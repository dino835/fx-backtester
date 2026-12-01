#!/usr/bin/env python
"""Swing portfolio pre-registered test (reports/swing_prereg/prereg.md, committed before this ran).

  python scripts/swing_prereg.py run           # S1, S2, S3 + P_full / P_api, run ONCE
  python scripts/swing_prereg.py run --fix S1  # a pre-declared fix (only if that family failed); logged as a new test

Discovery data only (2012-2021). Paths are simulated on M1 bars (bid), with the stop checked first inside an M1 bar.
"""
import os, sys, json, math, argparse
from pathlib import Path
from multiprocessing import Pool
from statistics import NormalDist
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
os.environ["FXBT_SPREAD_DIR"] = str(ROOT / "data" / "spread_pinned_entry")
import numpy as np, pandas as pd, yaml
from fxbt import runner
from fxbt.config import instruments
from fxbt.artifacts import ensure_dirs
from fxbt.signals import swing as W

OUT = ROOT / "reports" / "swing_prereg"
RUNS = OUT / "runs"


def _ensure_out():
    ensure_dirs(OUT, RUNS)
ELEVEN = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "SPX500", "EURJPY", "GBPJPY", "AUDUSD", "USDCAD", "GER40", "NAS100"]
API = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "EURJPY", "GBPJPY", "AUDUSD", "USDCAD"]
INDICES = ("SPX500", "NAS100", "GER40")
TEST_YEARS = list(range(2016, 2022)); WEEKS = len(pd.bdate_range("2016-01-01", "2021-12-31")) / 5
USD2Q = {"USD": 1.0, "JPY": 110.0, "CAD": 1.30, "EUR": 1 / 1.15}       # fixed approximations (prereg)
COSTS = yaml.safe_load(open(ROOT / "config" / "costs.yaml"))
PROFILES = ["exness_raw", "exness_zero", "headway_raw", "dukascopy_model"]


def cost_params(inst, prof):
    ic = instruments()[inst]; q = USD2Q[ic["quote_ccy"]]
    raw = COSTS["profiles"]["exness_raw"]["instruments"][inst]
    if prof == "dukascopy_model":
        o = {"spread": None, "comm_pct": ic.get("commission_per_million", 0.0) / 1e6, "comm": 0.0,
             "swl": raw["swap_long"] / raw["contract_size"] * q, "sws": raw["swap_short"] / raw["contract_size"] * q}
    else:
        p = COSTS["profiles"][prof]["instruments"].get(inst)
        if p is None: return None                                    # not offered (HeadWay NAS100)
        o = {"spread": p["spread"], "comm_pct": 0.0, "comm": p["commission_per_lot_side"] / p["contract_size"] * q,
             "swl": p["swap_long"] / p["contract_size"] * q, "sws": p["swap_short"] / p["contract_size"] * q}
    o["slip"] = ic.get("slippage", 0.0)
    return o


def load(inst):
    b = runner.get_bars(inst, "M1", "2011-01-01", "2022-01-01")
    b = b[b.index < pd.Timestamp("2022-01-01", tz="UTC")]
    m1 = dict(o=b.open.to_numpy(float), h=b.high.to_numpy(float), l=b.low.to_numpy(float), c=b.close.to_numpy(float),
              sp=b.spread.to_numpy(float))
    return b, m1


def nights(tdates_seq, t_in, t_out, index):
    """Rollovers crossed between the entry bar's trading date and the exit's; triple-swap days per prereg."""
    s = tdates_seq[(tdates_seq > t_in) & (tdates_seq <= t_out)]
    if len(s) == 0: return 0
    wd = pd.to_datetime(s.astype(str)).dayofweek.to_numpy()
    triple = (wd == 0) if index else (wd == 3)
    return int(len(s) + 2 * triple.sum())


