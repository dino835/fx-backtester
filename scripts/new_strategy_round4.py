#!/usr/bin/env python
"""Round 4 PART 2: new intraday strategy families for frequency (1-2 trades/pair/day). TUNING WINDOW ONLY (2012-2021; BTC 2014-2021).

Families (liquidity sweep at the core; M5 bars, signal on bar close, entry at next bar open, no look-ahead):
  fade_hour  - first sweep of the PRIOR CLOCK HOUR high/low that closes back inside -> fade (mean reversion)
  fade_asia  - same on the Asian range (NY 19:00-02:00), traded NY 02:00-17:00
  fade_pd    - same on the previous trading day's high/low
  disp_hour  - sweep of prior-hour level, then within 6 bars a displacement bar (body >= 0.8 ATR) closing back inside -> go with it
  disp_asia  - same on the Asian range
  brk_hour   - contrast (no sweep): first close beyond prior-hour level with body >= 0.8 ATR -> breakout continuation
Targets 1R/1.5R/2R or session TWAP (fades); time stop 3h; stop beyond the sweep extreme +0.1 ATR (min 0.5 ATR);
skip if round-trip cost > 25% of risk.
Confluences from research/confluences.yaml: TWAP 1.5-sigma stretch, killzone (NY 02-05, 07-11:30), RSI(2) 10/90, TWAP+killzone.
Costs: bar spread (bid/ask), slippage, commission from config/instruments.yaml; x1.5 stress = same signals, 1.5x costs.
Conservative fills: stop and target in the same bar -> stop. One position at a time, max 6 trades/day.
Walk-forward 4y train / 1y test; score = mean R - 1 SE (>=100 train trades). Selection A = best score; selection B = best score
among configs with train trades/day >= 1.0 (the frequency target)."""
import os, sys, json, math, itertools
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ.setdefault("FXBT_SPREAD_DIR", str(ROOT / "data" / "spread_r2"))
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import numpy as np, pandas as pd
from session_sweep_round2 import deflated_sr, bdays

OUT = ROOT / "reports" / "new_strategy"
END = "2022-01-01"
INSTS = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "SPX500", "BTCUSD"]
MIN_TRAIN = 100
TSTOP = 36
FAMS = ["fade_hour", "fade_asia", "fade_pd", "disp_hour", "disp_asia", "brk_hour"]


def start_for(i):
    return "2014-01-01" if i == "BTCUSD" else "2012-01-01"


def grid():
    for fam in FAMS:
        tg = ["1R", "1.5R", "twap"] if fam.startswith("fade") else ["1R", "1.5R", "2R"]
        fl = ["none", "kz"] if fam == "brk_hour" else ["none", "twap", "kz", "rsi2", "twap+kz"]
        for t, f, hrs in itertools.product(tg, fl, ["active", "all"]):
            yield (fam, t, f, hrs)


