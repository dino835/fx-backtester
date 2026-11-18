"""Plug-in registry for Session Sweep confluences: named, switchable FILTERS and entry TRIGGERS.

The sweep core (bias -> level -> sweep-and-reclaim -> breakout rule -> stop/target/cost) lives in
fxbt/strategies/session_sweep.py. Everything that decides *whether* a setup is good enough (filters) or
*where/when* to enter after a sweep (triggers) is a small class registered here, so new confluences can be
added and switched on from params/YAML without touching the core:

    params:
      trigger: mss_fvg                      # or {"name": "mss_fvg", "entry_at": "mid"}
      filters:                              # applied in order; first one that objects skips the setup
        - news_day                          # name only -> registered defaults
        - {name: location, range: session}  # name + params

Hooks (all causal: they may only use bars <= i):
  Filter.hook == "session": check(strat, i, S, None) runs once when a session opens (S has bias, ref range, side).
  Filter.hook == "setup":   check(strat, i, S, info) runs when a trigger has produced an entry; info has
                            entry, sl, tp, side, rr (when known), plus trigger extras.
  check() returns None to pass or a short skip reason (journaled as the session's outcome).
  Trigger.step(strat, i, S, first) returns None (keep waiting), ("skip", reason), or ("entry", dict) with at
  least {"entry": price}; it may set S["pending_reason"] = reason used if the entry deadline passes.
  prepare(strat, bars) is called once per run for vectorised, causal precomputation.

Round 2 ships: triggers mss_fvg; filters location, news_day. Round 3 adds the researched confluences.

Research catalog (research/confluences.yaml, one entry per confluence: id, type filter|trigger|exit,
default_params, param_range, ...) plugs in directly:
    cat = load_catalog()                       # id -> entry
    catalog_status(cat)                        # which ids are a registered plug-in, a core param, or pending
    params: filters: [{catalog: rsi_extreme, rsi_length: 2}]   # catalog defaults + overrides
A plug-in implementing a catalog entry registers under the catalog id, so `{catalog: <id>}` builds it with the
catalog's default_params (overrides win). Entries already covered by the sweep core map to core params (CORE_MAP).
"""
from __future__ import annotations
import numpy as np

FILTERS: dict = {}
TRIGGERS: dict = {}
EXITS: dict = {}
DEFAULT_CATALOG = "research/confluences.yaml"

# catalog ids already implemented by the sweep core / engine (no plug-in needed), with the matching params
CORE_MAP = {
    "close_back_inside": "core: sweep_window_min, max_closes_outside",
    "htf_bias_agree": "core: require_h4, weekly_mode, bias_strict, htf_swing_len",
    "news_blackout": "engine news_filter (config: before_min/after_min/categories) + filter 'news_day'",
    "fvg_entry": "trigger 'mss_fvg' (fvg_min_atr, entry_at)",
    "mss_choch": "trigger 'mss_fvg' (mss_swing_len)",
    "closer_first_target": "core: exit_mode (mid|rX), partial_r, partial_frac, atr_mult",
    "spread_eats_risk_skip": "core: max_cost_to_risk, atr_mult",
}


def register_filter(cls):
    FILTERS[cls.name] = cls
    return cls


def register_trigger(cls):
    TRIGGERS[cls.name] = cls
    return cls


def register_exit(cls):
    EXITS[cls.name] = cls
    return cls


def load_catalog(path=None) -> dict:
    """Read the research confluence catalog -> {id: entry}."""
    import yaml
    from pathlib import Path
    p = Path(path or Path(__file__).resolve().parents[1] / DEFAULT_CATALOG)
    d = yaml.safe_load(p.read_text())
    return {c["id"]: c for c in d.get("confluences", [])}


def catalog_status(cat: dict) -> list[dict]:
    reg = {"filter": FILTERS, "trigger": TRIGGERS, "exit": EXITS}
    out = []
    for cid, c in cat.items():
        r = reg.get(c.get("type"), {})
        st = "plug-in" if cid in r else ("core" if cid in CORE_MAP else "pending")
        out.append({"id": cid, "type": c.get("type"), "prior": c.get("prior"), "status": st, "how": CORE_MAP.get(cid, cid if st == "plug-in" else "")})
    return out


