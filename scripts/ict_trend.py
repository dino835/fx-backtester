#!/usr/bin/env python
"""ICT-style intraday trend continuation (boss's spec, 18 Nov 2026). XAUUSD, EURUSD, GBPUSD, USDJPY, SPX500 (no BTC).
Discovery + walk-forward on 2012-2021 only (4y train / 1y test); costs x1 and x1.5; deflated Sharpe with the full config count.
Optional single 2022+ check for survivors only (labelled weaker evidence, logged).  python scripts/ict_trend.py [--smoke]

1 Trend: D1 and H4 market structure. Fractal swings (2 bars each side, used only after confirmation). A break of structure (BOS) is a
  close beyond the last confirmed, unbroken swing. Trend = +1/-1 when the last TWO BOS point the same way, else 0 (no trade).
2 Opening: inside the London (07:00-10:00 London) or New York (08:30-11:00 NY; SPX 09:30-12:00 NY) window, the first M15 BOS/MSS in the
  trend direction. Optional liquidity grab first: price took out the Asian range (London) / London-morning range (NY) or the prior hour.
3 Entry: limit order at the near edge of a zone left by the displacement leg: FVG, IFVG (an opposite FVG the leg closed through), OB
  (last opposite candle at the leg start), or ANY (nearest available). Valid until the entry deadline; cancelled if price closes beyond
  the stop or reaches the target first. Confluence count N (0-3) from: OB+FVG overlap, discount/premium vs prior-day range, killzone
  time of the BOS, entry inside an unfilled same-direction H1 FVG.
4 Exit: stop beyond the zone or the swing that started the leg (+0.1 ATR(H1), floor 0.5 ATR(H1)); target = 2R or next opposing
  liquidity (prior-day / Asia or London-morning / session extreme, nearest >= 1R, cap 4R); 50% off at 1R + stop to break-even;
  time exit at the session close (16:00 London / 16:00 NY). One setup per session -> max 2 trades a day (SPX 1).
Execution on M5 bid/ask bars (spread + slippage + commission); same-bar stop and target -> stop."""
import os, sys, json, math, itertools
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ.setdefault("FXBT_SPREAD_DIR", str(ROOT / "data" / "spread_r2"))
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import numpy as np, pandas as pd
from session_sweep_round2 import deflated_sr

OUT = ROOT / "reports" / "ict_trend"
INSTS = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "SPX500"]
SMOKE = "--smoke" in sys.argv
M = lambda hh, mm=0: hh * 60 + mm
ENTRIES, STOPS, TGTS = ["fvg", "ifvg", "ob", "any"], ["zone", "swing"], ["2R", "liq"]
BIAS, GRAB, NCONF = ["d1", "h4", "d1+h4"], [False, True], [0, 1, 2, 3]
CONFS = ["ob_fvg", "location", "killzone", "htf_fvg"]


def sessions(inst):
    if inst == "SPX500":
        return {"NY": dict(clk="N", win=(M(9, 30), M(12)), dl=M(14), ex=M(16), kz=(M(9, 30), M(11)), ref="lonam")}
    return {"London": dict(clk="L", win=(M(7), M(10)), dl=M(12), ex=M(16), kz=(M(7), M(9)), ref="asia"),
            "NY": dict(clk="N", win=(M(8, 30), M(11)), dl=M(13), ex=M(16), kz=(M(8, 30), M(10)), ref="lonam")}


def trend_of(o, h, l, c):
    """per-bar trend after the bar closes: +1/-1 if last two BOS agree, else 0. Swings confirmed 2 bars later."""
    n = len(c); tr = np.zeros(n); sh = sl = None; shb = slb = True; last = []
    for j in range(n):
        k = j - 2
        if k >= 2 and h[k] > max(h[k - 1], h[k - 2], h[k + 1], h[k + 2]): sh, shb = h[k], False
        if k >= 2 and l[k] < min(l[k - 1], l[k - 2], l[k + 1], l[k + 2]): sl, slb = l[k], False
        if sh is not None and not shb and c[j] > sh: last.append(1); shb = True
        if sl is not None and not slb and c[j] < sl: last.append(-1); slb = True
        if len(last) >= 2 and last[-1] == last[-2]: tr[j] = last[-1]
    return tr


