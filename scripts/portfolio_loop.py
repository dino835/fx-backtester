#!/usr/bin/env python
"""Portfolio loop (boss, 19 Nov 2026): target >= 10 winning trades/week across XAUUSD, EURUSD, GBPUSD, USDJPY, SPX500
with positive pooled avg R after realistic costs. Starts from config/frozen/entry_loop_best.yaml (MOM pullback).
DISCOVERY ONLY 2012-2021 (entry_loop.get_bars clips + hold-out guard). 2022+ never touched.
A portfolio = several 'sleeves' (signal family + params). Each sleeve is walk-forward selected on its own (4y train / 1y test,
2016-2021 OOS, per market per year, mean R - 1 SE, >= 30 trades), exactly as in entry_loop. Sleeve OOS trades are pooled.
A sleeve may join only if its own OOS avg R at 1x >= 0 (boss's rule). Sleeves trade independently (1R each, overlaps allowed).
Multiple testing: the registry continues from the entry loop (every sleeve config Sharpe + every portfolio candidate p counted).
Keep rule (pre-registered, see reports/portfolio_loop/README.md):
  pooled exp1 > 0  AND  exp1 >= ref exp1 - 0.01  AND  trades/week >= ref (or exp1 > ref)  AND
  yearly total R at 1x >= ref's in >= 4 of 6 years.  Among kept candidates the one with most winners/week wins."""
import sys, json, math, itertools, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fxbt.artifacts import ensure_dirs
import entry_loop as E
import numpy as np, pandas as pd
from multiprocessing import Pool
from ict_trend import M

ROOT = E.ROOT
OUT = ROOT / "reports" / "portfolio_loop"
RUNS = OUT / "runs"
REG = OUT / "trials.json"
CACHE = ROOT / "data" / "portfolio_cache"


def _ensure_out():
    ensure_dirs(OUT, RUNS, CACHE)
WEEKS = len(pd.bdate_range("2016-01-01", "2021-12-31")) / 5
FROZEN_P = {**E.BASE_P, "maxcost": 0.1, "limonly": True, "pull": 0.382}
TOL = 0.01
BASE_INSTS = list(E.INSTS)
E.INSTS[:] = BASE_INSTS + ["AUDUSD", "USDCAD", "EURJPY", "GER40", "NAS100"]   # per-market reporting only; jobs use sleeve insts


# ---------------- new sleeves: limit / pullback versions of the other families, extra sessions, M15 momentum ----------------
def to_lim(D, s, mode):
    i, side = s["i"], s["side"]; h, l, c, atr = D["h"][i], D["l"][i], D["c"][i], D["atr"][i]
    if mode == "r38": lim = h - 0.382 * (h - l) if side > 0 else l + 0.382 * (h - l)       # 38% retrace of the signal bar
    elif mode == "retest": lim = s["lvl"]                                                       # retest of the broken range edge
    elif mode in ("c25", "c50"):                                       # fade: limit 0.25/0.5 ATR better than the close, stop shifted with it
        lim = c - side * (0.25 if mode == "c25" else 0.5) * atr               # (same stop distance as the market version)
        s = {**s, "stop": s["stop"] - (c - lim)}
    if (lim - s["stop"]) * side <= 0: return None
    return {**s, "etype": "lim", "lim": lim, "exp": i + 7}


