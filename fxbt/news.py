"""Economic-calendar loader + news blackout filter.

Source: ForexFactory weekly calendar pages (free, public, no login). Each event carries a unix
'dateline' so timestamps are exact UTC independent of display timezone. Pages are cached under
data/raw/forexfactory/<week>.html so the scrape is resumable; the parsed calendar is written to
data/calendar/economic_calendar.csv (all medium/high impact events, UTC) with a 'category' tag
for the key releases: NFP, CPI, FOMC, ECB, BOE, BOJ.

Please scrape politely (default 1 page / 2 s) - ForexFactory's terms discourage heavy automated use.
"""
from __future__ import annotations
import os
import re
import time
import json
import datetime as dt
import numpy as np
import pandas as pd
import requests
from .config import RAW, DATA

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
CAL_CSV = DATA / "calendar" / "economic_calendar.csv"
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]

# (currency, regex on event name) -> category
CATEGORIES = [
    ("NFP", "USD", r"^Non-Farm Employment Change$"),
    ("CPI", "USD", r"^(?:Core )?CPI m/m$|^CPI y/y$"),
    ("CPI", "GBP", r"^CPI y/y$"),
    ("CPI", "EUR", r"CPI Flash Estimate y/y|^CPI Flash Estimate|^Core CPI Flash Estimate y/y"),
    ("CPI", "JPY", r"Tokyo Core CPI y/y|^National Core CPI y/y"),
    ("FOMC", "USD", r"^Federal Funds Rate$|^FOMC Statement$|^FOMC Press Conference$"),
    ("ECB", "EUR", r"^Main Refinancing Rate$|^Monetary Policy Statement$|^ECB Press Conference$|^Deposit Facility Rate$"),
    ("BOE", "GBP", r"^Official Bank Rate$|^MPC Official Bank Rate Votes$|^Monetary Policy Summary$"),
    ("BOJ", "JPY", r"^BOJ Policy Rate$|^Monetary Policy Statement$|^BOJ Press Conference$"),
]

EVENT_RE = re.compile(
    r'"name":"(?P<name>(?:[^"\\]|\\.)*)".*?"dateline":(?P<ts>\d+),"country":"(?P<country>[^"]*)","currency":"(?P<ccy>[^"]*)"'
    r'.*?"impactName":"(?P<impact>[^"]*)".*?"timeLabel":"(?P<tl>[^"]*)".*?"actual":"(?P<actual>[^"]*)","previous":"(?P<prev>[^"]*)"'
    r',"revision":"[^"]*","forecast":"(?P<fc>[^"]*)"', re.S)


def _week_key(d: dt.date) -> str:
    return f"{MONTHS[d.month-1]}{d.day}.{d.year}"


def fetch_weeks(start: dt.date, end: dt.date, delay: float = 2.0, log=print):
    d = start - dt.timedelta(days=(start.weekday() + 1) % 7)  # FF weeks start Sunday
    fetch_weeks.fails = 0
    cache = RAW / "forexfactory"
    cache.mkdir(parents=True, exist_ok=True)
    s = requests.Session(); s.headers["User-Agent"] = UA
    while d <= end:
        k = _week_key(d)
        p = cache / f"{d.isoformat()}.html"
        recent = (dt.date.today() - d).days < 14
        if not p.exists() or recent:
            # FXBT_CAL_MAX_CONSECUTIVE_FAILS lets CI stop after a few blocked weeks
            # instead of spending hours on a source that is refusing the runner.
            try:
                fail_limit = int(os.environ.get("FXBT_CAL_MAX_CONSECUTIVE_FAILS", "0") or "0")
            except ValueError:
                fail_limit = 0
            attempts = 2 if fail_limit else 5
            ok = False
            for attempt in range(attempts):
                try:
                    r = s.get(f"https://www.forexfactory.com/calendar?week={k}", timeout=30)
                    if r.status_code == 200 and '"dateline"' in r.text:
                        p.write_text(r.text); ok = True; break
                except requests.RequestException:
                    pass
                time.sleep(delay * (attempt + 2))
            if ok:
                fetch_weeks.fails = 0
            else:
                fetch_weeks.fails = getattr(fetch_weeks, "fails", 0) + 1
                log(f"failed week {k}")
                if fail_limit and fetch_weeks.fails >= fail_limit:
                    raise RuntimeError(
                        f"ForexFactory failed {fetch_weeks.fails} weeks in a row (last {k}). "
                        "Stopping so a blocked runner does not keep scraping. "
                        "Build the calendar locally if GitHub runners are blocked, then re-run build-data; "
                        "cached HTML pages are reused."
                    )
            time.sleep(delay)
        else:
            fetch_weeks.fails = 0
        if d.day <= 7 and d.month == 1:
            log(f"calendar: fetched through {d}")
        d += dt.timedelta(days=7)


