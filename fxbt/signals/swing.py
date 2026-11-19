"""Swing families S1-S3 (reports/swing_prereg/prereg.md). Pure functions, no I/O.

The backtest (scripts/swing_prereg.py) and the live runner (scripts/live_runner.py) both call these, so a signal
is computed identically in research and in execution.

Bars are pandas DataFrames with open/high/low/close columns. Every indicator value at row t uses rows <= t only,
and a signal at row t is meant to be entered at the open of row t+1.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

GRID = {"S1": ("target2R", "chandelier"), "S2": ("bb_in_kc", "atr_pct"), "S3": ("rsi2", "ibs")}
MAX_BARS = {"S1": 30, "S2": 20, "S3": 10}
S3_MARKETS = ("SPX500", "NAS100", "GER40", "XAUUSD")


# ---------------------------------------------------------------- bar building
def trading_keys(idx: pd.DatetimeIndex):
    """FX trading day rolls at 17:00 New York. Returns (trading date as int yyyymmdd, H4 slot 0..5)."""
    ny = idx.tz_convert("America/New_York").tz_localize(None) - pd.Timedelta(hours=17)
    day = ny.normalize()
    tdate = day + pd.Timedelta(days=1)
    mins = ((ny - day).total_seconds() // 60).astype(int)
    return (tdate.year * 10000 + tdate.month * 100 + tdate.day).to_numpy(), (np.asarray(mins) // 240).astype(int), tdate


def make_bars(m1: pd.DataFrame, tf: str) -> pd.DataFrame:
    """Aggregate M1 (bid) into H4 or D1 bars on the 17:00-NY clock. Weekend stubs (Sat/Sun trading dates) are dropped.
    Columns: open high low close tdate (yyyymmdd) i0 i1 (first/last M1 row) t0 (UTC ns of the first M1)."""
    td, slot, tdate = trading_keys(m1.index)
    keep = tdate.dayofweek.to_numpy() < 5
    key = td.astype(np.int64) * 10 + (slot if tf == "H4" else 0)
    key = np.where(keep, key, -1)
    st = np.r_[True, key[1:] != key[:-1]]
    first = np.flatnonzero(st); last = np.r_[first[1:] - 1, len(key) - 1]
    ok = key[first] >= 0
    first, last = first[ok], last[ok]
    o, h, l, c = (m1[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    hh = np.maximum.reduceat(h, np.flatnonzero(st))[ok]; ll = np.minimum.reduceat(l, np.flatnonzero(st))[ok]
    return pd.DataFrame({"open": o[first], "high": hh, "low": ll, "close": c[last], "tdate": td[first],
                         "i0": first, "i1": last, "t0": m1.index.asi8[first]})


# ---------------------------------------------------------------- indicators
def ema(x, n): return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()
def sma(x, n): return pd.Series(x).rolling(n).mean().to_numpy()


def atr(b, n=14):
    pc = b.close.shift(1).fillna(b.close)
    tr = np.maximum(b.high - b.low, np.maximum((b.high - pc).abs(), (b.low - pc).abs()))
    return tr.ewm(alpha=1 / n, adjust=False).mean().to_numpy()


def rsi(c, n):
    d = pd.Series(c).diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    rs = up / dn.replace(0, np.nan)
    return (100 - 100 / (1 + rs)).fillna(100).to_numpy()


def adx(b, n=14):
    up = b.high.diff(); dn = -b.low.diff()
    pdm = np.where((up > dn) & (up > 0), up, 0.0); mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    a = pd.Series(atr(b, n))
    pdi = 100 * pd.Series(pdm).ewm(alpha=1 / n, adjust=False).mean() / a
    mdi = 100 * pd.Series(mdm).ewm(alpha=1 / n, adjust=False).mean() / a
    dx = 100 * (pdi - mdi).abs() / (pdi + mdi).replace(0, np.nan)
    return dx.ewm(alpha=1 / n, adjust=False).mean().to_numpy()


def d1_indicators(d: pd.DataFrame, donchian: int = 20) -> pd.DataFrame:
    d = d.copy(); c = d.close.to_numpy()
    d["ema50"], d["ema200"] = ema(c, 50), ema(c, 200)
    d["sma5"], d["sma200"] = sma(c, 5), sma(c, 200)
    d["atr14"], d["atr20"] = atr(d, 14), atr(d, 20)
    d["rsi2"] = rsi(c, 2); d["adx14"] = adx(d, 14)
    rng = (d.high - d.low).replace(0, np.nan); d["ibs"] = ((d.close - d.low) / rng).fillna(0.5)
    m = pd.Series(c).rolling(20).mean(); sd = pd.Series(c).rolling(20).std(ddof=0); e20 = ema(c, 20)
    d["squeeze"] = ((m + 2 * sd) < (e20 + 1.5 * d.atr20)) & ((m - 2 * sd) > (e20 - 1.5 * d.atr20))
    d["atr_pct"] = pd.Series(d.atr14).rolling(252, min_periods=252).rank(pct=True)
    d["don_hi"] = d.high.rolling(donchian).max().shift(1); d["don_lo"] = d.low.rolling(donchian).min().shift(1)
    d["warm"] = np.arange(len(d)) >= 252
    return d


def h4_indicators(h: pd.DataFrame) -> pd.DataFrame:
    h = h.copy(); c = h.close.to_numpy()
    h["ema20"] = ema(c, 20); h["rsi14"] = rsi(c, 14); h["atr14"] = atr(h, 14)
    h["low5"] = h.low.rolling(5).min(); h["high5"] = h.high.rolling(5).max()
    return h


# ---------------------------------------------------------------- signals
# Each returns a DataFrame: t (signal-bar row in the management timeframe), side (+1/-1), stop (price), atr.
def s1_signals(h4: pd.DataFrame, d1: pd.DataFrame, trend: str = "ema50") -> pd.DataFrame:
    """S1 trend pullback. Trend from the last COMPLETED D1 bar (the previous trading date). trend='adx' = S1-fix."""
    j = np.searchsorted(d1.tdate.to_numpy(), h4.tdate.to_numpy(), "left") - 1
    v = j >= 0; jj = np.clip(j, 0, None)
    dc, e200, e50, ax, warm = (d1[x].to_numpy()[jj] for x in ("close", "ema200", "ema50", "adx14", "warm"))
    strong = (ax > 20) if trend == "adx" else None
    up = v & warm & (dc > e200) & ((e50 > e200) if strong is None else strong)
    dn = v & warm & (dc < e200) & ((e50 < e200) if strong is None else strong)
    mid = (h4.rsi14 >= 40) & (h4.rsi14 <= 60)
    L = up & mid & (h4.low <= h4.ema20) & (h4.close > h4.ema20) & (h4.close > h4.open)
    S = dn & mid & (h4.high >= h4.ema20) & (h4.close < h4.ema20) & (h4.close < h4.open)
    out = []
    for side, m, ref in ((1, L, h4.low5 - 0.5 * h4.atr14), (-1, S, h4.high5 + 0.5 * h4.atr14)):
        t = np.flatnonzero(m.to_numpy() & np.isfinite(ref.to_numpy()))
        out.append(pd.DataFrame({"t": t, "side": side, "stop": ref.to_numpy()[t], "atr": h4.atr14.to_numpy()[t]}))
    return pd.concat(out).sort_values("t").reset_index(drop=True)


def s2_signals(d1: pd.DataFrame, gate: str) -> pd.DataFrame:
    g = (d1["squeeze"] if gate == "bb_in_kc" else (d1.atr_pct < 0.35)).astype(float)
    recent = g.shift(1).rolling(5, min_periods=1).max().fillna(0).to_numpy() > 0
    ok = d1.warm.to_numpy() & recent
    L = ok & (d1.close > d1.don_hi).to_numpy(); S = ok & (d1.close < d1.don_lo).to_numpy()
    out = []
    for side, m in ((1, L), (-1, S)):
        t = np.flatnonzero(m)
        out.append(pd.DataFrame({"t": t, "side": side, "stop": np.nan, "atr": d1.atr14.to_numpy()[t]}))   # stop = 2 ATR from the fill
    return pd.concat(out).sort_values("t").reset_index(drop=True)


def s3_signals(d1: pd.DataFrame, trigger: str) -> pd.DataFrame:
    up = d1.warm.to_numpy() & (d1.close > d1.sma200).to_numpy()
    trig = (d1.rsi2 < 10).to_numpy() if trigger == "rsi2" else ((d1.ibs < 0.15) & (d1.close < d1.close.shift(1))).to_numpy()
    t = np.flatnonzero(up & trig)
    return pd.DataFrame({"t": t, "side": 1, "stop": np.nan, "atr": d1.atr14.to_numpy()[t]})


def latest_signal(family: str, option: str, h4: pd.DataFrame | None, d1: pd.DataFrame, fix: bool = False):
    """Live use: the signal (if any) produced by the LAST completed bar, as a dict, else None."""
    if family == "S1":
        s = s1_signals(h4_indicators(h4), d1_indicators(d1), "adx" if fix else "ema50"); last = len(h4) - 1
    elif family == "S2":
        s = s2_signals(d1_indicators(d1, 55 if fix else 20), option); last = len(d1) - 1
    else:
        s = s3_signals(d1_indicators(d1), option); last = len(d1) - 1
    s = s[s.t == last]
    return None if s.empty else s.iloc[0].to_dict()
