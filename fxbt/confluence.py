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
    "ote_premium_discount": "plug-in filter 'location' (range, level); OTE band pending",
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
