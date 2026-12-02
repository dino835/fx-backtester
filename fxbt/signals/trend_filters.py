"""E3-B direction filters (pre-registered in reports/e3_trend_filter/PREREG.md).

Each filter returns +1 / -1 / 0 at a time t using only higher-timeframe bars whose END is at or
before t (no forming bar). HTF bars are resampled from the engine's M5 arrays (UTC, left-labelled),
so the backtest and the live scan compute them identically.

  d1_ema     : baseline, D1 EMA50 vs EMA200 (delegates to the frozen HTF.d1_ema_dir)
  st_h4/st_h1: SuperTrend(10, 3) direction on H4 / H1
  ema_stack  : H4 EMA21>EMA50 and H1 EMA21>EMA50 (+1), both < (-1), disagree (0)
  adx_h4_20/25: H4 ADX(14)+DMI, +DI vs -DI, only when ADX > 20 / 25, else 0
"""
from __future__ import annotations
import os
from pathlib import Path

import numpy as np
import pandas as pd

from fxbt.indicators import ema, supertrend

TREND_FILTERS = ("d1_ema", "st_h4", "st_h1", "ema_stack", "adx_h4_20", "adx_h4_25")
DEFAULT_TREND = "d1_ema"
CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "e3_trend.yaml"
ENV_KEY = "FXBT_E3_TREND"


def active_trend() -> str:
    """Config switch: env FXBT_E3_TREND wins, else config/e3_trend.yaml `trend_filter`, else d1_ema."""
    env = os.environ.get(ENV_KEY, "").strip()
    if env:
        name = env
    else:
        name = DEFAULT_TREND
        if CONFIG_PATH.exists():
            import yaml
            cfg = yaml.safe_load(CONFIG_PATH.read_text()) or {}
            name = str(cfg.get("trend_filter") or DEFAULT_TREND)
    if name not in TREND_FILTERS:
        raise ValueError(f"unknown E3 trend filter {name!r}; choose from {TREND_FILTERS}")
    return name


# ---------- HTF construction --------------------------------------------------

def _htf(D, freq: str) -> pd.DataFrame:
    key = ("_htf", freq)
    cache = D.setdefault("_trend_cache", {})
    if key in cache:
        return cache[key]
    idx = pd.DatetimeIndex(D["index"])
    idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    m5 = pd.DataFrame({"open": D["o"], "high": D["h"], "low": D["l"], "close": D["c"]}, index=idx)
    out = m5.resample(freq, label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    cache[key] = out
    return out


def _end_ns(bars: pd.DataFrame, freq: str) -> np.ndarray:
    ends = bars.index + pd.tseries.frequencies.to_offset(freq)
    return np.asarray(ends.as_unit("ns").asi8, dtype=np.int64)


def dmi(h, l, c, n: int = 14):
    """Wilder +DI, -DI and ADX (standard J. Welles Wilder definitions, causal)."""
    h, l, c = (np.asarray(x, float) for x in (h, l, c))
    up = np.r_[np.nan, np.diff(h)]
    dn = np.r_[np.nan, -np.diff(l)]
    plus = np.where((up > dn) & (up > 0), up, 0.0)
    minus = np.where((dn > up) & (dn > 0), dn, 0.0)
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    a = 1.0 / n
    s = lambda x: pd.Series(x).ewm(alpha=a, adjust=False, min_periods=n).mean().to_numpy()
    atr = s(tr)
    with np.errstate(invalid="ignore", divide="ignore"):
        pdi = 100 * s(plus) / atr
        mdi = 100 * s(minus) / atr
        dx = 100 * np.abs(pdi - mdi) / (pdi + mdi)
    adx = pd.Series(dx).ewm(alpha=a, adjust=False, min_periods=n).mean().to_numpy()
    return pdi, mdi, adx


def _series(D, name: str):
    """(end_ns, dir) arrays for a filter, cached on D."""
    cache = D.setdefault("_trend_cache", {})
    if name in cache:
        return cache[name]
    if name in ("st_h4", "st_h1"):
        freq = "4h" if name == "st_h4" else "1h"
        b = _htf(D, freq)
        _, d = supertrend(b.high.to_numpy(), b.low.to_numpy(), b.close.to_numpy(), 10, 3.0)
        d = d.astype(int)
        d[:10] = 0  # ATR(10) warm-up
        res = (_end_ns(b, freq), d)
    elif name == "ema_stack":
        parts = []
        for freq in ("4h", "1h"):
            b = _htf(D, freq)
            e21, e50 = ema(b.close, 21).to_numpy(), ema(b.close, 50).to_numpy()
            d = np.where(e21 > e50, 1, np.where(e21 < e50, -1, 0))
            d[~(np.isfinite(e21) & np.isfinite(e50))] = 0
            parts.append((_end_ns(b, freq), d.astype(int)))
        res = ("stack", parts)
    elif name in ("adx_h4_20", "adx_h4_25"):
        thr = 20.0 if name.endswith("20") else 25.0
        b = _htf(D, "4h")
        pdi, mdi, adx = dmi(b.high.to_numpy(), b.low.to_numpy(), b.close.to_numpy(), 14)
        d = np.where(pdi > mdi, 1, np.where(pdi < mdi, -1, 0))
        ok = np.isfinite(adx) & (adx > thr) & np.isfinite(pdi) & np.isfinite(mdi)
        d = np.where(ok, d, 0).astype(int)
        res = (_end_ns(b, "4h"), d)
    else:
        raise ValueError(name)
    cache[name] = res
    return res


def _at(end_ns, d, t_ns: int) -> int:
    k = int(np.searchsorted(end_ns, t_ns, side="right")) - 1
    return int(d[k]) if k >= 0 else 0


def trend_dir(D, t, name: str = DEFAULT_TREND) -> int:
    """Direction at time t from bars completed at or before t."""
    if name == "d1_ema":
        import sys
        root = Path(__file__).resolve().parents[2]
        if str(root / "scripts") not in sys.path:
            sys.path.insert(0, str(root / "scripts"))
        import e1_htf_prereg as HTF
        return int(HTF.d1_ema_dir(D["d1"], t))
    t = pd.Timestamp(t)
    t = t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
    t_ns = int(t.as_unit("ns").value)
    s = _series(D, name)
    if isinstance(s[0], str):
        (e4, d4), (e1, d1) = s[1]
        a, b = _at(e4, d4, t_ns), _at(e1, d1, t_ns)
        return a if (a == b and a != 0) else 0
    return _at(s[0], s[1], t_ns)