def _registry_for(kind):
    return {"filter": FILTERS, "trigger": TRIGGERS, "exit": EXITS}[kind]


class _Plugin:
    name = "base"
    defaults: dict = {}

    def __init__(self, **params):
        unknown = set(params) - set(self.defaults)
        if unknown:
            raise ValueError(f"{self.name}: unknown params {sorted(unknown)}")
        self.p = {**self.defaults, **params}

    def prepare(self, strat, bars):
        pass

    def __repr__(self):
        return f"{self.name}({self.p})"


class Filter(_Plugin):
    hook = "setup"

    def check(self, strat, i, S, info):
        return None


class Trigger(_Plugin):
    def step(self, strat, i, S, first):
        return None


def build(spec, registry):
    """spec: 'name' | {'name': ..., **params} | instance -> plugin instance."""
    if isinstance(spec, _Plugin):
        return spec
    if isinstance(spec, str):
        name, params = spec, {}
    else:
        spec = dict(spec)
        if "catalog" in spec:                      # research catalog entry: its default_params + overrides
            cid = spec.pop("catalog")
            cat = load_catalog(spec.pop("catalog_path", None))
            if cid not in cat:
                raise KeyError(f"'{cid}' not in confluence catalog")
            if cid not in registry:
                where = CORE_MAP.get(cid)
                raise NotImplementedError(f"catalog confluence '{cid}' has no registered plug-in yet"
                                          + (f" (covered by {where})" if where else " (round 3)"))
            cls = registry[cid]
            base = {k: v for k, v in (cat[cid].get("default_params") or {}).items() if k in cls.defaults}
            return cls(**{**base, **spec})
        name = spec.pop("name"); params = spec
    if name not in registry:
        raise KeyError(f"unknown confluence '{name}'. Registered: {sorted(registry)}")
    return registry[name](**params)


# ---------------------------------------------------------------------------------- built-in triggers
@register_trigger
class MssFvg(Trigger):
    """Spec entry: M5 market-structure shift (close through the last confirmed small swing formed before the
    sweep extreme), then a resting limit at the fair-value gap left by the MSS leg. No FVG, no trade."""
    name = "mss_fvg"
    defaults = {"entry_at": None, "fvg_min_atr": None}   # None -> strategy params (entry_at, fvg_min_atr)

    def step(self, strat, i, S, first):
        from .structure import find_fvg
        sp = strat.params
        side = S["side"]
        h, l, c = strat.h, strat.l, strat.c
        if S["phase"] == "swept":
            S["pending_reason"] = "no_mss"
            lst = strat.swl_list if side < 0 else strat.swh_list
            ref = next(((jj, pr) for jj, pr in reversed(lst) if jj < S["ext_i"]), None)
            if ref is None:
                return None
            if not ((c[i] < ref[1]) if side < 0 else (c[i] > ref[1])):
                return None
            S.update(mss_i=i, mss_time=strat.idx[i], mss_level=ref[1], phase="await_fvg", fvg_tries=0)
        S["pending_reason"] = "no_fvg"
        atr = strat.atr[S["mss_i"]]
        if not np.isfinite(atr) or atr <= 0:
            return ("skip", "no_atr")
        fmin = self.p["fvg_min_atr"] if self.p["fvg_min_atr"] is not None else sp["fvg_min_atr"]
        fvg = find_fvg(h, l, side, S["ext_i"] + 1, i - 1, fmin * atr, last_bar=i)
        if fvg is None:
            S["fvg_tries"] += 1
            return ("skip", "no_fvg") if S["fvg_tries"] > 1 else None
        k, bottom, top = fvg
        at = self.p["entry_at"] or sp["entry_at"]
        entry = (bottom if side < 0 else top) if at == "edge" else (bottom + top) / 2
        return ("entry", {"entry": entry, "fvg_bottom": bottom, "fvg_top": top, "trigger_i": S["mss_i"]})