def sig_orb_raw(D, cfg):
    orlen, comp, sm = cfg; h, l, c = D["h"], D["l"], D["c"]; out = []
    for sn, s in E.sessions(D["inst"]).items():
        A, Z, W, X = E.fa(D, s["clk"], s["start"]), E.fa(D, s["clk"], s["start"] + orlen), E.fa(D, s["clk"], s["wend"]), E.fa(D, s["clk"], s["ex"])
        widths = np.full(D["nd"], np.nan)
        for d in range(D["nd"]):
            if A[d] >= 0 and Z[d] > A[d]: widths[d] = h[A[d]:Z[d]].max() - l[A[d]:Z[d]].min()
        med = pd.Series(widths).rolling(60, min_periods=20).median().shift(1).to_numpy()
        for d in range(D["nd"]):
            a, z, w, x = A[d], Z[d], W[d], X[d]
            if a < 0 or z <= a or w <= z or x <= w: continue
            if comp and not (widths[d] < med[d]): continue
            hi, lo = h[a:z].max(), l[a:z].min()
            for j in range(z, w):
                side = 1 if c[j] > hi else -1 if c[j] < lo else 0
                if side:
                    stop = (lo if side > 0 else hi) if sm == "opp" else (hi + lo) / 2
                    out.append(dict(i=j, side=side, etype="mkt", stop=stop, tgt=("R", 2.0), ex=x, sess=sn, lvl=hi if side > 0 else lo)); break
    return out


def sig_asia_raw(D, cfg):
    if D["inst"] == "SPX500": return []
    sm, narrow, tR = cfg; h, l, c = D["h"], D["l"], D["c"]; out = []
    A, Z, W, X = E.fa(D, "N", M(19) - 1440), E.fa(D, "N", M(2)), E.fa(D, "N", M(5)), E.fa(D, "N", M(12))
    for d in range(D["nd"]):
        a, z, w, x = A[d], Z[d], W[d], X[d]
        if a < 0 or z <= a + 12 or w <= z or x <= w: continue
        hi, lo = h[a:z].max(), l[a:z].min()
        if narrow and not (hi - lo < 0.6 * D["datr"][d]): continue
        for j in range(z, w):
            side = 1 if c[j] > hi else -1 if c[j] < lo else 0
            if side:
                stop = (lo if side > 0 else hi) if sm == "opp" else (hi + lo) / 2
                out.append(dict(i=j, side=side, etype="mkt", stop=stop, tgt=("R", tR), ex=x, sess="London", lvl=hi if side > 0 else lo)); break
    return out


def wrap_lim(raw, nbase):
    def f(D, cfg):
        base, mode = cfg[:nbase], cfg[nbase]
        return [x for x in (to_lim(D, s, mode) for s in raw(D, base)) if x is not None]
    return f


def mom_lim(D, k, tR, mask, sess=None, bars=None, expn=None):
    """MOM pullback on M5 (bars=None) or on aggregated bars: trigger range >= k*ATR14, close in outer 25%, limit at 38% retrace."""
    o, h, l, c, atr, idx = (D["o"], D["h"], D["l"], D["c"], D["atr"], None) if bars is None else bars
    rng = h - l; pos = np.where(rng > 0, (c - l) / np.where(rng > 0, rng, 1), 0.5)
    ex = E.day_exit(D); out = []
    up = mask & (rng >= k * atr) & (pos >= 0.75) & (c > o); dn = mask & (rng >= k * atr) & (pos <= 0.25) & (c < o)
    expn = expn or (7 if bars is None else 19)
    for q in np.flatnonzero(up | dn):
        side = 1 if up[q] else -1; i = q if idx is None else idx[q]
        if ex[i] <= i + 1: continue
        stop = l[q] - 0.1 * atr[q] if side > 0 else h[q] + 0.1 * atr[q]
        lim = h[q] - 0.382 * rng[q] if side > 0 else l[q] + 0.382 * rng[q]
        out.append(dict(i=i, side=side, etype="lim", lim=lim, exp=i + expn, stop=stop, tgt=("R", tR), ex=ex[i], sess=sess or E.sess_of(D, i)))
    return out


def sig_mom_asia(D, cfg):        # Asian session 19:00-02:00 NY, USDJPY and XAUUSD only
    if D["inst"] not in ("USDJPY", "XAUUSD"): return []
    k, tR = cfg; lm = D["lmN"]
    return mom_lim(D, k, tR, (lm >= M(19) - 1440) & (lm < M(2)), sess="Asia")


