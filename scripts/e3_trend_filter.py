#!/usr/bin/env python
"""E3-B direction-filter study. Pre-registered: reports/e3_trend_filter/PREREG.md.

  python scripts/e3_trend_filter.py official      # 2012-2021, walk-forward OOS 2016-2021
  python scripts/e3_trend_filter.py holdout       # 2022-2026 previously seen (needs official first)
"""
from __future__ import annotations
import os, sys, json, math, argparse
from pathlib import Path
from multiprocessing import Pool
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.chdir(ROOT)

import numpy as np, pandas as pd
from fxbt.artifacts import artifact_dir, ensure_dirs
from fxbt import validation as V
from fxbt.signals.e3b import e3b_cell, session_hunts, sig_e3
import e3_prereg as E3
import e1_prereg as E1
import day_trend_prereg as DT
import tick_resolver as TR

OUT = artifact_dir("e3_trend_filter", "/workspace/e3_trend_filter")
RUNS, TRADES = OUT / "results", OUT / "trades"
REPO_OUT = ROOT / "reports" / "e3_trend_filter"
MARKETS = E3.MARKETS
TEST_YEARS = list(range(2016, 2022))
FAMILIES = {          # family -> pre-registered settings (walk-forward picks between them)
    "BASE": ["d1_ema"],
    "A": ["st_h4", "st_h1"],
    "B": ["ema_stack"],
    "C": ["adx_h4_20", "adx_h4_25"],
}
VARIANTS = [v for vs in FAMILIES.values() for v in vs]
LABEL = {
    "BASE": "BASE D1 EMA50/200", "A": "A SuperTrend(10,3) H4|H1",
    "B": "B EMA21/50 stack H4+H1", "C": "C ADX14+DMI H4 >20|>25",
}


def job(args):
    inst, start, end = args
    TR.AMB.clear()
    if E1.prep._cal is None:
        E1.prep._cal = E1._load_cal()
    D = E3.prep(inst, start, end)
    t0 = pd.Timestamp(start, tz="UTC")
    hunts = [h for h in session_hunts(D) if D["index"][h[1]] >= t0]
    res = {"_n_days": len({h[4] for h in hunts})}
    for v in VARIANTS:
        sigs = sig_e3(D, e3b_cell(v), hunts, inst)
        sigs.sort(key=lambda s: (int(s["fill_m1"]), str(s.get("session") or "")))
        res[v] = E3.simulate_list(D, sigs)
        print(f"  {inst} {v}: {len(res[v])} trades", flush=True)
    return inst, res


def run_window(start, end, label, unlock=False):
    V.guard(start, end, unlock, label)
    with Pool(len(MARKETS)) as pool:
        raw = dict(pool.map(job, [(i, start, end) for i in MARKETS]))
    return {inst: {v: E3.to_df(res[v], inst, v) for v in VARIANTS} for inst, res in raw.items()}


def pooled_years(frames, v, lo, hi):
    parts = [frames[i][v].pipe(lambda d: d[(d.year >= lo) & (d.year <= hi)]).assign(inst=i)
             for i in MARKETS if len(frames[i][v])]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def walk_forward(frames, fam):
    oos, picks = [], {}
    for y in TEST_YEARS:
        best, bs = None, -1e18
        for v in FAMILIES[fam]:
            t = pooled_years(frames, v, y - 4, y - 1)
            if len(t) < 30:
                continue
            r = t.r0.to_numpy(float)
            sc = r.mean() - (r.std(ddof=1) / math.sqrt(len(r)) if len(r) > 1 else 0.0)
            if sc > bs:
                best, bs = v, sc
        picks[y] = best
        if best:
            oos.append(pooled_years(frames, best, y, y).assign(pick=best))
    return (pd.concat(oos, ignore_index=True) if oos else pd.DataFrame()), picks


def summarize(O, lo, hi, end_date=None):
    rows, po = E3.block(O, year_lo=lo, year_hi=hi, end_date=end_date)
    rg = O["r_gen"].to_numpy(float) if len(O) else np.array([])
    rg = rg[np.isfinite(rg)]
    pos, neg = rg[rg > 0].sum(), -rg[rg < 0].sum()
    po["PF_gen"] = float(pos / neg) if neg > 0 else None
    if len(O):
        yr = O.groupby("year")["r_gen"].sum()
        po["years_positive_gen"] = int((yr > 0).sum())
    keep = ("n", "trades_day", "mean_td", "wr", "avgR", "PF", "maxDD_R", "years_positive", "n_years",
            "yearly_sumR", "avgR_gen", "PF_gen", "years_positive_gen", "p_one_sided", "totalR")
    return {k: po.get(k) for k in keep}, [{k: m.get(k) for k in ("market", "n", "wr", "avgR", "PF", "years_positive")}
                                          | {"market": inst} for m, inst in zip(rows, MARKETS)]


