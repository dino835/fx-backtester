#!/usr/bin/env python
"""Iterative improvement loop on the ICT trend-continuation intraday family (lower-TF variants A/B/C), boss 18 Nov 2026.
DISCOVERY DATA ONLY: bars are clipped to [2012-01-01, 2022-01-01) and the hold-out guard runs locked (no 2022+ data is loaded).

Modes
  diag            pooled walk-forward OOS trades of the current family -> reports/improve_loop/diagnosis.md (+ round-4 sweep replay)
  run <spec.json> evaluate candidate changes vs the current reference (one change per candidate), log to runs/<tag>.json + trials registry

Family evaluation (per market): every (variant x grid config) = 3 x 16 = 48 configs; each test year 2016-2021 picks the best train
config (4 previous years, score = mean R - 1 SE, >=30 train trades); OOS trades pooled over XAUUSD, EURUSD, GBPUSD, USDJPY, SPX500.
Learned filters (iterations) are chosen on the same 4 train years only: a bucket is kept if its unique train trades (pooled family,
or per market for market-scoped filters) number >=100 and have mean R > 0 at 1x costs.
Multiple testing: every config Sharpe of every candidate goes into a trial registry; deflated Sharpe vs all trials, BH-FDR on candidates."""
import os, sys, json, math, itertools, hashlib
from pathlib import Path
from multiprocessing import Pool
from statistics import NormalDist
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ.setdefault("FXBT_SPREAD_DIR", str(ROOT / "data" / "spread"))
os.environ.pop("FXBT_HOLDOUT_UNLOCK", None)
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import numpy as np, pandas as pd
from fxbt import runner, validation as V
from fxbt.artifacts import ensure_dirs

START, END = "2012-01-01", "2022-01-01"
_orig_get_bars = runner.get_bars
def _clipped_get_bars(name, tf, start, end):
    V.guard(START, END, False, "improve loop (discovery only)")      # raises if anything would reach the hold-out
    b = _orig_get_bars(name, tf, START, END)
    b = b[b.index < pd.Timestamp(END, tz="UTC")]
    assert len(b) and b.index[-1] < pd.Timestamp(END, tz="UTC")
    return b
runner.get_bars = _clipped_get_bars

import ict_lower_tf as LT
from ict_lower_tf import zones_for, VARIANTS, GRID
from ict_trend import sessions, first_at
from session_sweep_round2 import deflated_sr

OUT = ROOT / "reports" / "improve_loop"
RUNS = OUT / "runs"
REG = OUT / "trials.json"


def _ensure_out():
    ensure_dirs(OUT, RUNS)
INSTS = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "SPX500"]
VARIANTS = {**VARIANTS, "D: M30 structure + M15 entry": ("30min", "15min", "M5"), "E: H1 structure + M15 entry": ("1h", "15min", "M5")}
VK = {v: v[0] for v in VARIANTS}
CMS = (0.0, 1.0, 1.5)
TEST_YEARS = list(range(2016, 2022))
BASE_P = dict(entry="edge", atr="entry", buf=0.2, floor=1.0, maxw=8.0, tgts=["2R", "liq"], liqmin=1.0, liqcap=4.0,
              part=0.5, part_at=1.0, be_at=1.0, trail=None, maxcost=None, eks=["fvg", "any"], mindisp=None, nset=1, variants=["A", "B", "C"])
COLS = ["year", "dts", "r0", "r1", "r15", "cost", "mfe", "cls", "liqR", "sess", "hourN", "dow", "atrp", "er", "zk", "ov", "side",
        "agree", "si", "ekc", "tgc"]
CLS = {0: "target", 1: "timeout", 2: "stopped before +0.5R", 3: "stopped +0.5..1R", 4: "reversed after +1R"}
ZK = {"fvg": 0, "ifvg": 1, "ob": 2}; SESS = {"London": 0, "NY": 1}


def prep2(inst, vname):
    stf, etf, xtf = VARIANTS[vname]
    D = LT.prep(inst, stf, etf, xtf)
    S, X, nd = D["S"], D["X"], len(D["days"])
    D["satr"] = pd.Series(S["h"] - S["l"]).rolling(14).mean().shift(1).to_numpy()
    g = pd.DataFrame({"d": D["dX"], "h": X["h"], "l": X["l"], "o": X["o"]}).groupby("d").agg(h=("h", "max"), l=("l", "min"), o=("o", "first"))
    g = g.reindex(range(nd)); c = g.o.shift(-1).fillna(g.o)            # day close ~ next day's open (bid series)
    tr = np.maximum(g.h, c.shift(1)) - np.minimum(g.l, c.shift(1))
    atr = tr.rolling(14).mean()
    D["atrp"] = atr.rolling(252, min_periods=60).rank(pct=True).shift(1).to_numpy()
    D["er"] = (c.diff(20) / c.diff().abs().rolling(20).sum()).shift(1).to_numpy()
    return D


