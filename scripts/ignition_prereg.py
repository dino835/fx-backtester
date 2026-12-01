#!/usr/bin/env python
"""Ignition pre-registered tests H1-H5 (boss, 19 Nov 2026). Spec + pass criteria: reports/ignition_prereg/prereg.md
(committed before any run). Discovery data only (2012-2021), hold-out locked. Each H is run ONCE.
  python scripts/ignition_prereg.py core            # H1-H4 on the core 5 (stop-first same-bar rule)
  python scripts/ignition_prereg.py h5              # H5 on 11 markets with the pre-registered pick
  python scripts/ignition_prereg.py core --resolver # re-run with the tick/M1 same-bar resolver
"""
import os, sys, json, math, argparse
from pathlib import Path
from multiprocessing import Pool
from statistics import NormalDist
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import entry_loop as E                      # sets FXBT_SPREAD_DIR = pinned models, locks the hold-out
import numpy as np, pandas as pd, yaml
from ict_trend import M, day_keys
from fxbt import runner
from fxbt.artifacts import ensure_dirs
import tick_resolver as TR

OUT = ROOT / "reports" / "ignition_prereg"
RUNS = OUT / "runs"


def _ensure_out():
    ensure_dirs(OUT, RUNS)
CORE = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "SPX500"]
ELEVEN = CORE + ["EURJPY", "GBPJPY", "AUDUSD", "USDCAD", "GER40", "NAS100"]
IDX_US = ("SPX500", "NAS100")
WEEKS = len(pd.bdate_range("2016-01-01", "2021-12-31")) / 5
TEST_YEARS = list(range(2016, 2022)); TARGETS = (2.0, 3.0)
P = {**E.BASE_P, "maxcost": 0.05, "tR": None}
COSTS = yaml.safe_load(open(ROOT / "config" / "costs.yaml"))
NEWS = COSTS["news"]; NMULT = NEWS["spread_mult_primary"]; NREP = NEWS["spread_mult_report"]
CCY = {"XAUUSD": ["USD"], "SPX500": ["USD"], "NAS100": ["USD"], "GER40": ["EUR"]}
COLS = ["year", "dts", "r0", "r1", "r15", "cost", "side", "tR", "news", "r1_n2", "r15_n2", "r1_n3", "r15_n3",
        "atrpct", "sq", "bias", "dq_fast", "dq_cons", "dq_ticks", "i", "xi", "amb"]


def apply_costs(D):
    prof = COSTS["profiles"].get(COSTS.get("ignition_profile", COSTS["active_profile"])) or {}
    o = (prof.get("instruments", prof) or {}).get(D["inst"]) or {}
    ic = dict(D["ic"])
    for k in ("commission_per_million", "slippage"):
        if o.get(k) is not None: ic[k] = o[k]
    if o.get("spread") is not None: D["sp"] = np.full_like(D["sp"], float(o["spread"]))
    if o.get("spread_mult") is not None: D["sp"] = D["sp"] * float(o["spread_mult"])
    D["ic"] = ic
    return D


def news_times(inst):
    cal = pd.read_csv(ROOT / "data" / "calendar" / "economic_calendar.csv")
    cal = cal[cal.impact.isin(NEWS["impact"]) & (cal.all_day.astype(str) != "True")]
    ccys = CCY.get(inst, [inst[:3], inst[3:6]])
    t = pd.to_datetime(cal[cal.currency.isin(ccys)].time_utc, utc=True)
    t = t[(t >= "2011-12-01") & (t < "2022-01-01")]
    return np.sort(pd.DatetimeIndex(t).as_unit("ns").asi8)


