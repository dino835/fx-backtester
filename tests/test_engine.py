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
