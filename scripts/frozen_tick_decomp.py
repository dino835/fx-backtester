#!/usr/bin/env python
"""Diagnostic: the 6 frozen portfolio_loop_best cells with FIXED configs (no WF gate churn), 2016-2021 signals,
each signal simulated independently with the stop-first M5 rule vs the tick/M1 resolver. Explains where the change comes from."""
import sys, json
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import frozen_tick_diag as FD
PL, E, TR = FD.PL, FD.E, FD.TR
import numpy as np

CELLS = [("XAUUSD", "mom", (3.0, "lim", 2.0)), ("EURUSD", "mom", (2.0, "lim", 2.0)), ("GBPUSD", "mom", (3.0, "lim", 2.0)),
         ("GBPUSD", "mom15", (2.0, 2.0)), ("USDJPY", "mom15", (3.0, 3.0)), ("SPX500", "mom15", (3.0, 2.0))]


def cell(c):
    inst, fam, cfg = c
    P = PL.FROZEN_P if fam == "mom15" else {**PL.FROZEN_P, "kscale": 0.75}
    D = FD.prep_ts(inst)
    g = (cfg[0] * 0.75, *cfg[1:]) if fam == "mom" else cfg
    S = E.SIGF[fam](D, g); rows = []
    for s in S:
        if fam == "mom" and s["etype"] != "lim": continue
        if fam == "mom":
            hb, lb = D["h"][s["i"]], D["l"][s["i"]]
            s = {**s, "lim": hb - 0.382 * (hb - lb) if s["side"] > 0 else lb + 0.382 * (hb - lb)}
        if D["year"][D["dix"][s["i"]]] < 2016: continue
        a = E.sim(D, s, P, 1.0); b = TR.sim_resolved(D, s, P, 1.0)
        if a is None and b is None: continue
        fillbar_exit = a is not None and a[4] == next((j for j in range(s["i"] + 1, min(s["exp"], s["ex"]))
                                                    if (D["l"][j] + D["sp"][j] <= s["lim"] if s["side"] > 0 else D["h"][j] >= s["lim"])), -1)
        rows.append((np.nan if a is None else a[0], np.nan if b is None else b[0], bool(fillbar_exit)))
    A = np.array(rows, float)
    both = ~np.isnan(A[:, 0]) & ~np.isnan(A[:, 1]); d = A[both, 1] - A[both, 0]
    return f"{inst}|{fam}|{cfg}", {
        "signals_traded_stopfirst": int((~np.isnan(A[:, 0])).sum()), "signals_traded_resolver": int((~np.isnan(A[:, 1])).sum()),
        "avgR1_stopfirst": float(np.nanmean(A[:, 0])), "avgR1_resolver": float(np.nanmean(A[:, 1])),
        "both": int(both.sum()), "changed": int((np.abs(d) > 1e-9).sum()), "mean_change_on_both": float(d.mean()) if len(d) else None,
        "fillbar_exit_stopfirst": int(A[:, 2].sum()), "fillbar_exit_mean_change": float(d[A[both, 2] == 1].mean()) if (A[both, 2] == 1).any() else None,
        "other_mean_change": float(d[A[both, 2] == 0].mean()) if (A[both, 2] == 0).any() else None}


if __name__ == "__main__":
    with Pool(3) as p: R = dict(p.map(cell, CELLS))
    json.dump(R, open(ROOT / "reports" / "ignition_prereg" / "runs" / "frozen_decomp.json", "w"), indent=1)
    for k, v in R.items(): print(k, v)
