"""Pack live M5/M1/D1 frames into the E3 engine book so sig_e3 can run unchanged."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from fxbt.config import instruments
from fxbt.indicators import ema, wilder_atr_np, chandelier_stops
from fxbt.news import _asi8_ns
import day_trend_prereg as DT
import e1_prereg as E1
import e1_htf_prereg as HTF
import e2_prereg as E2

NY = E1.NY
LON = E1.LON


def _ohlc_np(df: pd.DataFrame):
    return (df["open"].to_numpy(float), df["high"].to_numpy(float),
            df["low"].to_numpy(float), df["close"].to_numpy(float))


def pack_book(inst: str, m5: pd.DataFrame, m1: pd.DataFrame, d1: pd.DataFrame | None = None) -> dict:
    """Build the same D dict E3.sig_e3 expects, at zero live costs, no news pad."""
    if m5 is None or len(m5) < 8:
        raise ValueError(f"{inst}: not enough M5 bars to pack")
    if m1 is None or len(m1) < 2:
        m1 = m5.copy()
    ic0 = instruments()[inst]
    ic = {**ic0, "slippage": 0.0, "slippage_pct": 0.0, "commission_per_million": 0.0}
    o, h, l, c = _ohlc_np(m5)
    atr = wilder_atr_np(h, l, c, 14)
    ema20 = ema(pd.Series(c), 20).to_numpy(float)
    ts = _asi8_ns(m5.index)
    t1 = _asi8_ns(m1.index)
    i5 = np.clip(np.searchsorted(ts, t1, "right") - 1, 0, len(ts) - 1)
    m1d = dict(
        ts=t1, o=m1["open"].to_numpy(float), h=m1["high"].to_numpy(float),
        l=m1["low"].to_numpy(float), c=m1["close"].to_numpy(float), i5=i5,
    )
    idx = pd.DatetimeIndex(m5.index)
    if idx.tz is None:
        idx = idx.tz_localize("UTC")
    else:
        idx = idx.tz_convert("UTC")
    ny = idx.tz_convert(NY)
    lon = idx.tz_convert(LON)
    sh, slv = DT.confirmed_swings(h, l)
    n = len(c)
    z = np.zeros(n, dtype=float)
    news = np.zeros(n, dtype=bool)

    # D1 EMA50/200 — prefer the long Yahoo daily frame; fall back to resampling M5.
    if d1 is not None and len(d1) >= 50:
        d1u = d1.copy()
        d1u.index = pd.DatetimeIndex(d1u.index)
        if d1u.index.tz is None:
            d1u.index = d1u.index.tz_localize("UTC")
        else:
            d1u.index = d1u.index.tz_convert("UTC")
        if "ema50" not in d1u or "ema200" not in d1u:
            close = d1u["close"]
            d1u = d1u.copy()
            d1u["ema50"] = ema(close, 50)
            d1u["ema200"] = ema(close, 200)
        d1_frame = d1u
    else:
        ohlc = pd.DataFrame({"open": o, "high": h, "low": l, "close": c}, index=idx)
        d1_frame, _h4 = HTF.resample_htf(ohlc)

    ohlc = pd.DataFrame({"open": o, "high": h, "low": l, "close": c}, index=idx)
    m15 = ohlc.resample("15min", label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}
    ).dropna()
    m15_sh, m15_sl = DT.confirmed_swings(m15.high.to_numpy(), m15.low.to_numpy(), left=1, right=1)
    ch_l, ch_s, _ = chandelier_stops(h, l, c, n=22, mult=3.0)

    return dict(
        inst=inst, ic=ic, o=o, h=h, l=l, c=c, atr=atr, ema20=ema20,
        sp=z, sp_ex=z, sp_dk=z, news=news,
        ts=ts, m1=m1d, index=idx, year=idx.year.to_numpy(), n=n,
        ny_m=ny.minute.to_numpy() + ny.hour.to_numpy() * 60,
        lon_m=lon.minute.to_numpy() + lon.hour.to_numpy() * 60,
        ny_date=ny.normalize(), lon_date=lon.normalize(),
        ny_date_i=ny.normalize().asi8, lon_date_i=lon.normalize().asi8,
        swing_hi=sh, swing_lo=slv, h4_dir=np.zeros(n, dtype=int), cost_unit=0.0,
        d1=d1_frame,
        m15_index=m15.index, m15_ts=_asi8_ns(m15.index),
        m15_sh=m15_sh, m15_sl=m15_sl,
        ch_long=ch_l, ch_short=ch_s,
    )