def simulate(m1, bars, sig, family, option, inst):
    """One option, one market: sequential (one position at a time). Returns gross trade records (bid prices)."""
    o, h, l, sp_m = m1["o"], m1["h"], m1["l"], m1["sp"]
    raw = cost_params(inst, "exness_raw"); SPR = raw["spread"]             # path (trigger) spread = primary profile
    B_o, B_c, i0, i1 = bars.open.to_numpy(), bars.close.to_numpy(), bars.i0.to_numpy(), bars.i1.to_numpy()
    A = bars.atr14.to_numpy(); S5 = bars["sma5"].to_numpy() if "sma5" in bars else None
    td = bars.tdate.to_numpy(); udays = np.unique(td); n = len(bars)
    maxb = W.MAX_BARS[family]; free_from = -1; recs = []
    for s in sig.itertuples():
        t = s.t
        if t <= free_from or t + 1 >= n: continue
        side = s.side; e = i0[t + 1]; eo = o[e]
        fill_bid = eo                                                    # bid at entry; ask = bid + spread
        if family == "S1":
            dist = side * ((fill_bid + (SPR if side == 1 else 0)) - s.stop)
            if dist > 3 * s.atr: continue
            dist = max(dist, 1.5 * s.atr)
        elif family == "S2": dist = 2 * s.atr
        else: dist = 3 * s.atr
        if not np.isfinite(dist) or dist <= 0: continue
        ref = fill_bid + (SPR if side == 1 else 0)                       # entry fill (before slippage)
        stop = ref - side * dist
        tgt = ref + side * 2 * dist if (family == "S1" and option == "target2R") else None
        trail = (family == "S1" and option == "chandelier") or family == "S2"
        best = -np.inf if side == 1 else np.inf
        exit_px = None; kind = None; xi = None; last_k = t
        for k in range(t + 1, min(t + 1 + maxb, n)):
            a, z = i0[k], i1[k] + 1
            if side == 1:
                hs = np.flatnonzero(l[a:z] <= stop); ht = np.flatnonzero(h[a:z] >= tgt) if tgt is not None else []
            else:
                hs = np.flatnonzero(h[a:z] + SPR >= stop); ht = np.flatnonzero(l[a:z] + SPR <= tgt) if tgt is not None else []
            js = hs[0] if len(hs) else 10**9; jt = ht[0] if len(ht) else 10**9
            if js < 10**9 and js <= jt:
                j = a + js
                exit_px = (min(o[j], stop) if side == 1 else max(o[j] + SPR, stop)) if j > e else stop
                kind = "stop"; xi = j; last_k = k; break
            if jt < 10**9:
                exit_px = tgt; kind = "target"; xi = a + jt; last_k = k; break
            last_k = k
            if trail:
                best = max(best, B_c[k]) if side == 1 else min(best, B_c[k])
                ns = best - side * 3 * A[k]
                stop = max(stop, ns) if side == 1 else min(stop, ns)
            if family == "S3" and B_c[k] > S5[k]:
                if k + 1 < n: exit_px = B_o[k + 1]; xi = i0[k + 1]; last_k = k + 1
                else: exit_px = B_c[k]; xi = i1[k]
                kind = "sma5"; break
        if exit_px is None:                                              # time exit at the next bar's open
            k = t + 1 + maxb
            if k < n: exit_px = B_o[k] + (SPR if side == -1 else 0); xi = i0[k]; last_k = k
            else: exit_px = B_c[n - 1] + (SPR if side == -1 else 0); xi = i1[n - 1]; last_k = n - 1
            kind = "time"
        elif kind == "sma5":
            pass                                                         # long-only exit at bid
        # exit_px is the actual exit price (long: bid; short: ask incl. the path spread). Express both legs on the bid
        # so each cost profile can add its own spread.
        entry_bid = fill_bid; exit_bid = exit_px - (SPR if side == -1 else 0)
        recs.append(dict(inst=inst, family=family, option=option, t=int(t), side=int(side), year=int(str(td[t + 1])[:4]),
                         e=int(e), xi=int(xi), entry_bid=entry_bid, exit_bid=exit_bid, dist=dist, kind=kind,
                         n_nights=nights(udays, td[t + 1], td[min(last_k, n - 1)], inst in INDICES),
                         sp_in_m1=sp_m[e], sp_out_m1=sp_m[min(xi, len(sp_m) - 1)]))
        free_from = last_k
    return recs


def add_R(df, inst):
    """Net R per cost profile and multiplier. Gross = (exit_bid - entry_bid)*side; the spread is paid once per round trip."""
    g = (df.exit_bid - df.entry_bid) * df.side
    for prof in PROFILES:
        cp = cost_params(inst, prof)
        if cp is None:
            for m in ("1", "15", "1ns"): df[f"r_{prof}_{m}"] = np.nan
            continue
        spr = ((df.sp_in_m1 + df.sp_out_m1) / 2) if cp["spread"] is None else cp["spread"]
        px = (df.entry_bid + df.exit_bid) / 2
        comm = 2 * (cp["comm"] + cp["comm_pct"] * px); slip = 2 * cp["slip"]
        swap = df.n_nights * np.where(df.side == 1, cp["swl"], cp["sws"])
        for m, cm, sw in (("0", 0.0, 0.0), ("1", 1.0, 1.0), ("15", 1.5, 1.0), ("1ns", 1.0, 0.0)):
            df[f"r_{prof}_{m}"] = (g - cm * (spr + comm + slip) + sw * swap) / df.dist
    df["cost_pct_raw"] = (cost_params(inst, "exness_raw")["spread"] + 2 * cost_params(inst, "exness_raw")["comm"] + 2 * cost_params(inst, "exness_raw")["slip"]) / df.dist
    return df


