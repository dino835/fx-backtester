#!/usr/bin/env python
"""E3-B refinements study (zero cost). Pre-registered: reports/e3_refine/PREREG.md.

  python scripts/e3_refine.py official    # 2012-2021, walk-forward OOS 2016-2021
  python scripts/e3_refine.py holdout     # 2022-2026 previously seen (frozen 2021 picks)
"""
from __future__ import annotations
import os, sys, json, math, argparse
from pathlib import Path
from multiprocessing import Pool

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
os.chdir(ROOT)

import numpy as np, pandas as pd
from fxbt.artifacts import artifact_dir, ensure_dirs
from fxbt import validation as V
from fxbt.indicators import chandelier_stops
from fxbt.news import news_mask_for_instrument
from fxbt.signals.e3b import E3_CELLS, MAX_LEGS, session_hunts, sig_e3
from fxbt.signals.e3_refine import SPECS, FAMILIES, SESSION_SUBSETS, apply_entry, sim_refined, signal_meta, passes_filters
import e3_prereg as E3
import e1_prereg as E1
import day_trend_prereg as DT
import tick_resolver as TR

OUT = artifact_dir("e3_refine", "/workspace/e3_refine")
RUNS = OUT / "results"
MARKETS = E3.MARKETS
TEST_YEARS = list(range(2016, 2022))
ENTRY_FAMS = {"F2", "F3"}
RNG = np.random.default_rng(20261202)


# ---------------- engine side (per market) ----------------

def _run_spec(D, inst, sigs_by_stop, metas, spec, chs):
    stop = float(spec.get("stop", 0.15))
    sigs, meta = sigs_by_stop[stop], metas[stop]
    cand = []
    for s, m in zip(sigs, meta):
        if not passes_filters(m, spec):
            continue
        s2 = apply_entry(D, s, spec.get("entry"))
        if s2 is None:
            continue
        cand.append((s2, m))
    cand.sort(key=lambda x: (int(x[0]["fill_m1"]), str(x[0].get("session") or "")))
    k = float(spec.get("k", 3.0))
    ch = chs.get(k)
    cap = min(MAX_LEGS, int(spec.get("cap", MAX_LEGS)))
    rows, last_day, n_day, last_dte, seen = [], None, 0, -1, set()
    T1 = D["m1"]["ts"]
    for s, m in cand:
        day = int(s.get("day_id") or 0)
        if day != last_day:
            last_day, n_day, last_dte, seen = day, 0, -1, set()
        if n_day >= cap:
            continue
        if spec.get("one_sess") and m["session"] in seen:
            continue
        dts = int(T1[int(s["fill_m1"])])
        if dts <= last_dte:
            continue
        r = sim_refined(D, s, tp=spec.get("tp"), part=spec.get("part"), k=k, ch=ch)
        if r is None:
            continue
        rr, dte = r
        rows.append((int(D["year"][int(s["i"])]), dts, int(dte), float(rr), day, m["session"]))
        last_dte, n_day = int(dte), n_day + 1
        seen.add(m["session"])
    return rows


def job(args):
    inst, start, end, specs = args
    TR.AMB.clear()
    if E1.prep._cal is None:
        E1.prep._cal = E1._load_cal()
    D = E3.prep(inst, start, end)
    t0 = pd.Timestamp(start, tz="UTC")
    hunts = [h for h in session_hunts(D) if D["index"][h[1]] >= t0]
    cuts = {(int(h[4]), h[0]): int(h[3]) for h in hunts}
    news60 = news_mask_for_instrument(D["index"], inst, calendar=E1.prep._cal, before_min=60, after_min=60)
    stops = sorted({float(sp.get("stop", 0.15)) for sp in specs.values()})
    sigs_by_stop, metas = {}, {}
    for st in stops:
        cell = {**E3_CELLS["E3-B"], "stop_atr": st}
        sigs = sig_e3(D, cell, hunts, inst)
        sigs.sort(key=lambda s: (int(s["fill_m1"]), str(s.get("session") or "")))
        sigs_by_stop[st] = sigs
        metas[st] = [signal_meta(D, s, cuts, news60) for s in sigs]
    chs = {3.0: None}
    for k in sorted({float(sp.get("k", 3.0)) for sp in specs.values()} - {3.0}):
        cl, cs, _ = chandelier_stops(D["h"], D["l"], D["c"], n=22, mult=k)
        chs[k] = (cl, cs)
    out = {name: _run_spec(D, inst, sigs_by_stop, metas, sp, chs) for name, sp in specs.items()}
    print(f"  {inst}: {len(out)} specs done", flush=True)
    return inst, out


