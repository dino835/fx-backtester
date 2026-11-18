"""Free Dukascopy M1 candle downloader (bid + ask), resumable and idempotent.

Raw daily .bi5 files are cached under data/raw/dukascopy/<SYM>/<YYYY>/<MM>/<DD>_<SIDE>.bi5
(a zero-byte file means "day has no data", e.g. weekend/holiday). Existing files are never
re-downloaded, so the job can be killed and restarted at any time.

bi5 format: LZMA-compressed big-endian records of 24 bytes:
  uint32 seconds-from-day-start, uint32 open, close, low, high (price*point), float32 volume
"""
from __future__ import annotations
import lzma
import struct
import time
import threading
import datetime as dt
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from ..config import RAW, PARQUET, fetch_tries

URL = "https://datafeed.dukascopy.com/datafeed/{sym}/{y:04d}/{m:02d}/{d:02d}/{side}_candles_min_1.bi5"
_session_local = threading.local()


def _session() -> requests.Session:
    s = getattr(_session_local, "s", None)
    if s is None:
        s = requests.Session()
        s.headers["User-Agent"] = "Mozilla/5.0 (fx-backtester research)"
        _session_local.s = s
    return s


def _get(url: str):
    """HTTP GET via curl: Dukascopy drops Python/OpenSSL TLS handshakes from this box (SSLEOFError)
    while curl works. Returns (status_code, bytes)."""
    import subprocess, tempfile, os
    fd, tmp = tempfile.mkstemp(suffix=".bi5"); os.close(fd)
    try:
        r = subprocess.run(["curl", "-s", "-m", "40", "-A", "Mozilla/5.0", "-o", tmp, "-w", "%{http_code}", url],
                           capture_output=True, text=True, timeout=60)
        code = int(r.stdout.strip() or 0)
        return code, open(tmp, "rb").read()
    except Exception:
        return 0, b""
    finally:
        os.unlink(tmp)


def raw_path(sym: str, day: dt.date, side: str) -> Path:
    return RAW / "dukascopy" / sym / f"{day.year:04d}" / f"{day.month:02d}" / f"{day.day:02d}_{side}.bi5"


def fetch_day(sym: str, day: dt.date, side: str, max_tries: int | None = None) -> str:
    if max_tries is None:
        max_tries = fetch_tries(8)
    """Download one day/side to the raw cache. Returns 'cached'|'ok'|'empty'|'fail'."""
    p = raw_path(sym, day, side)
    if p.exists():
        return "cached"
    url = URL.format(sym=sym, y=day.year, m=day.month - 1, d=day.day, side=side)
    delay = 2.0
    for _ in range(max_tries):
        try:
            code, content = _get(url)
            if code == 200:
                p.parent.mkdir(parents=True, exist_ok=True)
                tmp = p.with_suffix(".part")
                tmp.write_bytes(content)
                tmp.replace(p)
                return "ok" if content else "empty"
            if code == 404:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b"")
                return "empty"
            # 429 / 5xx -> back off
        except requests.RequestException:
            pass
        time.sleep(delay)
        delay = min(delay * 2, 60)
    return "fail"


def decode(path: Path, day: dt.date, point: float) -> pd.DataFrame:
    b = path.read_bytes() if path.exists() else b""
    if not b:
        return pd.DataFrame(columns=["time", "open", "high", "low", "close", "volume"])
    raw = lzma.decompress(b)
    arr = np.frombuffer(raw, dtype=np.dtype([("t", ">u4"), ("o", ">u4"), ("c", ">u4"), ("l", ">u4"), ("h", ">u4"), ("v", ">f4")]))
    base = pd.Timestamp(day, tz="UTC")
    return pd.DataFrame({
        "time": base + pd.to_timedelta(arr["t"].astype("int64"), unit="s"),
        "open": arr["o"].astype("float64") / point, "high": arr["h"].astype("float64") / point,
        "low": arr["l"].astype("float64") / point, "close": arr["c"].astype("float64") / point,
        "volume": arr["v"].astype("float64"),
    })


def days_in_range(start: dt.date, end: dt.date):
    d = start
    while d <= end:
        if d.weekday() != 5:  # Saturdays never trade (FX/CFD); BTC handled by another source
            yield d
        d += dt.timedelta(days=1)


def download(sym: str, start: dt.date, end: dt.date, workers: int = 4, log=print) -> dict:
    jobs = [(d, side) for d in days_in_range(start, end) for side in ("BID", "ASK") if not raw_path(sym, d, side).exists()]
    stats = {"cached_skipped": 0, "ok": 0, "empty": 0, "fail": 0, "todo": len(jobs)}
    t0 = time.time()
    with ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(fetch_day, sym, d, s): (d, s) for d, s in jobs}
        for i, f in enumerate(as_completed(futs), 1):
            res = f.result()
            stats[res if res != "cached" else "cached_skipped"] += 1
            if i % 200 == 0 or i == len(jobs):
                rate = i / max(time.time() - t0, 1e-9)
                eta = (len(jobs) - i) / max(rate, 1e-9)
                log(f"[{sym}] {i}/{len(jobs)} files  {rate:.1f}/s  ETA {eta/60:.1f} min  last={futs[f][0]}")
    return stats