# ---------------------------------------------------------------------------------- built-in filters
@register_filter
class Location(Filter):
    """Spec premium/discount: shorts only above 0.5 of the range, longs only below."""
    name = "location"
    hook = "setup"
    defaults = {"range": "session", "level": 0.5}   # session (current session H/L so far) | ref (prior session)

    def check(self, strat, i, S, info):
        lo, hi = (S["sess_lo"], S["sess_hi"]) if self.p["range"] == "session" else (S["ref_lo"], S["ref_hi"])
        rng = hi - lo
        fib = (info["entry"] - lo) / rng if rng > 0 else 0.5
        info["fib"] = fib
        lv = self.p["level"]
        if (info["side"] < 0 and fib <= lv) or (info["side"] > 0 and fib >= 1 - lv):
            return "location"
        return None


@register_filter
class NewsDay(Filter):
    """Skip a whole session on days with a key release (default: NY session on USD NFP/CPI/FOMC days)."""
    name = "news_day"
    hook = "session"
    defaults = {"sessions": ["ny"], "currencies": ["USD"], "categories": ["NFP", "CPI", "FOMC"]}

    def prepare(self, strat, bars):
        from . import news as N
        cal = N.load_calendar()
        ev = cal[cal.currency.isin(self.p["currencies"]) & cal.category.isin(self.p["categories"]) & ~cal.all_day.astype(bool)]
        self.days = set(ev.time_utc.dt.strftime("%Y-%m-%d"))

    def check(self, strat, i, S, info):
        from .strategies.session_sweep import NAMES
        if NAMES[S["sess"]] in self.p["sessions"] and S["date"] in self.days:
            return "news_day"
        return None


# =================================================================================== round 3 plug-ins
# Trigger / filter names equal the research catalog ids, so {catalog: <id>} builds them with catalog defaults.
def _map_tf(strat, values_by_htf_index, tf):
    """Map an HTF series (index = bar open) onto the strategy's base bars, causally (last fully closed HTF bar)."""
    from .data.store import TF
    from .strategies.session_sweep import _map_htf
    close_ns = (strat.idx + strat.step).asi8
    return _map_htf(values_by_htf_index.index, values_by_htf_index.to_numpy(), pd.Timedelta(TF[tf]), close_ns).astype(float)


import pandas as pd  # noqa: E402


def _ohlc(strat):
    return pd.DataFrame({"open": strat.o, "high": strat.h, "low": strat.l, "close": strat.c}, index=strat.idx)


@register_trigger
class ReclaimClose(Trigger):
    """Market entry at the close that reclaims the swept level (simplest, most frequent trigger)."""
    name = "reclaim_close"
    defaults = {"min_close_inside_atr": 0.0}

    def step(self, strat, i, S, first):
        if not first:
            return ("skip", "late_reclaim")
        L = S["level"]["price"]; a = strat.atr[i]
        if self.p["min_close_inside_atr"] > 0 and np.isfinite(a):
            if abs(strat.c[i] - L) < self.p["min_close_inside_atr"] * a:
                return ("skip", "weak_reclaim")
        return ("entry", {"entry": float(strat.c[i]), "market": True, "trigger_i": i})


@register_trigger
class FailedOrbReclaim(ReclaimClose):
    """Failed opening-range break: enter on the reclaim close only when the swept level is the session's opening range
    (use with levels including 'orb'; other level kinds fall back to the reclaim close unless orb_only)."""
    name = "failed_orb_reclaim"
    defaults = {"orb_minutes": 30, "fail_minutes": 90, "max_range_atr": 1.2, "session_open": "07:00_UTC", "orb_only": True}

    def step(self, strat, i, S, first):
        if self.p["orb_only"] and S["level"]["kind"] != "orb":
            return ("skip", "not_orb")
        if not first:
            return ("skip", "late_reclaim")
        return ("entry", {"entry": float(strat.c[i]), "market": True, "trigger_i": i})


