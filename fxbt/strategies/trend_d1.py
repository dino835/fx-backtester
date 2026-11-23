"""Low-frequency trend candidates on D1 bars. Pre-registered in reports/trend_d1/prereg.md.

Why this exists: every intraday family tested so far (M5-M30, flat by 16:00 NY) died on costs, because the stops were
only a few spreads wide. On D1 bars a 3 x ATR stop is ~150 pips on EURUSD, so spread and commission are about 1% of
risk. The cost that replaces them is overnight financing (swap). The engine charges it through the run-config key
`financing_pct_per_year` (default 0 = off); the trend_d1 configs set it.

Two modes, canonical parameters, nothing fitted on the data:
  donchian  close breaks the prior `entry_n`-bar high (long) or low (short) -> enter at the next open.
            Initial stop `stop_atr` x ATR, then a trailing stop `trail_atr` x ATR behind the best price.
            No re-entry until the position is out and a fresh breakout happens.
  tsmom     time-series momentum: sign of the `lookback`-bar return. Hold `hold_bars` bars (time exit) with an
            initial stop of `stop_atr` x ATR, then roll: re-enter at once if the sign still says trade.

All indicators are causal. The breakout level excludes the current bar (shift(1)), signals use the closed bar,
and the engine fills at the next bar's open.
"""
from __future__ import annotations
import numpy as np
from .base import Strategy, register
from ..engine.backtester import Signal
from .. import indicators as I


@register
class TrendD1(Strategy):
    name = "trend_d1"
    timeframe = "D1"
    default_params = {
        "mode": "donchian",   # donchian | tsmom
        "entry_n": 50,        # donchian: breakout window in bars (prior completed bars only)
        "lookback": 252,      # tsmom: return lookback in bars
        "hold_bars": 21,      # tsmom: bars per holding period (also the minimum gap between entries)
        "atr_n": 20,
        "stop_atr": 3.0,      # initial stop distance in ATRs
        "trail_atr": 3.0,     # donchian: trailing distance in ATRs (None = fixed stop only)
        "long_only": False,
    }

    def prepare(self, bars):
        p = self.params
        if p["mode"] not in ("donchian", "tsmom"):
            raise ValueError(f"trend_d1: unknown mode {p['mode']!r} (use 'donchian' or 'tsmom')")
        f = bars[["open", "high", "low", "close"]].copy()
        f["atr"] = I.atr(f, int(p["atr_n"]))
        n = int(p["entry_n"])
        # shift(1): the bar that breaks the channel is never part of the channel it has to break
        f["hh"] = f["high"].rolling(n, min_periods=n).max().shift(1)
        f["ll"] = f["low"].rolling(n, min_periods=n).min().shift(1)
        f["mom"] = f["close"] / f["close"].shift(int(p["lookback"])) - 1.0
        self._c = f["close"].to_numpy()
        self._atr = f["atr"].to_numpy()
        self._hh = f["hh"].to_numpy()
        self._ll = f["ll"].to_numpy()
        self._mom = f["mom"].to_numpy()
        self._last_entry = -10 ** 9
        return f

    def on_bar(self, i, feats, ctx):
        p = self.params
        if ctx["positions"]:
            return None
        a = self._atr[i]
        if not np.isfinite(a) or a <= 0:
            return None
        if p["mode"] == "donchian":
            if self._c[i] > self._hh[i]:                       # NaN compares False, so no signal during warm-up
                side = 1
            elif self._c[i] < self._ll[i] and not p["long_only"]:
                side = -1
            else:
                return None
            trail = p["trail_atr"] * a if p["trail_atr"] else None
            return Signal(side=side, sl_dist=p["stop_atr"] * a, trail_dist=trail, tag="donchian")
        # tsmom
        m = self._mom[i]
        if not np.isfinite(m) or m == 0 or i - self._last_entry < int(p["hold_bars"]):
            return None
        side = 1 if m > 0 else -1
        if side < 0 and p["long_only"]:
            return None
        self._last_entry = i
        return Signal(side=side, sl_dist=p["stop_atr"] * a, max_bars=int(p["hold_bars"]), tag="tsmom")