def sig_mom_pm(D, cfg):          # NY afternoon 12:00-15:30 NY, FX + gold (SPX already trades to 15:30 in the base sleeve)
    if D["inst"] == "SPX500": return []
    k, tR = cfg; lm = D["lmN"] % 1440
    return mom_lim(D, k, tR, (lm >= M(12)) & (lm < M(15, 30)))


def sig_momtf(D, cfg, mins):    # momentum pullback on aggregated M15/M30 bars, same hours as the base sleeve; limit waits 6 bars of that TF
    k, tR = cfg; nb = mins // 5
    key = D["dix"].astype(np.int64) * 1000 + (D["lmN"] + 1440) // mins
    st = np.r_[True, key[1:] != key[:-1]]
    first = np.flatnonzero(st); last = np.r_[first[1:] - 1, len(key) - 1]
    full = (last - first) == nb - 1
    o = D["o"][first]; c = D["c"][last]
    h = np.maximum.reduceat(D["h"], first); l = np.minimum.reduceat(D["l"], first)
    pc = np.r_[c[0], c[:-1]]; tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    atr = pd.Series(tr).ewm(span=14, adjust=False).mean().shift(1).bfill().to_numpy()
    lmN = D["lmN"][last] % 1440
    if D["inst"] in IDX_US: wm = (lmN >= M(9, 45)) & (lmN < M(15, 30))
    else: wm = (lmN >= M(2)) & (lmN < M(12))
    return mom_lim(D, k, tR, wm & full, bars=(o, h, l, c, atr, last), expn=6 * nb + 1)


IDX_US = ("SPX500", "NAS100")
sig_mom15 = lambda D, cfg: sig_momtf(D, cfg, 15)
sig_mom30 = lambda D, cfg: sig_momtf(D, cfg, 30)


E.SIGF.update({"orb_l": wrap_lim(sig_orb_raw, 3), "asia_l": wrap_lim(sig_asia_raw, 3),
               "vwap_l": wrap_lim(lambda D, cfg: E.sig_vwap(D, cfg), 3),
               "mom_asia": sig_mom_asia, "mom_pm": sig_mom_pm, "mom15": sig_mom15, "mom30": sig_mom30})
E.GRIDS.update({"orb_l": [g + (m,) for g in E.GRIDS["orb"] for m in ("r38", "retest")],
                "asia_l": [g + (m,) for g in E.GRIDS["asia"] for m in ("r38", "retest")],
                "vwap_l": [g + (m,) for g in E.GRIDS["vwap"] for m in ("c25", "c50")],
                "mom_asia": list(itertools.product([2.0, 3.0], [2.0, 3.0])), "mom_pm": list(itertools.product([2.0, 3.0], [2.0, 3.0])),
                "mom15": list(itertools.product([2.0, 3.0], [2.0, 3.0])), "mom30": list(itertools.product([2.0, 3.0], [2.0, 3.0]))})


# ---------------- sleeve evaluation (cached) ----------------
def skey(sl):
    k = [sl["fam"], sl["P"], E.GRIDS[sl["fam"]]] + ([sl["gate"]] if sl.get("gate") else []) + ([sl["insts"]] if sl.get("insts") else [])
    return hashlib.md5(json.dumps(k, sort_keys=True, default=str).encode()).hexdigest()[:12]