@register_trigger
class ThreeBarReversal(Trigger):
    """Bar 2 = the bar that made the sweep extreme; bar 3 closes beyond bar 2's opposite side -> market entry."""
    name = "three_bar_reversal"
    defaults = {"trigger_timeframe": "M5", "require_level_sweep": True, "require_close_in_far_third": False,
                "allow_without_fvg": True, "max_bars": 6}

    def step(self, strat, i, S, first):
        h, l, c = strat.h, strat.l, strat.c
        sd, e = S["side"], S["ext_i"]
        S["pending_reason"] = "no_3bar"
        if i <= e:
            return None
        if i - e > self.p["max_bars"]:
            return ("skip", "no_3bar")
        ok = (c[i] < l[e]) if sd < 0 else (c[i] > h[e])
        if ok and self.p["require_close_in_far_third"]:
            rng = h[i] - l[i]
            ok = rng > 0 and ((c[i] <= l[i] + rng / 3) if sd < 0 else (c[i] >= h[i] - rng / 3))
        if not ok:
            return None
        return ("entry", {"entry": float(c[i]), "market": True, "trigger_i": i})


@register_trigger
class PinBarAtLevel(Trigger):
    """Pin bar whose wick pierces the level with open and close back inside; wick >= wick_to_body x body -> market entry."""
    name = "pin_bar_at_level"
    defaults = {"trigger_timeframe": "M5", "wick_to_body": 1.5, "require_close_in_far_third": True, "allow_doji": False, "max_bars": 6}

    def step(self, strat, i, S, first):
        o, h, l, c = strat.o, strat.h, strat.l, strat.c
        sd, L = S["side"], S["level"]["price"]
        S["pending_reason"] = "no_pin"
        si = S.get("sweep_i", i)
        if i - si > self.p["max_bars"]:
            return ("skip", "no_pin")
        body = abs(c[i] - o[i]); rng = h[i] - l[i]
        if sd < 0:
            pierce, inside, wick = h[i] > L, (o[i] < L and c[i] < L), h[i] - max(o[i], c[i])
            far = c[i] <= l[i] + rng / 3
        else:
            pierce, inside, wick = l[i] < L, (o[i] > L and c[i] > L), min(o[i], c[i]) - l[i]
            far = c[i] >= h[i] - rng / 3
        if body == 0:
            if not self.p["allow_doji"]:
                return None
            body = rng
        if not (pierce and inside and rng > 0 and wick >= self.p["wick_to_body"] * body):
            return None
        if self.p["require_close_in_far_third"] and not far:
            return None
        return ("entry", {"entry": float(c[i]), "market": True, "trigger_i": i})


@register_filter
class KillzoneWindow(Filter):
    """Allow an entry only if the signal time falls in one of the enabled windows (default America/New_York clock)."""
    name = "killzone_window"
    hook = "setup"
    defaults = {"timezone": "America/New_York", "windows": None, "flatten_time": None, "window_set": ["london_kz", "ny_am_kz"]}
    CATALOG_WINDOWS = {"london_kz": ("02:00", "05:00"), "ny_am_kz": ("07:00", "10:00"), "sb_london": ("03:00", "04:00"),
                       "sb_ny_am": ("10:00", "11:00"), "sb_ny_pm": ("14:00", "15:00"), "spx_cash": ("09:30", "11:30")}

    def prepare(self, strat, bars):
        wins = {w["name"]: (w["start"], w["end"]) for w in (self.p["windows"] or [])} or {}
        wins = {**self.CATALOG_WINDOWS, **wins}
        mm = lambda s: int(s[:2]) * 60 + int(s[3:])
        self.ranges = [(mm(wins[n][0]), mm(wins[n][1])) for n in self.p["window_set"]]
        t = (strat.idx + strat.step).tz_convert(self.p["timezone"])
        self.mod = (t.hour * 60 + t.minute).to_numpy()

    def check(self, strat, i, S, info):
        m = self.mod[i]
        return None if any(a <= m < b for a, b in self.ranges) else "killzone"