def prep(inst):
    D = E.prep(inst)
    b = E.get_bars(inst); td, _ = day_keys(b.index, None); k = td.day_of_week.to_numpy() < 5
    ts = b.index[k].asi8.copy()
    if ts.max() < 1e17: ts = ts * 1000
    assert len(ts) == len(D["o"])
    D["ts"] = ts
    D = apply_costs(D)
    # M15 bars
    key = D["dix"].astype(np.int64) * 1000 + (D["lmN"] + 1440) // 15
    st = np.r_[True, key[1:] != key[:-1]]; first = np.flatnonzero(st); last = np.r_[first[1:] - 1, len(key) - 1]
    full = (last - first) == 2
    o = D["o"][first]; c = D["c"][last]; h = np.maximum.reduceat(D["h"], first); l = np.minimum.reduceat(D["l"], first)
    pc = np.r_[c[0], c[:-1]]; tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    atr = pd.Series(tr).ewm(span=14, adjust=False).mean().shift(1).bfill().to_numpy()
    D["m15"] = dict(first=first, last=last, full=full, o=o, h=h, l=l, c=c, atr=atr)
    # H1 bars (NY clock hours), ATR14 incl. the bar -> usable once the bar is complete
    hk = D["dix"].astype(np.int64) * 100 + (D["lmN"] + 1440) // 60
    hs = np.r_[True, hk[1:] != hk[:-1]]; hf = np.flatnonzero(hs); hl = np.r_[hf[1:] - 1, len(hk) - 1]
    Ho = D["o"][hf]; Hc = D["c"][hl]; Hh = np.maximum.reduceat(D["h"], hf); Hl = np.minimum.reduceat(D["l"], hf)
    Hpc = np.r_[Hc[0], Hc[:-1]]; Htr = np.maximum(Hh - Hl, np.maximum(abs(Hh - Hpc), abs(Hl - Hpc)))
    Hatr = pd.Series(Htr).ewm(span=14, adjust=False).mean()
    Hpct = Hatr.rolling(1000, min_periods=200).rank(pct=True).to_numpy()
    sma = pd.Series(Hc).rolling(20).mean(); sd = pd.Series(Hc).rolling(20).std(ddof=0)
    sq = ((sma + 2 * sd) < (sma + 1.5 * Hatr)) & ((sma - 2 * sd) > (sma - 1.5 * Hatr))
    sq3 = sq.astype(float).rolling(3, min_periods=1).max().to_numpy() > 0
    D["h1"] = dict(last=hl, atr=Hatr.to_numpy(), pct=Hpct, sq3=sq3)
    D["mo"] = E.fa(D, "N", 0)
    # news tag per M15 bar
    nt = news_times(inst); s0 = D["ts"][first] - 15 * 60 * 10**9; s1 = D["ts"][last] + 5 * 60 * 10**9
    D["m15"]["news"] = np.searchsorted(nt, s1, "left") > np.searchsorted(nt, s0, "left")
    D["m1"] = None if os.environ.get("IGN_NO_M1") else TR.load_m1(inst, D)
    return D


def signals(D, variant):
    X = D["m15"]; o, h, l, c, atr, first, last = X["o"], X["h"], X["l"], X["c"], X["atr"], X["first"], X["last"]
    rng = h - l; pos = np.where(rng > 0, (c - l) / np.where(rng > 0, rng, 1), 0.5)
    cmin = (D["lmN"][last] % 1440) + 5
    wm = (cmin >= M(9, 45)) & (cmin <= M(15)) if D["inst"] in IDX_US else (cmin >= M(2)) & (cmin <= M(14))
    up = wm & X["full"] & (rng >= 2.0 * atr) & (pos >= 0.75) & (c > o)
    dn = wm & X["full"] & (rng >= 2.0 * atr) & (pos <= 0.25) & (c < o)
    ex = E.day_exit(D); H = D["h1"]; out = []
    for q in np.flatnonzero(up | dn):
        side = 1 if up[q] else -1; i = last[q]
        if ex[i] <= i + 1: continue
        hq = np.searchsorted(H["last"], i, "right") - 1
        if hq < 0 or not np.isfinite(H["atr"][hq]): continue
        a1 = H["atr"][hq]; pct = H["pct"][hq]
        lim = h[q] - 0.382 * rng[q] if side > 0 else l[q] + 0.382 * rng[q]
        bstop = l[q] - 0.1 * atr[q] if side > 0 else h[q] + 0.1 * atr[q]
        dist = max((lim - bstop) * side, 0.8 * a1)
        d = D["dix"][i]; mi = D["mo"][d]
        bias = bool(mi >= 0 and mi <= i and (c[q] - D["o"][mi]) * side > 0)
        news = bool(X["news"][q])
        if variant == "H3" and not (np.isfinite(pct) and pct > 0.5): continue
        if variant == "H4" and not bias: continue
        if variant == "NEWS" and not news: continue
        out.append(dict(i=i, q=q, side=side, etype="lim", lim=lim, exp=i + 19, stop=lim - side * dist, tgt=("R", 2.0), ex=ex[i],
                        sess="NY" if D["inst"] in IDX_US else "London", news=news, pct=pct, sq=bool(H["sq3"][hq]), bias=bias))
    return out


