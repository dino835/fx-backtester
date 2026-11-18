"""Validation scaffolding: hold-out lock, walk-forward, Monte Carlo trade shuffle, parameter sweep."""
from __future__ import annotations
import os
import itertools
import datetime as dt
import numpy as np
import pandas as pd
from .config import load_yaml, CONFIG, REPORTS

UNLOCK_ENV = "FXBT_HOLDOUT_UNLOCK"
UNLOCK_VALUE = "I_HAVE_FINISHED_TUNING"


class HoldoutLockedError(RuntimeError):
    pass


def vcfg() -> dict:
    return load_yaml(CONFIG / "validation.yaml")


def holdout_start() -> pd.Timestamp:
    return pd.Timestamp(vcfg()["holdout"]["start"], tz="UTC")


def guard(start, end, unlock: bool = False, label: str = ""):
    """Raise if [start, end) touches the hold-out while it is locked. Every permitted hold-out
    run is appended to reports/holdout_access_log.md so peeks are counted and visible."""
    c = vcfg()["holdout"]
    hs = pd.Timestamp(c["start"], tz="UTC")
    end_ts = pd.Timestamp(end, tz="UTC") if end is not None else pd.Timestamp.now(tz="UTC")
    if end_ts <= hs:
        return
    if c.get("locked", True) and not (unlock and os.environ.get(UNLOCK_ENV) == UNLOCK_VALUE):
        raise HoldoutLockedError(
            f"Requested period ends {end_ts.date()} which overlaps the locked hold-out (from {hs.date()}). "
            f"Tune on the tuning window only. For the single final evaluation pass --unlock-holdout and set "
            f"{UNLOCK_ENV}={UNLOCK_VALUE}.")
    log = REPORTS / "holdout_access_log.md"
    REPORTS.mkdir(exist_ok=True)
    new = not log.exists()
    with open(log, "a") as f:
        if new:
            f.write("# Hold-out access log\n\nEvery run that touched the hold-out period. Keep this short.\n\n")
        note = os.environ.get("FXBT_HOLDOUT_NOTE", "").strip()
        extra = f"  {note}" if note else ""
        f.write(f"- {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC  {label}{extra}  [{start} .. {end_ts.date()})\n")


def walk_forward_windows(start: str, end: str, train_years=4, test_years=1, step_years=1):
    """Rolling windows inside [start, end): yields (train_start, train_end, test_start, test_end)."""
    s, e = pd.Timestamp(start), pd.Timestamp(end)
    t0 = s
    while True:
        tr_end = t0 + pd.DateOffset(years=train_years)
        te_end = tr_end + pd.DateOffset(years=test_years)
        if te_end > e:
            break
        yield (t0.date().isoformat(), tr_end.date().isoformat(), tr_end.date().isoformat(), te_end.date().isoformat())
        t0 = t0 + pd.DateOffset(years=step_years)


def walk_forward(run_fn, param_grid: dict, start: str, end: str, objective="profit_factor",
                 min_trades=30, **wf):
    """For each window: evaluate every param combo on TRAIN, pick the best by `objective`,
    run it on the following TEST window. run_fn(params, start, end) -> (summary_dict, result).
    Returns per-window table + concatenated out-of-sample trades."""
    rows, oos = [], []
    combos = [dict(zip(param_grid, v)) for v in itertools.product(*param_grid.values())] or [{}]
    for tr_s, tr_e, te_s, te_e in walk_forward_windows(start, end, **wf):
        scored = []
        for p in combos:
            s, _ = run_fn(p, tr_s, tr_e)
            val = s.get(objective, -np.inf) if s.get("trades", 0) >= min_trades else -np.inf
            scored.append((val if np.isfinite(val) else -np.inf, p, s))
        best_val, best_p, best_s = max(scored, key=lambda x: x[0])
        ts, res = run_fn(best_p, te_s, te_e)
        rows.append({"train": f"{tr_s}..{tr_e}", "test": f"{te_s}..{te_e}", "best_params": best_p,
                     f"train_{objective}": best_s.get(objective), "train_trades": best_s.get("trades"),
                     f"test_{objective}": ts.get(objective), "test_trades": ts.get("trades"),
                     "test_win_rate": ts.get("win_rate"), "test_expectancy_r": ts.get("expectancy_r"),
                     "test_max_dd": ts.get("max_drawdown")})
        if res is not None and len(res.trades):
            oos.append(res.trades.assign(wf_test=te_s))
    return pd.DataFrame(rows), (pd.concat(oos) if oos else pd.DataFrame())


def monte_carlo(trades: pd.DataFrame, n_sims=2000, risk_pct=0.5, seed=0, col="r") -> dict:
    """Shuffle trade order (bootstrap with replacement too) and compound at risk_pct per R.
    Returns drawdown / final-return distribution percentiles."""
    r = trades[col].dropna().to_numpy()
    if len(r) == 0:
        return {}
    rng = np.random.default_rng(seed)
    out = {}
    for mode in ("shuffle", "bootstrap"):
        mdds, finals = [], []
        for _ in range(n_sims):
            x = rng.permutation(r) if mode == "shuffle" else rng.choice(r, size=len(r), replace=True)
            eq = np.cumprod(1 + x * risk_pct / 100)
            peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
            mdds.append((eq / peak - 1).min()); finals.append(eq[-1] - 1)
        mdds, finals = np.array(mdds), np.array(finals)
        out[mode] = {"max_dd_p50": float(np.percentile(mdds, 50)), "max_dd_p95": float(np.percentile(mdds, 5)),
                     "max_dd_p99": float(np.percentile(mdds, 1)), "return_p5": float(np.percentile(finals, 5)),
                     "return_p50": float(np.percentile(finals, 50)), "prob_loss": float((finals < 0).mean())}
    return out


def sensitivity(run_fn, base_params: dict, grid: dict, start: str, end: str, metrics=("profit_factor", "expectancy_r", "win_rate", "max_drawdown", "trades")):
    """Full-grid sweep. A robust strategy shows a broad plateau, not one sharp peak.
    Returns a DataFrame (one row per combo)."""
    rows = []
    for v in itertools.product(*grid.values()):
        p = {**base_params, **dict(zip(grid, v))}
        s, _ = run_fn(p, start, end)
        rows.append({**dict(zip(grid, v)), **{m: s.get(m) for m in metrics}})
    return pd.DataFrame(rows)