def evaluate_gated(R, fam):
    """walk-forward cell gate: market m trades this sleeve in test year y only if the config picked on y-4..y-1
    (same pick rule as entry_loop: max mean R - 1 SE, >= 30 trades) had a positive train avg R at 1x. Decided before year y."""
    frames = {inst: {cfg: pd.DataFrame(a, columns=E.COLS).assign(inst=inst, cfg="|".join(map(str, cfg))) for cfg, a in cf.items()} for inst, cf in R.items()}
    oos, picks, srs = [], [], []
    for inst, cands in frames.items():
        for y in E.TEST_YEARS:
            best, bs, bm = None, -np.inf, None
            for cfg, df in cands.items():
                t = df[(df.year >= y - 4) & (df.year < y)]
                if len(t) < 30: continue
                sc = t.r1.mean() - t.r1.std(ddof=1) / math.sqrt(len(t))
                if sc > bs: best, bs, bm = cfg, sc, t.r1.mean()
            on = best is not None and bm > 0
            picks.append((inst, y, ("|".join(map(str, best)) if best else None), bool(on)))
            if on: d = cands[best]; oos.append(d[d.year == y])
    O = pd.concat(oos, ignore_index=True) if oos else pd.DataFrame(columns=E.COLS + ["inst"])
    if len(O) > 2 and O.r1.std(ddof=1) > 0: srs.append(float(O.r1.mean() / O.r1.std(ddof=1)))   # the gate itself = 1 extra trial
    return O, picks, srs


def reg_load():
    if REG.exists(): return json.loads(REG.read_text())
    return [dict(r, src="entry_loop") for r in json.loads(E.REG.read_text())]     # continue the entry-loop count


def eval_sleeves(sleeves, tag):
    _ensure_out()
    need = [sl for sl in sleeves if not (CACHE / f"{skey(sl)}.pkl").exists()]
    jobs = {}
    for sl in need:
        for inst in sl.get("insts", BASE_INSTS):
            jobs.setdefault((inst, sl["fam"]), [])
            if sl["P"] not in jobs[(inst, sl["fam"])]: jobs[(inst, sl["fam"])].append(sl["P"])
    reg = reg_load()
    if jobs:
        with Pool(4) as p: out = p.map(E.job, [(i, f, Ps) for (i, f), Ps in jobs.items()], chunksize=1)
        RR = {}
        for inst, fam, res in out:
            for pk, cf in res.items(): RR.setdefault((fam, pk), {})[inst] = cf
        for sl in need:
            Rs = {i: v for i, v in RR[(sl["fam"], E.pkey(sl["P"]))].items() if i in sl.get("insts", BASE_INSTS)}
            O, picks, srs = evaluate_gated(Rs, sl["fam"]) if sl.get("gate") else E.evaluate(Rs, sl["fam"], [])
            O = O.assign(sleeve=sl["name"])
            pd.to_pickle({"O": O, "picks": picks, "srs": srs}, CACHE / f"{skey(sl)}.pkl")
            m = E.metrics(O, len(E.INSTS))
            if sl.get("counted"): continue          # already in the entry-loop count (frozen MOM sleeve)
            reg.append({"tag": tag, "cand": "sleeve: " + sl["name"], "srs": srs, "p": m.get("p_one_sided", 1.0), "src": HOOKS["src"]})
        REG.write_text(json.dumps(reg))
    return {sl["name"]: pd.read_pickle(CACHE / f"{skey(sl)}.pkl") for sl in sleeves}


def pmetrics(O, reg):
    if len(O) == 0: return {"n": 0}
    m = E.metrics(O, len(E.INSTS))
    yt = O.groupby("year").r1.sum()
    m.update(trades_wk=len(O) / WEEKS, winners_wk=float((O.r1 > 0).sum()) / WEEKS, yearly_tot1={int(k): float(v) for k, v in yt.items()})
    allsrs = [x for r in reg for x in r["srs"]]
    m["dsr"] = E.deflated_sr(O.r1.to_numpy(), allsrs)[0]; m["n_trials_total"] = len(allsrs); m["n_candidates_total"] = len(reg)
    return m


def corr_table(O):
    d = O.groupby(["dts", "sleeve"]).r1.sum().unstack().fillna(0.0)
    return d.corr().round(2) if d.shape[1] > 1 else None