def dq(D, s):
    """Displacement quality (descriptive): M1 proxy + tick count where cached."""
    X = D["m15"]; q = s["q"]; m1 = D["m1"]
    a, b = np.searchsorted(m1["ts"], D["ts"][X["first"][q]]), np.searchsorted(m1["ts"], D["ts"][X["last"][q]] + 5 * 60 * 10**9)
    if b - a < 5: return np.nan, np.nan, np.nan
    o1, c1 = m1["o"][a:b], m1["c"][a:b]; rng = X["h"][q] - X["l"][q]
    mv = np.abs(c1[4:] - o1[:-4]) if len(c1) > 4 else np.abs(c1 - o1)
    fast = float(mv.max() / rng) if rng > 0 else np.nan
    cons = float(((c1 - o1) * s["side"] > 0).mean())
    nt = TR.tick_count(D["inst"], int(D["ts"][X["first"][q]]), int(D["ts"][X["last"][q]] + 5 * 60 * 10**9))
    return fast, cons, (np.nan if nt is None else float(nt))


def run_sim(D, s, Pp, cm, resolver):
    if resolver: return TR.sim_resolved(D, s, Pp, cm)
    r = E.sim(D, s, Pp, cm)
    return None if r is None else (*r, 0)


def job(args):
    inst, variants, resolver = args
    D = prep(inst)
    Dn = {m: dict(D, sp=D["sp"] * m) for m in [NMULT] + NREP}
    Pnc = {**P, "maxcost": 1e9}
    res = {}
    for v in variants:
        S = signals(D, v); cf = {}
        for tR in TARGETS:
            rows, last = [], -1
            for s in S:
                if s["i"] <= last: continue
                s = {**s, "tgt": ("R", tR)}
                DD = Dn[NMULT] if s["news"] else D
                r1 = run_sim(DD, s, P, 1.0, resolver)
                if r1 is None: continue
                r0, r15 = run_sim(DD, s, P, 0.0, resolver), run_sim(DD, s, P, 1.5, resolver)
                if r0 is None or r15 is None: continue
                alt = []
                for m in NREP:
                    if s["news"]:
                        a1, a15 = run_sim(Dn[m], s, Pnc, 1.0, resolver), run_sim(Dn[m], s, Pnc, 1.5, resolver)
                        alt += [a1[0] if a1 else np.nan, a15[0] if a15 else np.nan]
                    else: alt += [r1[0], r15[0]]
                last = r1[4]; d = D["dix"][s["i"]]
                rows.append((D["year"][d], D["dts"][d], r0[0], r1[0], r15[0], r1[1], s["side"], tR, s["news"], *alt,
                             s["pct"], s["sq"], s["bias"], *dq(D, s), s["i"], r1[4], r1[6]))
            cf[tR] = np.array(rows, float).reshape(-1, len(COLS))
        res[v] = cf
    res["_amb"] = list(TR.AMB)
    return inst, res