@register_filter
class OtePremiumDiscount(Filter):
    """Entry must retrace > discount_threshold of the impulse leg sweep-extreme -> MSS close (optionally inside the OTE band).
    Only meaningful for limit triggers (mss_fvg); market triggers enter at the leg end and pass through."""
    name = "ote_premium_discount"
    hook = "setup"
    defaults = {"discount_threshold": 0.5, "ote_only": False, "ote_low": 0.62, "ote_high": 0.79, "ote_sweet_spot": 0.705}

    def check(self, strat, i, S, info):
        if "mss_i" not in S:
            return None
        end, ext = strat.c[S["mss_i"]], S["ext"]
        leg = ext - end
        if leg == 0:
            return "ote"
        r = (info["entry"] - end) / leg
        info["ote_retr"] = r
        if r <= self.p["discount_threshold"]:
            return "ote"
        if self.p["ote_only"] and not (self.p["ote_low"] <= r <= self.p["ote_high"]):
            return "ote"
        return None


def _wilder_rsi(close: pd.Series, n: int) -> pd.Series:
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


@register_filter
class RsiExtreme(Filter):
    """Short-period RSI extreme at the sweep: shorts need RSI >= overbought, longs <= oversold, at any closed bar from
    the sweep extreme to the reclaim (RSI on rsi_timeframe, mapped causally)."""
    name = "rsi_extreme"
    hook = "setup"
    defaults = {"rsi_timeframe": "M15", "rsi_length": 2, "rsi_oversold": 10, "rsi_overbought": 90}

    def prepare(self, strat, bars):
        from .data.store import resample
        df = _ohlc(strat)
        tf = self.p["rsi_timeframe"]
        if tf == strat.base_tf:
            self.rsi = _wilder_rsi(df.close, self.p["rsi_length"]).to_numpy()
        else:
            hb = resample(df, tf)
            self.rsi = _map_tf(strat, _wilder_rsi(hb.close, self.p["rsi_length"]).fillna(50), tf)

    def check(self, strat, i, S, info):
        a, b = S["ext_i"], S.get("sweep_i", i)
        v = self.rsi[a:b + 1]
        v = v[np.isfinite(v)]
        if not len(v):
            return "rsi"
        ok = v.max() >= self.p["rsi_overbought"] if info["side"] < 0 else v.min() <= self.p["rsi_oversold"]
        return None if ok else "rsi"


@register_filter
class VwapTwapExtension(Filter):
    """Sweep extreme must be >= k sigma beyond the session mean (VWAP if real volume, else TWAP of typical price)."""
    name = "vwap_twap_extension"
    hook = "setup"
    defaults = {"session_reset": "22:00_UTC", "k_sigma": 2.0, "min_bars": 12, "use_volume_if_available": True}

    def prepare(self, strat, bars):
        tp = (strat.h + strat.l + strat.c) / 3
        rs = self.p["session_reset"]
        if rs.endswith("_NY") or rs == "00:00":
            t = strat.idx.tz_convert("America/New_York").tz_localize(None)
            hh, mmn = (int(rs[:2]), int(rs[3:5])) if rs != "00:00" else (0, 0)
            g = ((t - pd.Timedelta(hours=hh, minutes=mmn)).normalize().asi8)
        else:
            hh, mmn = int(rs[:2]), int(rs[3:5])
            g = ((strat.idx - pd.Timedelta(hours=hh, minutes=mmn)).normalize().asi8)
        w = np.ones(len(tp))
        if self.p["use_volume_if_available"] and "volume" in bars and np.nansum(bars["volume"].to_numpy()) > 0:
            w = np.nan_to_num(bars["volume"].to_numpy(float), nan=0.0) + 1e-12
        df = pd.DataFrame({"g": g, "w": w, "wx": w * tp, "wx2": w * tp * tp})
        cs = df.groupby("g")[["w", "wx", "wx2"]].cumsum()
        mean = cs.wx / cs.w
        var = (cs.wx2 / cs.w - mean ** 2).clip(lower=0)
        self.mean, self.sd = mean.to_numpy(), np.sqrt(var.to_numpy())
        self.cnt = df.groupby("g").cumcount().to_numpy() + 1

    def check(self, strat, i, S, info):
        e = S["ext_i"]
        if self.cnt[e] < self.p["min_bars"] or not self.sd[e] > 0:
            return "twap"
        k = self.p["k_sigma"]
        ok = strat.h[e] >= self.mean[e] + k * self.sd[e] if info["side"] < 0 else strat.l[e] <= self.mean[e] - k * self.sd[e]
        return None if ok else "twap"