def fmt_row(name, m, extra="-", keep="-"):
    if not m.get("n"): return f"| {name} | 0 | | | | | | | | | | |"
    return (f"| {name} | {m['n']} | {m['winners_wk']:.2f} | {m['trades_wk']:.2f} | {m['wr']*100:.0f}% | {m['exp1']:+.3f} | {m['exp15']:+.3f} | "
            f"{m['pf1']:.2f} | {m['maxdd']:.1f} | {m['years_pos']}/6 | {extra} | {keep} | "
            f"{m['winners_wk']:.1f} of 10 winners/wk at {m['exp1']:+.3f}R |")


HDR = ["| candidate | n | winners/wk | trades/wk | WR | R1 | R1.5 | PF1 | maxDD | yrs+ | yrs tot-R ≥ ref | keep? | distance to target |",
       "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]


HOOKS = {"init_state": lambda: {"sleeves": [{"name": "mom pullback (frozen)", "fam": "mom", "P": FROZEN_P, "counted": True}], "ledger": []},
         "base_P": lambda s: FROZEN_P, "fam_transform": None, "src": "portfolio_loop",
         "eligible": lambda m, c: m.get("exp1", -1) >= 0,
         "keep": lambda m, rm, yh: bool(m["exp1"] > 0 and m["exp1"] >= rm["exp1"] - TOL and (m["trades_wk"] >= rm["trades_wk"] or m["exp1"] > rm["exp1"]) and yh >= 4)}


def cmd_loop(path):
    spec = json.loads(Path(path).read_text())
    stf = OUT / "state.json"
    st = json.loads(stf.read_text()) if stf.exists() else HOOKS["init_state"]()
    done = {e["tag"] for e in st["ledger"]}
    for it in spec["iterations"]:
        if it["tag"] in done: continue
        new = [dict(s, P={**HOOKS["base_P"](s), **s.get("P", {})}) for s in it.get("sleeves", [])]
        allsl = st["sleeves"] + [s for s in new if s["name"] not in {x["name"] for x in st["sleeves"]}]
        res = eval_sleeves(allsl, it["tag"]); reg = reg_load()
        L = [f"\n## {it['tag']}: {it['why']}\n", "### Sleeves on their own (WF OOS 2016-2021)", *HDR]
        sm = {}
        for sl in allsl:
            sm[sl["name"]] = pmetrics(res[sl["name"]]["O"], reg)
            L.append(fmt_row(sl["name"] + (" (in portfolio)" if sl in st["sleeves"] else ""), sm[sl["name"]],
                             keep="eligible" if sm[sl["name"]].get("exp1", -1) >= 0 else "not eligible (<0 at 1x)"))
        ref_O = pd.concat([res[s["name"]]["O"] for s in st["sleeves"]], ignore_index=True); rm = pmetrics(ref_O, reg)
        cres = []
        for c in it["cands"]:
            if "transform" in c:
                T = c["transform"]; sls = []
                for sl in st["sleeves"]:
                    if T.get("fams") and sl["fam"] not in T["fams"]: sls.append(sl); continue
                    n = dict(sl, name=sl["name"] + T["suffix"], P={**sl["P"], **T.get("P", {})})
                    if T.get("opts"): n["fam"] = HOOKS["fam_transform"](sl["fam"], T["opts"])
                    if T.get("add_insts"): n["insts"] = sl.get("insts", BASE_INSTS) + T["add_insts"]
                    n.pop("counted", None); sls.append(n)
                newsl = [x for x in sls if x not in st["sleeves"]]
                res.update(eval_sleeves(newsl, it["tag"])); reg = reg_load()
                for x in newsl:
                    sm[x["name"]] = pmetrics(res[x["name"]]["O"], reg)
                    L.insert(L.index("### Sleeves on their own (WF OOS 2016-2021)") + 2 + len(sm), fmt_row(x["name"], sm[x["name"]], keep="eligible" if sm[x["name"]].get("exp1", -1) >= 0 else "not eligible (<0 at 1x)"))
                c = {**c, "add": [x["name"] for x in newsl]}
                allsl = allsl + newsl
            else:
                    sls = [s for s in st["sleeves"] if s["name"] not in c.get("drop", [])] + [s for s in allsl if s["name"] in c.get("add", [])]
            inel = [s["name"] for s in sls if s["name"] in c.get("add", []) and not HOOKS["eligible"](sm[s["name"]], c)]
            sls_ok = [s for s in sls if s["name"] not in inel]
            note = ("dropped as ineligible: " + ", ".join(inel)) if inel else ""
            if not sls_ok or sls_ok == st["sleeves"]:
                cres.append({"name": c["name"], "sleeves": [s["name"] for s in sls_ok], "metrics": {"n": 0}, "keep": False, "note": note + "; nothing changes vs reference"}); continue
            O = pd.concat([res[s["name"]]["O"] for s in sls_ok], ignore_index=True); m = pmetrics(O, reg)
            if not m.get("n"):
                cres.append({"name": c["name"], "sleeves": [s["name"] for s in sls_ok], "metrics": m, "keep": False, "note": note + " no OOS trades (no market had >= 30 train trades)"}); continue
            reg.append({"tag": it["tag"], "cand": "portfolio: " + c["name"], "srs": [], "p": m.get("p_one_sided", 1.0), "src": HOOKS["src"]})
            yh = sum(m["yearly_tot1"].get(y, -1e9) >= rm["yearly_tot1"].get(y, -1e9) for y in E.TEST_YEARS)
            keep = HOOKS["keep"](m, rm, yh)
            cres.append({"name": c["name"], "sleeves": [s["name"] for s in sls_ok], "metrics": m, "years_hold": yh, "keep": keep, "note": note,
                         "corr": None if corr_table(O) is None else corr_table(O).to_dict(), "_sl": sls_ok})
        REG.write_text(json.dumps(reg))
        L += ["\n### Portfolio candidates", *HDR, fmt_row("reference (current best)", rm)]
        for r in cres:
            L.append(fmt_row(r["name"], r["metrics"], r.get("years_hold", "-"), r["keep"]) + (f" {r['note']}" if r["note"] else ""))
        ok = [r for r in cres if r["keep"]]; win = max(ok, key=lambda r: r["metrics"]["winners_wk"]) if ok else None
        for r in cres:
            if r.get("corr"): L.append(f"\nDaily-R correlation ({r['name']}):\n\n" + pd.DataFrame(r["corr"]).to_markdown())
        allsrs = [x for r in reg for x in r["srs"]]; sig = E.bh([r["p"] for r in reg])
        L.append(f"\nMultiple testing: {len(reg)} candidates, {len(allsrs)} config Sharpes in the cumulative count; BH-FDR(10%) significant: {int(sig.sum())}.")
        L.append(f"ITER {it['tag']} kept={win['name'] if win else None}")
        best = win or (max([r for r in cres if r["metrics"].get("n")], key=lambda r: r["metrics"]["exp1"]) if any(r["metrics"].get("n") for r in cres) else None)
        st["ledger"].append({"tag": it["tag"], "why": it["why"], "change": it["change"], "kept": win["name"] if win else None,
                             "ref": rm, "best_name": best["name"] if best else None, "best": best["metrics"] if best else None,
                             "sleeves_alone": {k: {kk: v.get(kk) for kk in ("n", "exp1", "exp15", "trades_wk", "winners_wk", "years_pos", "pf1")} for k, v in sm.items()}})
        if win: st["sleeves"] = win["_sl"]
        for r in cres: r.pop("_sl", None)
        (RUNS / f"{it['tag']}.json").write_text(json.dumps({"sleeves_alone": sm, "ref": rm, "cands": cres}, indent=1, default=str))
        (RUNS / f"{it['tag']}.md").write_text("\n".join(L))
        stf.write_text(json.dumps(st, indent=1, default=str))
        print("\n".join(L), flush=True)


if __name__ == "__main__":
    _ensure_out()
    {"loop": lambda: cmd_loop(sys.argv[2])}[sys.argv[1]]()
