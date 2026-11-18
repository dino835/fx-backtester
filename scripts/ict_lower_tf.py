#!/usr/bin/env python
"""ICT trend continuation on LOWER timeframes (boss, 18 Nov 2026). XAUUSD, EURUSD, GBPUSD, USDJPY, SPX500 (no BTC).
Variants:  A = M15 structure + M15 entry zones (fills on M5);  B = M15 structure + M5 entry zones (fills on M5);
           C = M5 structure + M1 entry zones (fills on M1).
Kept: D1/H4 two-BOS trend bias, first BOS/MSS in the session window, FVG / IFVG / OB zones from the displacement leg,
stop beyond the swing that started the leg (+0.2 ATR of the entry TF, floor 1.0 ATR of the entry TF), 50% at 1R + break-even,
target 2R or next opposing liquidity, time exit at the session close. Liquidity grab and killzone filters OFF (they hurt in round ICT-1).
Small grid per variant: bias {h4, d1+h4} x entry {fvg, any} x confluence {none, OB+FVG overlap} x target {2R, liq} = 16 (48 per market).
Costs 0x / 1x / 1.5x (spread incl. Dukascopy year-month-hour model where available, slippage on stop/time fills, commission).
Walk-forward 4y/1y on 2012-2021; deflated Sharpe over all 48 configs of the market. 2022+ only for survivors (OOS exp > 0 at 1.5x), logged."""
import os, sys, json, math, itertools
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ.setdefault("FXBT_SPREAD_DIR", str(ROOT / "data" / "spread"))   # latest Dukascopy hour-of-day spread models
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import numpy as np, pandas as pd
from session_sweep_round2 import deflated_sr
from ict_trend import sessions, trend_of, day_keys, first_at, M

OUT = ROOT / "reports" / "ict_trend"
INSTS = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "SPX500"]
SMOKE = "--smoke" in sys.argv
VARIANTS = {"A: M15 structure + M15 entry": ("15min", "15min", "M5"), "B: M15 structure + M5 entry": ("15min", "5min", "M5"),
            "C: M5 structure + M1 entry": ("5min", "1min", "M1")}
GRID = list(itertools.product(["h4", "d1+h4"], ["fvg", "any"], [False, True], ["2R", "liq"]))
CMS = (0.0, 1.0, 1.5)
AGG = {"open": "first", "high": "max", "low": "min", "close": "last"}


def arr(df, step):
    return dict(o=df.open.to_numpy(), h=df.high.to_numpy(), l=df.low.to_numpy(), c=df.close.to_numpy(), t=df.index.asi8,
                tc=(df.index + pd.Timedelta(step)).asi8)