COLS = ["year", "dts", "dte", "r", "day", "session"]


def run_window(start, end, specs_by_inst, label, unlock=False):
    V.guard(start, end, unlock, label)
    with Pool(len(MARKETS)) as pool:
        raw = dict(pool.map(job, [(i, start, end, specs_by_inst[i]) for i in MARKETS]))
    return {i: {n: pd.DataFrame(rows, columns=COLS).assign(inst=i) for n, rows in res.items()} for i, res in raw.items()}


# ---------------- study side ----------------

def years_slice(df, lo, hi):
    return df[(df.year >= lo) & (df.year <= hi)]


def score(r):
    r = np.asarray(r, float)
    if len(r) < 30:
        return None
    return r.mean() - r.std(ddof=1) / math.sqrt(len(r))


def perpair_sessions(frames, inst, lo, hi):
    """F8c rule on [lo, hi]: drop a session if its baseline mean R < 0 with >= 30 trades."""
    b = years_slice(frames[inst]["base"], lo, hi)
    keep = []
    for sess in ("AS", "LN", "NY"):
        g = b[b.session == sess].r
        if len(g) >= 30 and g.mean() < 0:
            continue
        keep.append(sess)
    return tuple(keep)


def subset_name(keep):
    keep = tuple(s for s in ("AS", "LN", "NY") if s in keep)
    return "base" if keep == ("AS", "LN", "NY") else ("none" if not keep else "sess_" + "_".join(keep))


def trades_for(frames, name, lo, hi, rule_lo=None, rule_hi=None):
    """Pooled trades of a setting over [lo, hi]. perpair uses the session rule from [rule_lo, rule_hi]."""
    parts = []
    for inst in MARKETS:
        if name == "perpair":
            nm = subset_name(perpair_sessions(frames, inst, rule_lo, rule_hi))
            if nm == "none":
                continue
            df = frames[inst][nm]
        else:
            df = frames[inst][name]
        parts.append(years_slice(df, lo, hi))
    return pd.concat(parts, ignore_index=True)


def walk_forward(frames, settings):
    oos, picks, gains = [], {}, {}
    for y in TEST_YEARS:
        best, bs = None, -1e18
        for nm in settings:
            t = trades_for(frames, nm, y - 4, y - 1, y - 4, y - 1)
            sc = score(t.r)
            if sc is not None and sc > bs:
                best, bs = nm, sc
        picks[y] = best
        gains[y] = bs - score(trades_for(frames, "base", y - 4, y - 1).r)
        if best:
            oos.append(trades_for(frames, best, y, y, y - 4, y - 1).assign(pick=best))
    return pd.concat(oos, ignore_index=True), picks, gains


def metrics(O, lo, hi, end=None):
    end = end or f"{hi}-12-31"
    days = len(pd.bdate_range(f"{lo}-01-01", end))
    if len(O) == 0:
        return dict(n=0)
    O = O.sort_values("dts")
    r = O.r.to_numpy(float)
    cum = np.cumsum(r)
    dd = float(np.min(cum - np.maximum.accumulate(np.r_[0.0, cum])[1:]))
    pos, neg = r[r > 0].sum(), -r[r < 0].sum()
    yr = O.groupby("year").r.sum()
    mk = {i: (int((O.inst == i).sum()), float(O[O.inst == i].r.mean()) if (O.inst == i).any() else None) for i in MARKETS}
    return dict(n=int(len(r)), td=len(r) / days, wr=float((r > 0).mean()), avgR=float(r.mean()),
                PF=float(pos / neg) if neg > 0 else None, maxDD=dd, totalR=float(r.sum()),
                yrs=int((yr > 0).sum()), n_years=hi - lo + 1, yearly={int(k): float(v) for k, v in yr.items()},
                markets=mk)