def welch_p(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    if se == 0:
        return 1.0
    return float(1 - NormalDist().cdf((a.mean() - b.mean()) / se))


def official():
    ensure_dirs(OUT, RUNS, TRADES, REPO_OUT)
    frames = run_window("2012-01-01", "2022-01-01", "E3 trend-filter study 2012-2021 (hold-out locked)")
    rep = {"families": {}, "variants": {}}
    books = {}
    for fam in FAMILIES:
        O, picks = walk_forward(frames, fam)
        books[fam] = O
        po, mk = summarize(O, 2016, 2021)
        rep["families"][fam] = {"label": LABEL[fam], "picks": picks, "pooled": po, "markets": mk,
                                "gate_30": all((m["n"] or 0) >= 30 for m in mk)}
        O.to_csv(TRADES / f"oos_{fam}.csv", index=False)
    for v in VARIANTS:  # descriptive fixed-setting books
        po, mk = summarize(pooled_years(frames, v, 2016, 2021), 2016, 2021)
        rep["variants"][v] = {"pooled": po, "markets": mk}
    base = books["BASE"].r0.to_numpy(float)
    cands = ["A", "B", "C"]
    pv = [welch_p(books[f].r0.to_numpy(float), base) if len(books[f]) > 2 else 1.0 for f in cands]
    qv = DT.bh_q(pv)
    prior = E3.collect_prior_81() + [1.0] * 4  # 85 prior E3-family tests
    pabs = [rep["families"][f]["pooled"]["p_one_sided"] or 1.0 for f in cands]
    qabs = DT.bh_q(prior + pabs)[len(prior):]
    for f, p, q, pa, qa in zip(cands, pv, qv, pabs, qabs):
        rep["families"][f].update(p_vs_base=p, q_vs_base=float(q), q_abs_N88=float(qa))
    bpo = rep["families"]["BASE"]["pooled"]
    elig = [f for f in cands if rep["families"][f]["gate_30"]
            and (rep["families"][f]["pooled"]["PF"] or 0) >= (bpo["PF"] or 0)]
    elig.sort(key=lambda f: (rep["families"][f]["pooled"]["avgR"], rep["families"][f]["pooled"]["years_positive"]),
              reverse=True)
    best = elig[0] if elig else max(cands, key=lambda f: rep["families"][f]["pooled"]["avgR"] or -9)
    bp = rep["families"][best]["pooled"]
    beats = bool(elig) and bp["avgR"] > bpo["avgR"] and bp["PF"] > bpo["PF"]
    rep["decision"] = {
        "best_candidate": best, "replaces_base": beats,
        "significant": beats and rep["families"][best]["q_vs_base"] < 0.10,
        "winner": best if beats else "BASE",
    }
    (RUNS / "official.json").write_text(json.dumps(rep, indent=1, default=float))
    print(json.dumps(rep["decision"]), flush=True)
    for f in FAMILIES:
        po = rep["families"][f]["pooled"]
        print(f, po["n"], round(po["mean_td"] or 0, 3), round(po["wr"] or 0, 3), round(po["avgR"] or 0, 4),
              round(po["PF"] or 0, 3), round(po["maxDD_R"] or 0, 1), po["years_positive"],
              "gen", round(po["avgR_gen"] or 0, 4), rep["families"][f].get("q_vs_base"), flush=True)
    return rep


def holdout():
    ensure_dirs(OUT, RUNS, TRADES, REPO_OUT)
    off = json.loads((RUNS / "official.json").read_text())
    os.environ.setdefault("FXBT_HOLDOUT_NOTE", "E3 trend-filter study: previously-seen 2022-2026, confirmation only")
    frames = run_window("2022-01-01", "2026-11-14", "E3 trend filter previously-seen", unlock=True)
    rep = {}
    for fam in FAMILIES:
        picks = off["families"][fam]["picks"]
        v = picks.get("2021") or picks.get(2021)
        O = pooled_years(frames, v, 2022, 2026)
        po, mk = summarize(O, 2022, 2026, end_date="2026-11-13")
        rep[fam] = {"setting": v, "pooled": po, "markets": mk}
        print(fam, v, po["n"], round(po["avgR"] or 0, 4), round(po["PF"] or 0, 3), po["years_positive"], flush=True)
    (RUNS / "holdout.json").write_text(json.dumps(rep, indent=1, default=float))
    return rep


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["official", "holdout"])
    a = ap.parse_args()
    official() if a.cmd == "official" else holdout()