@register_filter
class AdrExhaustion(Filter):
    """ADR = mean daily range of the last adr_length completed days (22:00 UTC roll). skip_late blocks entries once today's
    range >= p x ADR; require_exhaustion only allows fades after it."""
    name = "adr_exhaustion"
    hook = "setup"
    defaults = {"adr_length": 14, "p": 1.0, "range_from": "session_high_low", "mode": "skip_late"}

    def prepare(self, strat, bars):
        from .data.store import resample
        df = _ohlc(strat)
        d1 = resample(df, "D1")
        adr = (d1.high - d1.low).rolling(self.p["adr_length"]).mean().fillna(0)
        self.adr = _map_tf(strat, adr, "D1")
        g = (strat.idx - pd.Timedelta(hours=22)).normalize().asi8
        x = pd.DataFrame({"g": g, "h": strat.h, "l": strat.l, "o": strat.o})
        if self.p["range_from"] == "day_open":
            op = x.groupby("g").o.transform("first")
            self.trav = np.maximum(x.groupby("g").h.cummax() - op, op - x.groupby("g").l.cummin()).to_numpy()
        else:
            self.trav = (x.groupby("g").h.cummax() - x.groupby("g").l.cummin()).to_numpy()

    def check(self, strat, i, S, info):
        a = self.adr[i]
        if not a > 0:
            return "adr"
        hit = self.trav[i] >= self.p["p"] * a
        if self.p["mode"] == "skip_late":
            return "adr" if hit else None
        return None if hit else "adr"


@register_filter
class SmtDivergence(Filter):
    """EURUSD/GBPUSD SMT: at the sweep, this market made a new window high (low) and the paired market did NOT."""
    name = "smt_divergence"
    hook = "setup"
    defaults = {"pair_map": {"EURUSD": "GBPUSD", "GBPUSD": "EURUSD"}, "window_minutes": 240, "timeframe": "M5",
                "min_tick_lead": 1, "symbol": None, "recent_bars": 3}

    def prepare(self, strat, bars):
        from .runner import get_bars
        sym = self.p["symbol"] or getattr(strat, "symbol", None)
        other = self.p["pair_map"].get(sym)
        if other is None:
            raise ValueError(f"smt_divergence: no pair for {sym}")
        ob = get_bars(other, strat.base_tf, strat.idx[0].tz_localize(None), (strat.idx[-1] + pd.Timedelta("1min")).tz_localize(None))
        ob = ob.copy(); ob.index = ob.index.as_unit("ns")
        al = ob[["high", "low"]].reindex(strat.idx)
        self.valid = al.high.notna().to_numpy()
        al = al.ffill()
        self.bh, self.bl = al.high.to_numpy(), al.low.to_numpy()
        self.W = max(int(self.p["window_minutes"] / (strat.step / pd.Timedelta("1min"))), 4)

    def check(self, strat, i, S, info):
        e, k = S["ext_i"], self.p["recent_bars"]
        a0 = max(e - self.W, 0)
        if e - k <= a0 or not self.valid[e]:
            return "smt"
        if info["side"] < 0:
            a_new = strat.h[e] > strat.h[a0:e - k + 1].max()
            b_new = self.bh[e - k + 1:max(S.get("sweep_i", e), e) + 1].max() > self.bh[a0:e - k + 1].max()
        else:
            a_new = strat.l[e] < strat.l[a0:e - k + 1].min()
            b_new = self.bl[e - k + 1:max(S.get("sweep_i", e), e) + 1].min() < self.bl[a0:e - k + 1].min()
        return None if (a_new and not b_new) else "smt"