def boot_p(O, B, n=2000):
    """One-sided p that R/trade(O) - R/trade(B) <= 0, paired day-block bootstrap (by market-day)."""
    key = lambda d: d.inst + ":" + d.day.astype(str)
    so = O.assign(k=key(O)).groupby("k").r.agg(["sum", "count"])
    sb = B.assign(k=key(B)).groupby("k").r.agg(["sum", "count"])
    j = so.join(sb.add_suffix("_b"), how="outer").fillna(0.0)
    a = j.to_numpy(float)
    idx = RNG.integers(0, len(a), size=(n, len(a)))
    S = a[idx]  # n x days x 4
    d = S[:, :, 0].sum(1) / np.maximum(S[:, :, 1].sum(1), 1) - S[:, :, 2].sum(1) / np.maximum(S[:, :, 3].sum(1), 1)
    return float((d <= 0).mean())


def holds(m, b):
    return bool(m["n"] and m["avgR"] > b["avgR"] and (m["PF"] or 0) > (b["PF"] or 0)
                and m["yrs"] >= 5 and m["maxDD"] >= 1.25 * b["maxDD"])


def merge(names):
    sp = {}
    for nm in names:
        sp.update(SPECS[nm])
    return sp


def official():
    ensure_dirs(OUT, RUNS)
    specs = {n: SPECS[n] for n in SPECS} | {n: {"sess": s} for n, s in SESSION_SUBSETS.items()}
    frames = run_window("2012-01-01", "2022-01-01", {i: specs for i in MARKETS},
                        "E3 refine study 2012-2021 (hold-out locked)")
    B = trades_for(frames, "base", 2016, 2021)
    bm = metrics(B, 2016, 2021)
    print("BASE", bm["n"], round(bm["avgR"], 4), round(bm["PF"], 3), round(bm["maxDD"], 1), bm["yrs"], flush=True)
    rep = {"base": bm, "families": {}, "settings": {}}
    gains_all = {}
    books = {}
    for fam, settings in FAMILIES.items():
        O, picks, gains = walk_forward(frames, settings)
        books[fam] = O
        gains_all[fam] = gains
        m = metrics(O, 2016, 2021)
        rep["families"][fam] = dict(settings=settings, picks=picks, m=m,
                                    gate30=all(v[0] >= 30 for v in m["markets"].values()))
    for nm in SPECS:
        if nm == "base":
            continue
        rep["settings"][nm] = metrics(trades_for(frames, nm, 2016, 2021, 2012, 2015), 2016, 2021)
    rep["settings"]["perpair"] = None
    # combination (train only)
    combo_years = {}
    for y in TEST_YEARS:
        ranked = sorted(((g[y], f) for f, g in gains_all.items() if g[y] is not None and g[y] > 0), reverse=True)
        chosen, entry_used = [], False
        for g, f in ranked:
            if f in ENTRY_FAMS and entry_used:
                continue
            chosen.append(f)
            entry_used |= f in ENTRY_FAMS
            if len(chosen) == 2:
                break
        combo_years[y] = [(f, rep["families"][f]["picks"][y]) for f in chosen]
    rep["combo_years"] = {y: v for y, v in combo_years.items()}
    # pass 2: run each year's combination spec per market
    specs2 = {i: {} for i in MARKETS}
    for y, ch in combo_years.items():
        for inst in MARKETS:
            sp = {}
            for f, nm in ch:
                if nm == "perpair":
                    sp["sess"] = perpair_sessions(frames, inst, y - 4, y - 1)
                else:
                    sp.update(SPECS[nm])
            specs2[inst][f"combo_{y}"] = sp
    frames2 = run_window("2012-01-01", "2022-01-01", specs2, "E3 refine combos 2012-2021 (hold-out locked)")
    C = pd.concat([years_slice(frames2[i][f"combo_{y}"], y, y) for y in TEST_YEARS for i in MARKETS], ignore_index=True)
    books["COMBO"] = C
    rep["families"]["COMBO"] = dict(settings=["train-chosen top-2"], picks={y: "+".join(nm for _, nm in v) or "base" for y, v in combo_years.items()},
                                    m=metrics(C, 2016, 2021))
    rep["families"]["COMBO"]["gate30"] = all(v[0] >= 30 for v in rep["families"]["COMBO"]["m"]["markets"].values())
    fams = list(rep["families"])
    ps = [boot_p(books[f], B) for f in fams]
    qs = DT.bh_q(ps)
    for f, p, q in zip(fams, ps, qs):
        rf = rep["families"][f]
        rf.update(p=p, q=float(q), holds=holds(rf["m"], bm) and rf["gate30"])
    held = [f for f in fams if rep["families"][f]["holds"]]
    held.sort(key=lambda f: (rep["families"][f]["q"] < 0.10, rep["families"][f]["m"]["avgR"]), reverse=True)
    rep["decision"] = dict(held=held, pick=held[0] if held else "BASE",
                           significant=bool(held) and rep["families"][held[0]]["q"] < 0.10)
    (RUNS / "official.json").write_text(json.dumps(rep, indent=1, default=float))
    for f in fams:
        rf = rep["families"][f]; m = rf["m"]
        print(f"{f:6s} n={m['n']:5d} td={m['td']:.3f} wr={m['wr']:.3f} R={m['avgR']:+.4f} PF={m['PF']:.3f} "
              f"DD={m['maxDD']:.1f} yrs={m['yrs']} q={rf['q']:.3f} holds={rf['holds']} picks={sorted(set(map(str, rf['picks'].values())))}",
              flush=True)
    print("DECISION", rep["decision"], flush=True)


