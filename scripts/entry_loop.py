#!/usr/bin/env python
"""Entry-signal loop (boss, 18 Nov 2026): NEW intraday entry families (not ICT / sweep) on XAUUSD, EURUSD, GBPUSD, USDJPY, SPX500.
DISCOVERY ONLY: bars clipped to [2012-01-01, 2022-01-01), hold-out guard locked. Spread models pinned (data/spread_pinned_entry:
Dukascopy year-month-hour models for EURUSD/GBPUSD/USDJPY; XAUUSD/SPX500 config default spread, as in all earlier discovery).
Families (rule sheets in reports/entry_loop/rule_sheets.md):
  orb   - opening-range breakout (London 07:00 / NY 08:00 for FX+gold, NY 09:30 cash open for SPX) with optional OR-compression filter
  vwap  - session-TWAP reversion after a >= k-sigma stretch (stretch-out or snap-back entry), target TWAP or 2R
  mom   - momentum ignition: range-expansion bar (>= k x ATR, close in the outer 25%), market or 50%-pullback limit entry
  asia  - Asian-range breakout at the London open (FX + gold only), optional narrow-range filter
Common management (lessons kept): skip if entry cost > 15% of risk (decided at 1x), 50% partial at 1R, break-even at 1.5R,
conservative fills (stop first when stop and target share a bar), flat at the session's time exit, one position at a time per config.
Walk-forward 4y/1y, test 2016-2021: each market picks its best train config per family each year (mean R - 1 SE, >= 30 trades)."""
import os, sys, json, math, itertools, hashlib
from pathlib import Path
from multiprocessing import Pool
from statistics import NormalDist
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ["FXBT_SPREAD_DIR"] = str(ROOT / "data" / "spread_pinned_entry")
os.environ.pop("FXBT_HOLDOUT_UNLOCK", None)
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import numpy as np, pandas as pd
from fxbt import runner, validation as V
from fxbt.artifacts import ensure_dirs
from ict_trend import day_keys, first_at, M
from session_sweep_round2 import deflated_sr

START, END = "2012-01-01", "2022-01-01"
OUT = ROOT / "reports" / "entry_loop"
RUNS = OUT / "runs"
REG = OUT / "trials.json"


def _ensure_out():
    ensure_dirs(OUT, RUNS)
INSTS = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "SPX500"]
FAMS = ["orb", "vwap", "mom", "asia"]
TEST_YEARS = list(range(2016, 2022)); CMS = (0.0, 1.0, 1.5)
BASE_P = dict(maxcost=0.15, part=0.5, part_at=1.0, be_at=1.5, align=None, stop_mult=1.0, tR=None, win=None, maxday=None, cheap=False, confirm=False, limonly=False, kscale=1.0, pull=0.5)
GRIDS = {"orb": list(itertools.product([30, 60], [False, True], ["opp", "mid"])),
         "vwap": list(itertools.product([2.0, 2.5], ["out", "back"], ["twap", "2R"])),
         "mom": list(itertools.product([2.0, 3.0], ["mkt", "lim"], [2.0, 3.0])),
         "asia": list(itertools.product(["opp", "mid"], [False, True], [2.0, 3.0]))}
COLS = ["year", "dts", "r0", "r1", "r15", "cost", "mfe", "cls", "sess", "hourN", "dow", "atrp", "er", "side", "riskatr"]
CLS = {0: "target", 1: "time exit", 2: "stopped before +0.5R", 3: "stopped +0.5..1R", 4: "reversed after +1R"}


def get_bars(inst):
    V.guard(START, END, False, "entry loop (discovery only)")
    b = runner.get_bars(inst, "M5", START, END)
    b = b[b.index < pd.Timestamp(END, tz="UTC")]
    assert b.index[-1] < pd.Timestamp(END, tz="UTC")
    return b


