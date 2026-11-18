#!/usr/bin/env python
"""Time-pattern research. MAIN: intraday trend continuation (opening -> continuation -> closing phases + strategy).
SUPPORTING (lighter): hour / day-of-week / hour x day drift, time-of-day reversals, post-news drift.
Discovery and walk-forward on 2012-2021 only. 2022+ data was already seen in round 4, so the final 2022+ check
(carry configs / survivors only) is labelled WEAKER evidence and logged in reports/holdout_access_log.md.
Instruments: XAUUSD, EURUSD, GBPUSD, USDJPY, SPX500 (BTC dropped by boss). M15 bars (from M5 bid + spread).
Clock: FX/gold in London local time (DST-aware), SPX500 in New York local time. Trading day rolls at 17:00 New York.
  python scripts/time_patterns.py [--smoke]"""
import os, sys, json, math, itertools
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ.setdefault("FXBT_SPREAD_DIR", str(ROOT / "data" / "spread_r2"))
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import numpy as np, pandas as pd
from statistics import NormalDist
from session_sweep_round2 import deflated_sr

OUT = ROOT / "reports" / "time_patterns"
INSTS = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "SPX500"]
SMOKE = "--smoke" in sys.argv
ND = NormalDist()
M = lambda hh, mm=0: hh * 60 + mm
WD = ["Mon", "Tue", "Wed", "Thu", "Fri"]


def clock(inst):
    if inst == "SPX500":
        return dict(tz="America/New_York", T=[M(10), M(11)], exit=M(16), cutoff=M(15),
                    sig={"overnight (open->9:30)": (None, M(9, 30)), "cash 1st 30m": (M(9, 30), M(10)), "open->10:00": (None, M(10)), "open->11:00": (None, M(11))})
    return dict(tz="Europe/London", T=[M(9), M(11)], exit=M(17), cutoff=M(16),
                sig={"Asia (open->07:00)": (None, M(7)), "London 1st hour": (M(7), M(8)), "open->09:00": (None, M(9)), "open->11:00": (None, M(11)),
                     "NY 1st hour (13:30-14:30)": (M(13, 30), M(14, 30))})


def prep(inst):
    from fxbt import runner
    from fxbt.config import instruments
    ic = instruments()[inst]
    b = runner.get_bars(inst, "M5", "2012-01-01", None)
    m = b.resample("15min", label="left", closed="left").agg({"open": "first", "high": "max", "low": "min", "close": "last", "spread": "first"}).dropna()
    h1 = b[["high", "low"]].resample("1h").agg({"high": "max", "low": "min"}).dropna()
    atrh = (h1.high - h1.low).rolling(14).mean().shift(1)
    idx = m.index
    ny = idx.tz_convert("America/New_York")
    tdate = ((ny - pd.Timedelta(hours=17)).normalize() + pd.Timedelta(days=1)).tz_localize(None)
    lt = idx.tz_convert(clock(inst)["tz"])
    lm = (lt.hour * 60 + lt.minute).to_numpy().astype(int)
    lm = np.where(lt.tz_localize(None).normalize() < tdate, lm - 1440, lm)     # previous-evening bars -> negative minutes
    keep = tdate.weekday.to_numpy() < 5
    m, tdate, lm, idx = m[keep], tdate[keep], lm[keep], idx[keep]
    dix, days = pd.factorize(tdate)          # tdate is sorted -> codes are increasing
    first = np.r_[0, np.flatnonzero(np.diff(dix)) + 1]
    D = dict(inst=inst, idx=idx, o=m.open.to_numpy(), h=m.high.to_numpy(), l=m.low.to_numpy(), c=m.close.to_numpy(),
             sp=m.spread.fillna(0).to_numpy(), lm=lm, dix=dix, days=pd.DatetimeIndex(days), first=first,
             last=np.r_[first[1:], len(m)] - 1, atrh=atrh.reindex(idx.floor("h")).to_numpy(),
             slip=ic.get("slippage", 0.0), slip_pct=ic.get("slippage_pct", 0.0), comm=ic.get("commission_per_million", 0.0) / 1e6)
    D["key"] = D["dix"].astype(np.int64) * 10000 + (D["lm"] + 1440)
    o, h, l, c = D["o"], D["h"], D["l"], D["c"]
    O, C = o[D["first"]], c[D["last"]]
    Hd = np.maximum.reduceat(h, D["first"]); Ld = np.minimum.reduceat(l, D["first"])
    D.update(O=O, C=C, adr=pd.Series(Hd - Ld).rolling(14).mean().shift(1).to_numpy(),
             d1=np.sign(pd.Series(C).shift(1) - pd.Series(C).rolling(20).mean().shift(1)).fillna(0).to_numpy(),
             prevdir=np.sign(pd.Series(C - O).shift(1)).fillna(0).to_numpy(), year=D["days"].year.to_numpy(), wd=D["days"].weekday.to_numpy())
    D["ok"] = np.isfinite(D["adr"]) & (D["adr"] > 0)
    return D