def prep(inst, stf, etf, xtf, base_cache={}):
    from fxbt import runner
    from fxbt.config import instruments
    ic = instruments()[inst]
    b = runner.get_bars(inst, xtf, "2012-01-01", None)
    tdx, lmx = day_keys(b.index, None)
    k = tdx.day_of_week.to_numpy() < 5
    b, tdx, lmx = b[k], tdx[k], {kk: v[k] for kk, v in lmx.items()}
    days = pd.DatetimeIndex(sorted(set(tdx)))
    st = b[list(AGG)].resample(stf).agg(AGG).dropna() if stf != {"M5": "5min", "M1": "1min"}[xtf] else b[list(AGG)]
    zn = b[list(AGG)].resample(etf).agg(AGG).dropna() if etf != {"M5": "5min", "M1": "1min"}[xtf] else b[list(AGG)]
    tds, lms = day_keys(st.index, None)
    ks = tds.day_of_week.to_numpy() < 5
    st, tds, lms = st[ks], tds[ks], {kk: v[ks] for kk, v in lms.items()}
    h1 = b[list(AGG)].resample("1h").agg(AGG).dropna()
    h4 = b[list(AGG)].resample("4h").agg(AGG).dropna()
    tr4 = trend_of(*(h4[c].to_numpy() for c in ("open", "high", "low", "close")))
    dd = b.groupby(tdx).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last")).reindex(days)
    trd = trend_of(dd.o.to_numpy(), dd.h.to_numpy(), dd.l.to_numpy(), dd.c.to_numpy())
    S, Z = arr(st, stf), arr(zn, etf)
    i4 = np.searchsorted((h4.index + pd.Timedelta(hours=4)).asi8, S["tc"], side="right") - 1
    zatr = pd.Series(Z["h"] - Z["l"]).rolling(14).mean().shift(1).to_numpy()
    D = dict(inst=inst, ic=ic, days=days, year=days.year.to_numpy(), S=S, Z=Z, zatr=zatr,
             X=dict(o=b.open.to_numpy(), h=b.high.to_numpy(), l=b.low.to_numpy(), sp=b.spread.fillna(0).to_numpy(), t=b.index.asi8),
             dX=days.get_indexer(tdx), lmX=lmx, dS=days.get_indexer(tds), lmS=lms,
             tr4=np.where(i4 >= 0, tr4[np.maximum(i4, 0)], 0), trd_prev=np.r_[0, trd[:-1]],
             pdh=np.r_[np.nan, dd.h.to_numpy()[:-1]], pdl=np.r_[np.nan, dd.l.to_numpy()[:-1]])
    for nm, (a, z) in (("asia", (0, M(7))), ("lonam", (M(7), M(13)))):
        msk = (lms["L"] >= a) & (lms["L"] < z)
        g = pd.DataFrame({"d": D["dS"][msk], "h": S["h"][msk], "l": S["l"][msk]}).groupby("d").agg(h=("h", "max"), l=("l", "min")).reindex(range(len(days)))
        D[nm + "_h"], D[nm + "_l"] = g.h.to_numpy(), g.l.to_numpy()
    h, l = S["h"], S["l"]; n = len(h)
    shm = np.zeros(n, bool); slm = np.zeros(n, bool)
    shm[2:-2] = (h[2:-2] > h[1:-3]) & (h[2:-2] > h[:-4]) & (h[2:-2] > h[3:-1]) & (h[2:-2] > h[4:])
    slm[2:-2] = (l[2:-2] < l[1:-3]) & (l[2:-2] < l[:-4]) & (l[2:-2] < l[3:-1]) & (l[2:-2] < l[4:])
    def last_conf(mask):
        a = np.full(n, -1); kk = np.flatnonzero(mask); a[np.minimum(kk + 2, n - 1)] = kk
        return pd.Series(a).replace(-1, np.nan).ffill().fillna(-1).astype(int).to_numpy()
    D["lsh"], D["lsl"] = last_conf(shm), last_conf(slm)
    return D


def zones_for(D, side, t0, t1, cS):
    """zones on the entry TF inside the displacement leg [t0, t1]; t1 = close time of the BOS bar."""
    Z = D["Z"]; o, h, l, c = Z["o"], Z["h"], Z["l"], Z["c"]
    a = int(np.searchsorted(Z["t"], t0)); j = int(np.searchsorted(Z["tc"], t1, side="right")) - 1
    if j - a < 2 or a < 2: return {}, j
    zs = {}
    for m_ in range(j - 1, a, -1):
        if side > 0 and l[m_ + 1] > h[m_ - 1] and l[m_ + 1:j + 1].min() > h[m_ - 1]: zs["fvg"] = (h[m_ - 1], l[m_ + 1]); break
        if side < 0 and h[m_ + 1] < l[m_ - 1] and h[m_ + 1:j + 1].max() < l[m_ - 1]: zs["fvg"] = (h[m_ + 1], l[m_ - 1]); break
    for m_ in range(min(a + 1, j - 1), max(a - 6, 0), -1):
        if (side > 0 and c[m_] < o[m_]) or (side < 0 and c[m_] > o[m_]): zs["ob"] = (l[m_], h[m_]); break
    for m_ in range(j - 2, max(j - 26, 1), -1):
        if side > 0 and h[m_ + 1] < l[m_ - 1] and c[m_ + 2:j + 1].max() > l[m_ - 1]: zs["ifvg"] = (h[m_ + 1], l[m_ - 1]); break
        if side < 0 and l[m_ + 1] > h[m_ - 1] and c[m_ + 2:j + 1].min() < h[m_ - 1]: zs["ifvg"] = (h[m_ - 1], l[m_ + 1]); break
    zs = {k: v for k, v in zs.items() if (side > 0 and v[1] < cS) or (side < 0 and v[0] > cS)}
    return zs, j


