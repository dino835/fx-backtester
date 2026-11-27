"""Event-driven, bar-by-bar backtester.

No look-ahead rules
-------------------
* A strategy sees bar i only after it has closed and returns order intents.
* Entries fill at the OPEN of bar i+1 (plus spread for buys, plus slippage).
* Stops/targets are evaluated inside later bars from their high/low. If SL and TP are both
  touched in the same bar we assume the STOP was hit first (conservative). Gaps through a
  level fill at the bar open.
* Trailing stops / break-even updates use the closed bar and apply from the next bar.

Prices: stored bars are BID. ask = bid + spread. Longs enter at ask, exit at bid; shorts enter
at bid, exit at ask. So longs' stops trigger on bid low, shorts' stops trigger on ask high.
"""
from __future__ import annotations
from dataclasses import dataclass, field
import math
import numpy as np
import pandas as pd

from .. import sessions as S
from ..costs import check_overnight, has_swap, financing_pct


@dataclass
class Signal:
    side: int                      # +1 long, -1 short
    sl: float | None = None        # absolute stop price, or...
    sl_dist: float | None = None   # ...distance from fill price
    tp: float | None = None        # absolute target, or...
    tp_r: float | None = None      # ...target as multiple of initial risk
    trail_dist: float | None = None    # trailing stop distance (price units), activates immediately
    trail_after_r: float | None = None # only start trailing after this many R in profit
    breakeven_r: float | None = None   # move stop to entry after this many R
    partials: list = field(default_factory=list)  # [(r_multiple, fraction_of_initial), ...]
    max_bars: int | None = None    # time stop
    tag: str = ""
    # --- limit-order entries (None = market order at next open) ---
    entry_limit: float | None = None   # resting limit price; fills when touched (bid for sells, ask for buys)
    expire_at: pd.Timestamp | None = None   # unfilled limit is cancelled at the first bar opening >= this time
    cancel_if: float | None = None     # cancel unfilled limit if price trades to this level first (e.g. the target)
    partial_prices: list = field(default_factory=list)  # [(price, fraction_of_initial), ...]
    be_after_partial: bool = False     # move stop to entry once any partial is taken
    trail_after_partial: bool = False  # trailing stop only starts after a partial
    exit_at: pd.Timestamp | None = None  # hard time exit (at the open of the first bar >= this time)
    meta: dict = field(default_factory=dict)  # free-form info copied into the trade record


@dataclass
class Position:
    side: int
    entry_time: pd.Timestamp
    entry: float
    units: float
    units_open: float
    sl: float
    tp: float | None
    risk_per_unit: float
    risk_amount: float
    sig: Signal
    signal_time: pd.Timestamp
    bars_held: int = 0
    best: float = 0.0
    partials_done: set = field(default_factory=set)
    realized: float = 0.0
    costs: float = 0.0
    fills: list = field(default_factory=list)


