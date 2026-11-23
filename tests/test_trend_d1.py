"""trend_d1 strategy and the optional financing accrual in the engine.  Run: python -m pytest -q tests/test_trend_d1.py"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fxbt.engine.backtester import Backtester, Signal
from fxbt.strategies import base as sb
from fxbt.strategies.base import Strategy
from fxbt.strategies.trend_d1 import TrendD1

IC = {"quote_ccy": "USD", "commission_per_million": 0.0, "slippage": 0.0}
RC = {"initial_equity": 10000, "risk_pct": 1.0, "max_trades_per_day": None, "max_open": 1,
      "sessions": [], "flat_on_friday_utc_hour": None}


def make_bars(closes, spread=0.0):
    """Daily bars: each open is the previous close, wicks +-0.1 around the body."""
    c = np.asarray(closes, float)
    o = np.r_[c[0], c[:-1]]
    idx = pd.date_range("2020-01-06", periods=len(c), freq="1D", tz="UTC")
    df = pd.DataFrame({"open": o, "high": np.maximum(o, c) + 0.1, "low": np.minimum(o, c) - 0.1, "close": c}, index=idx)
    df["spread"] = spread
    return df


def signals(strat, bars):
    f = strat.prepare(bars)
    return f, [strat.on_bar(i, f, {"positions": []}) for i in range(len(bars))]


def test_registered_and_daily():
    assert sb.get("trend_d1") is TrendD1
    assert TrendD1.timeframe == "D1"


def test_unknown_mode_raises():
    with pytest.raises(ValueError):
        TrendD1(mode="nope").prepare(make_bars([100.0] * 30))


def test_donchian_breakout_uses_prior_channel_only():
    b = make_bars([100.0] * 60 + [105.0] * 6)
    f, sig = signals(TrendD1(mode="donchian", entry_n=50, atr_n=14), b)
    # the channel at bar 60 is the max high of bars 10..59, NOT including bar 60's own 105.1 high
    assert f["hh"].iloc[60] == pytest.approx(100.1)
    first = next(i for i, x in enumerate(sig) if x is not None)
    assert first == 60 and sig[60].side == 1
    assert sig[60].sl_dist == pytest.approx(3.0 * f["atr"].iloc[60])
    assert sig[60].trail_dist == pytest.approx(3.0 * f["atr"].iloc[60])
    assert all(x is None for x in sig[:60])               # flat prices and warm-up: nothing before the breakout
    assert sig[61] is None                                 # 105 does not exceed the new channel high 105.1


def test_donchian_short_and_long_only():
    b = make_bars([100.0] * 60 + [95.0] * 6)
    _, sig = signals(TrendD1(mode="donchian", entry_n=50, atr_n=14), b)
    assert sig[60] is not None and sig[60].side == -1
    _, sig = signals(TrendD1(mode="donchian", entry_n=50, atr_n=14, long_only=True), b)
    assert all(x is None for x in sig)


def test_no_signal_while_in_a_position():
    b = make_bars([100.0] * 60 + [105.0] * 6)
    s = TrendD1(mode="donchian", entry_n=50, atr_n=14)
    f = s.prepare(b)
    assert s.on_bar(60, f, {"positions": [object()]}) is None


def test_engine_enters_next_open_and_rides_the_trend():
    closes = [100.0] * 60 + [100.0 + k for k in range(1, 41)]       # breakout on bar 60, then +1 per day
    b = make_bars(closes)
    r = Backtester(b, TrendD1(mode="donchian", entry_n=50, atr_n=14), IC, RC).run()
    assert len(r.trades) == 1
    t = r.trades.iloc[0]
    assert t.side == 1 and t.entry == pytest.approx(101.0)          # open of bar 61 = close of the signal bar 60
    assert t.exit_reason == "end_of_data" and t.r > 0


def test_tsmom_rolls_every_hold_bars_in_a_steady_uptrend():
    closes = 100.0 * 1.001 ** np.arange(420)
    b = make_bars(closes)
    r = Backtester(b, TrendD1(mode="tsmom", lookback=252, hold_bars=21, atr_n=20), IC, RC).run()
    tr = r.trades
    assert len(tr) >= 5 and (tr.side == 1).all()
    body = tr.iloc[:-1]                                             # the last trade is cut by the end of data
    assert (body.exit_reason == "time").all() and (body.bars_held == 21).all()
    gaps = pd.to_datetime(tr.entry_time).diff().dropna().dt.days
    assert (gaps >= 21).all()
    assert tr.entry_time.iloc[0] >= b.index[252]                    # nothing before 252 bars of history exist


class OneShot(Strategy):
    def __init__(self, sig):
        super().__init__(); self.sig = sig
    def on_bar(self, i, f, ctx):
        return self.sig if i == 0 else None


def test_financing_default_off_and_exact_when_on():
    b = make_bars([100.0] * 30)
    sig = Signal(1, sl_dist=5.0, max_bars=10)
    r0 = Backtester(b, OneShot(sig), IC, RC).run().trades.iloc[0]
    assert r0.costs == pytest.approx(0.0) and r0.r == pytest.approx(0.0)
    # 36.5%/yr = 0.1%/day of notional. Risk 1% of 10,000 = 100 over a 5.0 stop -> 20 units -> notional 2,000.
    # Held 10 daily bars -> 10 x 0.1% x 2,000 = 20.0 = 0.2R.
    r1 = Backtester(b, OneShot(sig), IC, {**RC, "financing_pct_per_year": 36.5}).run().trades.iloc[0]
    assert r1.costs == pytest.approx(20.0)
    assert r1.r == pytest.approx(-0.2)
    assert r1.exit_reason == "time"


def test_financing_follows_the_calendar_across_a_weekend():
    # two bars either side of a 3-day gap: the position is charged for the gap, not for 1 day
    idx = pd.DatetimeIndex(["2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07", "2020-01-08"], tz="UTC")
    b = pd.DataFrame({"open": 100.0, "high": 100.1, "low": 99.9, "close": 100.0, "spread": 0.0}, index=idx)
    r = Backtester(b, OneShot(Signal(1, sl_dist=5.0, max_bars=2)), IC, {**RC, "financing_pct_per_year": 36.5}).run()
    t = r.trades.iloc[0]
    # entry bar 01-03 (survives -> accrues 3 days to 01-06), bar 01-06 (accrues 1 day to 01-07), then time exit
    assert t.costs == pytest.approx(20 * 100 * 0.001 * 4.0)
