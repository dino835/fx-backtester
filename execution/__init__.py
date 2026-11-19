"""Execution layer (stub). Turns TradeSignal objects into orders through a Broker. Only a backtest/simulated broker
exists; there is deliberately NO live or paper broker implementation and nothing here connects to any account."""
from .broker import Broker, Order, Position, OrderStatus
from .backtest_broker import BacktestBroker
from .risk import RiskConfig, RiskManager
