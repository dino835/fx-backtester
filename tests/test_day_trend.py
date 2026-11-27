"""Unit tests for day-trend indicators, trailing path, and EOD flatten. No market data."""
import numpy as np
import pandas as pd
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from fxbt.indicators import supertrend, chandelier_stops, wilder_atr_np
import day_trend_prereg as DT


def _trend_up(n=80, start=100.0, step=0.5):
    close = start + step * np.arange(n)
    open_ = close - 0.2
    high = close + 0.3
    low = open_ - 0.1
    return open_, high, low, close


def test_supertrend_stays_below_an_uptrend():
    o, h, l, c = _trend_up()
    st, d = supertrend(h, l, c, period=10, mult=2.0)
    # After warmup, direction is long and the line is below price.
    assert (d[30:] == 1).all()
    assert np.all(st[30:] < c[30:])


def test_supertrend_stays_above_a_downtrend():
    o, h, l, c = _trend_up()
    # A clean downtrend (not a reversed uptrend, which would invert highs/lows wrongly).
    c = 140.0 - 0.5 * np.arange(len(c))
    o = c + 0.2
    h = o + 0.1
    l = c - 0.3
    st, d = supertrend(h, l, c, period=10, mult=2.0)
    assert (d[40:] == -1).all()
    assert np.all(st[40:] > c[40:])


def test_chandelier_long_stop_below_highest_high():
    o, h, l, c = _trend_up(n=40)
    long_s, short_s, atr = chandelier_stops(h, l, c, n=10, mult=3.0)
    assert np.nanmax(long_s[10:]) < np.nanmax(h)
    assert np.all(~np.isfinite(long_s[10:]) | (long_s[10:] < h[10:]))


def test_atr_trail_lets_a_winner_run_past_3R_then_exits_on_trail():
    """Synthetic M15+M1: long entry, trend runs, then a pullback hits the 3x ATR trail."""
    # 8 hours of M1 bars starting 08:00 UTC, treat as one session.
    idx1 = pd.date_range("2020-01-06 08:00", periods=8 * 60, freq="1min", tz="UTC")
    n = len(idx1)
    # Climb 0.2 per minute for 5 hours (300), then drop 8 points in 30 minutes.
    c1 = np.r_[np.linspace(100, 160, 300), np.linspace(160, 140, n - 300)]
    o1 = c1 - 0.05
    h1 = np.maximum(o1, c1) + 0.08
    l1 = np.minimum(o1, c1) - 0.08
    # Resample to M15
    df1 = pd.DataFrame({"open": o1, "high": h1, "low": l1, "close": c1}, index=idx1)
    df5 = df1.resample("15min").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    D = DT.pack_synthetic(df5, df1, spread=0.0)
    # Signal at first bar, stop 2.0 below the first close, trail 3x ATR, exit at last bar.
    s = dict(i=0, side=1, stop=float(df5.close.iloc[0] - 2.0), ex=len(df5) - 1, trail="atr", k_atr=3.0)
    r = DT.sim_trail(D, s, cm=0.0, sp=np.zeros(len(df5)))
    assert r is not None
    rr, cost, mfe, cls, dte, overnight = r
    assert overnight == 0
    assert mfe >= 3.0  # the run from 100 to 160 on a 2-point stop is ~30R
    assert rr > 3.0
    # Must not be an EOD-only 30R give-back: trail should have locked a large winner
    # after the drop from 160 to 140 (about 10 points = 5R off the peak, still >> 3R).
    assert rr > 5.0
    assert cls == DT.EXIT_TRAIL


def test_time_stop_flattens_same_session():
    idx1 = pd.date_range("2020-01-06 08:00", periods=4 * 60, freq="1min", tz="UTC")
    c1 = 100 + 0.01 * np.arange(len(idx1))
    df1 = pd.DataFrame({"open": c1, "high": c1 + 0.02, "low": c1 - 0.02, "close": c1}, index=idx1)
    df5 = df1.resample("15min").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    D = DT.pack_synthetic(df5, df1, spread=0.0)
    s = dict(i=0, side=1, stop=float(df5.close.iloc[0] - 5.0), ex=len(df5) - 1, trail="atr", k_atr=3.0)
    r = DT.sim_trail(D, s, cm=0.0, sp=np.zeros(len(df5)))
    assert r is not None
    rr, cost, mfe, cls, dte, overnight = r
    assert overnight == 0
    assert cls == DT.EXIT_TIME
    # Profit roughly the drift, well under a trail hit.
    assert rr > 0


def test_cost_cap_skips_tight_stops():
    idx1 = pd.date_range("2020-01-06 08:00", periods=60, freq="1min", tz="UTC")
    c1 = np.full(len(idx1), 100.0)
    df1 = pd.DataFrame({"open": c1, "high": c1 + 0.01, "low": c1 - 0.01, "close": c1}, index=idx1)
    df5 = df1.resample("15min").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    D = DT.pack_synthetic(df5, df1, spread=1.0)  # huge spread vs 0.05 stop
    D["ic"]["commission_per_million"] = 0.0
    D["ic"]["slippage"] = 0.0
    s = dict(i=0, side=1, stop=99.95, ex=len(df5) - 1, trail="atr", k_atr=3.0)
    r = DT.sim_trail(D, s, cm=1.0, sp=np.full(len(df5), 1.0), maxcost=0.10)
    assert r is None
