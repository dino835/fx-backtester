"""Risk sizing and guards for the execution layer: risk % per trade -> units, max open positions, daily loss stop."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class RiskConfig:
    risk_pct_per_trade: float = 0.5      # % of equity lost at the stop for size_r = 1
    max_open_positions: int = 3
    daily_loss_stop_pct: float = 2.0     # no new orders for the rest of the day after this % equity drawdown

    @classmethod
    def from_dict(cls, d: dict) -> "RiskConfig":
        return cls(**{k: d[k] for k in ("risk_pct_per_trade", "max_open_positions", "daily_loss_stop_pct") if k in d})


class RiskManager:
    def __init__(self, cfg: RiskConfig):
        self.cfg = cfg; self.day = None; self.day_start_equity = None

    def units_for(self, equity: float, entry: float, stop: float, size_r: float = 1.0, value_per_unit: float = 1.0) -> float:
        """value_per_unit: account-currency P&L per 1.0 price move per unit (1 for USD-quoted CFDs/FX in a USD account)."""
        risk_cash = equity * self.cfg.risk_pct_per_trade / 100 * size_r
        dist = abs(entry - stop) * value_per_unit
        return 0.0 if dist <= 0 else risk_cash / dist

    def can_open(self, day, equity: float, n_open: int) -> tuple[bool, str]:
        if day != self.day: self.day, self.day_start_equity = day, equity
        if n_open >= self.cfg.max_open_positions: return False, "max open positions"
        if equity <= self.day_start_equity * (1 - self.cfg.daily_loss_stop_pct / 100): return False, "daily loss stop"
        return True, "ok"