def day_keys(idx, tz):
    ny = idx.tz_convert("America/New_York")
    tdate = ((ny - pd.Timedelta(hours=17)).normalize() + pd.Timedelta(days=1)).tz_localize(None)
    out = {}
    for nm, z in (("L", "Europe/London"), ("N", "America/New_York")):
        lt = idx.tz_convert(z); lm = (lt.hour * 60 + lt.minute).to_numpy().astype(int)
        out[nm] = np.where(lt.tz_localize(None).normalize() < tdate, lm - 1440, lm)
    return tdate, out


def prep(inst):
    from fxbt import runner
    from fxbt.config import instruments
    ic = instruments()[inst]
    b = runner.get_bars(inst, "M5", "2012-01-01", None)
    td5, lm5 = day_keys(b.index, None)
    k5 = td5.day_of_week.to_numpy() < 5
    b, td5, lm5 = b[k5], td5[k5], {k: v[k5] for k, v in lm5.items()}
    m = b.resample("15min").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    td15, lm15 = day_keys(m.index, None)
    k15 = td15.day_of_week.to_numpy() < 5
    m, td15, lm15 = m[k15], td15[k15], {k: v[k15] for k, v in lm15.items()}
    days = pd.DatetimeIndex(sorted(set(td5)))
    d5 = days.get_indexer(td5); d15 = days.get_indexer(td15)
    h1 = b.resample("1h").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    atr1 = (h1.high - h1.low).rolling(14).mean().shift(1)
    h4 = b.resample("4h").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    tr4 = trend_of(*(h4[k].to_numpy() for k in ("open", "high", "low", "close")))
    dd = b.groupby(td5).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last")).reindex(days)
    trd = trend_of(dd.o.to_numpy(), dd.h.to_numpy(), dd.l.to_numpy(), dd.c.to_numpy())
    t15c = m.index + pd.Timedelta(minutes=15)
    i4 = np.searchsorted((h4.index + pd.Timedelta(hours=4)).asi8, t15c.asi8, side="right") - 1
    D = dict(inst=inst, ic=ic, days=days, year=days.year.to_numpy(),
             o5=b.open.to_numpy(), h5=b.high.to_numpy(), l5=b.low.to_numpy(), c5=b.close.to_numpy(), sp5=b.spread.fillna(0).to_numpy(),
             t5=b.index.asi8, d5=d5, lm5=lm5,
             o=m.open.to_numpy(), h=m.high.to_numpy(), l=m.low.to_numpy(), c=m.close.to_numpy(), t15c=t15c.asi8, d15=d15, lm15=lm15,
             tr4=np.where(i4 >= 0, tr4[np.maximum(i4, 0)], 0), trd_prev=np.r_[0, trd[:-1]],
             pdh=np.r_[np.nan, dd.h.to_numpy()[:-1]], pdl=np.r_[np.nan, dd.l.to_numpy()[:-1]],
             atr=atr1.reindex(m.index.floor("h")).to_numpy(),
             phl=h1.low.shift(1).reindex(m.index.floor("h")).to_numpy(), phh=h1.high.shift(1).reindex(m.index.floor("h")).to_numpy(),
             h1t=(h1.index + pd.Timedelta(hours=1)).asi8, h1h=h1.high.to_numpy(), h1l=h1.low.to_numpy())
    # session reference ranges per day: Asia (00:00-07:00 London) and London morning (07:00-13:00 London)
    for nm, (a, z) in (("asia", (0, M(7))), ("lonam", (M(7), M(13)))):
        msk = (lm15["L"] >= a) & (lm15["L"] < z)
        g = pd.DataFrame({"d": d15[msk], "h": m.high.to_numpy()[msk], "l": m.low.to_numpy()[msk]}).groupby("d").agg(h=("h", "max"), l=("l", "min")).reindex(range(len(days)))
        D[nm + "_h"], D[nm + "_l"] = g.h.to_numpy(), g.l.to_numpy()
    # swings on M15 (confirmed 2 bars later): last confirmed swing high/low index at each bar
    h, l = D["h"], D["l"]; n = len(h)
    shm = np.zeros(n, bool); slm = np.zeros(n, bool)
    shm[2:-2] = (h[2:-2] > h[1:-3]) & (h[2:-2] > h[:-4]) & (h[2:-2] > h[3:-1]) & (h[2:-2] > h[4:])
    slm[2:-2] = (l[2:-2] < l[1:-3]) & (l[2:-2] < l[:-4]) & (l[2:-2] < l[3:-1]) & (l[2:-2] < l[4:])
    def last_conf(mask):
        a = np.full(n, -1); ks = np.flatnonzero(mask); a[np.minimum(ks + 2, n - 1)] = ks
        return pd.Series(a).replace(-1, np.nan).ffill().fillna(-1).astype(int).to_numpy()
    D["lsh"], D["lsl"] = last_conf(shm), last_conf(slm)
    # H1 FVG list (formation close time, dir, lo, hi)
    H, L = D["h1h"], D["h1l"]
    up = np.flatnonzero(L[2:] > H[:-2]); dn = np.flatnonzero(H[2:] < L[:-2])
    D["hfvg"] = sorted([(D["h1t"][k + 2], 1, H[k], L[k + 2]) for k in up] + [(D["h1t"][k + 2], -1, H[k + 2], L[k]) for k in dn])
    D["hfvg_t"] = np.array([x[0] for x in D["hfvg"]])
    return D


