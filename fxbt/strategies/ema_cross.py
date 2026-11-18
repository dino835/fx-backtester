"""PLACEHOLDER strategy - only to prove the pipeline end to end. NOT boss's strategy.

EMA(fast) crosses EMA(slow) on the closed bar -> enter next open in the cross direction.
Stop = atr_sl * ATR, target = tp_r * risk (2R by default). Optional trend filter: only trade
in the direction of EMA(trend).
"""
import numpy as np
from .base import Strategy, register
from ..engine.backtester import Signal
from .. import indicators as I


@register
class EmaCross(Strategy):
    name = "ema_cross"
    timeframe = "M15"
    default_params = {"fast": 20, "slow": 50, "trend": 200, "atr_n": 14, "atr_sl": 1.5, "tp_r": 2.0,
                      "use_trend_filter": True, "trail_atr": None, "breakeven_r": None, "partials": []}

    def prepare(self, bars):
        p = self.params
        f = bars[["open", "high", "low", "close"]].copy()
        f["ema_f"] = I.ema(f.close, p["fast"])
        f["ema_s"] = I.ema(f.close, p["slow"])
        f["ema_t"] = I.ema(f.close, p["trend"])
        f["atr"] = I.atr(f, p["atr_n"])
        diff = np.sign(f.ema_f - f.ema_s)
        f["cross"] = np.where(diff != diff.shift(), diff, 0)
        f.loc[f.ema_s.isna() | diff.shift().isna(), "cross"] = 0
        self._cross = f["cross"].to_numpy(); self._atr = f["atr"].to_numpy()
        self._c = f["close"].to_numpy(); self._t = f["ema_t"].to_numpy()
        return f

    def on_bar(self, i, feats, ctx):
        if ctx["positions"]:
            return None
        x = self._cross[i]
        if x == 0 or not np.isfinite(self._atr[i]):
            return None
        p = self.params
        if p["use_trend_filter"] and (not np.isfinite(self._t[i]) or (x > 0) != (self._c[i] > self._t[i])):
            return None
        a = self._atr[i]
        return Signal(side=int(x), sl_dist=p["atr_sl"] * a, tp_r=p["tp_r"],
                      trail_dist=p["trail_atr"] * a if p["trail_atr"] else None,
                      breakeven_r=p["breakeven_r"], partials=[tuple(v) for v in p["partials"]], tag="ema_cross")