def at(D, minute):
    n = len(D["days"])
    k = np.arange(n, dtype=np.int64) * 10000 + minute + 1440
    i = np.minimum(np.searchsorted(D["key"], k), len(D["o"]) - 1)
    return np.where(D["dix"][i] == np.arange(n), i, -1)


def px(D, minute):
    i = at(D, minute)
    return np.where(i >= 0, D["o"][np.maximum(i, 0)], np.nan), i


def slip(D, p, cm):
    return (D["slip"] + p * D["slip_pct"]) * cm


def trade(D, e, x, side, stop_d, tgt_r, cm):
    """enter at open of bar e, time-exit at open of bar x (x>e); stop/target checked on bars e..x-1 (both in one bar -> stop)."""
    o, h, l, sp = D["o"], D["h"], D["l"], D["sp"]
    ep = o[e] + sp[e] * cm + slip(D, o[e], cm) if side > 0 else o[e] - slip(D, o[e], cm)
    stop = ep - side * stop_d; tgt = ep + side * tgt_r * stop_d if tgt_r else None
    xp, xb = None, x
    for j in range(e, x):
        s_ = sp[j] * cm
        if side > 0:
            if l[j] <= stop: xp = min(o[j], stop) - slip(D, stop, cm); xb = j; break
            if tgt is not None and h[j] >= tgt: xp = max(o[j], tgt) if j > e else tgt; xb = j; break
        else:
            if h[j] + s_ >= stop: xp = max(o[j] + s_, stop) + slip(D, stop, cm); xb = j; break
            if tgt is not None and l[j] + s_ <= tgt: xp = min(o[j] + s_, tgt) if j > e else tgt; xb = j; break
    if xp is None:
        xp = o[x] - slip(D, o[x], cm) if side > 0 else o[x] + sp[x] * cm + slip(D, o[x], cm)
    return ((xp - ep) * side - D["comm"] * (ep + xp) * cm) / stop_d, xb


def stats(r, years=None, ndays=None):
    r = np.asarray(r, float)
    if len(r) == 0:
        return {"n": 0}
    cum = np.cumsum(r); dd = float(np.min(cum - np.maximum.accumulate(np.r_[0, cum])[1:]))
    neg = -r[r < 0].sum()
    out = {"n": int(len(r)), "wr": float((r > 0).mean()), "exp": float(r.mean()), "pf": float(r[r > 0].sum() / neg) if neg > 0 else None,
           "maxdd": dd, "sum": float(r.sum())}
    if ndays: out["per_week"] = len(r) / ndays * 5
    if years is not None:
        ys = pd.Series(r).groupby(np.asarray(years)).sum()
        out["years_pos"] = f"{int((ys > 0).sum())}/{len(ys)}"
    return out