def prep(inst):
    from fxbt import runner, validation as V
    from fxbt.config import instruments
    V.guard(start_for(inst), END, False, "round4 research")          # raises if we touch the hold-out
    b = runner.get_bars(inst, "M5", start_for(inst), END)
    assert b.index[-1] < pd.Timestamp(END, tz="UTC")
    ic = instruments()[inst]
    o, h, l, c = (b[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    sp = b["spread"].fillna(0).to_numpy(float)
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    atr = pd.Series(tr).ewm(span=14, adjust=False).mean().to_numpy()
    ny = b.index.tz_convert("America/New_York")
    nym = (ny.hour * 60 + ny.minute).to_numpy()
    day = pd.Series((ny - pd.Timedelta(hours=17)).normalize().tz_localize(None).asi8, index=b.index)
    hour = pd.Series(b.index.floor("h").asi8, index=b.index)
    H, Lo = pd.Series(h, index=b.index), pd.Series(l, index=b.index)
    # TWAP from the 17:00 NY roll + sigma of typical price
    tp = pd.Series((h + l + c) / 3, index=b.index)
    n = tp.groupby(day.values).cumcount() + 1
    s1 = tp.groupby(day.values).cumsum(); s2 = (tp ** 2).groupby(day.values).cumsum()
    twap = (s1 / n).to_numpy(); sig = np.sqrt(np.maximum((s2 / n).to_numpy() - twap ** 2, 0))
    z = np.where((n.to_numpy() >= 12) & (sig > 0), (c - twap) / np.where(sig > 0, sig, 1), 0.0)
    d = pd.Series(c).diff(); up = d.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
    rsi = (100 - 100 / (1 + up / dn.replace(0, np.nan))).fillna(50).to_numpy()
    # levels
    hh, hl = H.groupby(hour.values).max(), Lo.groupby(hour.values).min()
    ph, pl = hh.shift(1), hl.shift(1)
    lv = {"hour": (hour.map(ph).to_numpy(), hour.map(pl).to_numpy(), hour.to_numpy())}
    asia_m = (nym >= 19 * 60) | (nym < 120)
    ah = H[asia_m].groupby(day[asia_m].values).max(); al = Lo[asia_m].groupby(day[asia_m].values).min()
    ok = (nym >= 120) & (nym < 17 * 60)
    lv["asia"] = (np.where(ok, day.map(ah).to_numpy(), np.nan), np.where(ok, day.map(al).to_numpy(), np.nan), day.to_numpy())
    dh, dl = H.groupby(day.values).max().shift(1), Lo.groupby(day.values).min().shift(1)
    lv["pd"] = (day.map(dh).to_numpy(), day.map(dl).to_numpy(), day.to_numpy())
    return dict(idx=b.index, o=o, h=h, l=l, c=c, sp=sp, atr=atr, nym=nym, day=day.to_numpy(), twap=twap, z=z, rsi=rsi, lv=lv,
                slip=lambda px: ic.get("slippage", 0.0) + px * ic.get("slippage_pct", 0.0),
                comm=ic.get("commission_per_million", 0.0) / 1e6)


def first_in_group(mask, g):
    m = pd.Series(mask.astype(np.int64))
    return mask & (m.groupby(g).cumsum().to_numpy() == 1)


def signals(D, fam):
    """returns list of (i, side, stop) sorted by i; side +1 long / -1 short"""
    h, l, c, o, atr = D["h"], D["l"], D["c"], D["o"], D["atr"]
    kind, lvl = fam.split("_")
    LH, LL, G = D["lv"][lvl]
    out = []
    with np.errstate(invalid="ignore"):
        hi_t = first_in_group(np.nan_to_num(h > LH), G); lo_t = first_in_group(np.nan_to_num(l < LL), G)
        if kind == "fade":
            for i in np.flatnonzero(hi_t & (c < LH)):
                out.append((i, -1, h[i] + 0.1 * atr[i]))
            for i in np.flatnonzero(lo_t & (c > LL)):
                out.append((i, 1, l[i] - 0.1 * atr[i]))
        elif kind == "disp":
            body = c - o
            for j in np.flatnonzero(hi_t):
                for i in range(j + 1, min(j + 7, len(c))):
                    if G[i] != G[j]: break
                    if -body[i] >= 0.8 * atr[i] and c[i] < LH[j]:
                        out.append((i, -1, h[j:i + 1].max() + 0.1 * atr[i])); break
            for j in np.flatnonzero(lo_t):
                for i in range(j + 1, min(j + 7, len(c))):
                    if G[i] != G[j]: break
                    if body[i] >= 0.8 * atr[i] and c[i] > LL[j]:
                        out.append((i, 1, l[j:i + 1].min() - 0.1 * atr[i])); break
        else:  # brk
            body = c - o
            up = first_in_group(np.nan_to_num(c > LH), G) & (body >= 0.8 * atr)
            dn = first_in_group(np.nan_to_num(c < LL), G) & (-body >= 0.8 * atr)
            for i in np.flatnonzero(up): out.append((i, 1, l[i] - 0.1 * atr[i]))
            for i in np.flatnonzero(dn): out.append((i, -1, h[i] + 0.1 * atr[i]))
    out.sort()
    return out


def keep(D, i, side, filt, hrs):
    m = D["nym"][i]
    if hrs == "active" and not (120 <= m < 960): return False
    kz = (120 <= m < 300) or (420 <= m < 690)
    zz = D["z"][i] * -side            # >0 = stretched against the trade direction (good for fades)
    if "kz" in filt and not kz: return False
    if "twap" in filt and zz < 1.5: return False
    if filt == "rsi2" and not ((side < 0 and D["rsi"][i] >= 90) or (side > 0 and D["rsi"][i] <= 10)): return False
    return True


def sim(D, i, side, stop, tgt_mode, cm):
    o, h, l, c, sp = D["o"], D["h"], D["l"], D["c"], D["sp"]
    n = len(c); e = i + 1
    if e >= n: return None
    c0 = c[i]
    if abs(c0 - stop) < 0.5 * D["atr"][i]:
        stop = c0 - side * 0.5 * D["atr"][i]
    sl = D["slip"](o[e]) * cm
    ep = o[e] + sp[e] * cm + sl if side > 0 else o[e] - sl
    risk = (ep - stop) * side
    if risk <= 0: return None
    # spread_eats_risk_skip (catalog): skip when base round-trip cost > 25% of risk (decided at x1 so x1.5 keeps the same trades)
    base_cost = sp[e] + 2 * D["slip"](o[e]) + 2 * D["comm"] * o[e]
    if base_cost > 0.25 * (abs(o[e] - stop)): return None
    if tgt_mode == "twap":
        tgt = D["twap"][i]; rr = (tgt - ep) * side / risk
        if rr < 0.5: return None
        tgt = ep + side * min(rr, 3.0) * risk
    else:
        tgt = ep + side * float(tgt_mode[:-1]) * risk
    xp, xi = None, None
    for j in range(e, min(e + TSTOP, n)):
        if D["day"][j] != D["day"][i] and j > e:      # flat at the daily roll
            xp = (o[j] - D["slip"](o[j]) * cm) if side > 0 else (o[j] + sp[j] * cm + D["slip"](o[j]) * cm); xi = j; break
        s_ = sp[j] * cm
        if side > 0:
            if l[j] <= stop: xp = min(o[j], stop) - D["slip"](stop) * cm; xi = j; break
            if h[j] >= tgt: xp = max(o[j], tgt) if j > e else tgt; xi = j; break
        else:
            if h[j] + s_ >= stop: xp = max(o[j] + s_, stop) + D["slip"](stop) * cm; xi = j; break
            if l[j] + s_ <= tgt: xp = min(o[j] + s_, tgt) if j > e else tgt; xi = j; break
    if xp is None:
        j = min(e + TSTOP, n) - 1; xi = j
        xp = (c[j] - D["slip"](c[j]) * cm) if side > 0 else (c[j] + sp[j] * cm + D["slip"](c[j]) * cm)
    comm = D["comm"] * (ep + xp) * cm
    return ((xp - ep) * side - comm) / risk, xi


def run_inst(inst):
    D = prep(inst)
    sigs = {f: signals(D, f) for f in FAMS}
    res = {}
    yrs = D["idx"].year.to_numpy()
    for cfg in grid():
        fam, tg, filt, hrs = cfg
        last, cnt, rows = -1, {}, []
        for i, side, stop in sigs[fam]:
            if i <= last or not keep(D, i, side, filt, hrs): continue
            dk = D["day"][i]
            if cnt.get(dk, 0) >= 6: continue
            a = sim(D, i, side, stop, tg, 1.0)
            if a is None: continue
            b = sim(D, i, side, stop, tg, 1.5)
            last = a[1]; cnt[dk] = cnt.get(dk, 0) + 1
            rows.append((int(yrs[i]), int(dk), a[0], b[0] if b else a[0] - 0.5))
        res["|".join(cfg)] = np.array(rows, float).reshape(-1, 4)
    return inst, res


def st(a, start, end):
    if len(a) == 0:
        return {"trades": 0, "tpd": 0.0, "day_share": 0.0, "wr": None, "pf1": None, "pf15": None, "exp1": None, "exp15": None, "maxdd": 0.0}
    r1, r15 = a[:, 2], a[:, 3]; bd = bdays(start, end)
    def pf(r): neg = -r[r < 0].sum(); return float(r[r > 0].sum() / neg) if neg > 0 else float("inf")
    cum = np.cumsum(r1); dd = float(np.min(cum - np.maximum.accumulate(np.r_[0, cum])[1:]))
    return {"trades": len(a), "tpd": len(a) / bd, "day_share": min(len(np.unique(a[:, 1])) / bd, 1.0), "wr": float((r1 > 0).mean()),
            "pf1": pf(r1), "pf15": pf(r15), "exp1": float(r1.mean()), "exp15": float(r15.mean()), "maxdd": dd}


def score(a):
    if len(a) < MIN_TRAIN: return -np.inf
    r = a[:, 2]; return float(r.mean() - r.std(ddof=1) / math.sqrt(len(r)))


def main():
    with Pool(6) as p:
        allres = dict(p.map(run_inst, INSTS))
    R = {"n_configs": len(list(grid())), "inst": {}}
    for inst, res in allres.items():
        y0 = int(start_for(inst)[:4]) + 4
        yr = lambda a, a0, a1: a[(a[:, 0] >= a0) & (a[:, 0] < a1)]
        sel = {"A": [], "B": []}; picks = {"A": [], "B": []}
        for y in range(y0, 2022):
            tr = {k: yr(a, y - 4, y) for k, a in res.items()}
            sc = {k: score(a) for k, a in tr.items()}
            ka = max(sc, key=sc.get)
            fq = {k: v for k, v in sc.items() if len(tr[k]) / bdays(f"{y-4}-01-01", f"{y}-01-01") >= 1.0}
            kb = max(fq, key=fq.get) if fq else None
            for tag, k in (("A", ka), ("B", kb)):
                picks[tag].append((y, k, None if k is None or not np.isfinite(sc[k]) else round(sc[k], 4)))
                if k is not None and np.isfinite(sc[k]): sel[tag].append(yr(res[k], y, y + 1))
        s0, e0 = f"{y0}-01-01", END
        full = {k: st(a, start_for(inst), END) for k, a in res.items()}
        srs = [ (a[:, 2].mean() / a[:, 2].std(ddof=1)) if len(a) > 2 and a[:, 2].std(ddof=1) > 0 else None for a in res.values()]
        out = {"picks": picks, "families": {}}
        for tag in ("A", "B"):
            a = np.vstack(sel[tag]) if sel[tag] else np.zeros((0, 4))
            out[f"oos_{tag}"] = st(a, s0, e0)
            out[f"dsr_{tag}"] = deflated_sr(a[:, 3], srs)[0] if len(a) > 10 else None
            out[f"curve_{tag}"] = np.cumsum(a[:, 3]).round(3).tolist()
        for fam in FAMS:   # in-sample frontier (whole tuning window): most frequent config still positive at x1.5, and best exp
            ks = [k for k in full if k.startswith(fam + "|")]
            pos = [k for k in ks if full[k]["trades"] >= MIN_TRAIN and (full[k]["exp15"] or -9) > 0]
            best = max(ks, key=lambda k: full[k]["exp15"] if full[k]["trades"] >= MIN_TRAIN and full[k]["exp15"] is not None else -9)
            out["families"][fam] = {"best_exp15": [best, full[best]], "max_tpd_pos15": [max(pos, key=lambda k: full[k]["tpd"]), full[max(pos, key=lambda k: full[k]["tpd"])]] if pos else None,
                                    "max_tpd_any": max(full[k]["tpd"] for k in ks), "n_pos15": len(pos), "n": len(ks)}
        R["inst"][inst] = out
    (OUT / "round4_research.json").write_text(json.dumps(R, indent=1, default=str))
    write_md(R)


def write_md(R):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f = lambda v, p=False: "-" if v is None else (f"{v*100:.1f}%" if p else f"{v:.3f}" if isinstance(v, float) else str(v))
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for i, o in R["inst"].items():
        ax.plot(o["curve_B"] or [0], label=f"{i} (sel. B)")
    ax.axhline(0, color="k", lw=.6); ax.set_xlabel("OOS trade #"); ax.set_ylabel("cum R at x1.5 costs"); ax.legend(fontsize=8)
    ax.set_title("Round 4 research: walk-forward OOS, frequency-constrained selection (>=1 trade/day in train)"); fig.tight_layout()
    fig.savefig(OUT / "round4_research_oos_cumR.png", dpi=110)
    L = ["# Round 4: new strategy research (tuning window only, hold-out untouched)\n", (__doc__ or "").split("\n\n", 1)[1].replace("\n", "  \n") + "\n",
         f"{R['n_configs']} configs per instrument. OOS = stitched walk-forward test years 2016-2021 (BTC 2018-2021).\n"]
    for tag, name in (("A", "Selection A: best score, any frequency"), ("B", "Selection B: frequency target (train >= 1 trade/day)")):
        L += [f"\n## {name}\n", "| Inst | Trades | Trades/day | Days with trade | Win rate | PF x1 | PF x1.5 | Exp R x1 | Exp R x1.5 | Max DD (R) | Deflated SR |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        for i, o in R["inst"].items():
            s = o[f"oos_{tag}"]
            L.append(f"| {i} | {s['trades']} | {f(s['tpd'])} | {f(s['day_share'],1)} | {f(s['wr'],1)} | {f(s['pf1'])} | {f(s['pf15'])} | {f(s['exp1'])} | {f(s['exp15'])} | {f(s['maxdd'])} | {f(o[f'dsr_{tag}'])} |")
    L += ["\n## In-sample frontier per family (whole tuning window, optimistic): most frequent config still positive at x1.5\n",
          "| Inst | " + " | ".join(FAMS) + " |", "|---|" + "---|" * len(FAMS)]
    for i, o in R["inst"].items():
        cells = []
        for fam in FAMS:
            m = o["families"][fam]["max_tpd_pos15"]
            cells.append(f"{m[1]['tpd']:.2f}/d @ {m[1]['exp15']:+.3f}R" if m else f"none (max {o['families'][fam]['max_tpd_any']:.2f}/d)")
        L.append(f"| {i} | " + " | ".join(cells) + " |")
    L += ["\n## Walk-forward picks (selection B)\n"]
    for i, o in R["inst"].items():
        L.append(f"- {i}: " + "; ".join(f"{y}: {k}" for y, k, _ in o["picks"]["B"]))
    L.append("\n![OOS](round4_research_oos_cumR.png)\n")
    (OUT / "round4_research.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--smoke":
        D = prep("EURUSD")
        for fam in FAMS:
            s = signals(D, fam); print(fam, len(s))
        import time; t = time.time()
        rows = [sim(D, i, sd, stp, "1R", 1.0) for i, sd, stp in signals(D, "fade_hour")[:3000]]
        rr = np.array([r[0] for r in rows if r]); print("fade_hour 1R first3000 no-overlap-ignored exp", rr.mean(), (rr > 0).mean(), time.time() - t, "s")
    else:
        main()