def wf(R, v):
    """Walk-forward 4y/1y: per market and test year pick the target with best train mean R - 1 SE (>= 30 train trades)."""
    oos, picks, srs = [], {}, []
    for inst, byv in R.items():
        fr = {tR: pd.DataFrame(a, columns=COLS).assign(inst=inst) for tR, a in byv[v].items()}
        for y in TEST_YEARS:
            best, bs = None, -1e9
            for tR, df in fr.items():
                t = df[(df.year >= y - 4) & (df.year < y)].r1
                if len(t) < 30: continue
                sc = t.mean() - t.std(ddof=1) / math.sqrt(len(t))
                if sc > bs: best, bs = tR, sc
            picks[f"{inst}|{y}"] = best
            if best is not None: oos.append(fr[best][fr[best].year == y])
        for tR, df in fr.items():
            t = df[df.year >= 2016].r1
            if len(t) > 2 and t.std(ddof=1) > 0: srs.append(float(t.mean() / t.std(ddof=1)))
    O = pd.concat(oos, ignore_index=True) if oos else pd.DataFrame(columns=COLS + ["inst"])
    return O, picks, srs


def metrics(O, nmk, col="r1", col15="r15"):
    if len(O) == 0: return {"n": 0}
    O = O.sort_values("dts"); r1 = O[col].to_numpy(); r15 = O[col15].to_numpy()
    cum = np.cumsum(r1); dd = float(np.min(cum - np.maximum.accumulate(np.r_[0, cum])[1:]))
    yr = O.groupby("year")[col].agg(["mean", "sum", "size"])
    t = r1.mean() / (r1.std(ddof=1) / math.sqrt(len(r1))) if len(r1) > 2 else 0
    w = float((r1 > 0).sum())
    return {"n": int(len(O)), "trades_wk": len(O) / WEEKS, "winners_wk": w / WEEKS, "winners_wk_pair": w / WEEKS / nmk,
            "wr": float((r1 > 0).mean()), "exp0": float(O.r0.mean()), "exp1": float(r1.mean()), "exp15": float(np.nanmean(r15)),
            "pf1": float(r1[r1 > 0].sum() / -r1[r1 < 0].sum()) if (r1 < 0).any() else None, "maxdd": dd,
            "years_pos": int((yr["sum"] > 0).sum()), "yearly_exp1": {int(k): float(v) for k, v in yr["mean"].items()},
            "yearly_tot1": {int(k): float(v) for k, v in yr["sum"].items()}, "yearly_n": {int(k): int(v) for k, v in yr["size"].items()},
            "cost_pct": float(O.cost.mean() * 100), "p_one_sided": float(1 - NormalDist().cdf(t)), "t": float(t),
            "news_share": float(O.news.mean()),
            "per_mkt": {i: {"n": int((O.inst == i).sum()), "exp1": float(O[O.inst == i][col].mean()), "exp15": float(O[O.inst == i][col15].mean())}
                        for i in sorted(O.inst.unique())},
            "dist_target": f"{w / WEEKS / nmk:.2f} winners/pair/wk vs 1-2 target ({max(0, 1 - w / WEEKS / nmk):.2f} short of the low end)"}


def registry_prior():
    reg = json.load(open(ROOT / "reports" / "portfolio_loop" / "trials.json"))
    ps = [r["p"] for r in reg if r.get("p") is not None]; srs = [x for r in reg for x in r["srs"]]
    conf = Path("/workspace/archive_discarded/confluence_loop_reports/trials.json")
    if conf.exists():
        c = json.load(open(conf))
        extra = [r for r in c if r.get("src") == "confluence_loop"] or c[len(reg):]
        ps += [r["p"] for r in extra if r.get("p") is not None]; srs += [x for r in extra for x in r["srs"]]
    return len(reg) + 1, ps, srs          # +1 = discarded confluence it0, counted conservatively


def bh_q(ps):
    ps = np.asarray(ps, float); n = len(ps); o = np.argsort(ps); q = np.empty(n)
    q[o] = np.minimum.accumulate((ps[o] * n / np.arange(1, n + 1))[::-1])[::-1]
    return np.minimum(q, 1)


def run(insts, variants, resolver, workers=5):
    with Pool(min(workers, len(insts))) as pool:
        R = dict(pool.map(job, [(i, variants, resolver) for i in insts]))
    return R