def first_at(lm, dix, ndays, minute):
    key = dix.astype(np.int64) * 10000 + lm + 1440
    k = np.arange(ndays, dtype=np.int64) * 10000 + minute + 1440
    i = np.minimum(np.searchsorted(key, k), len(lm) - 1)
    return np.where(dix[i] == np.arange(ndays), i, -1)


def find_setups(D):
    """one candidate per session x direction: first M15 BOS in that direction inside the window. Returns list of dicts."""
    o, h, l, c, n = D["o"], D["h"], D["l"], D["c"], len(D["c"])
    nd = len(D["days"]); out = []
    for sname, S in sessions(D["inst"]).items():
        lm = D["lm15"][S["clk"]]
        ws, we = first_at(lm, D["d15"], nd, S["win"][0]), first_at(lm, D["d15"], nd, S["win"][1])
        lm5 = D["lm5"][S["clk"]]
        dl5, ex5 = first_at(lm5, D["d5"], nd, S["dl"]), first_at(lm5, D["d5"], nd, S["ex"])
        for d in range(nd):
            a, z = ws[d], we[d]
            if a < 0 or z < 0 or z <= a or dl5[d] < 0 or ex5[d] < 0 or not np.isfinite(D["pdh"][d]): continue
            for side in (1, -1):
                for j in range(max(a, 30), z):
                    ks = D["lsh"][j] if side > 0 else D["lsl"][j]
                    if ks < 0: continue
                    lvl = h[ks] if side > 0 else l[ks]
                    seg = c[ks + 3:j]
                    if (side > 0 and c[j] > lvl and (len(seg) == 0 or seg.max() <= lvl)) or (side < 0 and c[j] < lvl and (len(seg) == 0 or seg.min() >= lvl)):
                        s = mk_setup(D, d, sname, S, side, j, ks, a, dl5[d], ex5[d])
                        if s: out.append(s)
                        break
    return out


