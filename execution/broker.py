from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Literal


class OrderStatus(str, Enum):
    WORKING = "working"; FILLED = "filled"; CANCELLED = "cancelled"; REJECTED = "rejected"


@dataclass
class Order:
    symbol: str
    side: Literal[1, -1]
    units: float
    order_type: Literal["limit", "market"]
    price: float | None
    stop_loss: float
    take_profits: list[tuple[float, float]]          # (price, units)
    expires_at: int | None = None
    client_id: str = ""
    status: OrderStatus = OrderStatus.WORKING
    id: str = ""


@dataclass
class Position:
    symbol: str
    side: Literal[1, -1]
    units: float
    entry: float
    stop_loss: float
    take_profits: list[tuple[float, float]] = field(default_factory=list)
    opened_at: int = 0
    id: str = ""


class Broker(ABC):
    """Minimal broker interface the strategy runner talks to. A future paper/live adapter (MT5, cTrader Open API,
    OANDA v20, ...) implements these methods; nothing else in the repo should know which broker is used."""

    @abstractmethod
    def place_order(self, order: Order) -> str: ...

    @abstractmethod
    def cancel_order(self, order_id: str) -> bool: ...

    @abstractmethod
    def modify_stop(self, position_id: str, new_stop: float) -> bool: ...

    @abstractmethod
    def close_position(self, position_id: str, units: float | None = None) -> bool: ...

    @abstractmethod
    def positions(self) -> list[Position]: ...

    @abstractmethod
    def open_orders(self) -> list[Order]: ...

    @abstractmethod
    def account_equity(self) -> float: ...