def prep(inst):
    from fxbt.config import instruments
    ic = instruments()[inst]
    b = get_bars(inst)
    td, lm = day_keys(b.index, None)
    k = td.day_of_week.to_numpy() < 5
    b, td, lm = b[k], td[k], {kk: v[k] for kk, v in lm.items()}
    days = pd.DatetimeIndex(sorted(set(td))); dix = days.get_indexer(td); nd = len(days)
    o, h, l, c = (b[x].to_numpy(float) for x in ("open", "high", "low", "close")); sp = b.spread.fillna(0).to_numpy(float)
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    atr = pd.Series(tr).ewm(span=14, adjust=False).mean().shift(1).bfill().to_numpy()
    g = pd.DataFrame({"d": dix, "h": h, "l": l, "c": c}).groupby("d").agg(h=("h", "max"), l=("l", "min"), c=("c", "last")).reindex(range(nd))
    dtr = np.maximum(g.h, g.c.shift(1)) - np.minimum(g.l, g.c.shift(1)); datr = dtr.rolling(14).mean()
    atrp = datr.rolling(252, min_periods=60).rank(pct=True).shift(1).to_numpy()
    er = (g.c.diff(20) / g.c.diff().abs().rolling(20).sum()).shift(1).to_numpy()
    # trailing "cheap hour" reference: median of the daily mean spread for this clock hour over the previous 250 trading days
    hr = b.index.hour.to_numpy()
    dh = pd.DataFrame({"d": dix, "hr": hr, "sp": sp}).groupby(["hr", "d"]).sp.mean()
    ref = dh.groupby(level=0, group_keys=False).apply(lambda x: x.rolling(250, min_periods=60).median().shift(1))
    spmed = ref.reindex(pd.MultiIndex.from_arrays([hr, dix])).to_numpy()
    return dict(inst=inst, ic=ic, o=o, h=h, l=l, c=c, sp=sp, atr=atr, spmed=spmed, dix=dix, nd=nd, days=days, lmL=lm["L"], lmN=lm["N"],
                year=days.year.to_numpy(), dow=days.day_of_week.to_numpy(), datr=datr.shift(1).to_numpy(), atrp=atrp, er=er,
                dts=days.asi8 if days.asi8.max() > 1e17 else days.asi8 * 1000)


def sessions(inst):
    if inst == "SPX500": return {"NY": dict(clk="N", start=M(9, 30), wend=M(13), ex=M(15, 55))}
    return {"London": dict(clk="L", start=M(7), wend=M(10, 30), ex=M(16)), "NY": dict(clk="N", start=M(8), wend=M(11, 30), ex=M(16))}


def fa(D, clk, minute):
    return first_at(D["lm" + clk], D["dix"], D["nd"], minute)


# ---------------- signals: list of dict(i, side, etype, lim, exp, stop, tgt, ex, sess) ----------------
def sig_orb(D, cfg):
    orlen, comp, sm = cfg; o, h, l, c = D["o"], D["h"], D["l"], D["c"]; out = []
    for sn, s in sessions(D["inst"]).items():
        A, Z, W, X = fa(D, s["clk"], s["start"]), fa(D, s["clk"], s["start"] + orlen), fa(D, s["clk"], s["wend"]), fa(D, s["clk"], s["ex"])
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
                    out.append(dict(i=j, side=side, etype="mkt", stop=stop, tgt=("R", 2.0), ex=x, sess=sn)); break
    return out


def win_mask(D, fam):
    lmN = D["lmN"] % 1440
    if D["inst"] in ("SPX500", "NAS100"): return (lmN >= M(9, 45)) & (lmN < M(15, 30))
    return (lmN >= M(2)) & (lmN < M(12))


def day_exit(D):
    ex = fa(D, "N", M(15, 55) if D["inst"] in ("SPX500", "NAS100") else M(16))
    return ex[D["dix"]]


def sess_of(D, i):
    m = D["lmN"][i] % 1440
    return "NY" if m >= M(8) else "London" if m >= M(2) else "Asia"