def build_year(sym: str, name: str, year: int, point: float, end: dt.date) -> Path | None:
    """Combine cached raw days for a year into data/m1/<name>/<year>.parquet (bid OHLC + ask OHLC)."""
    start = dt.date(year, 1, 1)
    stop = min(dt.date(year, 12, 31), end)
    frames = []
    for d in days_in_range(start, stop):
        bid = decode(raw_path(sym, d, "BID"), d, point)
        if bid.empty:
            continue
        ask = decode(raw_path(sym, d, "ASK"), d, point)
        df = bid.set_index("time")
        if not ask.empty:
            a = ask.set_index("time")[["open", "high", "low", "close"]].add_prefix("ask_")
            df = df.join(a, how="left")
        frames.append(df)
    if not frames:
        return None
    df = pd.concat(frames).sort_index()
    df = df[~df.index.duplicated()]
    # Dukascopy pads non-trading minutes with flat zero-volume candles -> drop them
    flat = (df["volume"] <= 0) & (df["open"] == df["close"]) & (df["high"] == df["low"])
    df = df[~flat]
    for c in ["ask_open", "ask_high", "ask_low", "ask_close"]:
        if c not in df:
            df[c] = np.nan
    out = PARQUET / name / f"{year}.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.index.name = "time"
    df.to_parquet(out, compression="zstd")
    return out


# ---------------------------------------------------------------------------------------------
# Spread model: Dukascopy hourly BID/ASK candles, one file per month (few requests, survives the
# throttling that blocks bulk M1 downloads). Gives median spread by year/month/hour-of-day.
# ---------------------------------------------------------------------------------------------
HOUR_URL = "https://datafeed.dukascopy.com/datafeed/{sym}/{y:04d}/{m:02d}/{side}_candles_hour_1.bi5"


def fetch_hour_month(sym: str, year: int, month: int, side: str, current: bool, max_tries: int | None = None) -> str:
    if max_tries is None:
        max_tries = fetch_tries(10)
    p = RAW / "dukascopy_h1" / sym / f"{year:04d}{month:02d}_{side}.bi5"
    if p.exists() and not current:
        return "cached"
    url = HOUR_URL.format(sym=sym, y=year, m=month - 1, side=side)
    delay = 3.0
    for _ in range(max_tries):
        try:
            code, content = _get(url)
            if code in (200, 404):
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(content if code == 200 else b"")
                return "ok"
        except requests.RequestException:
            pass
        time.sleep(delay)
        delay = min(delay * 2, 90)
    return "fail"


def decode_hour_month(path: Path, year: int, month: int, point: float) -> pd.DataFrame:
    b = path.read_bytes() if path.exists() else b""
    if not b:
        return pd.DataFrame()
    raw = lzma.decompress(b)
    arr = np.frombuffer(raw, dtype=np.dtype([("t", ">u4"), ("o", ">u4"), ("c", ">u4"), ("l", ">u4"), ("h", ">u4"), ("v", ">f4")]))
    base = pd.Timestamp(year=year, month=month, day=1, tz="UTC")
    return pd.DataFrame({"open": arr["o"].astype("float64") / point, "close": arr["c"].astype("float64") / point, "volume": arr["v"].astype("float64")},
                        index=base + pd.to_timedelta(arr["t"].astype("int64"), unit="s"))


def build_spread_model(sym: str, name: str, start: dt.date, end: dt.date, point: float, log=print, months=(1, 4, 7, 10)):
    """Download hourly bid/ask months and write data/spread/<name>.parquet (year, month, hour -> spread).
    By default only Jan/Apr/Jul/Oct are sampled (pass months=None for all); the loader falls back to the
    (year, hour) median for unsampled months. The model is rewritten after every month so partial
    progress is usable."""
    from ..config import DATA
    rows = []
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        current = (y, m) == (end.year, end.month)
        if months and m not in months:  # sample months to keep request count low (throttled feed)
            m += 1
            if m == 13:
                y, m = y + 1, 1
            continue
        st = [fetch_hour_month(sym, y, m, s, current) for s in ("BID", "ASK")]
        if "fail" in st:
            log(f"[{name}] spread {y}-{m:02d} fetch failed (will retry next run)")
        bid = decode_hour_month(RAW / "dukascopy_h1" / sym / f"{y:04d}{m:02d}_BID.bi5", y, m, point)
        ask = decode_hour_month(RAW / "dukascopy_h1" / sym / f"{y:04d}{m:02d}_ASK.bi5", y, m, point)
        if not bid.empty and not ask.empty:
            j = bid.join(ask, rsuffix="_ask", how="inner")
            j = j[(j["volume"] > 0)]
            sp = (j["open_ask"] - j["open"]).clip(lower=0)
            g = sp.groupby(sp.index.hour).median()
            for h, v in g.items():
                rows.append({"year": y, "month": m, "hour": int(h), "spread": float(v)})
            out = DATA / "spread" / f"{name}.parquet"
            out.parent.mkdir(parents=True, exist_ok=True)
            pd.DataFrame(rows).to_parquet(out)
        m += 1
        if m == 13:
            y, m = y + 1, 1
    if rows:
        out = DATA / "spread" / f"{name}.parquet"
        out.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_parquet(out)
        log(f"[{name}] spread model written {out} ({len(rows)} cells)")