def find_setups(D):
    S = D["S"]; o, h, l, c = S["o"], S["h"], S["l"], S["c"]
    nd = len(D["days"]); out = []
    for sname, ses in sessions(D["inst"]).items():
        lm = D["lmS"][ses["clk"]]
        ws, we = first_at(lm, D["dS"], nd, ses["win"][0]), first_at(lm, D["dS"], nd, ses["win"][1])
        dlx, exx = first_at(D["lmX"][ses["clk"]], D["dX"], nd, ses["dl"]), first_at(D["lmX"][ses["clk"]], D["dX"], nd, ses["ex"])
        for d in range(nd):
            a, z = ws[d], we[d]
            if a < 0 or z <= a or dlx[d] < 0 or exx[d] < 0 or not np.isfinite(D["pdh"][d]): continue
            for side in (1, -1):
                for j in range(max(a, 30), z):
                    ks = D["lsh"][j] if side > 0 else D["lsl"][j]
                    if ks < 0: continue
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
                                            dl=int(dlx[d]), ex=int(exx[d]), A=A, legx=(l[leg0] if side > 0 else h[leg0]), liq=liq, ov=ov,
                                            trd=int(D["trd_prev"][d]), tr4=int(D["tr4"][j]), zones={k: zs[k] for k in ("fvg", "any") if k in zs}))
                        break
    return out


def simulate(D, s, ek, tgt, cm):
    zl, zh = s["zones"][ek]; side, A = s["side"], s["A"]
    e = zh if side > 0 else zl
    raw = s["legx"] - side * 0.2 * A
    dist = max((e - raw) * side, 1.0 * A)
    if dist > 8 * A: return None
    stop = e - side * dist
    if tgt == "2R": tp = e + side * 2 * dist
    else:
        cand = sorted([(x - e) * side for x in s["liq"] if (x - e) * side >= dist]); tp = e + side * min(cand[0] if cand else 2 * dist, 4 * dist)
    ic, X = D["ic"], D["X"]; o5, h5, l5, sp5 = X["o"], X["h"], X["l"], X["sp"]
    slip = lambda p: (ic.get("slippage", 0.0) + p * ic.get("slippage_pct", 0.0)) * cm
    comm = ic.get("commission_per_million", 0.0) / 1e6 * cm
    i, dl, ex = s["i"], s["dl"], s["ex"]
    if i >= ex: return None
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
    one = fill + side * risk; part = False; rr = 0.0; st = stop
    for j in range(i, ex):
        sp = sp5[j] * cm
        lo_, hi_ = (l5[j], h5[j]) if side > 0 else (l5[j] + sp, h5[j] + sp)
        if (lo_ <= st) if side > 0 else (hi_ >= st):
            px = (min(o5[j], st) - slip(st)) if side > 0 else (max(o5[j] + sp, st) + slip(st))
            rr += (0.5 if part else 1.0) * (px - fill) * side / risk; break
        fav = hi_ if side > 0 else lo_
        if not part and (fav - one) * side >= 0: rr += 0.5; part = True; st = fill
        if (fav - tp) * side >= 0: rr += (0.5 if part else 1.0) * (tp - fill) * side / risk; break
    else:
        px = (o5[ex] - slip(o5[ex])) if side > 0 else (o5[ex] + sp5[ex] * cm + slip(o5[ex]))
        rr += (0.5 if part else 1.0) * (px - fill) * side / risk
    rr -= comm * 2 * fill / risk
    return rr, (sp5[i] * cm + slip(fill) + comm * 2 * fill) / risk