def sig_vwap(D, cfg):
    k, mode, tg = cfg; h, l, c, atr = D["h"], D["l"], D["c"], D["atr"]
    tp = (h + l + c) / 3; dix = D["dix"]
    if D["inst"] == "SPX500":
        live = (D["lmN"] % 1440) >= M(9, 30)
    else:
        live = np.ones(len(c), bool)
    grp = np.where(live, dix, -1)
    s = pd.DataFrame({"g": grp, "tp": np.where(live, tp, 0.0)})
    n = s.groupby("g").cumcount().to_numpy() + 1
    s1 = s.groupby("g").tp.cumsum().to_numpy(); s2 = (s.tp ** 2).groupby(s.g).cumsum().to_numpy()
    tw = s1 / n; sig = np.sqrt(np.maximum(s2 / n - tw ** 2, 0))
    z = np.where((n >= 12) & (sig > 0) & live, (c - tw) / np.where(sig > 0, sig, 1), 0.0)
    wm = win_mask(D, "vwap"); ex = day_exit(D); out = []
    zp = np.r_[0, z[:-1]]
    if mode == "out": cand = np.flatnonzero(wm & (np.abs(zp) < k) & (np.abs(z) >= k) & (dix == np.r_[-1, dix[:-1]]))
    else: cand = np.flatnonzero(wm & (np.abs(zp) >= k) & (np.abs(z) < k) & (np.sign(z) == np.sign(zp)) & (dix == np.r_[-1, dix[:-1]]))
    for i in cand:
        side = -1 if z[i] > 0 else 1
        if i < 6 or ex[i] <= i + 1: continue
        stop = h[i - 5:i + 1].max() + 0.25 * atr[i] if side < 0 else l[i - 5:i + 1].min() - 0.25 * atr[i]
        out.append(dict(i=i, side=side, etype="mkt", stop=stop, tgt=("px", tw[i]) if tg == "twap" else ("R", 2.0), ex=ex[i], sess=sess_of(D, i)))
    return out


def sig_mom(D, cfg):
    k, et, tR = cfg; o, h, l, c, atr = D["o"], D["h"], D["l"], D["c"], D["atr"]
    rng = h - l; pos = np.where(rng > 0, (c - l) / np.where(rng > 0, rng, 1), 0.5)
    wm = win_mask(D, "mom"); ex = day_exit(D); out = []
    up = wm & (rng >= k * atr) & (pos >= 0.75) & (c > o); dn = wm & (rng >= k * atr) & (pos <= 0.25) & (c < o)
    for i in np.flatnonzero(up | dn):
        side = 1 if up[i] else -1
        if ex[i] <= i + 1: continue
        stop = l[i] - 0.1 * atr[i] if side > 0 else h[i] + 0.1 * atr[i]
        sg = dict(i=i, side=side, etype=et, stop=stop, tgt=("R", tR), ex=ex[i], sess=sess_of(D, i))
        if et == "lim": sg["lim"] = (h[i] + l[i]) / 2; sg["exp"] = i + 7
        out.append(sg)
    return out


def sig_asia(D, cfg):
    if D["inst"] == "SPX500": return []
    sm, narrow, tR = cfg; h, l, c = D["h"], D["l"], D["c"]; out = []
    A, Z, W, X = fa(D, "N", M(19) - 1440), fa(D, "N", M(2)), fa(D, "N", M(5)), fa(D, "N", M(12))
    for d in range(D["nd"]):
        a, z, w, x = A[d], Z[d], W[d], X[d]
        if a < 0 or z <= a + 12 or w <= z or x <= w: continue
        hi, lo = h[a:z].max(), l[a:z].min()
        if narrow and not (hi - lo < 0.6 * D["datr"][d]): continue
        for j in range(z, w):
            side = 1 if c[j] > hi else -1 if c[j] < lo else 0
            if side:
                stop = (lo if side > 0 else hi) if sm == "opp" else (hi + lo) / 2
                out.append(dict(i=j, side=side, etype="mkt", stop=stop, tgt=("R", tR), ex=x, sess="London")); break
    return out


SIGF = {"orb": sig_orb, "vwap": sig_vwap, "mom": sig_mom, "asia": sig_asia}


