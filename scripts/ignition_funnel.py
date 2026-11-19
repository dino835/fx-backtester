import os; os.environ["IGN_NO_M1"] = "1"
"""Descriptive funnel for the ignition rule set (counts only, no returns -> not a test): signals -> limit filled -> cost <= 5%."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ignition_prereg as I, numpy as np
from multiprocessing import Pool

def f(inst):
    D = I.prep(inst); S = I.signals(D, "H1"); fills, costs, risk_pips = 0, [], []
    pip = D["ic"]["pip"]
    for s in S:
        DD = dict(D, sp=D["sp"] * I.NMULT) if s["news"] else D
        a = I.E.sim(DD, s, {**I.P, "maxcost": 1e9}, 1.0)
        if a: fills += 1; costs.append(a[1]); risk_pips.append(abs(s["lim"] - s["stop"]) / pip)
    c = np.array(costs); rp = np.array(risk_pips)
    return inst, {"signals": len(S), "per_year": len(S) / 10, "filled": fills, "cost_le_5pct": int((c <= 0.05).sum()),
                  "cost_le_10pct": int((c <= 0.10).sum()), "median_cost_pct": float(np.median(c) * 100),
                  "median_risk_pips": float(np.median(rp)), "risk_pips_needed_for_5pct_median": float(np.median(rp * c / 0.05))}

with Pool(3) as p: R = dict(p.map(f, I.ELEVEN))
json.dump(R, open(I.RUNS / "funnel.json", "w"), indent=1)
for k, v in R.items(): print(k, v)