def job(args):
    inst, families, fix = args; fix = fix or ""
    b, m1 = load(inst)
    h4 = W.h4_indicators(W.make_bars(b, "H4")); d1 = W.d1_indicators(W.make_bars(b, "D1"), 55 if "S2" in fix else 20)
    out = []
    for fam in families:
        if fam == "S3" and inst not in W.S3_MARKETS: continue
        for opt in W.GRID[fam]:
            if fam == "S1": sig, bars = W.s1_signals(h4, d1, "adx" if "S1" in fix else "ema50"), h4
            elif fam == "S2": sig, bars = W.s2_signals(d1, opt), d1
            else: sig, bars = W.s3_signals(d1, opt), d1
            if fam == "S3" and "S3" in fix:
                bars = bars.copy(); bars["sma5"] = bars.high.shift(1)          # S3-fix: exit on close > previous day's high
            out += simulate(m1, bars, sig, fam, opt, inst)
    df = pd.DataFrame(out)
    if len(df): df = add_R(df, inst)
    return inst, df


def wf(T):
    """Per family/market/OOS year: pick the option with max(mean - SE) of exness_raw 1x R on the 4 train years (>=15 trades)."""
    picks, oos = [], []
    for (fam, inst), g in T.groupby(["family", "inst"]):
        for Y in TEST_YEARS:
            tr = g[(g.year >= Y - 4) & (g.year < Y)]; sc = {}
            for opt in W.GRID[fam]:
                r = tr[tr.option == opt].r_exness_raw_1.to_numpy()
                if len(r) >= 15: sc[opt] = r.mean() - r.std(ddof=1) / math.sqrt(len(r))
            pick = max(sc, key=sc.get) if sc else W.GRID[fam][0]
            picks.append(dict(family=fam, inst=inst, year=Y, pick=pick, scores={k: round(v, 4) for k, v in sc.items()}))
            oos.append(g[(g.year == Y) & (g.option == pick)])
    return pd.DataFrame(picks), pd.concat(oos)


def metrics(O, nmk):
    if len(O) == 0: return {"n": 0}
    O = O.sort_values("e"); r1 = O.r_exness_raw_1.to_numpy(); r15 = O.r_exness_raw_15.to_numpy()
    cum = np.cumsum(r1); dd = float(np.min(cum - np.maximum.accumulate(np.r_[0, cum])[1:]))
    yr = O.groupby("year").r_exness_raw_1.sum()
    t = r1.mean() / (r1.std(ddof=1) / math.sqrt(len(r1))) if len(r1) > 2 else 0.0
    w = float((r1 > 0).sum())
    pf = lambda r: float(r[r > 0].sum() / -r[r < 0].sum()) if (r < 0).any() else None
    m = {"n": int(len(O)), "trades_wk": len(O) / WEEKS, "winners_wk": w / WEEKS, "winners_wk_pair": w / WEEKS / nmk,
         "wr": float((r1 > 0).mean()), "avgR_0x": float(O.r_exness_raw_0.mean()), "avgR_1x": float(r1.mean()), "avgR_15x": float(r15.mean()),
         "avgR_1x_noswap": float(O.r_exness_raw_1ns.mean()), "pf_1x": pf(r1), "maxdd_R": dd,
         "years_pos": int((yr > 0).sum()), "yearly_totR_1x": {int(k): round(float(v), 2) for k, v in yr.items()},
         "p_one_sided": float(1 - NormalDist().cdf(t)), "t": float(t), "sr": float(r1.mean() / r1.std(ddof=1)) if len(r1) > 2 else None,
         "median_cost_pct_risk": float(O.cost_pct_raw.median() * 100), "avg_hold_nights": float(O.n_nights.mean())}
    for prof in ("dukascopy_model", "headway_raw", "exness_zero"):
        m[f"avgR_1x_{prof}"] = float(np.nanmean(O[f"r_{prof}_1"])); m[f"avgR_15x_{prof}"] = float(np.nanmean(O[f"r_{prof}_15"]))
    m["per_mkt"] = {i: {"n": int(len(g)), "avgR_1x": round(float(g.r_exness_raw_1.mean()), 3), "avgR_15x": round(float(g.r_exness_raw_15.mean()), 3)}
                    for i, g in O.groupby("inst")}
    m["checks"] = {"avgR_15x>0": m["avgR_15x"] > 0, "PF>=1.15": (m["pf_1x"] or 0) >= 1.15, "years>=4": m["years_pos"] >= 4,
                   "duka_1x>0": m["avgR_1x_dukascopy_model"] > 0}
    m["pass_family_rules"] = all(m["checks"].values())
    return m


