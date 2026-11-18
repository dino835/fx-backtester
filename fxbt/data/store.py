"""Load stored M1 parquet and resample to higher timeframes.

All bars are UTC, bid prices, labelled by bar OPEN time (left-closed, left-labelled).
Columns: open high low close volume [ask_open ask_high ask_low ask_close] spread
"""
from __future__ import annotations
import os
from pathlib import Path
import pandas as pd
import numpy as np
from ..config import PARQUET, DATA

TF = {"M1": "1min", "M5": "5min", "M15": "15min", "M30": "30min", "H1": "1h", "H4": "4h", "D1": "1D"}


def available_years(name: str) -> list[int]:
    d = PARQUET / name
    return sorted(int(p.stem) for p in d.glob("*.parquet")) if d.exists() else []


def load_m1(name: str, start=None, end=None) -> pd.DataFrame:
    start = pd.Timestamp(start, tz="UTC") if start is not None else None
    end = pd.Timestamp(end, tz="UTC") if end is not None else None
    frames = []
    for y in available_years(name):
        if start is not None and y < start.year:
            continue
        if end is not None and y > end.year:
            continue
        frames.append(pd.read_parquet(PARQUET / name / f"{y}.parquet"))
    if not frames:
        raise FileNotFoundError(f"no M1 data for {name} in {PARQUET/name}; run scripts/download.py {name}")
    df = pd.concat(frames).sort_index()
    if start is not None:
        df = df[df.index >= start]
    if end is not None:
        df = df[df.index < end]
    return df


def resample(m1: pd.DataFrame, tf: str) -> pd.DataFrame:
    """Resample M1 to tf. D1 bars use 22:00 UTC rollover (FX convention, approx. NY 17:00)."""
    if tf == "M1":
        return m1.copy()
    rule = "24h" if tf == "D1" else TF[tf]   # Hour-based rule: 'offset' is ignored for Day freq on tz-aware data
    agg = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum",
           "ask_open": "first", "ask_high": "max", "ask_low": "min", "ask_close": "last"}
    agg = {k: v for k, v in agg.items() if k in m1}
    kw = {"offset": "22h"} if tf == "D1" else {}
    out = m1.resample(rule, label="left", closed="left", **kw).agg(agg)
    return out.dropna(subset=["open"])


def attach_spread(df: pd.DataFrame, name: str, cfg: dict) -> pd.DataFrame:
    """Add a 'spread' column (price units) using, in order: real ask data, the Dukascopy hourly
    spread model (year, month, hour median), config default (absolute or % of price)."""
    df = df.copy()
    sp = pd.Series(np.nan, index=df.index)
    if "ask_open" in df and df["ask_open"].notna().any():
        sp = (df["ask_open"] - df["open"]).clip(lower=0)
    # FXBT_SPREAD_DIR lets a study pin a frozen snapshot of the spread models (the downloader keeps adding files)
    model = Path(os.environ.get("FXBT_SPREAD_DIR", DATA / "spread")) / f"{name}.parquet"
    if sp.isna().any() and model.exists():
        m = pd.read_parquet(model).set_index(["year", "month", "hour"])["spread"]
        key = pd.MultiIndex.from_arrays([df.index.year, df.index.month, df.index.hour])
        modeled = pd.Series(m.reindex(key).values, index=df.index)
        yh = m.groupby(level=[0, 2]).median()   # (year, hour) for unsampled months
        k2 = pd.MultiIndex.from_arrays([df.index.year, df.index.hour])
        modeled = modeled.fillna(pd.Series(yh.reindex(k2).values, index=df.index))
        # fill holes in the model with that instrument-year's median
        ymed = m.groupby(level=0).median()
        modeled = modeled.fillna(pd.Series(ymed.reindex(df.index.year).values, index=df.index))
        sp = sp.fillna(modeled)
    if sp.isna().any():
        if cfg.get("spread_default_pct"):
            sp = sp.fillna(df["open"] * cfg["spread_default_pct"])
        else:
            sp = sp.fillna(cfg.get("spread_default", 0.0))
    # floor at config default * 0.5 to avoid unrealistically tight modelled spreads
    floor = (df["open"] * cfg["spread_default_pct"] * 0.5) if cfg.get("spread_default_pct") else cfg.get("spread_default", 0.0) * 0.5
    df["spread"] = np.maximum(sp.values, floor)
    return df


def load_bars(name: str, tf: str, cfg: dict, start=None, end=None) -> pd.DataFrame:
    return attach_spread(resample(load_m1(name, start, end), tf), name, cfg)
