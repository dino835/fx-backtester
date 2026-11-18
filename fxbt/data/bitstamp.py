"""Free Bitstamp BTC/USD M1 OHLC downloader (public API, no key).

Used for BTCUSD because Dukascopy's BTCUSD M1 history only starts around mid-2017.
Bitstamp has no bid/ask in OHLC, so the spread is modelled from config (spread_default_pct).
Raw monthly chunks are cached as parquet under data/raw/bitstamp/<YYYY>/<MM>.parquet; complete
months are never re-fetched (resumable/idempotent).
"""
from __future__ import annotations
import time
import datetime as dt
import pandas as pd
import requests
from ..config import RAW, PARQUET, fetch_tries

API = "https://www.bitstamp.net/api/v2/ohlc/{pair}/"


def _get(pair, start_ts, limit=1000, tries=None):
    if tries is None:
        tries = fetch_tries(8)
    delay = 2
    for _ in range(tries):
        try:
            r = requests.get(API.format(pair=pair), params={"step": 60, "limit": limit, "start": start_ts}, timeout=(10, 30))
            if r.status_code == 200:
                return r.json()["data"]["ohlc"]
        except (requests.RequestException, ValueError, KeyError):
            pass
        time.sleep(delay)
        delay = min(delay * 2, 60)
    raise RuntimeError(f"bitstamp fetch failed at {start_ts}")


def download_month(pair: str, year: int, month: int, today: dt.date, log=print) -> pd.DataFrame | None:
    p = RAW / "bitstamp" / pair / f"{year:04d}" / f"{month:02d}.parquet"
    m_start = dt.datetime(year, month, 1, tzinfo=dt.timezone.utc)
    m_end = dt.datetime(year + (month == 12), month % 12 + 1, 1, tzinfo=dt.timezone.utc)
    complete = m_end.date() <= today
    if p.exists() and complete:
        return pd.read_parquet(p)
    ts = int(m_start.timestamp())
    end_ts = int(min(m_end, dt.datetime.combine(today, dt.time(), dt.timezone.utc)).timestamp())
    rows = []
    while ts < end_ts:
        chunk = _get(pair, ts)
        if not chunk:
            break
        rows.extend(chunk)
        last = int(chunk[-1]["timestamp"])
        if last + 60 <= ts:
            break
        ts = last + 60
        time.sleep(0.15)
    if not rows:
        return None
    df = pd.DataFrame(rows)
    df["time"] = pd.to_datetime(df["timestamp"].astype("int64"), unit="s", utc=True)
    df = df.drop(columns="timestamp").set_index("time").astype(float)
    df = df[(df.index >= m_start) & (df.index < m_end)]
    df = df[~df.index.duplicated()].sort_index()[["open", "high", "low", "close", "volume"]]
    p.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(p, compression="zstd")
    log(f"[BTCUSD] {year}-{month:02d}: {len(df)} bars")
    return df


def download(pair: str, name: str, start: dt.date, today: dt.date, log=print):
    for year in range(start.year, today.year + 1):
        frames = []
        for month in range(1, 13):
            if dt.date(year, month, 1) < dt.date(start.year, start.month, 1) or dt.date(year, month, 1) >= today:
                continue
            df = download_month(pair, year, month, today, log)
            if df is not None:
                frames.append(df)
        if frames:
            df = pd.concat(frames)
            # Bitstamp pads silent minutes with zero-volume flat bars -> drop
            flat = (df["volume"] <= 0) & (df["high"] == df["low"])
            df = df[~flat]
            for c in ["ask_open", "ask_high", "ask_low", "ask_close"]:
                df[c] = float("nan")
            out = PARQUET / name / f"{year}.parquet"
            out.parent.mkdir(parents=True, exist_ok=True)
            df.to_parquet(out, compression="zstd")
            log(f"[BTCUSD] wrote {out} ({len(df)} bars)")
