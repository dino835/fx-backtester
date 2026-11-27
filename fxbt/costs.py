"""Overnight cost selection: per-symbol swap XOR flat financing, never both.

Rule (boss, merge of b3759e1 with the cost-profile work):
  * If the instrument (or an applied cost profile) has swap_long / swap_short, those
    rates are used and financing_pct_per_year is forced to 0 for that run.
  * Otherwise the run-config key financing_pct_per_year is used (0 = off; trend_d1
    sets 3.0). trend_d1 configs do not set cost_profile, so official T1/T2 results
    stay on the 3%/yr flat charge and are unchanged.
  * The engine raises if both would be charged, so a direct Backtester() call cannot
    double-count. resolve_overnight() is the helper that applies the force-to-zero
    rule before a run; the runner calls it.
"""
from __future__ import annotations
import copy
from pathlib import Path
from .config import load_yaml, CONFIG


def has_swap(inst_cfg: dict) -> bool:
    """True when per-symbol swap fields are present (a zero rate still counts as a profile swap)."""
    return inst_cfg is not None and ("swap_long" in inst_cfg or "swap_short" in inst_cfg)


def financing_pct(run_cfg: dict) -> float:
    return float((run_cfg or {}).get("financing_pct_per_year") or 0.0)


def check_overnight(run_cfg: dict, inst_cfg: dict) -> None:
    """Raise if a run would charge both models. Call this from the engine on every run."""
    if has_swap(inst_cfg) and financing_pct(run_cfg):
        raise ValueError(
            "overnight cost double-count: this instrument has swap_long/swap_short and "
            "financing_pct_per_year is also set. Use the per-symbol swaps and leave "
            "financing_pct_per_year at 0, or drop the swap fields and keep the flat %. "
            "Call fxbt.costs.resolve_overnight() to apply that rule automatically."
        )


def resolve_overnight(run_cfg: dict, inst_cfg: dict) -> tuple[dict, dict]:
    """Return copies with a single overnight model.

    Per-symbol swap_long/swap_short win: financing_pct_per_year is forced to 0.
    If there are no swap fields, financing_pct_per_year is left as-is (trend_d1: 3.0).
    """
    rc, ic = copy.deepcopy(run_cfg or {}), copy.deepcopy(inst_cfg or {})
    if has_swap(ic) and financing_pct(rc):
        rc["financing_pct_per_year"] = 0.0
    check_overnight(rc, ic)
    return rc, ic


def load_costs() -> dict:
    return load_yaml(CONFIG / "costs.yaml")


def apply_cost_profile(inst_cfg: dict, instrument: str, profile: str, costs: dict | None = None) -> dict:
    """Overlay a costs.yaml profile onto an instruments.yaml entry (explicit opt-in only).

    The runner never applies active_profile by default: that would silently switch
    trend_d1 off the official 3%/yr financing charge. Set run-config cost_profile
    to opt in. Swap fields from the profile, when present, cause resolve_overnight
    to zero financing_pct_per_year.
    """
    costs = costs if costs is not None else load_costs()
    profiles = costs.get("profiles") or {}
    if profile not in profiles:
        raise KeyError(f"unknown cost_profile {profile!r}; known: {sorted(profiles)}")
    out = copy.deepcopy(inst_cfg)
    entry = (profiles[profile].get("instruments") or {}).get(instrument)
    if not entry:
        return out
    for k, v in entry.items():
        if k in ("src", "unverified", "note", "broker_symbol"):
            continue
        out[k] = v
    return out