def mk_setup(D, d, sname, S, side, j, ks, ws, dl5, ex5):
    o, h, l, c = D["o"], D["h"], D["l"], D["c"]
    A = D["atr"][j]
    if not np.isfinite(A) or A <= 0: return None
    lo = max(ks - 2, j - 24)
    leg0 = lo + int(np.argmin(l[lo:j + 1])) if side > 0 else lo + int(np.argmax(h[lo:j + 1]))
    legx = l[leg0] if side > 0 else h[leg0]
    zones = {}
    for m_ in range(j - 1, leg0, -1):            # FVG inside the leg (latest first), unfilled by j
        if m_ - 1 < 0: break
        if side > 0 and l[m_ + 1] > h[m_ - 1] and l[m_ + 1:j + 1].min() > h[m_ - 1]:
            zones["fvg"] = (h[m_ - 1], l[m_ + 1]); break
        if side < 0 and h[m_ + 1] < l[m_ - 1] and h[m_ + 1:j + 1].max() < l[m_ - 1]:
            zones["fvg"] = (h[m_ + 1], l[m_ - 1]); break
    for m_ in range(min(leg0 + 1, j - 1), max(leg0 - 6, 0), -1):   # OB: last opposite candle at the leg start
        if (side > 0 and c[m_] < o[m_]) or (side < 0 and c[m_] > o[m_]):
            zones["ob"] = (l[m_], h[m_]); break
    for m_ in range(j - 2, max(j - 26, 1), -1):  # IFVG: an opposite FVG that the leg closed through
        if side > 0 and h[m_ + 1] < l[m_ - 1] and c[m_ + 2:j + 1].max() > l[m_ - 1]:
            zones["ifvg"] = (h[m_ + 1], l[m_ - 1]); break
        if side < 0 and l[m_ + 1] > h[m_ - 1] and c[m_ + 2:j + 1].min() < h[m_ - 1]:
            zones["ifvg"] = (h[m_ - 1], l[m_ + 1]); break
    zones = {k: v for k, v in zones.items() if (side > 0 and v[1] < c[j]) or (side < 0 and v[0] > c[j])}
    if not zones: return None
    near = max(zones, key=lambda k: zones[k][1]) if side > 0 else min(zones, key=lambda k: zones[k][0])
    zones["any"] = zones[near]
    lm = D["lm15"][S["clk"]][j]
    ref_h, ref_l = D[S["ref"] + "_h"][d], D[S["ref"] + "_l"][d]
    seg_l, seg_h = l[ws:j + 1], h[ws:j + 1]
    if side > 0:
        grab = bool((np.isfinite(ref_l) and seg_l.min() < ref_l) or np.any(seg_l < D["phl"][ws:j + 1]))
    else:
        grab = bool((np.isfinite(ref_h) and seg_h.max() > ref_h) or np.any(seg_h > D["phh"][ws:j + 1]))
    mid = (D["pdh"][d] + D["pdl"][d]) / 2
    liq = [x for x in ([D["pdh"][d], ref_h, seg_h.max()] if side > 0 else [D["pdl"][d], ref_l, seg_l.min()]) if np.isfinite(x)]
    t_end = D["t15c"][j]; i5 = int(np.searchsorted(D["t5"], t_end))
    ent = {}
    for ek, (zl, zh) in zones.items():
        e = zh if side > 0 else zl
        hf = False
        k1 = np.searchsorted(D["hfvg_t"], t_end, side="right")
        for (tt, dr, flo, fhi) in D["hfvg"][max(0, k1 - 60):k1]:
            if dr == side and tt > t_end - 48 * 3600 * 10**9 and flo <= e <= fhi: hf = True; break
        conf = {"ob_fvg": "ob" in zones and "fvg" in zones and zones["ob"][0] <= zones["fvg"][1] and zones["fvg"][0] <= zones["ob"][1],
                "location": (e < mid) if side > 0 else (e > mid), "killzone": S["kz"][0] <= lm < S["kz"][1], "htf_fvg": hf}
        ent[ek] = dict(e=e, zone_stop=(zl if side > 0 else zh), conf=conf)
    return dict(d=d, year=int(D["year"][d]), sess=sname, side=side, i5=i5, dl5=dl5, ex5=ex5, A=A, legx=legx, liq=liq, grab=grab,
                trd=int(D["trd_prev"][d]), tr4=int(D["tr4"][j]), ent=ent)


