"""E3-B refinements (pre-registered in reports/e3_refine/PREREG.md).

Signal-time filters, entry-timing variants and an exit simulator that reproduces the official
zero-cost E3 path (E2.sim_from_fill with cm=0) exactly when no refinement is set.
All filter inputs are known when the signal fires (no lookahead).
"""
from __future__ import annotations
import numpy as np

SPECS = {
    "base": {},
    # F1 trigger type
    "rej_only": {"trig": "rejection"}, "bos_only": {"trig": "bos"},
    # F2 entry timing
    "wait1": {"entry": "wait1"}, "wait1_conf": {"entry": "wait1c"},
    # F3 limit retrace
    "lim25": {"entry": "lim25"}, "lim50": {"entry": "lim50"},
    # F4 stop buffer
    "stop10": {"stop": 0.10}, "stop25": {"stop": 0.25},
    # F5 fixed TP on top of the trail
    "tp1.5": {"tp": 1.5}, "tp2": {"tp": 2.0}, "tp3": {"tp": 3.0},
    # F6 partial + breakeven
    "part1": {"part": 1.0}, "part1.5": {"part": 1.5},
    # F7 trail multiplier
    "trail2": {"k": 2.0}, "trail4": {"k": 4.0},
    # F8 sessions (perpair is chosen on train in the runner)
    "noLN": {"sess": ("AS", "NY")}, "noAS": {"sess": ("LN", "NY")},
    # F9 late-entry cutoff (minutes before hunt cut)
    "cut30": {"cut": 30}, "cut60": {"cut": 60},
    # F10 entry location in ATR from the sweep extreme
    "ea_le1.0": {"ea_max": 1.0}, "ea_le1.5": {"ea_max": 1.5}, "ea_ge0.5": {"ea_min": 0.5},
    # F11 news avoidance
    "news30": {"news": 30}, "news60": {"news": 60},
    # F12 caps
    "cap1": {"cap": 1}, "cap2": {"cap": 2}, "sess1": {"one_sess": True},
}
FAMILIES = {
    "F1": ["rej_only", "bos_only"], "F2": ["wait1", "wait1_conf"], "F3": ["lim25", "lim50"],
    "F4": ["stop10", "stop25"], "F5": ["tp1.5", "tp2", "tp3"], "F6": ["part1", "part1.5"],
    "F7": ["trail2", "trail4"], "F8": ["noLN", "noAS", "perpair"], "F9": ["cut30", "cut60"],
    "F10": ["ea_le1.0", "ea_le1.5", "ea_ge0.5"], "F11": ["news30", "news60"], "F12": ["cap1", "cap2", "sess1"],
}
FAMILY_NAMES = {
    "F1": "Trigger type", "F2": "Entry timing (wait a bar)", "F3": "Limit entry at retrace",
    "F4": "Stop buffer", "F5": "Fixed TP + trail", "F6": "Partial + breakeven", "F7": "Trail multiplier",
    "F8": "Sessions", "F9": "Late-entry cutoff", "F10": "Entry location (ATR)", "F11": "News avoidance",
    "F12": "Trade caps", "COMBO": "Train-chosen top-2 combination",
}
SESSION_SUBSETS = {
    "sess_AS": ("AS",), "sess_LN": ("LN",), "sess_NY": ("NY",),
    "sess_AS_LN": ("AS", "LN"), "sess_AS_NY": ("AS", "NY"), "sess_LN_NY": ("LN", "NY"),
}


def signal_meta(D, s, cuts, news60=None):
    m1_i = int(s["fill_m1"])
    fill_ns = int(D["m1"]["ts"][m1_i])
    sess = str(s.get("session") or "")
    cut = cuts.get((int(s["day_id"]), sess))
    mins = (int(D["ts"][min(cut, D["n"] - 1)]) - fill_ns) / 60e9 if cut is not None else np.inf
    atr = float(s["atr"])
    ea = abs(float(s["fill_px"]) - float(s["sweep_ext"])) / atr if atr > 0 else np.nan
    i = int(s["i"])
    return dict(session=sess, mode=str(s.get("mode") or ""), ea=ea, mins_to_cut=mins,
                news30=bool(D["news"][i]), news60=bool(news60[i]) if news60 is not None else False)


def passes_filters(m, spec) -> bool:
    if spec.get("trig") and m["mode"] != spec["trig"]:
        return False
    if spec.get("sess") is not None and m["session"] not in spec["sess"]:
        return False
    if spec.get("cut") and m["mins_to_cut"] < spec["cut"]:
        return False
    if spec.get("ea_max") is not None and not (m["ea"] <= spec["ea_max"]):
        return False
    if spec.get("ea_min") is not None and not (m["ea"] >= spec["ea_min"]):
        return False
    if spec.get("news") == 30 and m["news30"]:
        return False
    if spec.get("news") == 60 and m["news60"]:
        return False
    return True


def _zx(D, ex):
    return int(np.searchsorted(D["m1"]["ts"], D["ts"][min(int(ex), D["n"] - 1)]))


