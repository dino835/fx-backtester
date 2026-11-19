"""Pure strategy layer: functions here take bar data and emit TradeSignal objects. They never touch a broker,
an account or the network, so the same code drives the backtester and (later) the paper/live execution module."""
from .types import TradeSignal, Target
from .ignition import ignition_signals, IgnitionParams