def simulate(D, s, ek, stop_mode, tgt, cm):
    if ek not in s["ent"]: return None
    E = s["ent"][ek]; side, A = s["side"], s["A"]
    e = E["e"]; raw = (E["zone_stop"] if stop_mode == "zone" else s["legx"]) - side * 0.1 * A
    dist = max((e - raw) * side, 0.5 * A)
    if dist > 4 * A: return None
    stop = e - side * dist
    if tgt == "2R":
        tp = e + side * 2 * dist
    else:
        c_ = sorted([(x - e) * side for x in s["liq"] if (x - e) * side >= dist])
        tp = e + side * min(c_[0] if c_ else 2 * dist, 4 * dist)
    ic = D["ic"]; o5, h5, l5, sp5 = D["o5"], D["h5"], D["l5"], D["sp5"]
    slip = lambda p: (ic.get("slippage", 0.0) + p * ic.get("slippage_pct", 0.0)) * cm
    comm = ic.get("commission_per_million", 0.0) / 1e6 * cm
    i, dl, ex = s["i5"], s["dl5"], s["ex5"]
    if i >= ex: return None
    fill = None
    while i < min(dl, ex):
        sp = sp5[i] * cm
        if side > 0:
            if h5[i] >= tp: return None                       # ran to target without us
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
        adverse = lo_ <= st if side > 0 else hi_ >= st
        if adverse:
            px = (min(o5[j], st) - slip(st)) if side > 0 else (max(o5[j] + sp, st) + slip(st))
            rr += (0.5 if part else 1.0) * (px - fill) * side / risk; break
        fav = hi_ if side > 0 else lo_
        if not part and (fav - one) * side >= 0:
            rr += 0.5 * 1.0; part = True; st = fill
        if (fav - tp) * side >= 0:
            rr += (0.5 if part else 1.0) * (tp - fill) * side / risk; break
    else:
        px = (o5[ex] - slip(o5[ex])) if side > 0 else (o5[ex] + sp5[ex] * cm + slip(o5[ex]))
        rr += (0.5 if part else 1.0) * (px - fill) * side / risk
    rr -= comm * 2 * fill / risk
    cost = (sp5[i] * cm + slip(fill) + comm * 2 * fill) / risk
    return rr, cost


def configs():
    return list(itertools.product(BIAS, GRAB, ENTRIES, NCONF, STOPS, TGTS))