class Backtester:
    def __init__(self, bars: pd.DataFrame, strategy, inst_cfg: dict, run_cfg: dict, entry_filters=None):
        """bars: OHLC (bid) + 'spread' column. run_cfg keys (see config/backtest.yaml):
        initial_equity, risk_pct, max_trades_per_day, max_open, sessions, close_outside_session,
        flat_on_friday_utc_hour, slippage_mult, spread_mult, commission_mult, financing_pct_per_year."""
        self.bars = bars
        self.strategy = strategy
        self.ic = inst_cfg
        self.rc = run_cfg
        self.entry_filters = entry_filters or []
        self.windows = S.resolve(run_cfg.get("sessions"), run_cfg.get("session_defs"))
        check_overnight(self.rc, self.ic)

    # ---- cost helpers --------------------------------------------------------------------
    def _slip(self, price):
        s = self.ic.get("slippage", 0.0) + price * self.ic.get("slippage_pct", 0.0)
        return s * self.rc.get("slippage_mult", 1.0)

    def _to_account(self, amount_quote, price):
        """Convert P&L in quote currency to USD account currency."""
        return amount_quote / price if self.ic.get("quote_ccy", "USD") == "JPY" else amount_quote

    def _notional_usd(self, units, price):
        return units if self.ic.get("quote_ccy", "USD") == "JPY" else units * price

    def _commission(self, units, price):
        return self._notional_usd(abs(units), price) * self.ic.get("commission_per_million", 0.0) / 1e6 * self.rc.get("commission_mult", 1.0)

    def _accrue_overnight(self, p, i, t):
        """Charge exactly one overnight model (see fxbt.costs). Weekends included, to the next bar's open."""
        if i + 1 >= len(self.bars):
            return
        days = (self.bars.index[i + 1] - t).total_seconds() / 86400
        if has_swap(self.ic):
            rate = self.ic.get("swap_long" if p.side > 0 else "swap_short", 0.0) or 0.0
            contract = float(self.ic.get("contract_size") or 0.0)
            if contract <= 0:
                raise ValueError("swap_long/swap_short require a positive contract_size")
            # rate is USD per lot per night; negative = you pay, so it increases p.costs
            p.costs += -rate * (abs(p.units_open) / contract) * days
            return
        fin = financing_pct(self.rc)
        if fin:
            # Flat % per year of open notional, charged on every position (no credit for the receiving side).
            p.costs += self._notional_usd(p.units_open, p.entry) * fin / 100 * days / 365

    # ---- main loop -----------------------------------------------------------------------
    def run(self):
        b = self.bars
        feats = self.strategy.prepare(b)            # causal indicator frame aligned to bars
        idx = b.index
        o, h, l, c = (b[k].to_numpy() for k in ("open", "high", "low", "close"))
        spm = self.rc.get("spread_mult", 1.0)
        sp = b["spread"].to_numpy() * spm
        hours = idx.hour.to_numpy()
        days = idx.normalize()
        dow = idx.day_of_week.to_numpy()
        equity = float(self.rc.get("initial_equity", 100_000.0))
        risk_pct = float(self.rc.get("risk_pct", 0.5)) / 100
        max_tpd = self.rc.get("max_trades_per_day")
        max_open = self.rc.get("max_open", 1)
        close_out = self.rc.get("close_outside_session", False)
        fri_flat = self.rc.get("flat_on_friday_utc_hour")
        positions: list[Position] = []
        pending: list[tuple[Signal, int]] = []
        trades = []
        eq_curve = np.empty(len(b))
        trades_today, cur_day = 0, None
        day_start_eq = equity
        dll = self.rc.get("daily_loss_limit_pct")   # block new entries after losing this % of day-start equity
        limits: list[tuple[Signal, int]] = []        # resting limit orders
        self.order_log = []
        n = len(b)

        def blocked():
            if len(positions) >= max_open:
                return "max_open"
            if max_tpd and trades_today >= max_tpd:
                return "max_trades_per_day"
            if dll is not None and (equity - day_start_eq) <= -dll / 100 * day_start_eq:
                return "daily_loss_limit"
            return None

        for i in range(n):
            if days[i] != cur_day:
                cur_day, trades_today, day_start_eq = days[i], 0, equity
            # 1) fill pending market entries at this bar's open
            for sig, si in pending:
                if blocked():
                    self.order_log.append({"time": idx[i], "tag": sig.tag, "event": "blocked_" + blocked(), **sig.meta})
                    continue
                fill = (o[i] + sp[i] if sig.side > 0 else o[i]) + sig.side * self._slip(o[i])
                pos = self._open(sig, i, si, fill, equity)
                if pos is not None:
                    positions.append(pos)
                    trades_today += 1
            pending = []
            # 2) manage open positions intrabar
            still = []
            for p in positions:
                closed = self._manage(p, i, o[i], h[i], l[i], c[i], sp[i])
                if closed:
                    equity += p.realized - p.costs
                    trades.append(self._record(p, closed, feats))
                else:
                    still.append(p)
            positions = still
            # 3) resting limit orders
            keep = []
            for sig, si in limits:
                side = sig.side
                ev = None
                if sig.expire_at is not None and idx[i] >= sig.expire_at:
                    ev = "expired"
                elif sig.cancel_if is not None and ((side < 0 and o[i] <= sig.cancel_if) or (side > 0 and o[i] + sp[i] >= sig.cancel_if)):
                    ev = "cancelled_target_first"
                else:
                    touched = (h[i] >= sig.entry_limit) if side < 0 else (l[i] + sp[i] <= sig.entry_limit)
                    if touched:
                        why = blocked() or ("filter" if any(f(idx[i]) for f in self.entry_filters) else None)
                        if why:
                            ev = "blocked_" + why
                        else:
                            fill = max(o[i], sig.entry_limit) if side < 0 else min(o[i] + sp[i], sig.entry_limit)
                            pos = self._open(sig, i, si, fill, equity)
                            if pos is None:
                                ev = "rejected"
                            else:
                                trades_today += 1
                                ev = "filled"
                                # conservative: stop may be hit on the fill bar; target is not credited on it
                                stop_hit = (l[i] <= pos.sl) if side > 0 else (h[i] + sp[i] >= pos.sl)
                                if stop_hit:
                                    self._exit(pos, idx[i], o[i], sp[i], pos.units_open, "sl", exact_price=pos.sl - side * self._slip(o[i]))
                                    equity += pos.realized - pos.costs
                                    trades.append(self._record(pos, (idx[i], "sl"), feats))
                                else:
                                    pos.bars_held = 0
                                    positions.append(pos)
                    elif sig.cancel_if is not None and ((side < 0 and l[i] <= sig.cancel_if) or (side > 0 and h[i] + sp[i] >= sig.cancel_if)):
                        ev = "cancelled_target_first"
                if ev is None:
                    keep.append((sig, si))
                else:
                    self.order_log.append({"time": idx[i], "tag": sig.tag, "event": ev, **sig.meta})
            limits = keep
            # 4) forced exits on close (session end / friday)
            force = None
            if close_out and self.windows and not any(S.in_window(hours[i], w) for w in self.windows):
                force = "session_end"
            if fri_flat is not None and dow[i] == 4 and hours[i] >= fri_flat:
                force = "friday_flat"
            if i == n - 1:
                force = "end_of_data"
            if force and positions:
                for p in positions:
                    self._exit(p, idx[i], c[i], sp[i], p.units_open, force)
                    equity += p.realized - p.costs
                    trades.append(self._record(p, (idx[i], force), feats))
                positions = []
            if force and limits:
                for sig, si in limits:
                    self.order_log.append({"time": idx[i], "tag": sig.tag, "event": "cancelled_" + force, **sig.meta})
                limits = []
            # 5) mark-to-market equity at close
            mtm = sum(self._to_account(p.side * p.units_open * ((c[i] if p.side > 0 else c[i] + sp[i]) - p.entry), c[i])
                      + p.realized - p.costs for p in positions)
            eq_curve[i] = equity + mtm
            # 6) strategy decision on closed bar i (always called so stateful strategies see every bar)
            if i < n - 1:
                ctx = {"positions": positions, "equity": equity, "trades_today": trades_today, "limits": limits}
                sigs = self.strategy.on_bar(i, feats, ctx) or []
                if isinstance(sigs, Signal):
                    sigs = [sigs]
                if not sigs or force:
                    continue
                if self.windows and not any(S.in_window(hours[i + 1], w) for w in self.windows):
                    continue
                if max_tpd and trades_today >= max_tpd and days[i + 1] == cur_day:
                    continue
                if any(f(idx[i + 1]) for f in self.entry_filters):
                    for s_ in sigs:
                        self.order_log.append({"time": idx[i], "tag": s_.tag, "event": "blocked_filter", **s_.meta})
                    continue
                for s_ in sigs:
                    if s_.entry_limit is not None:
                        limits.append((s_, i))
                        self.order_log.append({"time": idx[i], "tag": s_.tag, "event": "placed", **s_.meta})
                    else:
                        pending.append((s_, i))

        eq = pd.Series(eq_curve, index=idx, name="equity")
        tr = pd.DataFrame(trades)
        res = BacktestResult(tr, eq, float(self.rc.get("initial_equity", 100_000.0)), self.bars, self.rc, self.ic)
        res.order_log = pd.DataFrame(self.order_log)
        res.journal = pd.DataFrame(getattr(self.strategy, "journal", []))
        return res

    # ---- order handling --------------------------------------------------------------------
    def _open(self, sig: Signal, i, si, fill, equity):
        side = sig.side
        if sig.sl is not None:
            sl = sig.sl
        elif sig.sl_dist:
            sl = fill - side * sig.sl_dist
        else:
            return None
        rpu = (fill - sl) * side
        if rpu <= 0:
            return None  # stop already on wrong side after the gap
        risk_amt = equity * float(self.rc.get("risk_pct", 0.5)) / 100
        rpu_acct = self._to_account(rpu, fill)
        units = risk_amt / rpu_acct
        lev_cap = self.rc.get("max_leverage")
        if lev_cap:
            units = min(units, lev_cap * equity / max(self._notional_usd(1, fill), 1e-12))
        if units <= 0 or not math.isfinite(units):
            return None
        tp = sig.tp if sig.tp is not None else (fill + side * sig.tp_r * rpu if sig.tp_r else None)
        p = Position(side, self.bars.index[i], fill, units, units, sl, tp, rpu, risk_amt, sig, self.bars.index[si])
        p.costs += self._commission(units, fill)
        p.fills.append(("entry", self.bars.index[i], fill, units))
        return p

    def _exit(self, p: Position, t, bid_price, spread, units, reason, exact_price=None):
        if exact_price is None:
            px = bid_price if p.side > 0 else bid_price + spread
            px -= p.side * self._slip(bid_price)
        else:
            px = exact_price
        p.realized += self._to_account(p.side * units * (px - p.entry), px)
        p.costs += self._commission(units, px)
        p.units_open -= units
        p.fills.append((reason, t, px, units))

    def _manage(self, p: Position, i, o, h, l, c, sp):
        """Process bar i for an open position. Returns (time, reason) if fully closed."""
        t = self.bars.index[i]
        # note: on the entry bar itself levels can be hit too (the fill was at that bar's open)
        side = p.side
        if p.sig.exit_at is not None and t >= p.sig.exit_at:
            self._exit(p, t, o, sp, p.units_open, "time_exit")
            return (t, "time_exit")
        # executable prices for the exit side
        ex_o, ex_h, ex_l = (o, h, l) if side > 0 else (o + sp, h + sp, l + sp)
        slip = self._slip(o)
        # stop first (conservative)
        if side > 0 and ex_l <= p.sl or side < 0 and ex_h >= p.sl:
            px = (min(ex_o, p.sl) if side > 0 else max(ex_o, p.sl)) - side * slip
            self._exit(p, t, o, sp, p.units_open, "sl" if abs(p.sl - (p.entry - side * p.risk_per_unit)) < 1e-12 else "trail_or_be", exact_price=px)
            return (t, p.fills[-1][0])
        # partial take-profits (limit orders: no slippage, gap gives better price)
        plist = [(p.entry + side * r * p.risk_per_unit, frac, f"partial_{r}R") for r, frac in p.sig.partials] + \
                [(lvl, frac, "partial_target") for lvl, frac in p.sig.partial_prices]
        for k, (lvl, frac, name) in enumerate(plist):
            if k in p.partials_done:
                continue
            if side > 0 and ex_h >= lvl or side < 0 and ex_l <= lvl:
                px = max(ex_o, lvl) if side > 0 else min(ex_o, lvl)
                u = min(p.units * frac, p.units_open)
                self._exit(p, t, o, sp, u, name, exact_price=px)
                p.partials_done.add(k)
                if p.sig.be_after_partial:
                    p.sl = max(p.sl, p.entry) if side > 0 else min(p.sl, p.entry)
                if p.units_open <= 1e-12:
                    return (t, "partials")
        # final target
        if p.tp is not None and (side > 0 and ex_h >= p.tp or side < 0 and ex_l <= p.tp):
            px = max(ex_o, p.tp) if side > 0 else min(ex_o, p.tp)
            self._exit(p, t, o, sp, p.units_open, "tp", exact_price=px)
            return (t, "tp")
        # end-of-bar updates (apply from next bar)
        p.bars_held += 1
        ex_c = c if side > 0 else c + sp
        move = side * ((ex_h if side > 0 else ex_l) - p.entry)
        p.best = max(p.best, move)
        best_r = p.best / p.risk_per_unit
        if p.sig.breakeven_r is not None and best_r >= p.sig.breakeven_r:
            p.sl = max(p.sl, p.entry) if side > 0 else min(p.sl, p.entry)
        if p.sig.trail_dist and (p.sig.trail_after_r is None or best_r >= p.sig.trail_after_r) \
                and (not p.sig.trail_after_partial or p.partials_done):
            ext = (h if side > 0 else l + sp)
            new = ext - side * p.sig.trail_dist
            p.sl = max(p.sl, new) if side > 0 else min(p.sl, new)
        self._accrue_overnight(p, i, t)
        if p.sig.max_bars and p.bars_held >= p.sig.max_bars:
            self._exit(p, t, c, sp, p.units_open, "time")
            return (t, "time")
        return None

    def _record(self, p: Position, closed, feats):
        exit_time, reason = closed
        net = p.realized - p.costs
        exit_px = np.average([f[2] for f in p.fills[1:]], weights=[f[3] for f in p.fills[1:]]) if len(p.fills) > 1 else np.nan
        return {
            "signal_time": p.signal_time, "entry_time": p.entry_time, "exit_time": exit_time,
            "side": p.side, "entry": p.entry, "exit": exit_px, "sl_initial": p.entry - p.side * p.risk_per_unit,
            "units": p.units, "risk_amount": p.risk_amount, "gross_pnl": p.realized, "costs": p.costs,
            "pnl": net, "r": net / p.risk_amount if p.risk_amount else np.nan,
            "exit_reason": reason, "bars_held": p.bars_held, "tag": p.sig.tag,
            "partial_taken": bool(p.partials_done), **{f"m_{k}": v for k, v in p.sig.meta.items()},
        }


@dataclass
class BacktestResult:
    trades: pd.DataFrame
    equity: pd.Series
    initial_equity: float
    bars: pd.DataFrame
    run_cfg: dict
    inst_cfg: dict
