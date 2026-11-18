"""Sanity tests for fills, stops, targets, costs and the hold-out lock.  Run: python -m pytest -q"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fxbt.engine.backtester import Backtester, Signal
from fxbt.strategies.base import Strategy
from fxbt import validation as V

IC = {"quote_ccy": "USD", "commission_per_million": 0.0, "slippage": 0.0}
RC = {"initial_equity": 10000, "risk_pct": 1.0, "max_trades_per_day": 10, "max_open": 1, "sessions": None}


def bars(rows):
    idx = pd.date_range("2020-01-06 08:00", periods=len(rows), freq="15min", tz="UTC")
    df = pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=idx)
    df["spread"] = 0.0
    return df


class OneShot(Strategy):
    def __init__(self, at, sig):
        super().__init__(); self.at, self.sig = at, sig
    def on_bar(self, i, f, ctx):
        return self.sig if i == self.at else None


def test_fill_next_open_and_tp():
    b = bars([[1.0, 1.0, 1.0, 1.0], [1.01, 1.02, 1.005, 1.015], [1.015, 1.05, 1.01, 1.04]])
    r = Backtester(b, OneShot(0, Signal(1, sl_dist=0.01, tp_r=2)), IC, RC).run()
    t = r.trades.iloc[0]
    assert t.entry == pytest.approx(1.01)          # next bar open, not signal close
    assert t.exit_reason == "tp" and t.exit == pytest.approx(1.03)
    assert t.r == pytest.approx(2.0)


def test_stop_first_when_both_hit():
    b = bars([[1.0] * 4, [1.0, 1.0, 1.0, 1.0], [1.0, 1.05, 0.95, 1.0]])
    r = Backtester(b, OneShot(0, Signal(1, sl_dist=0.01, tp_r=1)), IC, RC).run()
    assert r.trades.iloc[0].exit_reason == "sl"
    assert r.trades.iloc[0].r == pytest.approx(-1.0)


def test_gap_through_stop_fills_at_open():
    b = bars([[1.0] * 4, [1.0, 1.0, 1.0, 1.0], [0.97, 0.98, 0.96, 0.97]])
    r = Backtester(b, OneShot(0, Signal(1, sl_dist=0.01, tp_r=2)), IC, RC).run()
    assert r.trades.iloc[0].r == pytest.approx(-3.0)


def test_spread_short_exit_on_ask():
    b = bars([[1.0] * 4, [1.0, 1.0, 1.0, 1.0], [1.0, 1.0, 0.97, 0.98]])
    b["spread"] = 0.001
    r = Backtester(b, OneShot(0, Signal(-1, sl_dist=0.01, tp_r=2)), IC, RC).run()
    t = r.trades.iloc[0]
    assert t.entry == pytest.approx(1.0)                 # short sells at bid
    assert t.exit == pytest.approx(0.98) and t.exit_reason == "tp"   # ask low 0.971 <= tp 0.98


def test_partial_and_breakeven():
    b = bars([[1.0] * 4, [1.0, 1.0, 1.0, 1.0], [1.0, 1.011, 1.0, 1.01], [1.01, 1.01, 0.99, 0.99]])
    sig = Signal(1, sl_dist=0.01, tp_r=3, partials=[(1.0, 0.5)], breakeven_r=1.0)
    r = Backtester(b, OneShot(0, sig), IC, RC).run()
    t = r.trades.iloc[0]
    assert t.r == pytest.approx(0.5)   # half at +1R, rest stopped at breakeven


def test_holdout_locked():
    with pytest.raises(V.HoldoutLockedError):
        V.guard("2021-01-01", "2023-01-01")
    V.guard("2015-01-01", "2022-01-01")  # tuning window is fine


class LimitShot(Strategy):
    def __init__(self, sig):
        super().__init__(); self.sig = sig
    def on_bar(self, i, f, ctx):
        return self.sig if i == 0 else None


def test_limit_fill_expiry_and_cancel():
    # short limit at 1.010: bar1 doesn't reach, bar2 touches -> fill at limit, bar3 hits tp 1.000
    b = bars([[1.0] * 4, [1.0, 1.005, 0.999, 1.004], [1.004, 1.012, 1.003, 1.008], [1.008, 1.008, 0.995, 0.996]])
    sig = Signal(-1, sl=1.020, tp=1.000, entry_limit=1.010)
    r = Backtester(b, LimitShot(sig), IC, RC).run()
    t = r.trades.iloc[0]
    assert t.entry == pytest.approx(1.010) and t.exit_reason == "tp" and t.r == pytest.approx(1.0)
    # expiry before the touch -> no trade
    sig2 = Signal(-1, sl=1.020, tp=1.000, entry_limit=1.010, expire_at=b.index[2])
    r2 = Backtester(b, LimitShot(sig2), IC, RC).run()
    assert len(r2.trades) == 0 and "expired" in set(r2.order_log.event)
    # price reaches the target first -> cancelled
    b3 = bars([[1.0] * 4, [1.0, 1.001, 0.998, 0.999], [0.999, 1.012, 0.999, 1.01]])
    sig3 = Signal(-1, sl=1.020, tp=0.9985, entry_limit=1.010, cancel_if=0.9985)
    r3 = Backtester(b3, LimitShot(sig3), IC, RC).run()
    assert len(r3.trades) == 0 and "cancelled_target_first" in set(r3.order_log.event)


def test_partial_price_then_breakeven_runner():
    b = bars([[1.0] * 4, [1.0, 1.0, 1.0, 1.0], [1.0, 1.0, 0.989, 0.99], [0.99, 1.0005, 0.99, 1.0]])
    sig = Signal(-1, sl_dist=0.01, partial_prices=[(0.99, 0.5)], be_after_partial=True)
    r = Backtester(b, OneShot(0, sig), IC, RC).run()
    t = r.trades.iloc[0]
    assert t.r == pytest.approx(0.5) and t.exit_reason == "trail_or_be"


def test_daily_loss_limit_blocks():
    rc = {**RC, "daily_loss_limit_pct": 0.5}
    class Two(Strategy):
        def on_bar(self, i, f, ctx):
            return Signal(1, sl_dist=0.01, tp_r=5) if i in (0, 2) else None
    b = bars([[1.0] * 4, [1.0, 1.0, 0.98, 0.98], [0.98] * 4, [0.98] * 4, [0.98] * 4])
    r = Backtester(b, Two(), IC, rc).run()
    assert len(r.trades) == 1 and "blocked_daily_loss_limit" in set(r.order_log.event)