def parse_cache() -> pd.DataFrame:
    rows = []
    for p in sorted((RAW / "forexfactory").glob("*.html")):
        txt = p.read_text()
        # split into event objects to keep the regex local
        for chunk in txt.split('{"id":')[1:]:
            m = EVENT_RE.search(chunk[:4000])
            if not m:
                continue
            g = m.groupdict()
            rows.append({
                "time_utc": pd.Timestamp(int(g["ts"]), unit="s", tz="UTC"),
                "currency": g["ccy"], "event": json.loads(f'"{g["name"]}"'),
                "impact": g["impact"], "time_label": g["tl"],
                "actual": g["actual"], "forecast": g["fc"], "previous": g["prev"],
            })
    df = pd.DataFrame(rows).drop_duplicates(subset=["time_utc", "currency", "event"]).sort_values("time_utc")
    df["all_day"] = ~df["time_label"].str.contains(r"\d", regex=True)
    df["category"] = ""
    for cat, ccy, rx in CATEGORIES:
        m = (df.currency == ccy) & df.event.str.contains(rx, regex=True) & (df.category == "")
        df.loc[m, "category"] = cat
    return df


def build_calendar(start="2012-01-01", end=None, log=print) -> pd.DataFrame:
    end = dt.date.fromisoformat(end) if end else dt.date.today() + dt.timedelta(days=7)
    fetch_weeks(dt.date.fromisoformat(start), end, log=log)
    df = parse_cache()
    df = df[df.impact.isin(["high", "medium"]) | (df.category != "")]
    CAL_CSV.parent.mkdir(parents=True, exist_ok=True)
    out = df.copy(); out["time_utc"] = out["time_utc"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    out.to_csv(CAL_CSV, index=False)
    return df


def load_calendar(path=CAL_CSV) -> pd.DataFrame:
    df = pd.read_csv(path, keep_default_na=False)
    df["time_utc"] = pd.to_datetime(df["time_utc"], utc=True)
    return df


# instrument -> currencies whose news matters
INSTRUMENT_CCYS = {"EURUSD": ["EUR", "USD"], "GBPUSD": ["GBP", "USD"], "USDJPY": ["USD", "JPY"],
                   "USDCAD": ["USD", "CAD"],
                   "XAUUSD": ["USD"], "SPX500": ["USD"], "NAS100": ["USD"], "BTCUSD": ["USD"]}


class NewsFilter:
    """Callable entry filter: returns True (= block) if t is within [event-before, event+after].

    NewsFilter(cal, instrument="EURUSD", categories=["NFP","CPI","FOMC","ECB"], before=30, after=30)
    impacts=["high"] adds every high-impact event for the instrument's currencies.
    All-day / tentative events are ignored (no reliable time)."""

    def __init__(self, cal: pd.DataFrame, instrument: str | None = None, categories=None, impacts=None,
                 currencies=None, before: int = 30, after: int = 30):
        ccys = currencies or INSTRUMENT_CCYS.get(instrument, None)
        m = ~cal["all_day"].astype(bool)
        if ccys:
            m &= cal.currency.isin(ccys)
        sel = pd.Series(False, index=cal.index)
        if categories:
            sel |= cal.category.isin(categories)
        if impacts:
            sel |= cal.impact.isin(impacts)
        ev = cal[m & sel]["time_utc"].sort_values()
        self.times = ev.values.astype("datetime64[ns]").astype("int64")
        self.before = before * 60 * 10**9
        self.after = after * 60 * 10**9
        self.n_events = len(ev)

    def __call__(self, t) -> bool:
        x = pd.Timestamp(t).value
        j = np.searchsorted(self.times, x - self.after)
        return j < len(self.times) and self.times[j] <= x + self.before



def _asi8_ns(idx) -> np.ndarray:
    """DatetimeIndex.asi8 as nanoseconds. Pandas 2 often stores UTC bars as datetime64[us]."""
    idx = pd.DatetimeIndex(idx)
    if getattr(idx, "tz", None) is None:
        idx = idx.tz_localize("UTC")
    else:
        idx = idx.tz_convert("UTC")
    if hasattr(idx, "as_unit"):
        return np.asarray(idx.as_unit("ns").asi8, dtype=np.int64)
    ts = np.asarray(idx.asi8, dtype=np.int64)
    unit = getattr(idx, "unit", None)
    mul = {"ns": 1, "us": 1_000, "ms": 1_000_000, "s": 1_000_000_000}
    if unit in mul:
        return ts * mul[unit]
    if ts.size and abs(int(np.max(np.abs(ts)))) < 1e14:
        return ts * 1_000_000
    if ts.size and abs(int(np.max(np.abs(ts)))) < 1e17:
        return ts * 1_000
    return ts


def event_window_mask(index, event_times, before_min: int = 30, after_min: int = 30) -> np.ndarray:
    """True where each index timestamp falls in [event - before, event + after].

    Window and timestamps are both in nanoseconds. This is the fix for the
    session-open bug, which used w = minutes * 60 * 10**9 (ns) against
    DatetimeIndex.asi8 values that were in microseconds, so the window was
    ~20.8 days and almost every bar was tagged as news.
    """
    n = len(index)
    out = np.zeros(n, dtype=bool)
    if n == 0 or event_times is None:
        return out
    ev = pd.DatetimeIndex(pd.to_datetime(event_times, utc=True, errors="coerce")).dropna()
    if ev.empty:
        return out
    ev_ns = np.sort(_asi8_ns(ev))
    ts = _asi8_ns(index)
    before = int(before_min) * 60 * 10**9
    after = int(after_min) * 60 * 10**9
    j = np.searchsorted(ev_ns, ts)
    for k in range(n):
        i = j[k]
        if i < len(ev_ns) and ev_ns[i] - ts[k] <= after:
            out[k] = True
        elif i > 0 and ts[k] - ev_ns[i - 1] <= before:
            out[k] = True
    return out


def news_mask_for_instrument(index, instrument: str, calendar: pd.DataFrame | None = None,
                             before_min: int = 30, after_min: int = 30,
                             impacts=("high",)) -> np.ndarray:
    """High-impact (default) events for the instrument's currencies, ±window minutes."""
    if calendar is None:
        calendar = load_calendar()
    cal = calendar
    if "all_day" in cal.columns:
        cal = cal[~cal["all_day"].astype(str).isin(["True", "true", "1"])]
    if impacts and "impact" in cal.columns:
        cal = cal[cal.impact.isin(list(impacts))]
    ccys = INSTRUMENT_CCYS.get(instrument)
    if ccys is None:
        ccys = [instrument[:3], instrument[3:6]] if len(instrument) >= 6 else ["USD"]
    if "currency" in cal.columns:
        cal = cal[cal.currency.isin(ccys)]
    times = cal["time_utc"] if "time_utc" in cal.columns else []
    return event_window_mask(index, times, before_min, after_min)