def sim(D, s, P, cm):
    o, h, l, sp, ic = D["o"], D["h"], D["l"], D["sp"], D["ic"]
    side, i, ex = s["side"], s["i"], s["ex"]
    slip0 = lambda p: ic.get("slippage", 0.0) + p * ic.get("slippage_pct", 0.0); comm0 = ic.get("commission_per_million", 0.0) / 1e6
    slip = lambda p: slip0(p) * cm; comm = comm0 * cm
    if s["etype"] == "mkt":
        e0, j0 = o[i + 1], i + 1
    else:
        e0, j0 = s["lim"], None
    dist0 = (e0 - s["stop"]) * side
    if P["stop_mult"] != 1.0: dist0 *= P["stop_mult"]
    if dist0 <= 0 or dist0 < 0.3 * D["atr"][i]: return None
    stop = e0 - side * dist0
    if (sp[i] + 2 * slip0(e0) + 2 * comm0 * e0) / dist0 > P["maxcost"]: return None          # cost cap at 1x, same trades at every cm
    if s["etype"] == "mkt":
        fill = o[j0] + sp[j0] * cm + slip(o[j0]) if side > 0 else o[j0] - slip(o[j0])
    else:
        fill = None
        for j in range(i + 1, min(s["exp"], ex)):
            spj = sp[j] * cm
            if side > 0:
                if l[j] + spj <= e0: fill = min(e0, o[j] + spj); j0 = j; break
            else:
                if h[j] >= e0: fill = max(e0, o[j]); j0 = j; break
        if fill is None: return None
    risk = (fill - stop) * side
    if risk <= 0: return None
    if s["tgt"][0] == "R": tp = fill + side * (P["tR"] or s["tgt"][1]) * risk
    else:
        dpx = (s["tgt"][1] - e0) * side
        if dpx < 1.0 * dist0: return None
        tp = fill + side * min(dpx, P.get("tcap", 3) * dist0)
    pa, pf_ = P["part_at"], P["part"]
    rem, rr, st, mfe, part, be, cls, xi = 1.0, 0.0, stop, 0.0, False, False, 1, ex
    for j in range(j0, ex):
        spj = sp[j] * cm
        lo_, hi_ = (l[j], h[j]) if side > 0 else (l[j] + spj, h[j] + spj)
        if (lo_ <= st) if side > 0 else (hi_ >= st):
            px = (min(o[j], st) - slip(st)) if side > 0 else (max(o[j] + spj, st) + slip(st))
            rr += rem * (px - fill) * side / risk; cls = 2 if mfe < 0.5 else 3 if mfe < 1.0 else 4; xi = j; break
        fav = hi_ if side > 0 else lo_
        mfe = max(mfe, (fav - fill) * side / risk)
        if pf_ > 0 and not part and mfe >= pa: rr += pf_ * pa; rem -= pf_; part = True
        if P["be_at"] is not None and not be and mfe >= P["be_at"]: st = fill; be = True
        if (fav - tp) * side >= 0: rr += rem * (tp - fill) * side / risk; cls = 0; xi = j; break
    else:
        px = (o[ex] - slip(o[ex])) if side > 0 else (o[ex] + sp[ex] * cm + slip(o[ex]))
        rr += rem * (px - fill) * side / risk
    rr -= comm * 2 * fill / risk
    return rr, (sp[j0] * cm + slip(fill) + comm * 2 * fill) / risk, mfe, cls, xi, dist0 / D["atr"][i]


def pkey(P): return hashlib.md5(json.dumps(P, sort_keys=True).encode()).hexdigest()[:10]


def job(args):
    inst, fam, Ps = args
    D = prep(inst); res = {}
    sigs = {}
    SC = {"London": 0, "NY": 1, "Asia": 2}
    for P in Ps:
        cf = {}
        ks = P.get("kscale", 1.0) if fam == "mom" else 1.0
        for cfg in GRIDS[fam]:
            gcfg = (cfg[0] * ks, *cfg[1:]) if fam == "mom" else cfg
            if gcfg not in sigs: sigs[gcfg] = SIGF[fam](D, gcfg)
            S = sigs[gcfg]
            if P.get("limonly") and fam == "mom" and cfg[1] != "lim": continue
            rows, last, cnt, opens = [], -1, {}, []
            for s in S:
                if P.get("confirm") and s["etype"] == "mkt":          # one confirming close beyond the signal bar's close, enter a bar later
                    i0 = s["i"]
                    if i0 + 2 >= s["ex"] or not (D["c"][i0 + 1] - D["c"][i0]) * s["side"] > 0: continue
                    s = {**s, "i": i0 + 1}
                if fam == "mom" and s["etype"] == "lim" and P.get("pull", 0.5) != 0.5:
                    hb, lb = D["h"][s["i"]], D["l"][s["i"]]
                    s = {**s, "lim": hb - P["pull"] * (hb - lb) if s["side"] > 0 else lb + P["pull"] * (hb - lb)}
                if fam == "mom" and s["etype"] == "lim" and P.get("expb"):
                    s = {**s, "exp": s["i"] + 1 + P["expb"]}
                if P.get("cheap") and not (D["sp"][s["i"]] <= D["spmed"][s["i"]]): continue
                if P.get("maxconc"):                                   # portfolio loop it6: up to maxconc open positions per config
                    opens = [x for x in opens if x > s["i"]]
                    if len(opens) >= P["maxconc"]: continue
                elif s["i"] <= last: continue
                d = D["dix"][s["i"]]
                if P["maxday"] and cnt.get(d, 0) >= P["maxday"]: continue
                er = D["er"][d] * s["side"]
                if P["align"] == "with" and not er > 0: continue
                if P["align"] == "against" and not er < 0: continue
                r1 = sim(D, s, P, 1.0)
                if r1 is None: continue
                r0, r15 = sim(D, s, P, 0.0), sim(D, s, P, 1.5)
                if r0 is None or r15 is None: continue
                last = r1[4]; cnt[d] = cnt.get(d, 0) + 1; opens.append(r1[4])
                rows.append((D["year"][d], D["dts"][d], r0[0], r1[0], r15[0], r1[1], r1[2], r1[3], SC[s["sess"]], (D["lmN"][s["i"]] % 1440) // 60,
                             D["dow"][d], D["atrp"][d], er, s["side"], r1[5]))
            cf[cfg] = np.array(rows, float).reshape(-1, len(COLS))
        res[pkey(P)] = cf
    return inst, fam, res