def holdout():
    ensure_dirs(OUT, RUNS)
    off = json.loads((RUNS / "official.json").read_text())
    os.environ.setdefault("FXBT_HOLDOUT_NOTE", "E3 refine study: previously-seen 2022-2026, confirmation only")
    # rules frozen from the 2021 walk-forward step (train 2017-2020)
    pre = run_window("2017-01-01", "2021-01-01", {i: {"base": {}} for i in MARKETS},
                     "E3 refine: train 2017-2020 for frozen per-pair rule")
    specs = {i: {} for i in MARKETS}
    frozen = {}
    for fam, rf in off["families"].items():
        if fam == "COMBO":
            ch = off["combo_years"]["2021"]
            names = [nm for _, nm in ch]
        else:
            names = [rf["picks"]["2021"]]
        frozen[fam] = names
        for inst in MARKETS:
            sp = {}
            for nm in names:
                if nm == "perpair":
                    sp["sess"] = perpair_sessions(pre, inst, 2017, 2020)
                elif nm:
                    sp.update(SPECS[nm])
            specs[inst][fam] = sp
    for inst in MARKETS:
        specs[inst]["BASE"] = {}
    frames = run_window("2022-01-01", "2026-11-14", specs, "E3 refine previously-seen 2022-2026", unlock=True)
    rep = {}
    for fam in ["BASE"] + list(frozen):
        O = pd.concat([frames[i][fam] for i in MARKETS], ignore_index=True)
        m = metrics(O, 2022, 2026, end="2026-11-13")
        rep[fam] = dict(setting="+".join(frozen.get(fam, ["d1_ema"])), m=m)
        print(f"{fam:6s} {rep[fam]['setting']:14s} n={m['n']} td={m['td']:.3f} wr={m['wr']:.3f} R={m['avgR']:+.4f} "
              f"PF={m['PF']:.3f} DD={m['maxDD']:.1f} yrs={m['yrs']}/5", flush=True)
    (RUNS / "holdout.json").write_text(json.dumps(rep, indent=1, default=float))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["official", "holdout"])
    a = ap.parse_args()
    official() if a.cmd == "official" else holdout()