def stats(a, ndays):
    if len(a) == 0: return {"n": 0}
    r0, r1, r15 = a[:, 2], a[:, 3], a[:, 4]
    cum = np.cumsum(r1); dd = float(np.min(cum - np.maximum.accumulate(np.r_[0, cum])[1:]))
    ys = pd.Series(r1).groupby(a[:, 0]).sum()
    return {"n": len(a), "per_week": len(a) / ndays * 5, "wr": float((r1 > 0).mean()), "exp0": float(r0.mean()), "exp1": float(r1.mean()), "exp15": float(r15.mean()),
            "pf1": float(r1[r1 > 0].sum() / -r1[r1 < 0].sum()) if (r1 < 0).any() else None, "maxdd": dd, "years_pos": f"{int((ys > 0).sum())}/{len(ys)}",
            "cost_pct": float(np.mean(a[:, 5]) * 100)}


def run(job):
    inst, vname = job
    stf, etf, xtf = VARIANTS[vname]
    D = prep(inst, stf, etf, xtf)
    S = find_setups(D)
    sims = {}
    for si, s in enumerate(S):
        for ek in s["zones"]:
            for tg in ("2R", "liq"):
                rs = [simulate(D, s, ek, tg, cm) for cm in CMS]
                if rs[1] is None: continue
                sims[(si, ek, tg)] = tuple((r[0] if r else np.nan) for r in rs) + (rs[1][1],)
    def trades(cfg, years):
        bias, ek, ov, tg = cfg; rows = []
        for si, s in enumerate(S):
            if s["year"] not in years: continue
            b = s["tr4"] if bias == "h4" else (s["trd"] if s["trd"] == s["tr4"] else 0)
            if b != s["side"] or (ov and not s["ov"]) or (si, ek, tg) not in sims: continue
            rows.append((s["year"], s["d"], *sims[(si, ek, tg)]))
        a = np.array(rows, float).reshape(-1, 6)
        return a[np.isfinite(a[:, 2:5]).all(1)]
    grid = GRID[: (2 if SMOKE else None)]
    allt = {g: trades(g, set(range(2012, 2022))) for g in grid}
    nd = lambda y0, y1: int(((D["year"] >= y0) & (D["year"] < y1)).sum())
    score = lambda a: float(a[:, 3].mean() - a[:, 3].std(ddof=1) / math.sqrt(len(a))) if len(a) >= 30 else -np.inf
    picks, oos = [], []
    for y in range(2016, 2022):
        sc = {g: score(a[(a[:, 0] >= y - 4) & (a[:, 0] < y)]) for g, a in allt.items()}
        b = max(sc, key=sc.get)
        picks.append((y, list(b) if np.isfinite(sc[b]) else None))
        if np.isfinite(sc[b]): a = allt[b]; oos.append(a[a[:, 0] == y])
    O = np.vstack(oos) if oos else np.zeros((0, 6))
    sc = {g: score(a[(a[:, 0] >= 2018) & (a[:, 0] < 2022)]) for g, a in allt.items()}
    carry = max(sc, key=sc.get)
    srs = [float(a[:, 3].mean() / a[:, 3].std(ddof=1)) for a in allt.values() if len(a) > 2 and a[:, 3].std(ddof=1) > 0]
    base = trades(("h4", "fvg", False, "2R"), set(range(2016, 2022)))      # fixed baseline, no selection
    out = {"inst": inst, "variant": vname, "n_setups": len(S), "picks": picks, "oos": stats(O, nd(2016, 2022)), "oos_r15": O[:, 4].tolist(),
           "baseline": stats(base, nd(2016, 2022)), "carry": list(carry), "srs": srs}
    if not SMOKE and out["oos"].get("exp15", -1) > 0:
        from fxbt import validation as V
        V.guard("2022-01-01", None, True, f"ICT lower-TF WEAKER 2022+ check (survivor only, data already seen): {inst} {vname} carry {carry}")
        out["check_2022"] = stats(trades(carry, set(range(2022, 2100))), int((D["year"] >= 2022).sum()))
    return out