def welch_p(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or len(b) < 3: return None
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return float(1 - NormalDist().cdf((a.mean() - b.mean()) / se)) if se > 0 else None


def terciles(O, col):
    x = O.dropna(subset=[col])
    if len(x) < 30: return {"n": int(len(x))}
    b = pd.qcut(x[col].rank(method="first"), 3, labels=["low", "mid", "high"])
    g = x.groupby(b, observed=True).r1.agg(["size", "mean"])
    return {"n": int(len(x)), **{k: {"n": int(r["size"]), "exp1": round(float(r["mean"]), 3)} for k, r in g.iterrows()}}


def adjust(ms, n_total, prior_ps, prior_srs, srs_here, Os):
    hps = [m.get("p_one_sided") if m.get("p_one_sided") is not None else 1.0 for m in ms.values()]
    hps_full = hps + [1.0] * max(0, 6 - len(hps))              # tests not yet run count as p = 1 (conservative for BH)
    q = bh_q(list(prior_ps) + hps_full)[len(prior_ps):]
    for (k, m), qq in zip(ms.items(), q):
        p = m.get("p_one_sided")
        m["p_bonf"] = None if p is None else min(1.0, p * n_total); m["q_bh"] = float(qq)
        if k in Os and len(Os[k]) > 10:
            m["dsr"] = E.deflated_sr(Os[k].r1.to_numpy(), list(prior_srs) + srs_here)[0]
    return ms


def cmd_core(resolver):
    tag = "core_resolver" if resolver else "core"
    R = run(CORE, ["H1", "H3", "H4", "NEWS"], resolver)
    Os, ms, picks, srs = {}, {}, {}, []
    for v in ["H1", "H3", "H4", "NEWS"]:
        O, pk, s = wf(R, v); Os[v], picks[v] = O, pk; srs += s
        ms[v] = metrics(O, len(CORE))
    O1 = Os["H1"]; nw, nn = O1[O1.news == 1], O1[O1.news == 0]
    h2 = {"news": metrics(nw, len(CORE)) if len(nw) else {"n": 0}, "non_news": metrics(nn, len(CORE)) if len(nn) else {"n": 0}}
    h2["diff1"] = float(nw.r1.mean() - nn.r1.mean()) if len(nw) and len(nn) else None
    h2["diff1_n2"] = float(nw.r1_n2.mean() - nn.r1.mean()) if len(nw) and len(nn) else None
    h2["diff1_n3"] = float(nw.r1_n3.mean() - nn.r1.mean()) if len(nw) and len(nn) else None
    h2["p_one_sided"] = welch_p(nw.r1, nn.r1)
    sqd = {"squeeze": metrics(O1[O1.sq == 1], len(CORE)), "no_squeeze": metrics(O1[O1.sq == 0], len(CORE))}
    sqd["p_one_sided"] = welch_p(O1[O1.sq == 1].r1, O1[O1.sq == 0].r1)
    y1, y3 = ms["H1"].get("yearly_exp1", {}), ms["H3"].get("yearly_exp1", {})
    h3_gain = {y: (y3.get(y, -9) > y1.get(y, -9)) for y in TEST_YEARS}
    V = {"H1": {"pass": bool(ms["H1"].get("exp15", -1) > 0), "criterion": "OOS avgR at 1.5x > 0"},
         "H2": {"pass": bool(h2["diff1"] is not None and h2["diff1"] >= 0.05), "criterion": "news avgR1 - non-news avgR1 >= +0.05R"},
         "H3": {"pass": bool(sum(h3_gain.values()) >= 4), "criterion": "H3 yearly avgR1 > H1 in >= 4/6 years", "years_gain": sum(h3_gain.values()),
                "by_year": {str(k): v for k, v in h3_gain.items()}},
         "H4": {"pass": bool(ms["H4"].get("exp15", -9) > ms["H1"].get("exp15", -9)), "criterion": "H4 avgR1.5 > H1 avgR1.5"}}
    cands = {"H1": ms["H1"]["exp15"]}
    if V["H3"]["pass"]: cands["H3"] = ms["H3"]["exp15"]
    if V["H4"]["pass"]: cands["H4"] = ms["H4"]["exp15"]
    if V["H2"]["pass"]: cands["NEWS"] = ms["NEWS"]["exp15"]
    pick = max(cands, key=cands.get)
    n_total, pps, psrs = registry_prior(); n_total += 6
    adj = adjust({"H1": ms["H1"], "H2": {"p_one_sided": h2["p_one_sided"]}, "H3": ms["H3"], "SQ": {"p_one_sided": sqd["p_one_sided"]}, "H4": ms["H4"]},
                 n_total, pps, psrs, srs, Os)
    dqs = {c: terciles(O1, c) for c in ("dq_fast", "dq_cons", "dq_ticks")}
    amb = {i: R[i].get("_amb", []) for i in CORE}
    out = dict(tag=tag, resolver=resolver, metrics=ms, h2=h2, squeeze=sqd, verdicts=V, h5_candidates=cands, h5_pick=pick, adj=adj, n_total=n_total,
               picks=picks, dq=dqs, tick_stats=TR.STATS, amb_counts={i: len(a) for i, a in amb.items()})
    json.dump(out, open(RUNS / f"{tag}.json", "w"), indent=1, default=float)
    json.dump([x for a in amb.values() for x in a], open(RUNS / f"{tag}_amb.json", "w"))
    for v, O in Os.items(): O.to_csv(RUNS / f"{tag}_{v}_oos.csv.gz", index=False)
    print(json.dumps({k: {"pass": v["pass"]} for k, v in V.items()}), "pick", pick)
    for v in ["H1", "H3", "H4", "NEWS"]:
        m = ms[v]; print(v, {k: m.get(k) for k in ("n", "trades_wk", "winners_wk_pair", "exp1", "exp15", "pf1", "maxdd", "years_pos", "p_one_sided")})
    print("H2", {k: h2[k] for k in ("diff1", "diff1_n2", "diff1_n3", "p_one_sided")})


def cmd_h5(resolver):
    tag = "h5_resolver" if resolver else "h5"
    core = json.load(open(RUNS / ("core_resolver.json" if resolver else "core.json")))
    pick = core["h5_pick"]
    R = run(ELEVEN, [pick], resolver, workers=int(os.environ.get("IGN_WORKERS", 6)))
    O, pk, srs = wf(R, pick); m = metrics(O, len(ELEVEN))
    V = {"pass": bool((m.get("pf1") or 0) >= 1.1 and m.get("years_pos", 0) >= 4), "criterion": "PF1 >= 1.1 and >= 4/6 years positive"}
    n_total, pps, psrs = registry_prior(); n_total += 6
    core_ps = [core["adj"][k].get("p_one_sided") or 1.0 for k in ("H1", "H2", "H3", "SQ", "H4")]
    m = adjust({"H5": m}, n_total, pps + core_ps, psrs, srs, {"H5": O})["H5"]
    out = dict(tag=tag, pick=pick, metrics=m, verdict=V, picks=pk, n_total=n_total, tick_stats=TR.STATS)
    json.dump(out, open(RUNS / f"{tag}.json", "w"), indent=1, default=float); O.to_csv(RUNS / f"{tag}_oos.csv.gz", index=False)
    json.dump([x for i in ELEVEN for x in R[i].get("_amb", [])], open(RUNS / f"{tag}_amb.json", "w"))
    print(tag, pick, V, {k: m.get(k) for k in ("n", "trades_wk", "winners_wk_pair", "exp1", "exp15", "pf1", "maxdd", "years_pos", "p_one_sided", "p_bonf")})


if __name__ == "__main__":
    _ensure_out()
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["core", "h5"]); ap.add_argument("--resolver", action="store_true")
    a = ap.parse_args()
    {"core": cmd_core, "h5": cmd_h5}[a.cmd](a.resolver)