def find_setups2(D):
    """identical setup logic to ict_lower_tf.find_setups, plus diagnosis features"""
    S = D["S"]; o, h, l, c = S["o"], S["h"], S["l"], S["c"]
    nd = len(D["days"]); out = []; dow = D["days"].day_of_week.to_numpy()
    for sname, ses in sessions(D["inst"]).items():
        lm = D["lmS"][ses["clk"]]
        ws, we = first_at(lm, D["dS"], nd, ses["win"][0]), first_at(lm, D["dS"], nd, ses["win"][1])
        dlx, exx = first_at(D["lmX"][ses["clk"]], D["dX"], nd, ses["dl"]), first_at(D["lmX"][ses["clk"]], D["dX"], nd, ses["ex"])
        for d in range(nd):
            a, z = ws[d], we[d]
            if a < 0 or z <= a or dlx[d] < 0 or exx[d] < 0 or not np.isfinite(D["pdh"][d]): continue
            for side in (1, -1):
                nb, used = 0, -1
                for j in range(max(a, 30), z):
                    ks = D["lsh"][j] if side > 0 else D["lsl"][j]
                    if ks < 0 or ks == used: continue
                    lvl = h[ks] if side > 0 else l[ks]; seg = c[ks + 3:j]
                    if (side > 0 and c[j] > lvl and (len(seg) == 0 or seg.max() <= lvl)) or (side < 0 and c[j] < lvl and (len(seg) == 0 or seg.min() >= lvl)):
                        lo = max(ks - 2, j - 24)
                        leg0 = lo + int(np.argmin(l[lo:j + 1])) if side > 0 else lo + int(np.argmax(h[lo:j + 1]))
                        zs, zj = zones_for(D, side, S["t"][leg0], S["tc"][j], c[j])
                        A = D["zatr"][zj] if zj >= 0 else np.nan
                        if zs and np.isfinite(A) and A > 0:
                            near = max(zs, key=lambda k: zs[k][1]) if side > 0 else min(zs, key=lambda k: zs[k][0])
                            zs["any"] = zs[near]
                            ref_h, ref_l = D[ses["ref"] + "_h"][d], D[ses["ref"] + "_l"][d]
                            seg_h, seg_l = h[a:j + 1], l[a:j + 1]
                            liq = [x for x in ([D["pdh"][d], ref_h, seg_h.max()] if side > 0 else [D["pdl"][d], ref_l, seg_l.min()]) if np.isfinite(x)]
                            ov = "ob" in zs and "fvg" in zs and zs["ob"][0] <= zs["fvg"][1] and zs["fvg"][0] <= zs["ob"][1]
                            out.append(dict(d=d, year=int(D["year"][d]), sess=sname, side=side, i=int(np.searchsorted(D["X"]["t"], S["tc"][j])),
                                            dl=int(dlx[d]), ex=int(exx[d]), A=A, As=float(D["satr"][j]), legx=(l[leg0] if side > 0 else h[leg0]), liq=liq, ov=ov,
                                            trd=int(D["trd_prev"][d]), tr4=int(D["tr4"][j]), zones={k: zs[k] for k in ("fvg", "any") if k in zs},
                                            zk=ZK[near], hourN=int((D["lmS"]["N"][j] % 1440) // 60), dow=int(dow[d]),
                                            atrp=float(D["atrp"][d]), er=float(D["er"][d]) * side, dts=int(D["days"][d].value),
                                            k=nb, disp=float(abs(c[j] - o[j]) / D["satr"][j]) if D["satr"][j] > 0 else np.nan))
                        nb += 1; used = ks
                        if nb >= 2: break
    return out


def sim2(D, s, ek, P, tg, cm):
    zl, zh = s["zones"][ek]; side = s["side"]
    A = s["A"] if P["atr"] == "entry" else s["As"]
    if not (np.isfinite(A) and A > 0): return None
    e = (zh if side > 0 else zl) if P["entry"] == "edge" else (zl + zh) / 2
    raw = s["legx"] - side * P["buf"] * A
    dist = max((e - raw) * side, P["floor"] * A)
    if dist > P["maxw"] * A: return None
    stop = e - side * dist
    liqd = sorted((x - e) * side for x in s["liq"] if (x - e) * side > 0)
    liqR = liqd[0] / dist if liqd else np.nan
    if tg.endswith("R"): tp = e + side * float(tg[:-1]) * dist
    else:
        cand = [x for x in liqd if x >= P["liqmin"] * dist]; tp = e + side * min(cand[0] if cand else 2 * dist, P["liqcap"] * dist)
    ic, X = D["ic"], D["X"]; o5, h5, l5, sp5 = X["o"], X["h"], X["l"], X["sp"]
    slip0 = lambda p: ic.get("slippage", 0.0) + p * ic.get("slippage_pct", 0.0)
    comm0 = ic.get("commission_per_million", 0.0) / 1e6
    i, dl, ex = s["i"], s["dl"], s["ex"]
    if i >= ex: return None
    if P["maxcost"] is not None and (sp5[i] + 2 * slip0(e) + 2 * comm0 * e) / dist > P["maxcost"]: return None   # decided at 1x
    slip = lambda p: slip0(p) * cm; comm = comm0 * cm
    fill = None
    while i < min(dl, ex):
        sp = sp5[i] * cm
        if side > 0:
            if h5[i] >= tp: return None
            if l5[i] + sp <= e: fill = min(e, o5[i] + sp); break
            if l5[i] < stop: return None
        else:
            if l5[i] + sp <= tp: return None
            if h5[i] >= e: fill = max(e, o5[i]); break
            if h5[i] + sp > stop: return None
        i += 1
    if fill is None: return None
    risk = (fill - stop) * side
    if risk <= 0: return None
    pa = P["part_at"]; pf_ = P["part"] if pa else 0.0
    rem, rr, st, mfe, part, be, cls = 1.0, 0.0, stop, 0.0, False, False, 1
    for j in range(i, ex):
        sp = sp5[j] * cm
        lo_, hi_ = (l5[j], h5[j]) if side > 0 else (l5[j] + sp, h5[j] + sp)
        if (lo_ <= st) if side > 0 else (hi_ >= st):
            px = (min(o5[j], st) - slip(st)) if side > 0 else (max(o5[j] + sp, st) + slip(st))
            rr += rem * (px - fill) * side / risk; cls = 2 if mfe < 0.5 else 3 if mfe < 1.0 else 4; break
        fav = hi_ if side > 0 else lo_
        mfe = max(mfe, (fav - fill) * side / risk)
        if pf_ > 0 and not part and mfe >= pa: rr += pf_ * pa; rem -= pf_; part = True
        if P["be_at"] is not None and not be and mfe >= P["be_at"]: st = fill if (st - fill) * side < 0 else st; be = True
        if P["trail"] and be: st = st + side * max(0.0, ((fill + side * (mfe - P["trail"]) * risk) - st) * side)
        if (fav - tp) * side >= 0: rr += rem * (tp - fill) * side / risk; cls = 0; break
    else:
        px = (o5[ex] - slip(o5[ex])) if side > 0 else (o5[ex] + sp5[ex] * cm + slip(o5[ex]))
        rr += rem * (px - fill) * side / risk
    rr -= comm * 2 * fill / risk
    return rr, (sp5[i] * cm + slip(fill) + comm * 2 * fill) / risk, mfe, cls, liqR


def pkey(P): return hashlib.md5(json.dumps(P, sort_keys=True).encode()).hexdigest()[:10]


def job(args):
    inst, vname, Ps = args
    Ps = [P for P in Ps if VK[vname] in P.get("variants", ["A", "B", "C"])]
    if not Ps: return inst, vname, {}
    D = prep2(inst, vname); SU = find_setups2(D)
    res = {}
    for P in Ps:
        rows = {}
        for si, s in enumerate(SU):
            if s["year"] >= 2022 or s["k"] >= P.get("nset", 1): continue
            for ek in s["zones"]:
                for tg in P["tgts"]:
                    rs = [sim2(D, s, ek, P, tg, cm) for cm in CMS]
                    if rs[1] is None or rs[0] is None or rs[2] is None: continue
                    rows[(si, ek, tg)] = rs
        cfgs = {}
        for bias, ek, ov, _ in GRID:
            if ek not in P.get("eks", ["fvg", "any"]): continue
            for tg in P["tgts"]:
                cfg = (bias, ek, ov, tg)
                if cfg in cfgs: continue
                out = []
                for si, s in enumerate(SU):
                    b = s["tr4"] if bias == "h4" else (s["trd"] if s["trd"] == s["tr4"] else 0)
                    if b != s["side"] or (ov and not s["ov"]) or (si, ek, tg) not in rows: continue
                    if s["k"] >= P.get("nset", 1) or (P.get("mindisp") and not s["disp"] >= P["mindisp"]): continue
                    r = rows[(si, ek, tg)]
                    out.append((s["year"], s["dts"], r[0][0], r[1][0], r[2][0], r[1][1], r[1][2], r[1][3], r[1][4], SESS[s["sess"]], s["hourN"], s["dow"],
                                s["atrp"], s["er"], s["zk"], int(s["ov"]), s["side"], int(s["trd"] == s["tr4"]), si, int(ek == "any"), P["tgts"].index(tg)))
                cfgs[cfg] = np.array(out, float).reshape(-1, len(COLS))
        res[pkey(P)] = cfgs
    return inst, vname, res


# ---------------- filters (learned on train years only) ----------------
BUCKETS = {
    "hourN": lambda df: df.hourN.astype(int).astype(str),
    "sess": lambda df: df.sess.map({0: "London", 1: "NY"}),
    "dow": lambda df: df.dow.astype(int).astype(str),
    "atrq": lambda df: pd.cut(df.atrp, [-.01, .2, .4, .6, .8, 1.01], labels=["q1", "q2", "q3", "q4", "q5"]).astype(str),
    "erb": lambda df: pd.cut(df.er, [-9, -0.1, 0.1, 0.3, 9], labels=["against", "flat", "mild", "strong"]).astype(str),
    "costb": lambda df: pd.cut(df.cost, [-1, .10, .15, .20, .30, 99], labels=["<10%", "10-15%", "15-20%", "20-30%", ">30%"]).astype(str),
    "liqb": lambda df: pd.cut(df.liqR, [0, 1, 2, 3, 1e9], labels=["<1R", "1-2R", "2-3R", ">3R"]).astype(str).replace("nan", "none"),
    "zk": lambda df: df.zk.map({0: "fvg", 1: "ifvg", 2: "ob"}),
    "inst": lambda df: df.inst, "variant": lambda df: df.variant,
    "inst_sess": lambda df: df.inst + "|" + df.sess.map({0: "London", 1: "NY"}),
    "inst_variant": lambda df: df.inst + "|" + df.variant,
}


def to_df(a, inst, var, cfg):
    df = pd.DataFrame(a, columns=COLS); df["inst"] = inst; df["variant"] = var; df["cfg"] = "|".join(map(str, cfg)); return df


def evaluate(R, P, filters, tag=""):
    """R: {(inst, var): {cfg: array}}  -> pooled WF OOS DataFrame + config SRs."""
    frames = {k: {cfg: to_df(a, k[0], k[1], cfg) for cfg, a in cf.items()} for k, cf in R.items()}
    allu = pd.concat([df for cf in frames.values() for df in cf.values()], ignore_index=True)
    allu = allu.drop_duplicates(["inst", "variant", "si", "ekc", "tgc"])
    keep = {}                                   # (filter idx, test year) -> set of kept buckets
    for fi, f in enumerate(filters):
        if f.startswith("fixed:"):                   # pre-registered fixed keep-list, e.g. fixed:inst_sess=EURUSD|London,SPX500|NY
            for y in TEST_YEARS: keep[(fi, y)] = set(f.split("=", 1)[1].split(","))
            continue
        bk = BUCKETS[f]
        for y in TEST_YEARS:
            tr = allu[(allu.year >= y - 4) & (allu.year < y)]
            g = tr.groupby(bk(tr)).r1.agg(["mean", "count"])
            keep[(fi, y)] = set(g.index[(g["count"] >= 100) & (g["mean"] > 0)])
    def filt(df, y):
        m = np.ones(len(df), bool)
        for fi, f in enumerate(filters): m &= BUCKETS[f[6:].split("=")[0] if f.startswith("fixed:") else f](df).isin(keep[(fi, y)]).to_numpy()
        return df[m]
    oos = []; picks = []; srs = []
    for inst in INSTS:
        cands = {(k[1], cfg): df for k, cf in frames.items() if k[0] == inst for cfg, df in cf.items()}
        for y in TEST_YEARS:
            best, bs = None, -np.inf
            for key, df in cands.items():
                t = filt(df[(df.year >= y - 4) & (df.year < y)], y)
                if len(t) < 30: continue
                sc = t.r1.mean() - t.r1.std(ddof=1) / math.sqrt(len(t))
                if sc > bs: best, bs = key, sc
            picks.append((inst, y, None if best is None else f"{best[0][0]}|{best[1]}"))
            if best is not None:
                d = cands[best]; oos.append(filt(d[d.year == y], y))
        for key, df in cands.items():
            t = pd.concat([filt(df[df.year == y], y) for y in TEST_YEARS]) if filters else df[df.year >= 2016]
            if len(t) > 2 and t.r1.std(ddof=1) > 0: srs.append(float(t.r1.mean() / t.r1.std(ddof=1)))
    O = pd.concat(oos, ignore_index=True) if oos else pd.DataFrame(columns=COLS)
    return O, picks, srs, {f"{fi}:{y}": sorted(map(str, v)) for (fi, y), v in keep.items()}


def metrics(O):
    if len(O) == 0: return {"n": 0}
    O = O.sort_values("dts"); r1 = O.r1.to_numpy()
    cum = np.cumsum(r1); dd = float(np.min(cum - np.maximum.accumulate(np.r_[0, cum])[1:]))
    weeks = len(pd.bdate_range("2016-01-01", "2021-12-31")) / 5
    yr = O.groupby("year").r1.agg(["mean", "sum", "count"])
    t = r1.mean() / (r1.std(ddof=1) / math.sqrt(len(r1))) if len(r1) > 2 else 0
    return {"n": int(len(O)), "per_week_per_mkt": len(O) / weeks / len(INSTS), "wr": float((r1 > 0).mean()), "exp0": float(O.r0.mean()),
            "exp1": float(r1.mean()), "exp15": float(O.r15.mean()), "pf1": float(r1[r1 > 0].sum() / -r1[r1 < 0].sum()) if (r1 < 0).any() else None,
            "maxdd": dd, "years_pos": int((yr["sum"] > 0).sum()), "n_years": int(len(yr)), "yearly_exp1": {int(k): float(v) for k, v in yr["mean"].items()},
            "cost_pct": float(O.cost.mean() * 100), "p_one_sided": float(1 - NormalDist().cdf(t)),
            "per_mkt": {i: {"n": int((O.inst == i).sum()), "exp1": float(O[O.inst == i].r1.mean()) if (O.inst == i).any() else None} for i in INSTS}}


def load_reg():
    return json.loads(REG.read_text()) if REG.exists() else []


def run_all(Ps):
    jobs = [(i, v, Ps) for i in INSTS for v in VARIANTS]
    with Pool(3) as p:
        out = p.map(job, jobs, chunksize=1)
    return {pk: {(i, VK[v]): res[pk] for i, v, res in out if pk in res} for pk in map(pkey, Ps)}


def bh(ps, q=0.10):
    ps = np.asarray(ps); n = len(ps); o = np.argsort(ps); thr = np.zeros(n, bool)
    k = [i for i in range(n) if ps[o[i]] <= q * (i + 1) / n]
    if k: thr[o[:max(k) + 1]] = True
    return thr


def cmd_run(spec):
    if not isinstance(spec, dict): spec = json.loads(Path(spec).read_text())
    tag = spec["tag"]
    base_P = {**BASE_P, **spec.get("base_P", {})}; base_F = spec.get("base_filters", [])
    cands = [{"name": "reference (current best)", "P": {}, "filters": []}] + spec["cands"]
    Ps = []
    for c in cands:
        c["Pfull"] = {**base_P, **c.get("P", {})}; c["Ffull"] = c["Fset"] if "Fset" in c else base_F + c.get("filters", [])
        if c["Pfull"] not in Ps: Ps.append(c["Pfull"])
    RR = run_all(Ps)
    reg = load_reg(); results = []
    for c in cands:
        O, picks, srs, keep = evaluate(RR[pkey(c["Pfull"])], c["Pfull"], c["Ffull"], tag)
        m = metrics(O)
        if c["name"].startswith("reference") and any(r["tag"] == "baseline" for r in reg) and tag != "baseline":
            pass                                                     # reference re-run is not a new trial
        else:
            reg.append({"tag": tag, "cand": c["name"], "n_srs": len(srs), "srs": srs, "p": m.get("p_one_sided", 1.0)})
        results.append({"name": c["name"], "P": c["Pfull"], "filters": c["Ffull"], "metrics": m, "picks": picks, "kept_buckets": keep,
                        "r1": O.r1.tolist() if len(O) else []})
        if spec.get("save_trades") and c["name"].startswith("reference"):
            O.to_pickle(ROOT / "data" / f"improve_oos_{tag}.pkl")
        O.to_pickle(ROOT / "data" / f"improve_oos_{tag}_{len(results)}.pkl")
    allsrs = [x for r in reg for x in r["srs"]]
    ps = [r["p"] for r in reg]; sig = bh(ps)
    for r in results:
        r["metrics"]["dsr"] = deflated_sr(np.array(r["r1"]), allsrs)[0] if len(r["r1"]) > 10 else None
        r["metrics"]["n_trials_total"] = len(allsrs)
    for r, s in zip(reg, sig): r["bh_sig"] = bool(s)
    REG.write_text(json.dumps(reg))
    ref = results[0]["metrics"]
    for r in results:
        m = r["metrics"]
        if m.get("n", 0) and ref.get("n", 0):
            hold = sum(m["yearly_exp1"].get(y, -9) >= ref["yearly_exp1"].get(y, -9) - 0.01 for y in TEST_YEARS)
            r["years_improve_or_hold"] = hold
            r["keep_rule_pass"] = bool(m["exp1"] > ref["exp1"] and hold >= 4)
        r.pop("r1")
    (RUNS / f"{tag}.json").write_text(json.dumps(results, indent=1, default=str))
    f = lambda v: "-" if v is None else f"{v:.3f}" if isinstance(v, float) else str(v)
    print(f"\n## {tag}\n\n| candidate | n | tr/wk/mkt | WR | R0 | R1 | R1.5 | PF1 | maxDD | yrs+ | yrs≥ref | cost% | DSR | keep? |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in results:
        m = r["metrics"]
        if not m.get("n"): print(f"| {r['name']} | 0 |"); continue
        print(f"| {r['name']} | {m['n']} | {f(m['per_week_per_mkt'])} | {m['wr']*100:.1f}% | {f(m['exp0'])} | {f(m['exp1'])} | {f(m['exp15'])} | {f(m['pf1'])} | {m['maxdd']:.1f} | {m['years_pos']}/{m['n_years']} | {r.get('years_improve_or_hold','-')} | {m['cost_pct']:.1f} | {f(m['dsr'])} | {r.get('keep_rule_pass')} |")
        print(f"|  per-market R1: " + ", ".join(f"{k} {f(v['exp1'])} (n={v['n']})" for k, v in m["per_mkt"].items()) + " |")
    print("TOTAL_TRIALS", len(allsrs), "CANDIDATES", len(reg), "BH_SIG", sum(sig), flush=True)
    return results


def cmd_loop(path):
    """pre-registered iterations: each iteration's candidates are run against the current best; the keep rule picks at most one."""
    L = json.loads(Path(path).read_text())
    state_f = OUT / "state.json"
    st = json.loads(state_f.read_text()) if state_f.exists() else {"base_P": {}, "base_filters": [], "ledger": []}
    done = {e["tag"] for e in st["ledger"]}
    for it in L["iterations"]:
        if it["tag"] in done: continue
        res = cmd_run({"tag": it["tag"], "base_P": st["base_P"], "base_filters": st["base_filters"], "cands": it["cands"]})
        ok = [r for r in res[1:] if r.get("keep_rule_pass")]
        win = max(ok, key=lambda r: r["metrics"]["exp1"]) if ok else None
        e = {"tag": it["tag"], "why": it["why"], "tried": [r["name"] for r in res[1:]], "ref": res[0]["metrics"],
             "kept": win["name"] if win else None, "result": (win or max(res[1:], key=lambda r: r["metrics"].get("exp1", -9)))["metrics"],
             "result_name": (win or max(res[1:], key=lambda r: r["metrics"].get("exp1", -9)))["name"]}
        if win:
            c = next(c for c in it["cands"] if c["name"] == win["name"])
            st["base_P"] = {**st["base_P"], **c.get("P", {})}
            st["base_filters"] = c["Fset"] if "Fset" in c else st["base_filters"] + c.get("filters", [])
        st["ledger"].append(e); state_f.write_text(json.dumps(st, indent=1, default=str))
        print(f"ITER {it['tag']} kept={e['kept']}", flush=True)


# ---------------- diagnosis ----------------
def table(df, key, label):
    g = df.groupby(key)
    yrs = df.groupby([key, "year"]).r1.sum().unstack().gt(0).sum(axis=1)
    ny = df.groupby([key, "year"]).r1.sum().unstack().notna().sum(axis=1)
    t = pd.DataFrame({"n": g.r1.size(), "share": g.r1.size() / len(df), "WR": g.r1.apply(lambda r: (r > 0).mean()), "R0": g.r0.mean(),
                      "R1": g.r1.mean(), "R1.5": g.r15.mean(), "sumR1": g.r1.sum(), "yrs+": yrs.astype(str) + "/" + ny.astype(str)})
    L = [f"\n### By {label}\n", "| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |", "|---|---|---|---|---|---|---|---|---|"]
    for k, r in t.iterrows():
        flag = " **WIN**" if r.n >= 100 and r.R1 > 0 and int(r["yrs+"].split("/")[0]) >= 4 else ""
        L.append(f"| {k}{flag} | {int(r.n)} | {r.share*100:.0f}% | {r.WR*100:.0f}% | {r.R0:+.3f} | {r.R1:+.3f} | {r['R1.5']:+.3f} | {r.sumR1:+.1f} | {r['yrs+']} |")
    return L, t


def sweep_replay():
    """round-4 sweep families: replay the walk-forward picks (selection A) with the Dukascopy spread model, add features."""
    import new_strategy_round4 as R4
    picks = json.loads((ROOT / "reports" / "new_strategy" / "round4_research.json").read_text())["inst"]
    rows = []
    for inst in INSTS:
        D = R4.prep(inst); yrs = D["idx"].year.to_numpy(); sigs = {}
        ny = D["idx"].tz_convert("America/New_York"); dow = ny.day_of_week.to_numpy()
        dser = pd.DataFrame({"d": D["day"], "h": D["h"], "l": D["l"], "c": D["c"]}).groupby("d").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
        tr = np.maximum(dser.h, dser.c.shift(1)) - np.minimum(dser.l, dser.c.shift(1))
        atrp = tr.rolling(14).mean().rolling(252, min_periods=60).rank(pct=True).shift(1)
        er = (dser.c.diff(20) / dser.c.diff().abs().rolling(20).sum()).shift(1)
        atrp_i = pd.Series(D["day"]).map(atrp).to_numpy(); er_i = pd.Series(D["day"]).map(er).to_numpy()
        for y, cfg, _ in picks[inst]["picks"]["A"]:
            if cfg is None: continue
            fam, tg, filt, hrs = cfg.split("|")
            if fam not in sigs: sigs[fam] = R4.signals(D, fam)
            last, cnt = -1, {}
            for i, side, stop in sigs[fam]:
                if yrs[i] != y or i <= last or not R4.keep(D, i, side, filt, hrs): continue
                dk = D["day"][i]
                if cnt.get(dk, 0) >= 6: continue
                a = R4.sim(D, i, side, stop, tg, 1.0)
                if a is None: continue
                b = R4.sim(D, i, side, stop, tg, 1.5); z = R4.sim(D, i, side, stop, tg, 0.0)
                last = a[1]; cnt[dk] = cnt.get(dk, 0) + 1
                e = i + 1; c0 = D["c"][i]; st_ = stop
                if abs(c0 - st_) < 0.5 * D["atr"][i]: st_ = c0 - side * 0.5 * D["atr"][i]
                ep = D["o"][e] + D["sp"][e] + D["slip"](D["o"][e]) if side > 0 else D["o"][e] - D["slip"](D["o"][e])
                risk = (ep - st_) * side
                seg = (D["h"][e:a[1] + 1].max() - ep) if side > 0 else (ep - (D["l"][e:a[1] + 1] + D["sp"][e:a[1] + 1]).min())
                mfe = seg / risk; cost = (D["sp"][e] + 2 * D["slip"](D["o"][e]) + 2 * D["comm"] * D["o"][e]) / risk
                r1 = a[0]; cls = 0 if r1 > 0 else (1 if r1 > -0.8 else (2 if mfe < 0.5 else 3 if mfe < 1 else 4))
                m = D["nym"][i]; sess = 2 if (m >= 19 * 60 or m < 120) else 0 if m < 8 * 60 else 1
                rows.append(dict(inst=inst, fam=fam, year=y, dts=int(dk), r0=z[0] if z else np.nan, r1=r1, r15=b[0] if b else r1 - 0.5, cost=cost, mfe=mfe,
                                 cls=cls, hourN=m // 60, dow=dow[i], sess3=sess, atrp=atrp_i[i], er=er_i[i] * side))
    return pd.DataFrame(rows)


def cmd_diag():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    O = pd.read_pickle(ROOT / "data" / "improve_oos_baseline.pkl")
    base = json.loads((RUNS / "baseline.json").read_text())[0]["metrics"]
    O = O.copy(); O["exit"] = O.cls.astype(int).map(CLS)
    for k in ("sess", "atrq", "erb", "costb", "liqb", "zk"): O[k + "_b"] = BUCKETS[k](O)
    O["hourN_b"] = O.hourN.astype(int); O["dow_b"] = O.dow.astype(int).map(dict(enumerate(["Mon", "Tue", "Wed", "Thu", "Fri"])))
    O["ov_b"] = O.ov.map({0: "no OB+FVG overlap", 1: "OB+FVG overlap"}); O["agree_b"] = O.agree.map({0: "D1 not agreeing", 1: "D1 agrees with H4"})
    O["inst_sess"] = BUCKETS["inst_sess"](O); O["inst_variant"] = BUCKETS["inst_variant"](O)
    L = ["# Improvement loop: diagnosis of the losers (discovery data 2012-2021 only)\n",
         f"Pool: walk-forward OOS trades 2016-2021 of the ICT trend-continuation family (variants A/B/C, 48 configs per market, best train config picked each year), "
         f"5 markets, {len(O)} trades. Pooled: avg R {base['exp0']:+.3f} at 0x, {base['exp1']:+.3f} at 1x, {base['exp15']:+.3f} at 1.5x; PF {base['pf1']:.2f}; "
         f"win rate {base['wr']*100:.0f}%; {base['per_week_per_mkt']:.2f} trades/week per market; max DD {base['maxdd']:.1f}R; years positive {base['years_pos']}/6.\n",
         "**WIN** marks a subset with n >= 100, avg R > 0 at 1x and positive in at least 4 of 6 years. These are descriptive (found on the pool itself); "
         "the iterations only use filters re-learned on each walk-forward train window.\n"]
    tabs = {}
    for key, lab in (("exit", "how the trade died"), ("costb_b", "cost at entry as % of risk"), ("inst", "market"), ("variant", "variant"),
                     ("sess_b", "session"), ("hourN_b", "New York hour of the BOS"), ("dow_b", "day of week"), ("atrq_b", "D1 ATR percentile (1y)"),
                     ("erb_b", "trend strength (D1 20-day efficiency ratio, signed with trade)"), ("liqb_b", "distance to nearest opposing liquidity (R)"),
                     ("zk_b", "zone that triggered the entry"), ("ov_b", "OB+FVG overlap"), ("agree_b", "D1/H4 agreement"),
                     ("inst_sess", "market x session"), ("inst_variant", "market x variant")):
        Lk, t = table(O, key, lab); L += Lk; tabs[key] = t
    ex = tabs["exit"]
    L.append("\n### Where the R goes (1x)\n")
    L.append("Loss budget by exit type: " + "; ".join(f"{k}: {v.sumR1:+.0f}R" for k, v in ex.iterrows()) + f". Total {O.r1.sum():+.0f}R; costs alone {(O.r1 - O.r0).sum():+.0f}R.\n")
    try:
        W = sweep_replay(); W.to_pickle(ROOT / "data" / "improve_sweep_oos.pkl")
        W["exit"] = W.cls.astype(int).map({0: "won", 1: "timeout (not stopped)", 2: "stopped before +0.5R", 3: "stopped +0.5..1R", 4: "reversed after +1R"})
        W["sess_b"] = W.sess3.map({0: "London 02-08 NY", 1: "NY 08-17", 2: "Asia 19-02 NY"})
        W["costb_b"] = BUCKETS["costb"](W); W["atrq_b"] = BUCKETS["atrq"](W); W["erb_b"] = BUCKETS["erb"](W)
        W["hourN_b"] = W.hourN.astype(int); W["dow_b"] = W.dow.astype(int).map(dict(enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])))
        L += [f"\n## Round-4 sweep families (replayed walk-forward picks, Dukascopy spread model), {len(W)} OOS trades\n",
              f"Pooled avg R {W.r0.mean():+.3f} at 0x, {W.r1.mean():+.3f} at 1x, {W.r15.mean():+.3f} at 1.5x; win rate {(W.r1 > 0).mean()*100:.0f}%; "
              f"{len(W) / (len(pd.bdate_range('2016-01-01', '2021-12-31')) / 5) / 5:.2f} trades/week per market. Exit types are approximate (no partials in this family).\n"]
        for key, lab in (("exit", "how the trade died"), ("costb_b", "cost at entry as % of risk"), ("fam", "family"), ("inst", "market"), ("sess_b", "session"),
                         ("hourN_b", "New York hour"), ("dow_b", "day of week"), ("atrq_b", "D1 ATR percentile"), ("erb_b", "trend strength")):
            L += table(W, key, lab)[0]
    except Exception as exn:
        L.append(f"\n(sweep replay failed: {exn!r})\n"); W = None
    fig, ax = plt.subplots(2, 2, figsize=(13, 8.5))
    for a, key, lab in ((ax[0, 0], "exit", "exit type"), (ax[0, 1], "costb_b", "cost % of risk"), (ax[1, 0], "hourN_b", "NY hour of BOS"), (ax[1, 1], "atrq_b", "D1 ATR pct")):
        t = tabs[key]; x = np.arange(len(t))
        a.bar(x - 0.2, t.R0, 0.4, label="avg R 0x"); a.bar(x + 0.2, t.R1, 0.4, label="avg R 1x")
        for xi, n in zip(x, t.n): a.text(xi, 0, str(int(n)), ha="center", va="bottom", fontsize=7)
        a.set_xticks(x); a.set_xticklabels([str(k) for k in t.index], rotation=30, fontsize=7); a.axhline(0, color="k", lw=.6); a.set_title(lab, fontsize=9)
    ax[0, 0].legend(fontsize=8); fig.suptitle("ICT family, pooled WF OOS 2016-2021: avg R per trade before (0x) and after (1x) costs; labels = trade counts")
    fig.tight_layout(); fig.savefig(OUT / "diagnosis.png", dpi=110)
    L.append("\n![diagnosis](diagnosis.png)\n")
    (OUT / "diagnosis.md").write_text("\n".join(L)); print("\n".join(L))


if __name__ == "__main__":
    _ensure_out()
    if sys.argv[1] == "run": cmd_run(sys.argv[2])
    elif sys.argv[1] == "diag": cmd_diag()
    elif sys.argv[1] == "loop": cmd_loop(sys.argv[2])
