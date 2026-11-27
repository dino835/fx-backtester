"""Overnight costs are charged once: per-symbol swap XOR financing_pct_per_year, never both."""
import sys
from pathlib import Path
import pandas as pd
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fxbt.costs import resolve_overnight, check_overnight, apply_cost_profile, has_swap
from fxbt.engine.backtester import Backtester, Signal
from fxbt.strategies.base import Strategy

IC = {"quote_ccy": "USD", "commission_per_million": 0.0, "slippage": 0.0}
RC = {"initial_equity": 10000, "risk_pct": 1.0, "max_trades_per_day": None, "max_open": 1,
      "sessions": [], "flat_on_friday_utc_hour": None}


def make_bars(n=30):
    idx = pd.date_range("2020-01-06", periods=n, freq="1D", tz="UTC")
    return pd.DataFrame({"open": 100.0, "high": 100.1, "low": 99.9, "close": 100.0, "spread": 0.0}, index=idx)


class OneShot(Strategy):
    def __init__(self, sig):
        super().__init__(); self.sig = sig
    def on_bar(self, i, f, ctx):
        return self.sig if i == 0 else None


def run(ic, rc):
    return Backtester(make_bars(), OneShot(Signal(1, sl_dist=5.0, max_bars=10)), ic, rc).run().trades.iloc[0]


def test_flat_financing_alone_matches_the_existing_accrual():
    # Same numbers as tests/test_trend_d1.py: 36.5%/yr, 20 units, 10 days -> 20.0 = 0.2R
    t = run(IC, {**RC, "financing_pct_per_year": 36.5})
    assert t.costs == pytest.approx(20.0) and t.r == pytest.approx(-0.2)


def test_per_symbol_swap_alone_is_charged_and_financing_is_off():
    # 20 units / contract 100 = 0.2 lots; swap_long -10 USD/lot/night * 10 days = 20.0
    ic = {**IC, "contract_size": 100, "swap_long": -10.0, "swap_short": 0.0}
    t = run(ic, {**RC, "financing_pct_per_year": 0})
    assert t.costs == pytest.approx(20.0) and t.r == pytest.approx(-0.2)


def test_engine_raises_if_both_are_non_zero():
    ic = {**IC, "contract_size": 100, "swap_long": -10.0, "swap_short": 0.0}
    with pytest.raises(ValueError, match="double-count"):
        check_overnight({**RC, "financing_pct_per_year": 36.5}, ic)
    with pytest.raises(ValueError, match="double-count"):
        run(ic, {**RC, "financing_pct_per_year": 36.5})


def test_resolve_overnight_keeps_only_swap_and_the_engine_charges_it_once():
    ic = {**IC, "contract_size": 100, "swap_long": -10.0, "swap_short": 0.0}
    rc, ic2 = resolve_overnight({**RC, "financing_pct_per_year": 36.5}, ic)
    assert rc["financing_pct_per_year"] == 0.0 and has_swap(ic2)
    t = run(ic2, rc)
    # Would be 40.0 if both models were applied; 20.0 means swap only, once
    assert t.costs == pytest.approx(20.0) and t.r == pytest.approx(-0.2)


def test_resolve_overnight_leaves_trend_d1_financing_when_there_are_no_swaps():
    rc, ic = resolve_overnight({**RC, "financing_pct_per_year": 3.0}, IC)
    assert rc["financing_pct_per_year"] == 3.0 and not has_swap(ic)
    assert "swap_long" not in ic


def test_apply_cost_profile_exness_raw_eurusd_has_swaps():
    ic = apply_cost_profile({"quote_ccy": "USD"}, "EURUSD", "exness_raw")
    assert has_swap(ic) and ic["swap_long"] == -5.50
    rc, ic2 = resolve_overnight({"financing_pct_per_year": 3.0}, ic)
    assert rc["financing_pct_per_year"] == 0.0