def prior_pvalues():
    import ignition_prereg as IG
    n_prior, ps, srs = IG.registry_prior()
    c = json.load(open(ROOT / "reports/ignition_prereg/runs/core_resolver.json"))
    h = json.load(open(ROOT / "reports/ignition_prereg/runs/h5_resolver.json"))
    ign = [c["metrics"][k].get("p_one_sided") for k in ("H1", "H3", "H4")] + [h["metrics"]["p_one_sided"]]
    ign = [1.0 if p is None else p for p in ign] + [1.0, 1.0]           # H2 (difference test) and NEWS counted as p = 1
    return n_prior + 6, ps + ign, srs


def main():
    _ensure_out()
    ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("--fix", default=None)
    ap.add_argument("--workers", type=int, default=3); a = ap.parse_args()
    fams = a.fix.split(",") if a.fix else ["S1", "S2", "S3"]; tag = "fix_" + "_".join(fams) if a.fix else "main"
    with Pool(a.workers) as pool:
        R = dict(pool.map(job, [(i, fams, a.fix) for i in ELEVEN]))
    T = pd.concat([d for d in R.values() if len(d)]); T.to_csv(RUNS / f"{tag}_all_trades.csv.gz", index=False)   # local only (git-ignored: contains prices)
    picks, O = wf(T); O.drop(columns=["entry_bid", "exit_bid", "sp_in_m1", "sp_out_m1", "dist"]).to_csv(RUNS / f"{tag}_oos_trades.csv.gz", index=False)   # no prices in the repo; picks.to_csv(RUNS / f"{tag}_wf_picks.csv", index=False)
    n_prior, prior_ps, prior_srs = prior_pvalues()
    res = {"tag": tag, "families": {}, "portfolios": {}}
    for fam in fams:
        nm = len(W.S3_MARKETS) if fam == "S3" else len(ELEVEN)
        res["families"][fam] = metrics(O[O.family == fam], nm)
        res["families"][fam + "_api"] = metrics(O[(O.family == fam) & O.inst.isin(API)], 1 if fam == "S3" else len(API))
    res["portfolios"]["P_full"] = metrics(O, len(ELEVEN)); res["portfolios"]["P_api"] = metrics(O[O.inst.isin(API)], len(API))
    tests = [res["families"][f] for f in fams] + [res["portfolios"]["P_full"], res["portfolios"]["P_api"]]
    n_total = n_prior + len(tests) + (0 if not a.fix else 3 + 2)        # a fix run also counts the 5 main tests already logged
    if a.fix:                                                        # BH over prior + the 5 main tests + these
        mj = json.load(open(RUNS / "main.json"))
        prior_ps = list(prior_ps) + [mj["families"][f]["p_one_sided"] for f in ("S1", "S2", "S3")] + [mj["portfolios"][k]["p_one_sided"] for k in ("P_full", "P_api")]
    import entry_loop as E
    from ignition_prereg import bh_q
    q = bh_q(list(prior_ps) + [m.get("p_one_sided", 1.0) for m in tests])[len(prior_ps):]
    srs_here = [m.get("sr") for m in tests if m.get("sr") is not None]
    for m, qq in zip(tests, q):
        m["q_bh"] = float(qq); m["p_bonf"] = min(1.0, m.get("p_one_sided", 1.0) * n_total)
    for k in ("P_full", "P_api"):
        m = res["portfolios"][k]; sub = O if k == "P_full" else O[O.inst.isin(API)]
        m["dsr"] = E.deflated_sr(sub.r_exness_raw_1.to_numpy(), list(prior_srs) + srs_here)[0]
        m["pass"] = m["pass_family_rules"] and m["q_bh"] < 0.10
    for f in fams: res["families"][f]["pass"] = res["families"][f]["pass_family_rules"]
    res["n_total"] = n_total
    res["pick_share"] = picks.groupby(["family", "pick"]).size().to_dict()
    res["pick_share"] = {f"{k[0]}:{k[1]}": int(v) for k, v in res["pick_share"].items()}
    json.dump(res, open(RUNS / f"{tag}.json", "w"), indent=1, default=float)
    print(json.dumps({k: {kk: (vv if not isinstance(vv, dict) else "…") for kk, vv in v.items()} if isinstance(v, dict) else v
                      for k, v in res.items()}, indent=1, default=str)[:6000])


if __name__ == "__main__":
    main()