BUCKETS = {
    "sess": lambda df: df.sess.map({0: "London", 1: "NY", 2: "Asia"}),
    "hourN": lambda df: df.hourN.astype(int).astype(str),
    "dow": lambda df: df.dow.astype(int).map(dict(enumerate(["Mon", "Tue", "Wed", "Thu", "Fri"]))),
    "atrq": lambda df: pd.cut(df.atrp, [-.01, .2, .4, .6, .8, 1.01], labels=["q1", "q2", "q3", "q4", "q5"]).astype(str),
    "erb": lambda df: pd.cut(df.er, [-9, -0.1, 0.1, 0.3, 9], labels=["against", "flat", "mild", "strong"]).astype(str),
    "costb": lambda df: pd.cut(df.cost, [-1, .05, .10, .15, 99], labels=["<5%", "5-10%", "10-15%", ">15%"]).astype(str),
    "inst": lambda df: df.inst, "inst_sess": lambda df: df.inst + "|" + df.sess.map({0: "London", 1: "NY", 2: "Asia"}),
    "riskb": lambda df: pd.cut(df.riskatr, [0, 1, 2, 4, 1e9], labels=["<1 ATR", "1-2 ATR", "2-4 ATR", ">4 ATR"]).astype(str),
}


def evaluate(R, fam, filters):
    frames = {inst: {cfg: (lambda df: df.assign(inst=inst, cfg="|".join(map(str, cfg))))(pd.DataFrame(a, columns=COLS)) for cfg, a in cf.items()}
              for inst, cf in R.items()}
    keep = {}
    if filters:
        # all configs' trades, equal weight per config (no de-duplication: a dedupe on trade fields drops identical losers but keeps
        # target-dependent winners, which biased the first it2/it3 run upward). Count is scaled to unique trades by the configs per market.
        allu = pd.concat([df for cf in frames.values() for df in cf.values()])
        ncfg = len(GRIDS[fam])
        for fi, f in enumerate(filters):
            for y in TEST_YEARS:
                tr = allu[(allu.year >= y - 4) & (allu.year < y)]
                g = tr.groupby(BUCKETS[f](tr)).r1.agg(["mean", "count"])
                keep[(fi, y)] = set(g.index[(g["count"] / ncfg >= 100) & (g["mean"] > 0)])
    def filt(df, y):
        m = np.ones(len(df), bool)
        for fi, f in enumerate(filters): m &= BUCKETS[f](df).isin(keep[(fi, y)]).to_numpy()
        return df[m]
    oos, picks, srs = [], [], []
    for inst, cands in frames.items():
        for y in TEST_YEARS:
            best, bs = None, -np.inf
            for cfg, df in cands.items():
                t = filt(df[(df.year >= y - 4) & (df.year < y)], y)
                if len(t) < 30: continue
                sc = t.r1.mean() - t.r1.std(ddof=1) / math.sqrt(len(t))
                if sc > bs: best, bs = cfg, sc
            picks.append((inst, y, None if best is None else "|".join(map(str, best))))
            if best is not None: d = cands[best]; oos.append(filt(d[d.year == y], y))
        for cfg, df in cands.items():
            t = pd.concat([filt(df[df.year == y], y) for y in TEST_YEARS]) if len(df) else df
            if len(t) > 2 and t.r1.std(ddof=1) > 0: srs.append(float(t.r1.mean() / t.r1.std(ddof=1)))
    O = pd.concat(oos, ignore_index=True) if oos else pd.DataFrame(columns=COLS + ["inst"])
    return O, picks, srs


