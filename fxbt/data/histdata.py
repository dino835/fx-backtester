"""Free HistData.com M1 bid OHLC downloader (no account needed).

Why: Dukascopy's free datafeed throttles this box hard (HTTP 503/429 on most requests), so
HistData is the primary M1 source for FX, gold and the S&P 500 CFD. HistData timestamps are
EST *without* DST (fixed UTC-5); we convert to UTC. Bid only, no ask -> spread comes from the
spread model (Dukascopy hourly bid/ask where fetched, otherwise config defaults).

Past years come as one zip per year, the current year as one zip per month.
Raw zips cached in data/raw/histdata/<SYM>/<YYYY>.zip or <YYYY><MM>.zip. Completed periods are
never re-downloaded (resumable/idempotent); the current month is refreshed on every run.
"""
from __future__ import annotations
import io
import re
import time
import zipfile
import datetime as dt
import pandas as pd
import requests
from ..config import RAW, PARQUET, fetch_tries

PAGE = "https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/{sym}/{period}"
GET = "https://www.histdata.com/get.php"


def _fetch(sym: str, year: int, month: int | None, tries: int | None = None) -> bytes:
    if tries is None:
        tries = fetch_tries(6)
    period = f"{year}" if month is None else f"{year}/{month}"
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0 (fx-backtester research)"
    delay = 3
    for _ in range(tries):
        try:
            page = s.get(PAGE.format(sym=sym.lower(), period=period), timeout=30).text
            tk = re.search(r'name="tk" id="tk" value="([^"]+)"', page).group(1)
            datemonth = re.search(r'name="datemonth" id="datemonth" value="([^"]+)"', page).group(1)
            r = s.post(GET, data={"tk": tk, "date": str(year), "datemonth": datemonth, "platform": "ASCII",
                                  "timeframe": "M1", "fxpair": sym.upper()},
                       headers={"Referer": PAGE.format(sym=sym.lower(), period=period)}, timeout=180)
            if r.status_code == 200 and r.content[:2] == b"PK":
                return r.content
        except (requests.RequestException, AttributeError):
            pass
        time.sleep(delay)
        delay *= 2
    raise RuntimeError(f"histdata fetch failed {sym} {period}")


def raw_files(sym: str, year: int, today: dt.date, log=print) -> list:
    d = RAW / "histdata" / sym
    d.mkdir(parents=True, exist_ok=True)
    if year < today.year:
        p = d / f"{year}.zip"
        if not p.exists():
            p.write_bytes(_fetch(sym, year, None)); log(f"[{sym}] fetched {year}")
        return [p]
    out = []
    for m in range(1, today.month + 1):
        p = d / f"{year}{m:02d}.zip"
        current = (m == today.month)
        if not p.exists() or current:
            try:
                p.write_bytes(_fetch(sym, year, m)); log(f"[{sym}] fetched {year}-{m:02d}")
            except RuntimeError as e:
                log(f"[{sym}] {e}")
                if not p.exists():
                    continue
        out.append(p)
    return out


def parse_zip(path) -> tuple[pd.DataFrame, str]:
    with zipfile.ZipFile(path) as z:
        csv = [n for n in z.namelist() if n.endswith(".csv")][0]
        txt = [n for n in z.namelist() if n.endswith(".txt")]
        status = z.read(txt[0]).decode("latin-1") if txt else ""
        df = pd.read_csv(io.BytesIO(z.read(csv)), sep=";", header=None,
                         names=["ts", "open", "high", "low", "close", "volume"])
    t = pd.to_datetime(df.pop("ts"), format="%Y%m%d %H%M%S") + pd.Timedelta(hours=5)  # EST(no DST) -> UTC
    df.index = t.dt.tz_localize("UTC")
    df.index.name = "time"
    return df.astype(float), status


def build_year(sym: str, name: str, year: int, today: dt.date, log=print):
    files = raw_files(sym, year, today, log)
    if not files:
        return None
    frames = [parse_zip(f)[0] for f in files]
    df = pd.concat(frames).sort_index()
    df = df[~df.index.duplicated()]
    # rows that leaked across the UTC year boundary belong to the neighbouring file
    df = df[df.index.year == year] if year < today.year else df[df.index.year >= year]
    for c in ["ask_open", "ask_high", "ask_low", "ask_close"]:
        df[c] = float("nan")
    out = PARQUET / name / f"{year}.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, compression="zstd")
    log(f"[{name}] wrote {out} ({len(df)} bars)")
    return out
