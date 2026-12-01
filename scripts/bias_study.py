#!/usr/bin/env python
"""E1 daily-bias accuracy study (analysis only, no trading rules, no trades).

Measures how often each E1 bias version called the day's direction, separate from entries.
Bias calls reuse the E1 / E1-HTF engine functions (frozen, no lookahead):
  A   Asia bias        e1_prereg.asia_ohlc + the E1 neutral rule (|close-open| < 0.3*ATR14 -> no call)
  AD  Asia + D1 trend  A only when it agrees with D1 EMA50/EMA200 (e1_htf_prereg.d1_ema_dir)
  D   D1 EMA50/200 alone
  CF  coin flip (theoretical 50%, plus a seeded random simulation band)
  UP  always-up reference (= share of up days; a drift reference, not a strategy)

Scoring (day = E1 session: open .. 16:00 America/New_York flatten bar, from day_slices):
  a   NY 16:00 close vs London 08:00 open
  b   NY 16:00 close vs Asia-window open (overlaps the Asia bias window by construction)
  b2  NY 16:00 close vs Asia-window close (diagnostic, no overlap with the Asia call)
  c   bigger half of the session range: (high - session open) > (session open - low) -> up

Big days: session range / session open in the top 25% of the market's *previous* days
(expanding percentile, >= MIN_HIST prior days, no lookahead). Note the day is labelled
"big" using its own realised range, which is only known afterwards.

  python scripts/bias_study.py report     # rebuild tables from the cached per-day csv
  python scripts/bias_study.py run        # builds /workspace/bias_study_f8b9a1e/days.csv, stats, md
"""
from __future__ import annotations
import os, sys, math, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.chdir(ROOT)

import numpy as np
import pandas as pd

MARKETS = ["XAUUSD", "NAS100", "SPX500", "EURUSD", "GBPUSD", "USDJPY"]
INDEX = {"NAS100", "SPX500"}
START, END = "2016-01-01", "2026-11-14"   # data ends 13 Nov 2026
OOS_YEARS = range(2016, 2022)
SEEN_YEARS = range(2022, 2027)
VERSIONS = ["A", "AD", "D"]
SCORES = ["a", "b", "b2", "c"]
MIN_HIST = 100          # prior days required before a big-day label exists
BIG_Q = 0.75
SEED = 20261201
N_SIMS = 2000
OUT = Path("/workspace/bias_study_f8b9a1e")
REPO_OUT = ROOT / "reports" / "bias_study"


# ------------------------------------------------------------------ statistics
def wilson(k: int, n: int, z: float = 1.959964):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (c - h, c + h)


def binom_p(k: int, n: int) -> float:
    """Exact two-sided binomial p-value against p = 0.5 (symmetric)."""
    if n == 0:
        return float("nan")
    m = max(k, n - k)
    j = np.arange(m, n + 1)
    lg = (np.vectorize(math.lgamma)(n + 1.0) - np.vectorize(math.lgamma)(j + 1.0)
          - np.vectorize(math.lgamma)(n - j + 1.0) - n * math.log(2))
    return float(min(1.0, 2.0 * np.exp(lg).sum()))


def hit_stats(call: np.ndarray, actual: np.ndarray) -> dict:
    """call, actual: arrays of -1/0/+1. Only days with call != 0 and actual != 0 are scored."""
    call, actual = np.asarray(call), np.asarray(actual)
    m = (call != 0) & (actual != 0)
    n = int(m.sum())
    k = int((call[m] == actual[m]).sum())
    lo, hi = wilson(k, n)
    return dict(n=n, hits=k, hit=(k / n if n else np.nan), lo=lo, hi=hi, p=binom_p(k, n))


