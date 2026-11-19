#!/usr/bin/env python
"""Diagnostic (ignition prereg section 4): re-run the frozen portfolio_loop_best walk-forward (M5 + M15 momentum pullback,
WF market gate, 2016-2021 OOS) once with the tick/M1 same-bar resolver instead of the stop-first rule. Not a new candidate."""
import sys, json
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import portfolio_loop as PL
E = PL.E
import numpy as np, pandas as pd
import tick_resolver as TR
from ict_trend import day_keys

_orig_prep = E.prep


def prep_ts(inst):
    D = _orig_prep(inst)
    b = E.get_bars(inst); td, _ = day_keys(b.index, None); k = td.day_of_week.to_numpy() < 5
    ts = b.index[k].asi8.copy(); D["ts"] = ts * 1000 if ts.max() < 1e17 else ts
    D["m1"] = TR.load_m1(inst, D)
    return D


def sim_res(D, s, P, cm):
    r = TR.sim_resolved(D, s, P, cm)
    return None if r is None else r[:6]


def job(a):
    E.prep = prep_ts; E.sim = sim_res; TR.AMB.clear()
    inst, fam, res = E.job(a)
    return inst, fam, res, list(TR.AMB), dict(TR.STATS)


if __name__ == "__main__":
    tag = sys.argv[1] if len(sys.argv) > 1 else "frozen_resolver"
    st = json.load(open(ROOT / "reports" / "portfolio_loop" / "state.json"))
    base = PL.eval_sleeves(st["sleeves"], "diag")                 # cached stop-first results (unchanged)
    Ob = pd.concat([v["O"] for v in base.values()], ignore_index=True)
    jobs = [(i, sl["fam"], [sl["P"]]) for sl in st["sleeves"] for i in PL.BASE_INSTS]
    with Pool(5) as p: out = p.map(job, jobs, chunksize=1)
    amb, stats, Os = [], {}, []
    for sl in st["sleeves"]:
        Rs = {inst: res[E.pkey(sl["P"])] for inst, fam, res, a, s in out if fam == sl["fam"]}
        O, picks, srs = PL.evaluate_gated(Rs, sl["fam"]); Os.append(O.assign(sleeve=sl["name"]))
    for inst, fam, res, a, s in out:
        amb += a
        for k, v in s.items(): stats[k] = stats.get(k, 0) + v
    Or = pd.concat(Os, ignore_index=True)
    reg = PL.reg_load()
    mb, mr = PL.pmetrics(Ob, reg), PL.pmetrics(Or, reg)
    keys = ("n", "trades_wk", "winners_wk", "wr", "exp0", "exp1", "exp15", "pf1", "maxdd", "years_pos", "yearly_exp1", "p_one_sided")
    res = {"stop_first": {k: mb.get(k) for k in keys}, "resolver": {k: mr.get(k) for k in keys}, "tick_stats": stats, "unresolved_m1_amb": len(amb)}
    out_dir = ROOT / "reports" / "ignition_prereg" / "runs"
    json.dump(res, open(out_dir / f"{tag}.json", "w"), indent=1, default=float)
    json.dump(amb, open(out_dir / f"{tag}_amb.json", "w"))
    print(json.dumps(res, indent=1, default=float))
