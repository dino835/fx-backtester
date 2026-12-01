"""Pluggable live bar sources. All frames are UTC, columns open/high/low/close."""
from __future__ import annotations
from dataclasses import dataclass
import pandas as pd

# Yahoo (and most web APIs) can leave the last bar still forming.
# Live scans use only just-closed bars.


def to_utc_ohlc(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or len(df) == 0:
        return pd.DataFrame(columns=["open", "high", "low", "close"])
    out = df.copy()
    out.columns = [str(c).strip().lower() for c in out.columns]
    rename = {}
    for c in list(out.columns):
        if c in ("adj close", "adjclose"):
            continue
        if c.startswith("open"):
            rename[c] = "open"
        elif c.startswith("high"):
            rename[c] = "high"
        elif c.startswith("low"):
            rename[c] = "low"
        elif c.startswith("close"):
            rename[c] = "close"
    out = out.rename(columns=rename)
    keep = [c for c in ("open", "high", "low", "close") if c in out.columns]
    out = out[keep].astype(float)
    idx = pd.DatetimeIndex(out.index)
    if idx.tz is None:
        idx = idx.tz_localize("UTC")
    else:
        idx = idx.tz_convert("UTC")
    out.index = idx
    out = out[~out.index.duplicated(keep="last")].sort_index()
    return out.dropna(subset=["open", "high", "low", "close"])


def drop_incomplete(df: pd.DataFrame, interval: str, now=None) -> pd.DataFrame:
    """Drop the last bar if it has not yet closed."""
    if df is None or len(df) == 0:
        return df
    now = pd.Timestamp(now) if now is not None else pd.Timestamp.now(tz="UTC")
    if now.tzinfo is None:
        now = now.tz_localize("UTC")
    else:
        now = now.tz_convert("UTC")
    off = pd.tseries.frequencies.to_offset(interval)
    idx = df.index
    if idx.tz is None:
        end = idx.tz_localize("UTC") + off
    else:
        end = idx.tz_convert("UTC") + off
    return df.loc[end <= now].copy()


def weekdays_only(df: pd.DataFrame) -> pd.DataFrame:
    """Match E1.prep: drop Saturday and Sunday bars."""
    if df is None or len(df) == 0:
        return df
    return df[df.index.day_of_week < 5].copy()


@dataclass(frozen=True)
class LiveBars:
    inst: str
    m5: pd.DataFrame
    m1: pd.DataFrame
    d1: pd.DataFrame
    source: str
    delay_note: str


class DataSource:
    """Fetch recent M5, M1 and D1 bars for one instrument."""

    name = "base"
    delay_note = ""

    def fetch(self, inst: str, now=None) -> LiveBars:
        raise NotImplementedError
