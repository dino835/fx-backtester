import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from execution import BacktestBroker, Order, RiskConfig, RiskManager, Broker
from fxbt.signals import ignition_signals, TradeSignal


def test_backtest_broker_limit_fill_partial_and_stop():
    b = BacktestBroker(equity=1000)
    assert isinstance(b, Broker)
    oid = b.place_order(Order("EURUSD", 1, 100.0, "limit", 1.0, 0.9, [(1.1, 50.0), (1.2, 50.0)]))
    b.on_bar("EURUSD", 1, 1.05, 1.06, 0.99, 1.0)          # fills at the limit
    assert len(b.positions()) == 1 and b.open_orders() == []
    b.on_bar("EURUSD", 2, 1.0, 1.11, 1.0, 1.1)            # first target
    assert b.positions()[0].units == 50.0
    b.on_bar("EURUSD", 3, 1.1, 1.1, 0.85, 0.9)            # stopped
    assert b.positions() == [] and abs(b.equity - (1000 + 5 - 5)) < 1e-9


def test_risk_manager_sizes_and_guards():
    rm = RiskManager(RiskConfig(risk_pct_per_trade=1.0, max_open_positions=2, daily_loss_stop_pct=2.0))
    assert abs(rm.units_for(10000, 1.1000, 1.0978) - 100 / 0.0022) < 1e-6
    assert rm.can_open("d1", 10000, 0)[0] and not rm.can_open("d1", 10000, 2)[0]
    assert not rm.can_open("d1", 9790, 0)[0] and rm.can_open("d2", 9790, 0)[0]


def test_ignition_signal_object():
    idx = pd.date_range("2016-01-04 07:00", periods=40, freq="15min", tz="UTC")
    o = np.full(40, 1.1000); c = o + 0.0001; h = c + 0.0002; l = o - 0.0002
    o[30], h[30], l[30], c[30] = 1.1000, 1.1031, 1.0998, 1.1030      # ignition up bar
    m15 = pd.DataFrame({"open": o, "high": h, "low": l, "close": c}, index=idx)
    sig = ignition_signals("EURUSD", m15, pd.Series(0.0020, index=idx))
    s = [x for x in sig if x.created_at == idx[30].value + 15 * 60 * 10**9]
    assert len(s) == 1 and isinstance(s[0], TradeSignal) and s[0].side == 1
    assert abs(s[0].entry - (1.1031 - 0.382 * 0.0033)) < 1e-9
    assert s[0].risk >= 0.8 * 0.0020 - 1e-12
    assert abs(s[0].target_prices()[1] - (s[0].entry + 2 * s[0].risk)) < 1e-9