def metrics(O, nmk):
    if len(O) == 0: return {"n": 0}
    O = O.sort_values("dts"); r1 = O.r1.to_numpy()
    cum = np.cumsum(r1); dd = float(np.min(cum - np.maximum.accumulate(np.r_[0, cum])[1:]))
    weeks = len(pd.bdate_range("2016-01-01", "2021-12-31")) / 5
    yr = O.groupby("year").r1.agg(["mean", "sum"])
    t = r1.mean() / (r1.std(ddof=1) / math.sqrt(len(r1))) if len(r1) > 2 else 0
    return {"n": int(len(O)), "per_week_per_pair": len(O) / weeks / nmk, "wr": float((r1 > 0).mean()), "exp0": float(O.r0.mean()), "exp1": float(r1.mean()),
            "exp15": float(O.r15.mean()), "pf1": float(r1[r1 > 0].sum() / -r1[r1 < 0].sum()) if (r1 < 0).any() else None, "maxdd": dd,
            "years_pos": int((yr["sum"] > 0).sum()), "n_years": int(len(yr)), "yearly_exp1": {int(k): float(v) for k, v in yr["mean"].items()},
            "cost_pct": float(O.cost.mean() * 100), "p_one_sided": float(1 - NormalDist().cdf(t)),
            "per_mkt": {i: {"n": int((O.inst == i).sum()), "exp1": float(O[O.inst == i].r1.mean()) if (O.inst == i).any() else None} for i in INSTS}}


def bh(ps, q=0.10):
    ps = np.asarray(ps); n = len(ps); o = np.argsort(ps); thr = np.zeros(n, bool)
    k = [i for i in range(n) if ps[o[i]] <= q * (i + 1) / n]
    if k: thr[o[:max(k) + 1]] = True
    return thr


def run_cands(tag, cands, save=False):
    """cands: list of dict(name, fam, P (full), filters). Returns results list."""
    jobs = {}
    for c in cands:
        for fam in c["fam"].split("+"):
            for inst in INSTS:
                if fam == "asia" and inst == "SPX500": continue
                jobs.setdefault((inst, fam), [])
                if c["P"] not in jobs[(inst, fam)]: jobs[(inst, fam)].append(c["P"])
    with Pool(4) as p:
        out = p.map(job, [(i, f, Ps) for (i, f), Ps in jobs.items()], chunksize=1)
    RR = {}
    for inst, fam, res in out:
        for pk, cf in res.items(): RR.setdefault((fam, pk), {})[inst] = cf
    reg = json.loads(REG.read_text()) if REG.exists() else []
    results = []
    for c in cands:
        Os, picks, srs = [], [], []
        for fam in c["fam"].split("+"):              # a portfolio = each family selected on its own, OOS trades pooled
            R = RR[(fam, pkey(c["P"]))]
            O1, p1, s1 = evaluate(R, fam, c["filters"]); Os.append(O1.assign(fam=fam)); picks += p1; srs += s1
        O = pd.concat(Os, ignore_index=True)
        m = metrics(O, len(INSTS))
        if not c.get("is_ref"): reg.append({"tag": tag, "cand": c["name"], "srs": srs, "p": m.get("p_one_sided", 1.0)})
        results.append({**{k: v for k, v in c.items()}, "metrics": m, "picks": picks, "r1": O.r1.tolist() if len(O) else []})
        if save: O.to_pickle(ROOT / "data" / f"entry_oos_{tag}_{c['name'].split(':')[0].strip()}.pkl")
    allsrs = [x for r in reg for x in r["srs"]]; sig = bh([r["p"] for r in reg])
    for r, s in zip(reg, sig): r["bh_sig"] = bool(s)
    REG.write_text(json.dumps(reg))
    for r in results:
        r["metrics"]["dsr"] = deflated_sr(np.array(r["r1"]), allsrs)[0] if len(r["r1"]) > 10 else None
        r["metrics"]["n_trials_total"] = len(allsrs); r["metrics"]["n_candidates_total"] = len(reg); r["metrics"]["bh_sig_total"] = int(sig.sum())
    return results


