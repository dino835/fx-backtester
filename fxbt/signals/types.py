from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal


@dataclass(frozen=True)
class Target:
    r_multiple: float          # distance from entry in units of initial risk
    fraction: float            # share of the position closed there (fractions sum to <= 1; remainder runs to the last target)


@dataclass(frozen=True)
class TradeSignal:
    symbol: str
    side: Literal[1, -1]       # +1 long, -1 short
    entry: float               # limit price (order_type "limit") or reference price for "market"
    stop: float
    targets: tuple[Target, ...]
    size_r: float = 1.0        # position size in R (1.0 = one unit of the risk budget; execution turns R into lots)
    order_type: Literal["limit", "market"] = "limit"
    created_at: int = 0        # UTC ns of the bar close that produced the signal
    expires_at: int | None = None   # UTC ns after which an unfilled limit is cancelled
    flat_by: int | None = None      # UTC ns time exit
    breakeven_at_r: float | None = None
    meta: dict = field(default_factory=dict, compare=False)

    @property
    def risk(self) -> float:
        return abs(self.entry - self.stop)

    def target_prices(self) -> list[float]:
        return [self.entry + self.side * t.r_multiple * self.risk for t in self.targets]
