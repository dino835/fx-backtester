"""Market-structure helpers: fractal swings, swing-based bias state, sweeps, MSS and FVG.

All functions are causal: a swing at bar j with `n` bars each side is only *confirmed* at bar j+n.
"""
from __future__ import annotations
import numpy as np
import pandas as pd


def fractal_swings(high: np.ndarray, low: np.ndarray, n: int):
    """Boolean arrays (is_swing_high, is_swing_low) at the swing bar itself (not yet causal:
    use confirmation index j+n). Swing high: high[j] > max of n bars before and >= max of n bars after."""
    L = len(high)
    sh = np.zeros(L, bool); sl = np.zeros(L, bool)
    if L < 2 * n + 1:
        return sh, sl
    from numpy.lib.stride_tricks import sliding_window_view as sw
    hw = sw(high, 2 * n + 1); lw = sw(low, 2 * n + 1)
    c = n
    left_h = hw[:, :c].max(axis=1); right_h = hw[:, c + 1:].max(axis=1)
    left_l = lw[:, :c].min(axis=1); right_l = lw[:, c + 1:].min(axis=1)
    sh[n:L - n] = (hw[:, c] > left_h) & (hw[:, c] >= right_h)
    sl[n:L - n] = (lw[:, c] < left_l) & (lw[:, c] <= right_l)
    return sh, sl


def structure_state(bars: pd.DataFrame, n: int = 2, strict: bool = True) -> pd.Series:
    """Swing-structure bias per bar, known at that bar's CLOSE.

    direction: flips to +1 on a close above the last confirmed swing high, to -1 on a close below
               the last confirmed swing low ("bias flips only on a candle close through the last swing").
    pattern:   +1 if the last two confirmed swing highs AND lows are rising (HH+HL), -1 if both falling
               (LH+LL), else 0.
    state:     strict=True -> direction if pattern agrees, else 0 (mixed = no trade)
               strict=False -> direction only.
    """
    h, l, c = bars["high"].to_numpy(), bars["low"].to_numpy(), bars["close"].to_numpy()
    sh, sl = fractal_swings(h, l, n)
    out = np.zeros(len(bars), dtype=np.int8)
    highs, lows = [], []
    d = 0
    for i in range(len(bars)):
        j = i - n
        if j >= 0:
            if sh[j]:
                highs.append(h[j])
            if sl[j]:
                lows.append(l[j])
        if highs and c[i] > highs[-1]:
            d = 1
        elif lows and c[i] < lows[-1]:
            d = -1
        if len(highs) >= 2 and len(lows) >= 2:
            p = 1 if (highs[-1] > highs[-2] and lows[-1] > lows[-2]) else (-1 if (highs[-1] < highs[-2] and lows[-1] < lows[-2]) else 0)
        else:
            p = 0
        out[i] = (d if p == d else 0) if strict else d
    return pd.Series(out, index=bars.index)


def combine_bias(d1: int, h4: int, w1: int, weekly_mode: str = "veto", require_h4: bool = True) -> int:
    """Daily/4H bias with weekly override.
    require_h4: daily and 4H must agree (disagreement = mixed = 0); otherwise daily alone.
    weekly_mode: 'veto'     -> a clear weekly bias opposite to the daily/4H bias blocks trading
                 'override' -> a clear weekly bias replaces the daily/4H bias
                 'ignore'   -> weekly not used"""
    base = d1 if (not require_h4 or d1 == h4) else 0
    if weekly_mode == "override" and w1 != 0:
        return w1
    if weekly_mode == "veto" and w1 != 0 and base != 0 and w1 != base:
        return 0
    return base


def find_fvg(high, low, side: int, k_from: int, k_to: int, min_size: float = 0.0, last_bar: int | None = None):
    """Most recent fair value gap whose middle candle k is in [k_from, k_to] (needs bar k+1 <= last_bar).
    side=-1 (bearish): low[k-1] > high[k+1]; zone (bottom=high[k+1], top=low[k-1]).
    side=+1 (bullish): high[k-1] < low[k+1]; zone (bottom=high[k-1], top=low[k+1]).
    A gap already fully traded back through (by bars k+2..last_bar) is ignored.
    Returns (k, bottom, top) or None."""
    last_bar = len(high) - 1 if last_bar is None else last_bar
    for k in range(min(k_to, last_bar - 1), max(k_from, 1) - 1, -1):
        if side < 0:
            bottom, top = high[k + 1], low[k - 1]
            if top - bottom > max(min_size, 0) and top > bottom:
                if k + 2 > last_bar or high[k + 2:last_bar + 1].max() < top:
                    return k, bottom, top
        else:
            bottom, top = high[k - 1], low[k + 1]
            if top - bottom > max(min_size, 0) and top > bottom:
                if k + 2 > last_bar or low[k + 2:last_bar + 1].min() > bottom:
                    return k, bottom, top
    return None
