"""Causal indicators (value at bar t uses only bars <= t)."""
import numpy as np
import pandas as pd


def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False, min_periods=n).mean()


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    pc = df["close"].shift()
    tr = pd.concat([df["high"] - df["low"], (df["high"] - pc).abs(), (df["low"] - pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def adx(df: pd.DataFrame, n: int = 14) -> pd.Series:
    up = df["high"].diff()
    dn = -df["low"].diff()
    plus = np.where((up > dn) & (up > 0), up, 0.0)
    minus = np.where((dn > up) & (dn > 0), dn, 0.0)
    a = atr(df, n)
    pdi = 100 * pd.Series(plus, index=df.index).ewm(alpha=1 / n, adjust=False).mean() / a
    mdi = 100 * pd.Series(minus, index=df.index).ewm(alpha=1 / n, adjust=False).mean() / a
    dx = 100 * (pdi - mdi).abs() / (pdi + mdi).replace(0, np.nan)
    return dx.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def rolling_pct_rank(s: pd.Series, window: int) -> pd.Series:
    """Percentile of the current value within the trailing window (causal)."""
    return s.rolling(window, min_periods=max(20, window // 5)).rank(pct=True)


def wilder_atr_np(h, l, c, n: int = 14) -> np.ndarray:
    """Wilder ATR. Seeded with the SMA of the first n true ranges, then recursive."""
    h, l, c = (np.asarray(x, dtype=float) for x in (h, l, c))
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    atr = np.full(len(tr), np.nan)
    if len(tr) == 0:
        return atr
    if len(tr) < n:
        atr[:] = pd.Series(tr).expanding().mean().to_numpy()
        return atr
    atr[n - 1] = tr[:n].mean()
    for i in range(n, len(tr)):
        atr[i] = (atr[i - 1] * (n - 1) + tr[i]) / n
    return atr


def supertrend(h, l, c, period: int = 10, mult: float = 3.0):
    """Standard Supertrend on closed bars (uses close[i], so trade the next open).

    Returns (line, direction) as float and int arrays, direction +1 / -1.
    """
    h, l, c = (np.asarray(x, dtype=float) for x in (h, l, c))
    n = len(c)
    atr = wilder_atr_np(h, l, c, period)
    hl2 = (h + l) / 2.0
    upper = hl2 + mult * atr
    lower = hl2 - mult * atr
    fu, fl = upper.copy(), lower.copy()
    st = np.full(n, np.nan)
    direction = np.ones(n, dtype=int)
    if n == 0:
        return st, direction
    st[0] = fl[0] if np.isfinite(fl[0]) else hl2[0]
    for i in range(1, n):
        if not np.isfinite(lower[i]) or not np.isfinite(upper[i]):
            fu[i], fl[i] = fu[i - 1], fl[i - 1]
            st[i] = st[i - 1]
            direction[i] = direction[i - 1]
            continue
        fl[i] = lower[i] if (not np.isfinite(fl[i - 1]) or lower[i] > fl[i - 1] or c[i - 1] < fl[i - 1]) else fl[i - 1]
        fu[i] = upper[i] if (not np.isfinite(fu[i - 1]) or upper[i] < fu[i - 1] or c[i - 1] > fu[i - 1]) else fu[i - 1]
        if not np.isfinite(st[i - 1]):
            direction[i] = 1 if c[i] > hl2[i] else -1
            st[i] = fl[i] if direction[i] > 0 else fu[i]
            continue
        if st[i - 1] == fu[i - 1]:
            if c[i] <= fu[i]:
                st[i] = fu[i]
                direction[i] = -1
            else:
                st[i] = fl[i]
                direction[i] = 1
        else:
            if c[i] >= fl[i]:
                st[i] = fl[i]
                direction[i] = 1
            else:
                st[i] = fu[i]
                direction[i] = -1
    return st, direction


def chandelier_stops(h, l, c, n: int = 22, mult: float = 3.0, atr_period: int = 14):
    """Chandelier exit levels: long = n-bar high - mult*ATR, short = n-bar low + mult*ATR."""
    h, l, c = (np.asarray(x, dtype=float) for x in (h, l, c))
    atr = wilder_atr_np(h, l, c, atr_period)
    hh = pd.Series(h).rolling(n, min_periods=n).max().to_numpy()
    ll = pd.Series(l).rolling(n, min_periods=n).min().to_numpy()
    long_stop = hh - mult * atr
    short_stop = ll + mult * atr
    return long_stop, short_stop, atr