def fmt_table(results, ref=None):
    f = lambda v: "-" if v is None else f"{v:+.3f}" if isinstance(v, float) else str(v)
    L = ["| candidate | n | tr/wk/pair | WR | R0 | R1 | R1.5 | PF1 | maxDD | yrs+ | yrs≥ref | cost% | DSR | keep? |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        m = r["metrics"]
        if not m.get("n"): L.append(f"| {r['name']} | 0 |"); continue
        L.append(f"| {r['name']} | {m['n']} | {m['per_week_per_pair']:.2f} | {m['wr']*100:.0f}% | {f(m['exp0'])} | {f(m['exp1'])} | {f(m['exp15'])} | {m['pf1']:.2f} | {m['maxdd']:.1f} | "
                 f"{m['years_pos']}/{m['n_years']} | {r.get('years_hold','-')} | {m['cost_pct']:.1f} | {f(m['dsr'])} | {r.get('keep','-')} |")
    return L


def cmd_base():
    cands = [{"name": f"{fam}: baseline", "fam": fam, "P": dict(BASE_P), "filters": []} for fam in FAMS]
    res = run_cands("baseline", cands, save=True)
    for r in res: r.pop("r1")
    (RUNS / "baseline.json").write_text(json.dumps(res, indent=1, default=str))
    print("\n".join(fmt_table(res)), flush=True)
    for r in res: print(r["name"], {k: v["exp1"] for k, v in r["metrics"]["per_mkt"].items()})


def table(df, key, label):
    yrs = df.groupby([key, "year"]).r1.sum().unstack()
    t = pd.DataFrame({"n": df.groupby(key).r1.size(), "WR": df.groupby(key).r1.apply(lambda r: (r > 0).mean()), "R0": df.groupby(key).r0.mean(),
                      "R1": df.groupby(key).r1.mean(), "R15": df.groupby(key).r15.mean(), "sum": df.groupby(key).r1.sum(),
                      "yp": yrs.gt(0).sum(axis=1), "ny": yrs.notna().sum(axis=1)})
    L = [f"\n**By {label}**\n", "| bucket | n | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |", "|---|---|---|---|---|---|---|---|"]
    for k, r in t.iterrows():
        flag = " **WIN**" if r.n >= 100 and r.R1 > 0 and r.yp >= 4 else ""
        L.append(f"| {k}{flag} | {int(r.n)} | {r.WR*100:.0f}% | {r.R0:+.3f} | {r.R1:+.3f} | {r.R15:+.3f} | {r['sum']:+.1f} | {int(r.yp)}/{int(r.ny)} |")
    return L, t


def cmd_diag():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    base = {r["fam"]: r["metrics"] for r in json.loads((RUNS / "baseline.json").read_text())}
    L = ["# Entry-signal loop: baseline diagnosis (discovery 2012-2021, walk-forward OOS 2016-2021)\n",
         "Each family: 8 configs per market, best train config picked per market per year; OOS trades pooled over markets. "
         "**WIN** = n >= 100, avg R > 0 at 1x, positive in >= 4 of 6 years (descriptive only; iterations re-learn any filter on train windows).\n"]
    fig, axs = plt.subplots(2, 2, figsize=(13, 8.5)); axs = axs.ravel()
    for k, fam in enumerate(FAMS):
        O = pd.read_pickle(ROOT / "data" / f"entry_oos_baseline_{fam}.pkl"); m = base[fam]
        O["exit"] = O.cls.astype(int).map(CLS)
        for b in ("sess", "atrq", "erb", "costb", "riskb", "dow"): O[b + "_b"] = BUCKETS[b](O)
        O["hour_b"] = O.hourN.astype(int)
        L += [f"\n## {fam}: {m['n']} trades, {m['per_week_per_pair']:.2f}/week/pair, avg R {m['exp0']:+.3f} (0x) {m['exp1']:+.3f} (1x) {m['exp15']:+.3f} (1.5x), "
              f"PF {m['pf1']:.2f}, max DD {m['maxdd']:.1f}R, years + {m['years_pos']}/6\n",
              "Loss budget (1x): " + "; ".join(f"{e}: {g.r1.sum():+.0f}R" for e, g in O.groupby("exit")) + f"; costs alone {(O.r1 - O.r0).sum():+.0f}R.\n"]
        for key, lab in (("exit", "how the trade died"), ("costb_b", "cost % of risk"), ("riskb_b", "stop distance in M5 ATR"), ("inst", "market"),
                         ("sess_b", "session"), ("hour_b", "NY hour"), ("dow_b", "day of week"), ("atrq_b", "D1 ATR percentile"),
                         ("erb_b", "trend strength (D1 ER signed with trade)")):
            L += table(O, key, lab)[0]
        t = table(O, "erb_b", "")[1].reindex(["against", "flat", "mild", "strong"])
        x = np.arange(len(t)); ax = axs[k]
        ax.bar(x - 0.2, t.R0, 0.4, label="0x"); ax.bar(x + 0.2, t.R1, 0.4, label="1x"); ax.axhline(0, color="k", lw=.6)
        ax.set_xticks(x); ax.set_xticklabels(t.index, fontsize=8); ax.set_title(f"{fam}: avg R by D1 trend alignment (n={m['n']})", fontsize=9)
    axs[0].legend(fontsize=8); fig.suptitle("Entry families, WF OOS 2016-2021: avg R per trade by trend alignment, before/after costs")
    fig.tight_layout(); fig.savefig(OUT / "diagnosis.png", dpi=110)
    L.append("\n![diagnosis](diagnosis.png)\n")
    (OUT / "diagnosis.md").write_text("\n".join(L)); print("\n".join(L[:3]))


def cmd_loop(path):
    spec = json.loads(Path(path).read_text())
    stf = OUT / "state.json"
    st = json.loads(stf.read_text()) if stf.exists() else {"fam": spec["fam"], "P": dict(BASE_P), "filters": [], "ledger": []}
    done = {e["tag"] for e in st["ledger"]}
    for it in spec["iterations"]:
        if it["tag"] in done: continue
        ref = {"name": "reference (current best)", "fam": st["fam"], "P": st["P"], "filters": st["filters"], "is_ref": True}
        cands = [ref] + [{"name": c["name"], "fam": c.get("fam", st["fam"]), "P": {**st["P"], **c.get("P", {})},
                          "filters": c["Fset"] if "Fset" in c else st["filters"] + c.get("filters", [])} for c in it["cands"]]
        res = run_cands(it["tag"], cands)
        rm = res[0]["metrics"]
        for r in res[1:]:
            m = r["metrics"]
            if m.get("n"):
                r["years_hold"] = sum(m["yearly_exp1"].get(y, -9) >= rm["yearly_exp1"].get(y, -9) - 0.01 for y in TEST_YEARS)
                r["keep"] = bool(m["exp1"] > rm["exp1"] and r["years_hold"] >= 4)
        for r in res: r.pop("r1")
        (RUNS / f"{it['tag']}.json").write_text(json.dumps(res, indent=1, default=str))
        ok = [r for r in res[1:] if r.get("keep")]; win = max(ok, key=lambda r: r["metrics"]["exp1"]) if ok else None
        best = win or max(res[1:], key=lambda r: r["metrics"].get("exp1", -9))
        st["ledger"].append({"tag": it["tag"], "why": it["why"], "kept": win["name"] if win else None, "best_name": best["name"], "best": best["metrics"], "ref": rm})
        if win: st["fam"], st["P"], st["filters"] = win["fam"], win["P"], win["filters"]
        stf.write_text(json.dumps(st, indent=1, default=str))
        print(f"\n## {it['tag']}\n" + "\n".join(fmt_table(res)) + f"\nITER {it['tag']} kept={win['name'] if win else None}", flush=True)


if __name__ == "__main__":
    _ensure_out()
    {"base": lambda: cmd_base(), "diag": lambda: cmd_diag(), "loop": lambda: cmd_loop(sys.argv[2])}[sys.argv[1]]()