def apply_entry(D, s, mode):
    """Return a (possibly modified) signal for an entry-timing variant, or None to skip."""
    if not mode:
        return s
    side, stop, ex = int(s["side"]), float(s["stop"]), int(s["ex"])
    m1 = D["m1"]
    if mode in ("wait1", "wait1c"):
        jb = int(s["i"])
        nb = jb + 1
        if nb >= ex or nb >= D["n"]:
            return None
        if (D["h"][jb] >= stop) if side < 0 else (D["l"][jb] <= stop):
            return None
        if mode == "wait1c" and not ((D["c"][jb] - D["o"][jb]) * side > 0):
            return None
        k = int(np.searchsorted(m1["ts"], D["ts"][nb], "left"))
        if k >= len(m1["o"]):
            return None
        px = float(m1["o"][k])
        return {**s, "fill_m1": k, "fill_raw": px, "fill_px": px, "i": int(m1["i5"][k])}
    if mode in ("lim25", "lim50"):
        x = 0.25 if mode == "lim25" else 0.50
        a = int(s["fill_m1"])
        raw = float(s["fill_raw"])
        risk0 = (raw - stop) * side
        if not risk0 > 0:
            return None
        L = raw - side * x * risk0
        end = min(a + 30, _zx(D, ex))
        for j in range(a, end):
            hit_stop = (m1["h"][j] >= stop) if side < 0 else (m1["l"][j] <= stop)
            if hit_stop:
                return None
            if (m1["h"][j] >= L) if side < 0 else (m1["l"][j] <= L):
                px = max(float(m1["o"][j]), L) if side < 0 else min(float(m1["o"][j]), L)
                return {**s, "fill_m1": j, "fill_raw": px, "fill_px": px, "i": int(m1["i5"][j])}
        return None
    raise ValueError(mode)


def sim_refined(D, s, tp=None, part=None, k=3.0, ch=None):
    """Zero-cost E3 exit path. Defaults reproduce E2.sim_from_fill(cm=0). Returns (R, exit_ts_ns) or None.

    tp: fixed take-profit in R (limit, checked after the stop in the same M1 bar).
    part: take 50% at part×R, then move the stop to entry.
    k: ATR trail multiplier; ch: (chandelier_long, chandelier_short) arrays for that multiplier.
    """
    m1 = D["m1"]
    side, ex, a, stop = int(s["side"]), int(s["ex"]), int(s["fill_m1"]), float(s["stop"])
    if a >= len(m1["o"]):
        return None
    fill = float(s["fill_raw"])
    risk = (fill - stop) * side
    if not np.isfinite(risk) or risk <= 0:
        return None
    trail, extreme = stop, fill
    ch_long, ch_short = ch if ch is not None else (s.get("ch_long", D.get("ch_long")), s.get("ch_short", D.get("ch_short")))
    T1, o1, h1, l1, i5 = m1["ts"], m1["o"], m1["h"], m1["l"], m1["i5"]
    zx = _zx(D, ex)
    if a >= zx:
        return None
    last_closed = int(i5[a])
    pos, realized = 1.0, 0.0

    def tighter(cand, cur):
        if not np.isfinite(cand):
            return cur
        return cand if (cand - cur) * side > 0 else cur

    for j in range(a, zx):
        closed = int(i5[j]) - 1
        if closed > last_closed and closed >= 0:
            atr = D["atr"][closed]
            if np.isfinite(atr) and atr > 0:
                trail = tighter(extreme - side * k * atr, trail)
            band = ch_long if side > 0 else ch_short
            if band is not None and closed < len(band):
                trail = tighter(float(band[closed]), trail)
            last_closed = closed
        lo_, hi_ = l1[j], h1[j]
        extreme = max(extreme, hi_) if side > 0 else min(extreme, lo_)
        if (lo_ <= trail) if side > 0 else (hi_ >= trail):
            px = min(o1[j], trail) if side > 0 else max(o1[j], trail)
            return realized + pos * (px - fill) * side / risk, int(T1[j])
        if part and pos == 1.0:
            lvl = fill + side * part * risk
            if (hi_ >= lvl) if side > 0 else (lo_ <= lvl):
                px = max(o1[j], lvl) if side > 0 else min(o1[j], lvl)
                realized += 0.5 * (px - fill) * side / risk
                pos = 0.5
                trail = tighter(fill, trail)
        if tp:
            lvl = fill + side * tp * risk
            if (hi_ >= lvl) if side > 0 else (lo_ <= lvl):
                px = max(o1[j], lvl) if side > 0 else min(o1[j], lvl)
                return realized + pos * (px - fill) * side / risk, int(T1[j])
    jx = min(zx, len(o1) - 1)
    return realized + pos * (o1[jx] - fill) * side / risk, int(T1[jx])


# ---------------------------------------------------------------------------
# Config switch for the refined entry (study: reports/e3_refine/).
# Default "market" = frozen E3-B entry at the next bar open (unchanged live behaviour).
# "lim50" = rest a limit at entry -/+ 0.5 x risk toward the sweep for 30 min; cancelled
# if the stop trades first. Env FXBT_E3_ENTRY overrides config/e3_refine.yaml.
ENTRY_MODES = ("market", "lim50")
ENTRY_ENV = "FXBT_E3_ENTRY"
DEFAULT_ENTRY = "market"


def _entry_config_path():
    from pathlib import Path
    return Path(__file__).resolve().parents[2] / "config" / "e3_refine.yaml"


def active_entry() -> str:
    import os
    name = os.environ.get(ENTRY_ENV, "").strip()
    if not name:
        name = DEFAULT_ENTRY
        p = _entry_config_path()
        if p.exists():
            import yaml
            cfg = yaml.safe_load(p.read_text()) or {}
            name = str(cfg.get("entry_mode") or DEFAULT_ENTRY)
    if name not in ENTRY_MODES:
        raise ValueError(f"unknown E3 entry mode {name!r}; choose from {ENTRY_MODES}")
    return name


def refine_signals(D, sigs, mode: str = "market"):
    """Apply the entry switch to frozen E3-B signals. 'market' returns them untouched.

    With 'lim50' a signal is returned only once its limit has filled within the data
    available (so a live scan alerts at the limit fill; unfilled/cancelled ones are dropped).
    """
    if mode in (None, "", "market"):
        return list(sigs)
    if mode not in ENTRY_MODES:
        raise ValueError(mode)
    out = []
    for s in sigs:
        r = apply_entry(D, s, mode)
        if r is not None:
            out.append(r)
    return out
