"""Momentum-ignition signal (ignition pre-registration, reports/ignition_prereg/prereg.md), as a pure function on
completed M15 bars + completed H1 ATR. Mirrors scripts/ignition_prereg.signals (the research version on arrays)."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import pandas as pd
from .types import TradeSignal, Target


@dataclass(frozen=True)
class IgnitionParams:
    k_atr: float = 2.0            # M15 range >= k x M15 ATR14
    outer: float = 0.25           # close in the outer 25% of the bar
    retrace: float = 0.382        # limit at 38.2% retrace from the close-side extreme
    stop_pad_atr: float = 0.1     # stop beyond the bar's far extreme + 0.1 x M15 ATR
    min_stop_h1_atr: float = 0.8  # stop at least 0.8 x H1 ATR14 from entry
    target_r: float = 2.0
    partial_r: float = 1.0
    partial_frac: float = 0.5
    breakeven_r: float = 1.5
    wait_bars: int = 6            # M15 bars the limit stays working


def atr14(df: pd.DataFrame) -> pd.Series:
    pc = df.close.shift(1).fillna(df.close)
    tr = np.maximum(df.high - df.low, np.maximum((df.high - pc).abs(), (df.low - pc).abs()))
    return tr.ewm(span=14, adjust=False).mean()


def ignition_signals(symbol: str, m15: pd.DataFrame, h1_atr_at_close: pd.Series, p: IgnitionParams = IgnitionParams(),
                     allowed: pd.Series | None = None) -> list[TradeSignal]:
    """m15: completed M15 bars (UTC index = bar open, columns open/high/low/close). h1_atr_at_close: H1 ATR14 of the last
    COMPLETED H1 bar at each M15 bar's close (aligned to m15.index). allowed: optional bool mask (session hours, filters)."""
    atr = atr14(m15).shift(1).bfill()
    rng = m15.high - m15.low
    pos = ((m15.close - m15.low) / rng.where(rng > 0)).fillna(0.5)
    big = rng >= p.k_atr * atr
    up = big & (pos >= 1 - p.outer) & (m15.close > m15.open)
    dn = big & (pos <= p.outer) & (m15.close < m15.open)
    if allowed is not None: up, dn = up & allowed, dn & allowed
    step = pd.Timedelta(minutes=15).value
    out = []
    for ts in m15.index[up | dn]:
        side = 1 if up[ts] else -1
        h, l, a = m15.high[ts], m15.low[ts], atr[ts]
        a1 = h1_atr_at_close.get(ts, np.nan)
        if not np.isfinite(a1): continue
        r = h - l
        entry = h - p.retrace * r if side > 0 else l + p.retrace * r
        bstop = l - p.stop_pad_atr * a if side > 0 else h + p.stop_pad_atr * a
        dist = max((entry - bstop) * side, p.min_stop_h1_atr * a1)
        close_ns = ts.value + step
        out.append(TradeSignal(symbol=symbol, side=side, entry=float(entry), stop=float(entry - side * dist),
                               targets=(Target(p.partial_r, p.partial_frac), Target(p.target_r, 1 - p.partial_frac)),
                               created_at=close_ns, expires_at=close_ns + p.wait_bars * step, breakeven_at_r=p.breakeven_r,
                               meta={"trigger_range_atr": float(r / a)}))
    return out