def write(res):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f = lambda v, p=False: "-" if v is None else (f"{v*100:.1f}%" if p else f"{v:.3f}" if isinstance(v, float) else str(v))
    by_inst = {}
    for r in res: by_inst.setdefault(r["inst"], []).append(r)
    for i, rs in by_inst.items():                      # deflated Sharpe over all configs tried for that market (3 variants)
        srs = sum((r["srs"] for r in rs), [])
        for r in rs:
            r["dsr"] = deflated_sr(np.array(r["oos_r15"]), srs)[0] if len(r["oos_r15"]) > 10 else None
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.5), sharey=True)
    for ax, v in zip(axs, VARIANTS):
        rs = [r for r in res if r["variant"] == v]; x = np.arange(len(rs))
        for k, (key, lab) in enumerate((("exp0", "0x costs"), ("exp1", "1x"), ("exp15", "1.5x"))):
            ax.bar(x + (k - 1) * 0.27, [r["oos"].get(key) or 0 for r in rs], 0.27, label=lab)
        ax.set_xticks(x); ax.set_xticklabels([r["inst"] for r in rs], fontsize=8); ax.axhline(0, color="k", lw=.6); ax.set_title(v, fontsize=9)
    axs[0].set_ylabel("avg R per trade, walk-forward OOS 2016-2021"); axs[0].legend(fontsize=8)
    fig.suptitle("ICT lower timeframes: what costs eat (zero cost vs realistic vs 1.5x)"); fig.tight_layout(); fig.savefig(OUT / "lower_tf_costs.png", dpi=110)
    n_total = len(GRID) * len(res)
    L = ["# ICT trend continuation: lower timeframes\n",
         f"Discovery and walk-forward use 2012-2021 only (4y train / 1y test, score = mean R − 1 SE, at least 30 train trades). There are {len(GRID)} configs per variant per market, "
         f"{n_total} in total; the deflated Sharpe counts all {len(GRID)*3} configs of each market. Costs are shown at 0x / 1x / 1.5x. Spreads use the Dukascopy year-month-hour model for EURUSD/GBPUSD/USDJPY "
         "and config defaults for XAUUSD/SPX500 (no model yet), with slippage on stop and time exits and commission.\n",
         "Kept: D1/H4 BOS trend, session BOS/MSS, FVG/ANY zone entries, stop beyond the swing, OB+FVG overlap as an optional confluence. Liquidity grab and killzone are off (they hurt before, and no variant needed them).\n",
         "## Walk-forward OOS 2016-2021 (selected configs)\n",
         "| Variant | Market | Trades/week | Win rate | Avg R 0x | Avg R 1x | Avg R 1.5x | PF 1x | Max DD (R) | Test years + | Cost % of risk | Deflated SR | 2022+ (weaker, 1.5x) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        a = r["oos"]; c = r.get("check_2022")
        L.append(f"| {r['variant'][:1]} | {r['inst']} | {f(a.get('per_week'))} | {f(a.get('wr'),1)} | {f(a.get('exp0'))} | {f(a.get('exp1'))} | {f(a.get('exp15'))} | {f(a.get('pf1'))} | {f(a.get('maxdd'))} | {a.get('years_pos','-')} | {f(a.get('cost_pct'))}% | {f(r['dsr'])} | "
                 + (f"{c['n']} tr, {f(c['exp15'])}R" if c else "no survivor") + " |")
    L += ["\n## Fixed baseline, no selection (H4 bias, FVG entry, no overlap filter, 2R), test years 2016-2021\n",
          "| Variant | Market | Trades/week | Win rate | Avg R 0x | Avg R 1x | Avg R 1.5x | PF 1x | Max DD | Years + | Cost % of risk |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        a = r["baseline"]
        L.append(f"| {r['variant'][:1]} | {r['inst']} | {f(a.get('per_week'))} | {f(a.get('wr'),1)} | {f(a.get('exp0'))} | {f(a.get('exp1'))} | {f(a.get('exp15'))} | {f(a.get('pf1'))} | {f(a.get('maxdd'))} | {a.get('years_pos','-')} | {f(a.get('cost_pct'))}% |")
    L.append("\n![costs](lower_tf_costs.png)\n")
    (OUT / "lower_tf.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    jobs = [(i, v) for v in VARIANTS for i in (INSTS[:1] if SMOKE else INSTS)]
    with Pool(2 if not SMOKE else 3) as p:
        res = p.map(run, jobs, chunksize=1)
    (OUT / "lower_tf_results.json").write_text(json.dumps([{k: v for k, v in r.items() if k not in ("oos_r15", "srs")} for r in res], indent=1, default=str))
    write(res)