def run_inst(inst):
    D = prep(inst)
    S = find_setups(D)
    sims = {}
    for si, s in enumerate(S):
        for ek in s["ent"]:
            for sm in STOPS:
                for tg in TGTS:
                    r1 = simulate(D, s, ek, sm, tg, 1.0)
                    if r1 is None: continue
                    r15 = simulate(D, s, ek, sm, tg, 1.5)
                    sims[(si, ek, sm, tg)] = (r1[0], r15[0] if r15 else r1[0], r1[1])
    def trades(cfg, years=None):
        bias, grab, ek, N, sm, tg = cfg
        rows = []
        used = set()
        for si, s in enumerate(S):
            if years is not None and s["year"] not in years: continue
            b = s["trd"] if bias == "d1" else s["tr4"] if bias == "h4" else (s["trd"] if s["trd"] == s["tr4"] else 0)
            if b != s["side"] or (grab and not s["grab"]): continue
            if ek not in s["ent"] or sum(s["ent"][ek]["conf"].values()) < N: continue
            key = (si, ek, sm, tg)
            if key not in sims or (s["d"], s["sess"]) in used: continue
            used.add((s["d"], s["sess"]))
            rows.append((s["year"], s["d"], *sims[key]))
        return np.array(rows, float).reshape(-1, 5)
    cf = configs()[: (6 if SMOKE else None)]
    allt = {c: trades(c, set(range(2012, 2022))) for c in cf}
    nd = lambda y0, y1: int(((D["year"] >= y0) & (D["year"] < y1)).sum())
    def st(a, ndays=None):
        if len(a) == 0: return {"n": 0}
        r1, r15 = a[:, 2], a[:, 3]
        cum = np.cumsum(r1); dd = float(np.min(cum - np.maximum.accumulate(np.r_[0, cum])[1:]))
        pf = lambda r: float(r[r > 0].sum() / -r[r < 0].sum()) if (r < 0).any() else None
        ys = pd.Series(r1).groupby(a[:, 0]).sum()
        return {"n": len(a), "per_week": len(a) / ndays * 5 if ndays else None, "wr": float((r1 > 0).mean()), "exp1": float(r1.mean()), "exp15": float(r15.mean()),
                "pf1": pf(r1), "pf15": pf(r15), "maxdd": dd, "years_pos": f"{int((ys > 0).sum())}/{len(ys)}", "cost_pct_risk": float(np.median(a[:, 4]) * 100)}
    score = lambda a: float(a[:, 2].mean() - a[:, 2].std(ddof=1) / math.sqrt(len(a))) if len(a) >= 40 else -np.inf
    picks, oos = [], []
    for y in range(2016, 2022):
        sc = {c: score(a[(a[:, 0] >= y - 4) & (a[:, 0] < y)]) for c, a in allt.items()}
        b = max(sc, key=sc.get)
        if np.isfinite(sc[b]):
            picks.append((y, list(b))); a = allt[b]; oos.append(a[a[:, 0] == y])
        else:
            picks.append((y, None))
    O = np.vstack(oos) if oos else np.zeros((0, 5))
    srs = [a[:, 2].mean() / a[:, 2].std(ddof=1) for a in allt.values() if len(a) > 2 and a[:, 2].std(ddof=1) > 0]
    sc = {c: score(a[(a[:, 0] >= 2018) & (a[:, 0] < 2022)]) for c, a in allt.items()}
    carry = max(sc, key=sc.get)
    # attribution, OOS years 2016-2021: (a) marginal mean exp of all configs sharing an option value; (b) confluence present vs absent
    marg = {}
    for dim, vals in (("bias", BIAS), ("grab", GRAB), ("entry", ENTRIES), ("N", NCONF), ("stop", STOPS), ("target", TGTS)):
        k = ["bias", "grab", "entry", "N", "stop", "target"].index(dim)
        for v in vals:
            xs = [allt[c][allt[c][:, 0] >= 2016][:, 2] for c in cf if c[k] == v]
            xs = [x for x in xs if len(x) >= 20]
            marg[f"{dim}={v}"] = (float(np.mean([x.mean() for x in xs])) if xs else None, float(np.median([len(x) for x in xs])) if xs else 0)
    conf_split = {}
    for cname in CONFS:
        for ek in ENTRIES:
            pr, ab = [], []
            for si, s in enumerate(S):
                if s["year"] < 2016 or s["year"] > 2021 or ek not in s["ent"]: continue
                b = s["trd"] if s["trd"] == s["tr4"] else 0
                if b != s["side"]: continue
                key = (si, ek, "swing", "2R")
                if key in sims: (pr if s["ent"][ek]["conf"][cname] else ab).append(sims[key][0])
            conf_split[f"{cname}|{ek}"] = (float(np.mean(pr)) if pr else None, len(pr), float(np.mean(ab)) if ab else None, len(ab))
    ent_split = {}
    for ek in ENTRIES:
        a = trades(("d1+h4", False, ek, 0, "swing", "2R"), set(range(2016, 2022)))
        ent_split[ek] = st(a, nd(2016, 2022))
    out = {"n_setups": len(S), "n_configs": len(cf), "picks": picks, "oos": st(O, nd(2016, 2022)),
           "dsr": deflated_sr(O[:, 3], srs)[0] if len(O) > 10 else None, "curve": np.cumsum(O[:, 3]).round(3).tolist(),
           "carry": list(carry), "carry_is": st(allt[carry], nd(2012, 2022)), "marg": marg, "conf_split": conf_split, "entry_split": ent_split}
    if not SMOKE and out["oos"].get("exp15", -1) > 0:
        from fxbt import validation as V
        V.guard("2022-01-01", None, True, f"ICT trend-continuation WEAKER 2022+ check (survivor only, data already seen): {inst} carry {carry}")
        a = trades(carry, set(range(2022, 2100)))
        out["check_2022"] = st(a, int((D["year"] >= 2022).sum()))
    return inst, out