def coin_band(actual: np.ndarray, mask: np.ndarray, rng, sims: int = N_SIMS):
    """Seeded random +-1 calls on the same scored days; returns (mean, 2.5%, 97.5%) hit rate."""
    act = np.asarray(actual)[np.asarray(mask) & (np.asarray(actual) != 0)]
    n = len(act)
    if n == 0:
        return (np.nan, np.nan, np.nan)
    rates = np.empty(sims)
    step = max(1, int(2e7 // n))
    for s in range(0, sims, step):
        e = min(sims, s + step)
        r = rng.integers(0, 2, size=(e - s, n)) * 2 - 1
        rates[s:e] = (r == act[None, :]).mean(axis=1)
    return (float(rates.mean()), float(np.percentile(rates, 2.5)), float(np.percentile(rates, 97.5)))


def mcnemar_p(hit_x: np.ndarray, hit_y: np.ndarray) -> tuple[int, int, float]:
    """Exact McNemar on paired hit/miss: (x-only hits, y-only hits, p)."""
    b = int((hit_x & ~hit_y).sum())
    c = int((~hit_x & hit_y).sum())
    return b, c, binom_p(b, b + c)


def two_prop_p(k1, n1, k2, n2) -> float:
    if n1 == 0 or n2 == 0:
        return float("nan")
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return float("nan")
    z = (k1 / n1 - k2 / n2) / se
    return float(math.erfc(abs(z) / math.sqrt(2)))


# ------------------------------------------------------------------ bias calls
def asia_call(aw) -> int:
    """E1's Asia bias, identical to e1_prereg.sig_e1 (bias == 'asia'): 0 = no call that day."""
    if aw is None or not np.isfinite(aw["atr"]):
        return 0
    if abs(aw["c"] - aw["o"]) < 0.3 * aw["atr"] or aw["c"] == aw["o"]:
        return 0
    return 1 if aw["c"] > aw["o"] else -1


def combine_asia_d1(asia: int, d1: int) -> int:
    """Asia + D1 filter: a call only when they agree and D1 is defined."""
    return asia if (asia != 0 and d1 != 0 and asia == d1) else 0


def sgn(x: float) -> int:
    if not np.isfinite(x) or x == 0:
        return 0
    return 1 if x > 0 else -1


def range_half_dir(open_, hi, lo) -> int:
    """+1 if the move from the session open to the high exceeds the move to the low."""
    return sgn((hi - open_) - (open_ - lo))


def expanding_big_flag(rng_pct: np.ndarray, q: float = BIG_Q, min_hist: int = MIN_HIST) -> np.ndarray:
    """big[t] = rng[t] >= q-quantile of rng[:t] (strictly prior days). False until min_hist."""
    r = np.asarray(rng_pct, float)
    out = np.zeros(len(r), bool)
    hist: list[float] = []
    import bisect
    for t, x in enumerate(r):
        if len(hist) >= min_hist and np.isfinite(x):
            k = len(hist)
            pos = q * (k - 1)
            lo_i = int(math.floor(pos))
            hi_i = min(k - 1, lo_i + 1)
            thr = hist[lo_i] + (hist[hi_i] - hist[lo_i]) * (pos - lo_i)
            out[t] = x >= thr
        if np.isfinite(x):
            bisect.insort(hist, float(x))
    return out


# ------------------------------------------------------------------ per-market build
def london_open_idx(D, a: int) -> int | None:
    """Index of the first bar at/after 08:00 Europe/London on the session's London date, <= a."""
    d = D["lon_date_i"][a]
    lo = a
    while lo > 0 and D["lon_date_i"][lo - 1] == d:
        lo -= 1
    seg = np.flatnonzero(D["lon_m"][lo:a + 1] >= 8 * 60)
    return int(lo + seg[0]) if len(seg) else None


def build_market(inst: str) -> pd.DataFrame:
    import e1_prereg as E1, e1_htf_prereg as HTF, day_trend_prereg as DT
    from fxbt import validation as V
    os.environ.setdefault("FXBT_HOLDOUT_NOTE", "bias-accuracy study (descriptive, no trades, no tuning)")
    E1.prep._cal = E1._load_cal() if E1.prep._cal is None else E1.prep._cal
    D = HTF.prep(inst, START, END)
    days = DT.day_slices(D, inst)
    HTF.attach_htf_dirs(D, days)
    rows = []
    for a, z, fh, day_id in days:
        if z - a < 8:                      # E1 skips these sessions
            continue
        aw = E1.asia_ohlc(D, a, inst)
        asia = asia_call(aw)
        d1 = int(D["htf_d1"].get(int(day_id), 0))
        o_s = float(D["o"][a])
        hi, lo = float(D["h"][a:z].max()), float(D["l"][a:z].min())
        close_ny = float(D["c"][z - 1])
        li = london_open_idx(D, a)
        lon_open = float(D["o"][li]) if li is not None else np.nan
        rows.append(dict(
            market=inst, day_id=int(day_id), year=int(str(day_id)[:4]),
            asia=asia, d1=d1, asia_ad=combine_asia_d1(asia, d1),
            act_a=sgn(close_ny - lon_open),
            act_b=sgn(close_ny - aw["o"]) if aw else 0,
            act_b2=sgn(close_ny - aw["c"]) if aw else 0,
            act_c=range_half_dir(o_s, hi, lo),
            rng_pct=(hi - lo) / o_s if o_s else np.nan,
            asia_move_atr=((aw["c"] - aw["o"]) / aw["atr"]) if aw and np.isfinite(aw["atr"]) and aw["atr"] > 0 else np.nan,
        ))
    df = pd.DataFrame(rows)
    df["big"] = expanding_big_flag(df["rng_pct"].to_numpy())
    # cross-check with the engine: every E1-A signal's side must equal the recorded Asia call
    sigs = E1.sig_e1(D, E1.E1_CELLS["E1-A"], days, inst)
    side_by_day = {}
    for s in sigs:
        side_by_day.setdefault(int(s["day_id"]), set()).add(int(s["side"]))
    bad = 0
    asia_by_day = dict(zip(df.day_id, df.asia))
    for did, sides in side_by_day.items():
        if len(sides) != 1 or next(iter(sides)) != asia_by_day.get(did, 0):
            bad += 1
    df.attrs["xcheck"] = dict(signal_days=len(side_by_day), mismatches=bad)
    df = df[df.year >= 2016].reset_index(drop=True)
    return df


# ------------------------------------------------------------------ aggregation
CALL_COL = {"A": "asia", "AD": "asia_ad", "D": "d1"}


def period_mask(df, period: str):
    if period == "2016-2021":
        return df.year.between(2016, 2021).to_numpy()
    if period == "2022-2026":
        return df.year.between(2022, 2026).to_numpy()
    return np.ones(len(df), bool)


def cell(df: pd.DataFrame, version: str, score: str, mask=None) -> dict:
    mask = np.ones(len(df), bool) if mask is None else mask
    sub = df[mask]
    act = sub[f"act_{score}"].to_numpy()
    if version == "UP":
        call = np.ones(len(sub), int)
    else:
        call = sub[CALL_COL[version]].to_numpy()
    st = hit_stats(call, act)
    st["days"] = int(len(sub))
    st["coverage"] = float((call != 0).mean()) if len(sub) else np.nan
    return st


def build_stats(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    periods = ["2016-2021", "2022-2026", "all"]
    for period in periods:
        pm = period_mask(df, period)
        for scope, groups in (("overall", [("ALL", np.ones(len(df), bool))]),
                              ("market", [(m, (df.market == m).to_numpy()) for m in MARKETS]),
                              ("year", [(str(y), (df.year == y).to_numpy()) for y in range(2016, 2027)])):
            for g, gm in groups:
                for big in (False, True):
                    m = pm & gm & (df.big.to_numpy() if big else True)
                    if scope == "year" and period != "all":
                        continue
                    for v in VERSIONS + ["UP"]:
                        for sc in SCORES:
                            c = cell(df, v, sc, m)
                            rows.append(dict(period=period, scope=scope, group=g, big_only=big,
                                             version=v, score=sc, **c))
    return pd.DataFrame(rows)


def add_coin_bands(st: pd.DataFrame, df: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    cf = {}
    for period in ["2016-2021", "2022-2026", "all"]:
        pm = period_mask(df, period)
        for big in (False, True):
            for v in VERSIONS:
                for sc in SCORES:
                    call = df[CALL_COL[v]].to_numpy()
                    m = pm & (call != 0) & (df.big.to_numpy() if big else True)
                    cf[(period, big, v, sc)] = coin_band(df[f"act_{sc}"].to_numpy(), m, rng)
    st = st.copy()
    for i, nm in enumerate(["cf_mean", "cf_lo", "cf_hi"]):
        st[nm] = [cf.get((r.period, r.big_only, r.version, r.score), (np.nan,) * 3)[i]
                  if (r.scope == "overall" and r.version in VERSIONS) else np.nan for r in st.itertuples()]
    return st


def paired_tests(df: pd.DataFrame) -> pd.DataFrame:
    """Does the Asia call add anything beyond D1 alone? (per period/score; all days and big days)"""
    out = []
    for period in ["2016-2021", "2022-2026"]:
        pm = period_mask(df, period)
        for big in (False, True):
            base = pm & (df.big.to_numpy() if big else True)
            for sc in SCORES:
                act = df[f"act_{sc}"].to_numpy()
                a_, d_ = df.asia.to_numpy(), df.d1.to_numpy()
                ok = base & (act != 0) & (a_ != 0) & (d_ != 0)
                ha, hd = (a_ == act)[ok], (d_ == act)[ok]
                b, c, p = mcnemar_p(ha, hd)
                agree, dis = ok & (a_ == d_), ok & (a_ != d_)
                ka, na = int((d_ == act)[agree].sum()), int(agree.sum())
                kd, nd = int((d_ == act)[dis].sum()), int(dis.sum())
                out.append(dict(period=period, big_only=big, score=sc,
                                n_both=int(ok.sum()), asia_hit=ha.mean(), d1_hit=hd.mean(),
                                asia_only_right=b, d1_only_right=c, mcnemar_p=p,
                                d1_hit_when_agree=ka / na if na else np.nan, n_agree=na,
                                d1_hit_when_disagree=kd / nd if nd else np.nan, n_disagree=nd,
                                agree_vs_disagree_p=two_prop_p(ka, na, kd, nd)))
    return pd.DataFrame(out)


# ------------------------------------------------------------------ report
def pct(x, d=1):
    return "–" if x is None or not np.isfinite(x) else f"{100 * x:.{d}f}%"


def fp(p):
    return "–" if p is None or not np.isfinite(p) else ("<0.001" if p < 0.001 else f"{p:.3f}")


def fmt_cell(r) -> str:
    return f"{pct(r.hit)} [{pct(r.lo, 0)}–{pct(r.hi, 0)}] n={r.n} p={fp(r.p)}"


def pick(st, **kw):
    q = st
    for k, v in kw.items():
        q = q[q[k] == v]
    return q


def write_report(df, st, pt, xcheck, path: Path):
    L = []
    w = L.append
    w("# E1 daily-bias accuracy study (analysis only)\n")
    vf = REPO_OUT / "verdict.md"
    if vf.exists():
        w(vf.read_text().strip() + "\n")
    w("Descriptive study. No trades, no new rules, no tuning. Bias calls come from the frozen E1 / E1-HTF engine "
      "functions (`e1_prereg.asia_ohlc` + E1's neutral rule, `e1_htf_prereg.d1_ema_dir`); no lookahead. "
      f"Script: `scripts/bias_study.py`. Days: {len(df)} market-days, 2016 to 13 Nov 2026, six markets "
      "(XAUUSD, NAS100, SPX500, EURUSD, GBPUSD, USDJPY). Hit rate = share of *called* days where the call matched "
      "the day's direction; flat days (no move) are dropped. 95% CI is Wilson; p is an exact two-sided binomial "
      "test against 50%.\n")
    w("**Versions:** A = Asia close vs open (neutral if |move| < 0.3 x ATR14); AD = A only when it agrees with D1 EMA50/200; "
      "D = D1 EMA50/200 alone; CF = coin flip (50% theory + seeded random simulation); UP = always-up reference "
      "(= share of up days, a drift check).\n")
    w("**Scoring:** (a) NY 16:00 close vs London 08:00 open; (b) NY 16:00 close vs Asia-window open; "
      "(c) bigger half of the session range (open to high vs open to low). "
      "(b2) is an extra diagnostic: NY close vs Asia-window *close*. Note (b) overlaps the Asia call by construction "
      "(the Asia move is part of the thing being predicted), so (b) flatters A and AD; (a), (b2) and (c) do not.\n")
    w("**Engine cross-check:** " + "; ".join(
        f"{m}: {x['signal_days']} E1-A signal days, {x['mismatches']} side mismatches" for m, x in xcheck.items()) + ".\n")
    w("**Implementation note (important):** for NAS100/SPX500 the prereg text says the Asia window is the prior cash "
      "session 09:30–16:00 NY, but the engine function runs from 09:30 NY of the *previous* NY date to the session open, "
      "so it also contains the overnight/London hours. The study reuses the engine as built. On Mondays the previous NY "
      "date is Sunday, so the index window is only the Monday pre-open bars.\n")

    # overall table
    for period in ["2016-2021", "2022-2026"]:
        w(f"## Overall hit rate, {period}" + (" (out-of-sample era)" if period == "2016-2021" else " (previously seen)") + "\n")
        w("| version | coverage | (a) NY close vs London open | (b) vs Asia open | (b2) vs Asia close | (c) bigger half |")
        w("|---|---:|---|---|---|---|")
        for v, label in (("A", "A Asia"), ("AD", "AD Asia+D1"), ("D", "D D1 alone"), ("UP", "UP always-up")):
            r0 = pick(st, period=period, scope="overall", big_only=False, version=v, score="a").iloc[0]
            cells = [fmt_cell(pick(st, period=period, scope="overall", big_only=False, version=v, score=s).iloc[0]) for s in SCORES]
            w(f"| {label} | {pct(r0.coverage, 0)} | " + " | ".join(cells) + " |")
        cfs = []
        for s in SCORES:
            r = pick(st, period=period, scope="overall", big_only=False, version="A", score=s).iloc[0]
            cfs.append(f"50% (sim {pct(r.cf_lo, 1)}–{pct(r.cf_hi, 1)} for A's n)")
        w("| CF coin flip | 100% | " + " | ".join(cfs) + " |\n")
        w("The simulated coin-flip band uses A's scored days; AD and D bands are in `stats.csv` (they are within a point or so).\n")

    # significance verdict helpers
    w("## Big days (top 25% by range, expanding percentile, no lookahead on the threshold)\n")
    w("The label uses the day's own realised range, so this is hindsight selection: it tells us how right the "
      "bias is on days that turned out big, not on days we could pre-select.\n")
    for period in ["2016-2021", "2022-2026"]:
        w(f"### Big days, {period}\n")
        w("| version | (a) | (b) | (c) |")
        w("|---|---|---|---|")
        for v, label in (("A", "A Asia"), ("AD", "AD Asia+D1"), ("D", "D D1 alone"), ("UP", "UP always-up")):
            cells = [fmt_cell(pick(st, period=period, scope="overall", big_only=True, version=v, score=s).iloc[0]) for s in ("a", "b", "c")]
            w(f"| {label} | " + " | ".join(cells) + " |")
        w("")
    # per-market, score c and a, 2016-2021 and 2022-2026, all versions
    for sc, nm in (("a", "(a) NY close vs London open"), ("c", "(c) bigger half of range")):
        for period in ["2016-2021", "2022-2026"]:
            w(f"## Per market, {nm}, {period}\n")
            w("| market | days | A | AD | D | up-day share | A big days |")
            w("|---|---:|---|---|---|---|---|")
            for m in MARKETS:
                rA = pick(st, period=period, scope="market", group=m, big_only=False, version="A", score=sc).iloc[0]
                rAD = pick(st, period=period, scope="market", group=m, big_only=False, version="AD", score=sc).iloc[0]
                rD = pick(st, period=period, scope="market", group=m, big_only=False, version="D", score=sc).iloc[0]
                rU = pick(st, period=period, scope="market", group=m, big_only=False, version="UP", score=sc).iloc[0]
                rB = pick(st, period=period, scope="market", group=m, big_only=True, version="A", score=sc).iloc[0]
                short = lambda r: f"{pct(r.hit)} (n={r.n}, p={fp(r.p)})"
                w(f"| {m} | {rA.days} | {short(rA)} | {short(rAD)} | {short(rD)} | {pct(rU.hit)} | {short(rB)} |")
            w("")
    # indices vs FX/gold
    w("## Indices vs FX and gold (pooled)\n")
    w("| group | period | score | A | AD | D | UP (up-day share) |")
    w("|---|---|---|---|---|---|---|")
    for gname, gm in (("NAS100+SPX500", df.market.isin(INDEX).to_numpy()),
                      ("XAUUSD+4 FX", ~df.market.isin(INDEX).to_numpy())):
        for period in ["2016-2021", "2022-2026"]:
            for sc in ("a", "c"):
                m = period_mask(df, period) & gm
                cs = []
                for v in ("A", "AD", "D", "UP"):
                    r = cell(df, v, sc, m)
                    cs.append(f"{pct(r['hit'])} (n={r['n']}, p={fp(r['p'])})")
                w(f"| {gname} | {period} | {sc} | " + " | ".join(cs) + " |")
    w("")
    # per year pooled
    w("## Per year, all six markets pooled (hit rate, n)\n")
    for sc, nm in (("a", "(a)"), ("c", "(c)")):
        w(f"### Scoring {nm}\n")
        w("| year | A | AD | D | up-day share |")
        w("|---|---|---|---|---|")
        for y in range(2016, 2027):
            cs = []
            for v in ("A", "AD", "D", "UP"):
                r = pick(st, period="all", scope="year", group=str(y), big_only=False, version=v, score=sc).iloc[0]
                cs.append(f"{pct(r.hit)} ({r.n})" if v != "UP" else pct(r.hit))
            w(f"| {y} | " + " | ".join(cs) + " |")
        w("")
    # paired tests
    w("## Does the Asia call add anything to D1 alone? (days where both A and D1 call)\n")
    w("| period | days | score | A hit | D1 hit | McNemar p | D1 hit when A agrees (n) | D1 hit when A disagrees (n) | p |")
    w("|---|---|---|---|---|---|---|---|---|")
    for r in pt.itertuples():
        if r.big_only:
            continue
        w(f"| {r.period} | {r.n_both} | {r.score} | {pct(r.asia_hit)} | {pct(r.d1_hit)} | {fp(r.mcnemar_p)} | "
          f"{pct(r.d1_hit_when_agree)} ({r.n_agree}) | {pct(r.d1_hit_when_disagree)} ({r.n_disagree}) | {fp(r.agree_vs_disagree_p)} |")
    w("")
    w("AD's calls are by construction D1's calls on the days A agrees, so AD's hit rate equals the 'D1 hit when A agrees' column. "
      "If agreement carried information, that column would beat the disagree column.\n")
    path.write_text("\n".join(L))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    REPO_OUT.mkdir(parents=True, exist_ok=True)
    from fxbt import validation as V
    os.environ.setdefault("FXBT_UNLOCK_NOTE", "")
    os.environ[V.UNLOCK_ENV] = V.UNLOCK_VALUE
    os.environ.setdefault("FXBT_HOLDOUT_NOTE", "bias-accuracy study, descriptive only, no trades, no tuning (previously seen data)")
    V.guard("2022-01-01", END, True, "E1 bias-accuracy study 2022-2026 (descriptive, not for tuning)")
    frames, xcheck = [], {}
    for m in MARKETS:
        d = build_market(m)
        xcheck[m] = d.attrs["xcheck"]
        frames.append(d)
        print(m, len(d), xcheck[m], flush=True)
    df = pd.concat(frames, ignore_index=True)
    df.to_csv(OUT / "days.csv", index=False)
    st = add_coin_bands(build_stats(df), df)
    pt = paired_tests(df)
    st.to_csv(REPO_OUT / "stats.csv", index=False, float_format="%.5f")
    pt.to_csv(REPO_OUT / "paired_vs_d1.csv", index=False, float_format="%.5f")
    (OUT / "xcheck.json").write_text(json.dumps(xcheck))
    write_report(df, st, pt, xcheck, REPO_OUT / "results.md")
    print("done")


def report_only():
    """Rebuild stats and results.md from the cached per-day table (no market data needed)."""
    df = pd.read_csv(OUT / "days.csv")
    xcheck = json.loads((OUT / "xcheck.json").read_text())
    st = add_coin_bands(build_stats(df), df)
    pt = paired_tests(df)
    st.to_csv(REPO_OUT / "stats.csv", index=False, float_format="%.5f")
    pt.to_csv(REPO_OUT / "paired_vs_d1.csv", index=False, float_format="%.5f")
    write_report(df, st, pt, xcheck, REPO_OUT / "results.md")
    print("report rebuilt")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        main()
    elif len(sys.argv) > 1 and sys.argv[1] == "report":
        report_only()
    else:
        print(__doc__)