# ------------------------------------------------------------------ MAIN: phases
def phases(D):
    ck = clock(D["inst"]); ok = D["ok"] & (D["year"] < 2022)
    O, C, adr, yr = D["O"], D["C"], D["adr"], D["year"]
    day = np.sign(C - O)
    res = {"opening": {}, "continuation": {}, "closing": {}}

    def rec(nm, s, ref, v):
        rest = np.sign(C - ref)
        v = v & (s != 0) & np.isfinite(ref) & (rest != 0)
        yh = pd.Series((s[v] == rest[v]).astype(float)).groupby(yr[v]).mean()
        res["opening"][nm] = {"n": int(v.sum()), "hold_day": float((s[v] == day[v]).mean()), "hold_rest": float((s[v] == rest[v]).mean()),
                              "years": f"{int((yh > 0.5).sum())}/{len(yh)}", "rest_move": float(np.mean(s[v] * (C[v] - ref[v]) / adr[v]))}
    for name, (a, bmin) in ck["sig"].items():
        pa = O if a is None else px(D, a)[0]
        pb, _ = px(D, bmin)
        rec(name, np.sign(pb - pa), pb, ok & np.isfinite(pa))
    rec("prior-day direction", D["prevdir"], O, ok.copy())
    rec("D1 trend (close vs SMA20)", D["d1"], O, ok.copy())
    for T in ck["T"]:
        pT, _ = px(D, T); s = np.sign(pT - O)
        rec(f"open->{T//60:02d}:00 & D1 agree", s, pT, ok & (s == D["d1"]))
        rec(f"open->{T//60:02d}:00 & prior-day agree", s, pT, ok & (s == D["prevdir"]))
    T = ck["T"][0]; pT, iT = px(D, T); s = np.sign(pT - O)
    v = ok & (s != 0) & np.isfinite(pT)
    fwd, fwd_pb = {}, {}
    for hh in range(T // 60, ck["exit"] // 60):
        ph_, _ = px(D, hh * 60)
        f = s * (C - ph_) / adr; pbm = s * (ph_ - pT) < 0; w = v & np.isfinite(ph_)
        fwd[f"{hh:02d}:00"] = float(np.nanmean(f[w])); fwd_pb[f"{hh:02d}:00"] = float(np.nanmean(f[w & pbm])) if (w & pbm).sum() > 30 else None
    mae, mfe, ext_t = [], [], []
    h, l, lm = D["h"], D["l"], D["lm"]
    for d in np.flatnonzero(v):
        a, z = iT[d], D["last"][d] + 1
        if a < 0 or z - a < 2: continue
        hs, ls = h[a:z], l[a:z]
        if s[d] > 0:
            mae.append((pT[d] - ls.min()) / adr[d]); mfe.append((hs.max() - pT[d]) / adr[d]); ext_t.append(lm[a + int(np.argmax(hs))])
        else:
            mae.append((hs.max() - pT[d]) / adr[d]); mfe.append((pT[d] - ls.min()) / adr[d]); ext_t.append(lm[a + int(np.argmin(ls))])
    et = pd.Series(ext_t) // 60
    res["continuation"] = {"bias": f"day open -> {T//60:02d}:00", "fwd": fwd, "fwd_pb": fwd_pb,
                           "mae_med": float(np.median(mae)), "mae_p75": float(np.percentile(mae, 75)), "mfe_med": float(np.median(mfe))}
    res["closing"] = {"ext_hour_share": {f"{int(k):02d}:00": float(x) for k, x in et.value_counts(normalize=True).sort_index().items() if k >= 0},
                      "ext_median": f"{int(np.median(ext_t))//60:02d}:{int(np.median(ext_t))%60:02d}"}
    return res


# ------------------------------------------------------------------ MAIN: trend-continuation strategy
def tc_grid(inst):
    return list(itertools.product(clock(inst)["T"], ["early", "early+d1", "d1"], [0.5, 1.0], [1.0, 1.5], [1.5, 0]))


def tc_run(D, cfg, cm, days_mask):
    T, br, k, smult, tg = cfg
    ck = clock(D["inst"])
    o, h, l, c, atrh = D["o"], D["h"], D["l"], D["c"], D["atrh"]
    pT, iT = px(D, T); iX = at(D, ck["exit"]); iC = at(D, ck["cutoff"])
    early = np.sign(pT - D["O"])
    rows = []
    for d in np.flatnonzero(days_mask & D["ok"]):
        a, x, cut = iT[d], iX[d], iC[d]
        if a < 0 or x < 0 or cut < 0 or x <= a: continue
        b = early[d] if br == "early" else D["d1"][d] if br == "d1" else (early[d] if early[d] == D["d1"][d] else 0)
        if b == 0: continue
        ext = o[a]; j = a; ntr = 0
        while j < cut and ntr < 2:
            ext = max(ext, h[j]) if b > 0 else min(ext, l[j])
            A = atrh[j]
            if np.isfinite(A) and A > 0:
                depth = (ext - l[j]) if b > 0 else (h[j] - ext)
                turn = (c[j] > o[j]) if b > 0 else (c[j] < o[j])
                if depth >= k * A and turn and j + 1 < x:
                    r, xb = trade(D, j + 1, x, b, smult * A, tg, cm)
                    rows.append((D["year"][d], d, r)); ntr += 1
                    j = xb + 1; ext = o[min(j, len(o) - 1)]; continue
            j += 1
    return np.array(rows, float).reshape(-1, 3)


def score(r):
    if len(r) < 100: return -np.inf
    return float(r.mean() - r.std(ddof=1) / math.sqrt(len(r)))


def run_inst(inst):
    D = prep(inst)
    pre = D["year"] < 2022
    out = {"phases": phases(D)}
    grid = tc_grid(inst)[: (4 if SMOKE else None)]
    res = {cfg: tc_run(D, cfg, 1.0, pre) for cfg in grid}
    ndays = lambda y0, y1: int(((D["year"] >= y0) & (D["year"] < y1) & D["ok"]).sum())
    picks, r1, r15, yrs, yrs15 = [], [], [], [], []
    for y in range(2016, 2022):
        sc = {cfg: score(r[(r[:, 0] >= y - 4) & (r[:, 0] < y), 2]) for cfg, r in res.items()}
        best = max(sc, key=sc.get)
        if not np.isfinite(sc[best]): picks.append((y, None)); continue
        picks.append((y, list(best)))
        a = res[best]; a = a[a[:, 0] == y]
        b = tc_run(D, best, 1.5, pre & (D["year"] == y))
        r1 += list(a[:, 2]); r15 += list(b[:, 2]); yrs += list(a[:, 0]); yrs15 += list(b[:, 0])
    srs = [r[:, 2].mean() / r[:, 2].std(ddof=1) for r in res.values() if len(r) > 2 and r[:, 2].std(ddof=1) > 0]
    tc = {"n_configs": len(grid), "picks": picks, "oos_x1": stats(r1, yrs, ndays(2016, 2022)), "oos_x15": stats(r15, yrs15, ndays(2016, 2022)),
          "dsr": deflated_sr(np.array(r15), srs)[0] if len(r15) > 10 else None, "curve": np.cumsum(r15).round(3).tolist()}
    sc = {cfg: score(r[(r[:, 0] >= 2018) & (r[:, 0] < 2022), 2]) for cfg, r in res.items()}
    carry = max(sc, key=sc.get); a = res[carry]
    tc.update(carry=list(carry), carry_x1=stats(a[:, 2], a[:, 0], ndays(2012, 2022)), carry_x15=stats(tc_run(D, carry, 1.5, pre)[:, 2]))
    out["tc"] = tc
    out["pat"] = patterns(D)
    return inst, out


# ------------------------------------------------------------------ SUPPORTING: lighter pattern scan
def patterns(D, lo=2012, hi=2022):
    ok = D["ok"] & (D["year"] >= lo) & (D["year"] < hi)
    adr, yr, wd = D["adr"], D["year"], D["wd"]
    hyp = []
    hp = {hh: px(D, hh * 60) for hh in range(0, 24)}
    for hh in range(0, 23):
        p0, i0 = hp[hh]; p1, i1 = hp[hh + 1]
        r = (p1 - p0) / adr; v = ok & np.isfinite(r) & (i0 >= 0) & (i1 > i0)
        hyp.append((f"hour {hh:02d}-{hh+1:02d} drift", r[v], yr[v], i0[v], i1[v], np.ones(v.sum())))
        for w, wn in enumerate(WD):
            vv = v & (wd == w)
            hyp.append((f"{wn} hour {hh:02d}-{hh+1:02d} drift", r[vv], yr[vv], i0[vv], i1[vv], np.ones(vv.sum())))
    dr = (D["C"] - D["O"]) / adr
    for w, wn in enumerate(WD):
        v = ok & (wd == w) & np.isfinite(dr)
        hyp.append((f"{wn} full-day drift", dr[v], yr[v], D["first"][v], D["last"][v], np.ones(v.sum())))
    revs = ({"London-open move (07-08) then 08-12": (M(7), M(8), M(12)), "into 4pm fix (15-16) then 16-18": (M(15), M(16), M(18)),
             "Asia (open->07) then 07-12": (None, M(7), M(12)), "London (07-12) then 13-17": (M(7), M(12), M(17))}
            if D["inst"] != "SPX500" else
            {"cash open (9:30-10) then 10-12": (M(9, 30), M(10), M(12)), "overnight then cash session": (None, M(9, 30), M(16)),
             "9:30-15 then last hour": (M(9, 30), M(15), M(16)), "10-12 then 12-14": (M(10), M(12), M(14))})
    for nm, (a, b, z) in revs.items():
        pa = D["O"] if a is None else px(D, a)[0]
        pb, ib = px(D, b); pz, iz = px(D, z)
        sa = np.sign(pb - pa); r = sa * (pz - pb) / adr
        v = ok & np.isfinite(r) & (sa != 0) & (ib >= 0) & (iz > ib)
        hyp.append((nm + " [+ = continuation, - = reversal]", r[v], yr[v], ib[v], iz[v], sa[v]))
    wk = pd.Series(D["days"]).dt.to_period("W").to_numpy()
    wopen = pd.Series(D["O"]).groupby(wk).transform("first").to_numpy()
    p12, i12 = px(D, M(12)); p16, i16 = px(D, M(16))
    sa = np.sign(p12 - wopen); r = sa * (p16 - p12) / adr
    v = ok & (wd == 4) & np.isfinite(r) & (sa != 0) & (i16 > i12) & (i12 >= 0)
    hyp.append(("Friday 12-16 vs week-to-date [+ = continuation, - = reversal]", r[v], yr[v], i12[v], i16[v], sa[v]))
    from fxbt import news as N
    cal = N.load_calendar()
    extra = {"EURUSD": [("ECB", "EUR")], "GBPUSD": [("BOE", "GBP")], "USDJPY": [("BOJ", "JPY")]}.get(D["inst"], [])
    utc = D["idx"].as_unit("ns").asi8
    for cat, cur in [("NFP", "USD"), ("CPI", "USD"), ("FOMC", "USD")] + extra:
        ev = cal[(cal.category == cat) & (cal.currency == cur)]
        ev = ev[(ev.time_utc.dt.year >= lo) & (ev.time_utc.dt.year < hi)]
        if not len(ev): continue
        t = ev.time_utc.dt.floor("15min").dt.tz_convert("UTC").astype("datetime64[ns, UTC]").astype("int64").to_numpy()
        i0 = np.searchsorted(utc, t)
        for m1 in (15, 30, 60):
            for m2 in (60, 180):
                ia = i0; ib = i0 + m1 // 15; iz = ib + m2 // 15
                g = iz < len(utc); ia, ib, iz = ia[g], ib[g], iz[g]
                dd = D["dix"][ia]; g2 = (D["dix"][iz] == dd) & ok[dd] & (utc[ia] - t[g] < 15 * 60 * 10**9)
                ia, ib, iz, dd = ia[g2], ib[g2], iz[g2], dd[g2]
                sa = np.sign(D["o"][ib] - D["o"][ia]); r = sa * (D["o"][iz] - D["o"][ib]) / adr[dd]
                v = sa != 0
                hyp.append((f"{cat} first {m1}m then next {m2}m [+ = continuation, - = reversal]", r[v], yr[dd][v], ib[v], iz[v], sa[v]))
    cost = float(np.nanmedian((D["sp"] + 2 * (D["slip"] + D["o"] * D["slip_pct"]) + 2 * D["comm"] * D["o"])[D["first"]] / adr))
    out = []
    for nm, r, y, i0, i1, sg in hyp:
        if len(r) < 30: continue
        mu, sd = float(np.mean(r)), float(np.std(r, ddof=1))
        t = mu / (sd / math.sqrt(len(r))) if sd > 0 else 0.0
        ys = pd.Series(r).groupby(y).mean()
        out.append({"name": nm, "n": len(r), "mean_adr": mu, "t": t, "p": 2 * (1 - ND.cdf(abs(t))), "years_same_sign": int((np.sign(ys) == np.sign(mu)).sum()),
                    "n_years": len(ys), "cost_adr": cost, "_obs": list(map(float, r)), "_trade": (list(map(int, i0)), list(map(int, i1)), list(map(float, sg)), list(map(int, y)))})
    return out


def pattern_trades(D, p, direction, cm, stop_adr=0.3):
    i0, i1, sg, y = p["_trade"]
    rows = []
    for a, z, s, yy in zip(i0, i1, sg, y):
        side = int(np.sign(s) * direction)
        A = D["adr"][D["dix"][a]]
        if side == 0 or z <= a or not np.isfinite(A): continue
        rows.append((yy, trade(D, a, z, side, stop_adr * A, 0, cm)[0]))
    return np.array(rows, float).reshape(-1, 2)


def main():
    insts = INSTS[:1] if SMOKE else INSTS
    with Pool(len(insts)) as pool:
        got = pool.map(run_inst, insts)
    R = {"inst": {}, "patterns": []}
    allp = []
    for inst, out in got:
        R["inst"][inst] = {k: v for k, v in out.items() if k != "pat"}
        for p in out["pat"]:
            p["inst"] = inst; allp.append(p)
    m = len(allp); ps = np.array([p["p"] for p in allp]); order = np.argsort(ps); thr = 0
    for rank, i in enumerate(order, 1):
        if ps[i] <= 0.05 * rank / m: thr = rank
    sig = set(order[:thr].tolist())
    for i, p in enumerate(allp):
        p["bh_sig"] = i in sig; p["bonf_sig"] = p["p"] <= 0.05 / m; p["consistent"] = p["years_same_sign"] >= 7
    R["n_pattern_hypotheses"] = m
    Ds = {}
    surv = [p for p in allp if p["bh_sig"] and p["consistent"]]
    for p in surv:
        D = Ds.setdefault(p["inst"], prep(p["inst"]))
        dirn = 1 if p["mean_adr"] > 0 else -1
        a1, a15 = pattern_trades(D, p, dirn, 1.0), pattern_trades(D, p, dirn, 1.5)
        nd = int(((D["year"] < 2022) & D["ok"]).sum())
        p["trade_x1"] = stats(a1[:, 1], a1[:, 0], nd); p["trade_x15"] = stats(a15[:, 1])
        obs = np.array(p["_obs"]); oy = np.array(p["_trade"][3]); wf1, wfy = [], []
        for y in range(2016, 2022):
            tr = obs[(oy >= y - 4) & (oy < y)]
            if len(tr) < 10: continue
            a = pattern_trades(D, p, 1 if tr.mean() > 0 else -1, 1.0); a = a[a[:, 0] == y]
            wf1 += list(a[:, 1]); wfy += list(a[:, 0])
        p["wf_oos_x1"] = stats(wf1, wfy)
        p["tradeable"] = bool(p["trade_x15"].get("exp", -1) > 0 and p["trade_x1"].get("exp", -1) > 0 and p["wf_oos_x1"].get("exp", -1) > 0)
    if not SMOKE:
        from fxbt import validation as V
        for inst, out in got:
            V.guard("2022-01-01", None, True, f"time-pattern research WEAKER 2022+ check (data already seen in round 4): {inst} trend-continuation carry + tradeable survivors")
            D = Ds.setdefault(inst, prep(inst))
            post = D["year"] >= 2022; nd = int((post & D["ok"]).sum())
            carry = tuple(out["tc"]["carry"])
            a1 = tc_run(D, carry, 1.0, post); a15 = tc_run(D, carry, 1.5, post)
            R["inst"][inst]["tc"]["check_x1"] = stats(a1[:, 2], a1[:, 0], nd); R["inst"][inst]["tc"]["check_x15"] = stats(a15[:, 2])
        for p in surv:
            if not p.get("tradeable"): continue
            D = Ds[p["inst"]]
            q = next((x for x in patterns(D, 2022, 2100) if x["name"] == p["name"]), None)
            if q:
                dirn = 1 if p["mean_adr"] > 0 else -1
                a1, a15 = pattern_trades(D, q, dirn, 1.0), pattern_trades(D, q, dirn, 1.5)
                p["check_x1"] = stats(a1[:, 1]); p["check_x15"] = stats(a15[:, 1])
    R["patterns"] = [{k: v for k, v in p.items() if k not in ("_trade", "_obs")} for p in allp]
    (OUT / "results.json").write_text(json.dumps(R, indent=1, default=str))
    write(R)


def write(R):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f = lambda v, p=False: "-" if v is None else (f"{v*100:.1f}%" if p else f"{v:.3f}" if isinstance(v, float) else str(v))
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for i, o in R["inst"].items():
        ax.plot(o["tc"]["curve"] or [0], label=i)
    ax.axhline(0, color="k", lw=.6); ax.set_xlabel("OOS trade #"); ax.set_ylabel("cum R, costs x1.5"); ax.legend()
    ax.set_title("Trend continuation: walk-forward OOS 2016-2021 (costs x1.5)"); fig.tight_layout(); fig.savefig(OUT / "trend_continuation_oos_cumR.png", dpi=110)
    fig, axs = plt.subplots(1, len(R["inst"]), figsize=(4 * len(R["inst"]), 4.2), squeeze=False)
    im = None
    for ax, inst in zip(axs[0], R["inst"]):
        Z = np.full((5, 23), np.nan)
        for p in R["patterns"]:
            if p["inst"] == inst and p["name"][:3] in WD and " hour " in p["name"]:
                Z[WD.index(p["name"][:3]), int(p["name"].split("hour ")[1][:2])] = p["t"]
        im = ax.imshow(Z, aspect="auto", cmap="RdBu_r", vmin=-4, vmax=4); ax.set_yticks(range(5)); ax.set_yticklabels(WD)
        ax.set_xticks(range(0, 23, 3)); ax.set_title(f"{inst} ({'NY' if inst == 'SPX500' else 'London'} hour)")
    fig.colorbar(im, ax=axs[0].tolist(), label="t-stat of hourly drift")
    fig.suptitle("Hour x weekday drift 2012-2021 (multiple-testing bar is about |t| > 4)"); fig.savefig(OUT / "hour_weekday_heatmap.png", dpi=100)
    L = ["# Intraday trend continuation (main) + time patterns (supporting)\n",
         "Discovery and walk-forward use 2012-2021 only. The 2022+ check is **weaker evidence** because that data was already seen in round 4. "
         "FX/gold are on London time and SPX on New York time; the trading day rolls at 17:00 New York. Costs are realistic (spread + slippage + commission) at x1 and x1.5. BTC is excluded.\n",
         "## Trend-continuation strategy: walk-forward OOS 2016-2021\n",
         "Rules: the bias is set at a fixed time T (day open to T direction, the D1 trend, or both agreeing). Entry is on an M15 pullback of at least k×ATR(H1) from the running extreme, "
         "followed by a bar closing back in the bias direction. The stop is s×ATR(H1). Exit at a 1.5R target or at a fixed time (17:00 London / 16:00 New York). "
         "Max 2 trades a day. There are 48 configs per market, selected by 4y-train/1y-test walk-forward scored by mean − 1 SE.\n",
         "| Market | Trades/week | Win rate | Exp R x1 | Exp R x1.5 | PF x1 | PF x1.5 | Max DD (R) | OOS years + | Deflated SR | 2022+ (weaker): trades/wk, WR, exp x1 / x1.5 |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, o in R["inst"].items():
        t = o["tc"]; a, b = t["oos_x1"], t["oos_x15"]; c1, c15 = t.get("check_x1", {}), t.get("check_x15", {})
        L.append(f"| {i} | {f(a.get('per_week'))} | {f(a.get('wr'),1)} | {f(a.get('exp'))} | {f(b.get('exp'))} | {f(a.get('pf'))} | {f(b.get('pf'))} | {f(a.get('maxdd'))} | {a.get('years_pos','-')} | {f(t['dsr'])} | {f(c1.get('per_week'))}, {f(c1.get('wr'),1)}, {f(c1.get('exp'))} / {f(c15.get('exp'))} |")
    L += ["\nThe carry config (best on 2018-2021) over 2012-2021 is in-sample, so its years-positive count is optimistic:\n"]
    for i, o in R["inst"].items():
        t = o["tc"]; a = t["carry_x1"]; cf = t["carry"]
        L.append(f"- {i}: T={cf[0]//60:02d}:{cf[0]%60:02d}, bias={cf[1]}, pullback {cf[2]}×ATR(H1), stop {cf[3]}×ATR(H1), {'1.5R target' if cf[4] else 'time exit'}: "
                 f"{f(a.get('per_week'))} trades/wk, WR {f(a.get('wr'),1)}, exp x1 {f(a.get('exp'))} / x1.5 {f(t['carry_x15'].get('exp'))}, PF {f(a.get('pf'))}, max DD {f(a.get('maxdd'))}R, years + {a.get('years_pos')}")
    L += ["\n## Phase statistics (2012-2021)\n", "### Opening: does the early direction hold?\n",
          "| Market | Signal | n | P(= day dir) | P(= rest-of-day dir) | Years rest > 50% | Rest-of-day move (ADR) |", "|---|---|---|---|---|---|---|"]
    for i, o in R["inst"].items():
        for nm, s in o["phases"]["opening"].items():
            L.append(f"| {i} | {nm} | {s['n']} | {f(s['hold_day'],1)} | {f(s['hold_rest'],1)} | {s['years']} | {s['rest_move']:+.3f} |")
    L.append("\nP(= day dir) is inflated because the early move is part of the day. P(= rest-of-day dir) is the number that matters for trading after the signal.\n\n### Continuation and closing\n")
    for i, o in R["inst"].items():
        c, cl = o["phases"]["continuation"], o["phases"]["closing"]
        best = sorted([(v, k) for k, v in c["fwd_pb"].items() if v is not None], reverse=True)[:3]
        top = sorted(cl["ext_hour_share"].items(), key=lambda kv: -kv[1])[:3]
        L.append(f"- **{i}** (bias = {c['bias']}): median pullback {c['mae_med']:.2f} ADR (75th pct {c['mae_p75']:.2f}); median continuation {c['mfe_med']:.2f} ADR. "
                 "Best pullback-entry hours (mean move to close, ADR): " + (", ".join(f"{k} {v:+.3f}" for v, k in best) or "-")
                 + ". The day's extreme in the bias direction most often forms at " + ", ".join(f"{k} ({v*100:.0f}%)" for k, v in top) + f"; median {cl['ext_median']}.")
    P = R["patterns"]; m = R["n_pattern_hypotheses"]
    real = [p for p in P if p["bh_sig"] and p["consistent"]]
    trd = [p for p in real if p.get("tradeable")]
    L += [f"\n## Supporting time patterns ({m} hypotheses; Benjamini-Hochberg FDR 5% + at least 7/10 years with the same sign)\n",
          f"Bonferroni survivors: {sum(p['bonf_sig'] for p in P)}. FDR + consistency survivors: {len(real)}. Trades use a fixed time window, a 0.3×ADR stop and a time exit.\n",
          "**Real and tradeable after costs:**" + (" none" if not trd else "")]
    for p in trd:
        a, b = p["trade_x1"], p["trade_x15"]; c1, c15 = p.get("check_x1", {}), p.get("check_x15", {})
        L.append(f"- {p['inst']}: {p['name']}. {f(a.get('per_week'))} trades/wk, WR {f(a.get('wr'),1)}, exp {f(a.get('exp'))} / {f(b.get('exp'))} (x1/x1.5), PF {f(a.get('pf'))}, "
                 f"max DD {f(a.get('maxdd'))}R, years + {a.get('years_pos')}, WF-OOS exp {f(p['wf_oos_x1'].get('exp'))}; 2022+ (weaker): {c1.get('n', 0)} trades, exp {f(c1.get('exp'))} / {f(c15.get('exp'))}")
    nt = [p for p in real if not p.get("tradeable")]
    L.append("\n**Statistically real but not tradeable after costs:**" + (" none" if not nt else ""))
    for p in nt[:15]:
        L.append(f"- {p['inst']}: {p['name']}. Mean {p['mean_adr']:+.4f} ADR vs cost about {p['cost_adr']:.4f} ADR, t={p['t']:.1f}, {p['years_same_sign']}/10 yrs; trade exp x1 {f(p['trade_x1'].get('exp'))}, WF-OOS {f(p['wf_oos_x1'].get('exp'))}")
    noise = sorted([p for p in P if not (p["bh_sig"] and p["consistent"])], key=lambda p: p["p"])[:8]
    L.append(f"\n**Noise:** {m - len(real)} of {m} failed FDR or year consistency. The strongest-looking ones that still failed:")
    for p in noise:
        L.append(f"- {p['inst']}: {p['name']} (t={p['t']:.1f}, {p['years_same_sign']}/10 yrs, FDR {'pass' if p['bh_sig'] else 'fail'})")
    L += ["\n![OOS](trend_continuation_oos_cumR.png)\n\n![heatmap](hour_weekday_heatmap.png)\n"]
    (OUT / "trend_continuation.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