def write(R):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f = lambda v, p=False: "-" if v is None else (f"{v*100:.1f}%" if p else f"{v:.3f}" if isinstance(v, float) else str(v))
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for i, o in R.items(): ax.plot(o["curve"] or [0], label=i)
    ax.axhline(0, color="k", lw=.6); ax.set_xlabel("OOS trade #"); ax.set_ylabel("cum R, costs x1.5"); ax.legend()
    ax.set_title("ICT trend continuation: walk-forward OOS 2016-2021 (costs x1.5)"); fig.tight_layout(); fig.savefig(OUT / "ict_oos_cumR.png", dpi=110)
    keys = list(next(iter(R.values()))["marg"].keys())
    fig, ax = plt.subplots(figsize=(10, 5))
    w = 0.15
    for n_, (i, o) in enumerate(R.items()):
        ax.barh(np.arange(len(keys)) + n_ * w, [o["marg"][k][0] if o["marg"][k][0] is not None else 0 for k in keys], w, label=i)
    ax.set_yticks(np.arange(len(keys)) + 2 * w); ax.set_yticklabels(keys, fontsize=8); ax.axvline(0, color="k", lw=.6)
    ax.set_xlabel("mean exp R (x1) across configs with this option, OOS years 2016-2021"); ax.legend(fontsize=8); ax.set_title("Which options helped (right) or hurt (left)")
    fig.tight_layout(); fig.savefig(OUT / "ict_option_attribution.png", dpi=110)
    L = ["# ICT trend continuation: results\n",
         "Discovery and walk-forward use 2012-2021 only (4y train / 1y test, score = mean R − 1 SE, at least 40 train trades). Costs are realistic at x1 and x1.5. "
         f"{next(iter(R.values()))['n_configs']} configs per market are counted in the deflated Sharpe. The plain-English rules are in [rule_sheet.md](rule_sheet.md).\n",
         "## Walk-forward out-of-sample, 2016-2021\n",
         "| Market | Trades/week | Win rate | Avg R x1 | Avg R x1.5 | PF x1 | PF x1.5 | Max DD (R) | OOS years + | Cost % of risk (median) | Deflated SR | 2022+ (weaker) |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, o in R.items():
        a = o["oos"]; c = o.get("check_2022")
        L.append(f"| {i} | {f(a.get('per_week'))} | {f(a.get('wr'),1)} | {f(a.get('exp1'))} | {f(a.get('exp15'))} | {f(a.get('pf1'))} | {f(a.get('pf15'))} | {f(a.get('maxdd'))} | {a.get('years_pos','-')} | {f(a.get('cost_pct_risk'))}% | {f(o['dsr'])} | "
                 + (f"{c['n']} tr, WR {f(c['wr'],1)}, {f(c['exp1'])} / {f(c['exp15'])}" if c else "not run (no survivor)") + " |")
    L += ["\n## Best config per market (picked on 2018-2021) over 2012-2021: in-sample, optimistic\n"]
    for i, o in R.items():
        c, a = o["carry"], o["carry_is"]
        L.append(f"- {i}: bias {c[0]}, grab {'required' if c[1] else 'not required'}, entry {c[2].upper()}, confluences ≥ {c[3]}, stop {c[4]}, target {c[5]}: "
                 f"{f(a.get('per_week'))} trades/wk, WR {f(a.get('wr'),1)}, avg R {f(a.get('exp1'))} / {f(a.get('exp15'))}, PF {f(a.get('pf1'))}, max DD {f(a.get('maxdd'))}R, years + {a.get('years_pos')}")
    L += ["\n## Entry types: fixed baseline (D1+H4 bias, no grab, N=0, swing stop, 2R), OOS years 2016-2021\n", "| Market | FVG | IFVG | OB | ANY |", "|---|---|---|---|---|"]
    for i, o in R.items():
        L.append(f"| {i} | " + " | ".join(f"{o['entry_split'][e].get('n',0)} tr, WR {f(o['entry_split'][e].get('wr'),1)}, {f(o['entry_split'][e].get('exp1'))}R" for e in ENTRIES) + " |")
    L += ["\n## Confluence attribution, OOS years 2016-2021 (baseline trades split by whether each confluence was present)\n",
          "Avg R x1 with / without the confluence (trade counts in brackets), ANY-zone entry:\n", "| Market | " + " | ".join(CONFS) + " |", "|---|---|---|---|---|"]
    for i, o in R.items():
        cells = []
        for cn in CONFS:
            a, na, b, nb = o["conf_split"][f"{cn}|any"]
            cells.append(f"{f(a)} ({na}) / {f(b)} ({nb})")
        L.append(f"| {i} | " + " | ".join(cells) + " |")
    L += ["\n## Option attribution: mean OOS avg R (x1) across all configs using each option\n", "| Option | " + " | ".join(R) + " |", "|---|" + "---|" * len(R)]
    for k in keys:
        L.append(f"| {k} | " + " | ".join(f(R[i]["marg"][k][0]) for i in R) + " |")
    L += ["\n![OOS](ict_oos_cumR.png)\n\n![attribution](ict_option_attribution.png)\n"]
    (OUT / "results.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    insts = INSTS[:1] if SMOKE else INSTS
    with Pool(len(insts)) as p:
        R = dict(p.map(run_inst, insts))
    (OUT / "results.json").write_text(json.dumps(R, indent=1, default=str))
    write(R)
