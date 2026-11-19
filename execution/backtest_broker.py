"""In-memory simulated broker for tests and dry runs: fills limits/stops/targets on bar updates (stop first on
ambiguous bars, like the research backtester). No network access."""
from __future__ import annotations
import itertools
from .broker import Broker, Order, Position, OrderStatus


class BacktestBroker(Broker):
    def __init__(self, equity: float = 10_000.0, spread: dict[str, float] | None = None):
        self.equity = equity; self.spread = spread or {}
        self._orders: dict[str, Order] = {}; self._pos: dict[str, Position] = {}; self._ids = itertools.count(1)
        self.closed: list[dict] = []

    # --- Broker API
    def place_order(self, order: Order) -> str:
        order.id = f"o{next(self._ids)}"; order.status = OrderStatus.WORKING; self._orders[order.id] = order
        return order.id

    def cancel_order(self, order_id: str) -> bool:
        o = self._orders.get(order_id)
        if not o or o.status != OrderStatus.WORKING: return False
        o.status = OrderStatus.CANCELLED; return True

    def modify_stop(self, position_id: str, new_stop: float) -> bool:
        if position_id not in self._pos: return False
        self._pos[position_id].stop_loss = new_stop; return True

    def close_position(self, position_id: str, units: float | None = None, price: float | None = None) -> bool:
        p = self._pos.get(position_id)
        if not p: return False
        u = p.units if units is None else min(units, p.units)
        px = p.entry if price is None else price
        self._book(p, u, px, "manual")
        return True

    def positions(self) -> list[Position]: return list(self._pos.values())
    def open_orders(self) -> list[Order]: return [o for o in self._orders.values() if o.status == OrderStatus.WORKING]
    def account_equity(self) -> float: return self.equity

    # --- simulation
    def _book(self, p: Position, units: float, px: float, why: str):
        pnl = (px - p.entry) * p.side * units; self.equity += pnl
        self.closed.append(dict(id=p.id, symbol=p.symbol, units=units, entry=p.entry, exit=px, pnl=pnl, why=why))
        p.units -= units
        if p.units <= 1e-12: self._pos.pop(p.id, None)

    def on_bar(self, symbol: str, ts: int, o: float, h: float, l: float, c: float):
        sp = self.spread.get(symbol, 0.0)
        for od in [x for x in self.open_orders() if x.symbol == symbol]:
            if od.expires_at is not None and ts >= od.expires_at: od.status = OrderStatus.CANCELLED; continue
            fill = None
            if od.order_type == "market": fill = o + (sp if od.side > 0 else 0)
            elif od.side > 0 and l + sp <= od.price: fill = min(od.price, o + sp)
            elif od.side < 0 and h >= od.price: fill = max(od.price, o)
            if fill is not None:
                od.status = OrderStatus.FILLED
                self._pos[od.id] = Position(od.symbol, od.side, od.units, fill, od.stop_loss, list(od.take_profits), ts, od.id)
        for p in [x for x in self.positions() if x.symbol == symbol]:
            lo, hi = (l, h) if p.side > 0 else (l + sp, h + sp)
            if (lo <= p.stop_loss) if p.side > 0 else (hi >= p.stop_loss):
                self._book(p, p.units, p.stop_loss, "stop"); continue
            for tp in sorted(p.take_profits, key=lambda t: (t[0] - p.entry) * p.side):
                if ((hi >= tp[0]) if p.side > 0 else (lo <= tp[0])) and p.id in self._pos:
                    self._book(p, min(tp[1], p.units), tp[0], "target"); p.take_profits.remove(tp)
