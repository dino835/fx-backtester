#!/usr/bin/env python
"""E3: multi-session sweep at the extreme.

Pre-registered in reports/e3/prereg.md (commit 0555b1e) before this engine existed.

  python scripts/e3_prereg.py official
  python scripts/e3_prereg.py holdout
"""
from __future__ import annotations
import os, sys, json, math, argparse
from pathlib import Path
from multiprocessing import Pool

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.chdir(ROOT)

import numpy as np, pandas as pd
from fxbt.indicators import chandelier_stops
from fxbt import validation as V
import day_trend_prereg as DT
import e1_prereg as E1
import e1_htf_prereg as HTF
import e2_prereg as E2
import tick_resolver as TR
from fxbt.news import _asi8_ns

OUT = Path("/workspace/e3_0555b1e")
REPO_OUT = ROOT / "reports" / "e3"
RUNS = OUT / "results"
TRADES = OUT / "trades"
for d in (OUT, RUNS, TRADES, REPO_OUT):
    d.mkdir(parents=True, exist_ok=True)

PREREG_SHA = "0555b1e593523c9071643f51459a8ee3910cdb42"
MARKETS = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "USDCAD"]
SESSIONS = ("AS", "LN", "NY")
TEST_YEARS = list(range(2016, 2022))
N_PRIOR = 81
N_CELLS = 4
N_TOTAL = N_PRIOR + N_CELLS
WARMUP_DAYS = 420
MAX_LEGS = 4
NY = E1.NY
LON = E1.LON
TR.fetch_hour = lambda *a, **k: "skip-no-network"

# One-way generic broker-neutral ECN spreads (price units). Round-turn = 2x.
# Documented in reports/e3/prereg.md.
GENERIC_SPREAD = {
    "EURUSD": 0.000020,
    "GBPUSD": 0.000040,
    "USDJPY": 0.0040,
    "USDCAD": 0.000045,
    "XAUUSD": 0.15,
}

E3_CELLS = {
    "E3-A": dict(d1=False, stop_atr=0.15),
    "E3-B": dict(d1=True,  stop_atr=0.15),
    "E3-C": dict(d1=False, stop_atr=0.30),
    "E3-D": dict(d1=True,  stop_atr=0.30),
}
CAP_P, CAP_Y = 0.15, 0.35  # tight cap, same as E2-C

ROW_COLS = [
    "year", "dts", "dte", "r0", "r1", "r15", "r_gen", "cost", "side",
    "news", "overnight", "mfe", "day_id", "leg",
    "wr_high", "wr_low", "mid", "sweep_ext", "fill_px", "atr",
    "entry_atr", "correct_half", "mode", "exit_kind", "session",
]

E2_OFFICIAL = Path("/workspace/e2_c96d54d/results/official.json")
HTF_OFFICIAL = Path("/workspace/e1_htf_ced8764/results/official.json")
E1_OFFICIAL = Path("/workspace/e1_6a5a99e/results/official.json")
DT_OFFICIAL = Path("/workspace/day_trend_3ec2ecb/results/official.json")


# ----- prep ------------------------------------------------------------------

def prep(inst, start, end):
    early = (pd.Timestamp(start, tz="UTC") - pd.Timedelta(days=WARMUP_DAYS)).strftime("%Y-%m-%d")
    D = E2.prep(inst, early, end)  # E1 M5+M1, D1, M15 3-bar swings, Chandelier
    # Zero live costs (main result). Keep a constant generic spread for the sensitivity row.
    # E2.prep stores m15_ts via raw .asi8 (microseconds on recent pandas). Force ns.
    D["m15_ts"] = _asi8_ns(D["m15_index"])
    D["ic"] = {**D["ic"], "slippage": 0.0, "slippage_pct": 0.0, "commission_per_million": 0.0}
    z = np.zeros(int(D["n"]), dtype=float)
    D["sp"] = z
    D["sp_ex"] = z
    D["sp_dk"] = z
    D["cost_unit"] = 0.0
    g = float(GENERIC_SPREAD[inst])
    D["sp_gen"] = np.full(int(D["n"]), g, dtype=float)
    D["gen_sp"] = g
    return D


# ----- session windows -------------------------------------------------------

def _first_at_or_after(minutes, start, end, thresh):
    for k in range(start, end):
        if minutes[k] >= thresh:
            return k
    return end


def prior_ny_ohlc(D, a):
    """Previous weekday 08:00–16:00 America/New_York."""
    t = D["index"][a].tz_convert(NY)
    prev = t.normalize() - pd.Timedelta(days=1)
    while int(prev.day_of_week) >= 5:
        prev = prev - pd.Timedelta(days=1)
    start = prev + pd.Timedelta(hours=8)
    end = prev + pd.Timedelta(hours=16)
    start_ns = int(_asi8_ns(pd.DatetimeIndex([start]))[0])
    end_ns = int(_asi8_ns(pd.DatetimeIndex([end]))[0])
    end_i = int(np.searchsorted(D["ts"], end_ns, "left"))
    return E1.window_bars(D, start_ns, min(end_i, a))


def london_morning_ohlc(D, a_ny):
    """08:00 Europe/London to the NY-open bar `a_ny` (exclusive)."""
    lon = D["lon_m"]
    start = max(0, int(a_ny) - 12 * 12 - 8)
    a_lon = None
    for k in range(start, int(a_ny)):
        if lon[k] >= 8 * 60 and (k == 0 or lon[k - 1] < 8 * 60 or lon[k] < lon[k - 1]):
            a_lon = k
    if a_lon is None or a_lon >= a_ny:
        return None
    return E1.window_bars(D, int(D["ts"][a_lon]), a_ny)


def session_hunts(D):
    """(sess, a, z, cut, day_id, open_m, minutes) for AS, LN, NY on each weekday.

    AS/LN: hunt 08:00 London, cut 07:00 NY, flatten 08:00 NY.
    NY:    hunt 08:00 NY,     cut 15:00 NY, flatten 16:00 NY.
    """
    n = D["n"]
    lon_m, ny_m = D["lon_m"], D["ny_m"]
    out = []
    seen = set()
    i = 0
    while i < n:
        # start each group at the first 08:00 London bar of a new London date
        if lon_m[i] < 8 * 60:
            i += 1
            continue
        d = int(D["lon_date_i"][i])
        if d in seen:
            i += 1
            continue
        seen.add(d)
        a_lon = i
        z_ny = _first_at_or_after(ny_m, a_lon, n, 8 * 60)
        # 07:00 NY cutoff for AS/LN
        cut_as = _first_at_or_after(ny_m, a_lon, z_ny if z_ny > a_lon else n, 7 * 60)
        z_flat = _first_at_or_after(ny_m, z_ny if z_ny < n else a_lon, n, 16 * 60)
        cut_ny = _first_at_or_after(ny_m, z_ny if z_ny < n else a_lon, z_flat if z_flat > (z_ny or 0) else n, 15 * 60)
        ny_ts = D["index"][a_lon].tz_convert(NY)
        day_id = int(ny_ts.strftime("%Y%m%d"))
        if z_ny - a_lon >= 8:
            out.append(("AS", a_lon, z_ny, cut_as, day_id, 8 * 60, lon_m))
            out.append(("LN", a_lon, z_ny, cut_as, day_id, 8 * 60, lon_m))
        if z_ny < n and z_flat - z_ny >= 8:
            out.append(("NY", z_ny, z_flat, cut_ny, day_id, 8 * 60, ny_m))
        i = z_flat if z_flat > a_lon else a_lon + 1
    return out


def _anchor(D, sess, a, inst):
    t_open = D["index"][a]
    sw_h, sw_l = E2.last_m15_swings(
        D["m15_sh"], D["m15_sl"], D["m15_index"], t_open, m15_ts=D.get("m15_ts"),
    )
    if sess == "AS":
        aw = E1.asia_ohlc(D, a, inst)
    elif sess == "LN":
        aw = prior_ny_ohlc(D, a)
    else:
        aw = london_morning_ohlc(D, a)
    highs = [x for x in ((aw or {}).get("h"), sw_h) if x is not None and np.isfinite(x)]
    lows = [x for x in ((aw or {}).get("l"), sw_l) if x is not None and np.isfinite(x)]
    if not highs or not lows:
        return None
    an_h, an_l = max(highs), min(lows)
    if an_h <= an_l:
        return None
    return an_h, an_l


# ----- signals ---------------------------------------------------------------

def sig_e3(D, cell, hunts, inst):
    use_d1 = bool(cell["d1"])
    stop_k = float(cell["stop_atr"])
    p, y = CAP_P, CAP_Y
    out = []
    # one position / 4 legs per NY day, across sessions (hunts are in time order)
    used_day = {}  # day_id -> (n_day, last_dte_fill_m1, last_ext_by_sess)
    for sess, a, z, cut, day_id, open_m, minutes in hunts:
        if z - a < 8 or cut <= a:
            continue
        t_open = D["index"][a]
        d1_side = int(HTF.d1_ema_dir(D["d1"], t_open)) if use_d1 else 0
        if use_d1 and d1_side == 0:
            continue
        anc = _anchor(D, sess, a, inst)
        if anc is None:
            continue
        an_h, an_l = anc
        hunt_end = min(cut, z)
        sweep_on, sweep_ext, sweep_i = False, np.nan, -1
        side = int(d1_side) if use_d1 else 0  # 0 = wait for the sweep to set direction
        last_ext = None
        scanned_from = scanned_limit = None
        state = used_day.get(day_id, {"n": 0, "used_i": set()})
        n_day, used_i = state["n"], state["used_i"]
        if n_day >= MAX_LEGS:
            continue
        for j in range(a, hunt_end):
            atr = D["atr"][j]
            wr_h, wr_l, mid = E2._working_range(D, a, j, an_h, an_l, open_m, minutes)
            if not np.isfinite(atr) or atr <= 0 or (wr_h - wr_l) < 0.5 * atr:
                continue
            # detect a sweep; when D1 is off, the first sweep sets the side
            hi_s = D["h"][j] > wr_h
            lo_s = D["l"][j] < wr_l
            if not sweep_on:
                cand = 0
                if use_d1:
                    if d1_side < 0 and hi_s:
                        cand = -1
                    elif d1_side > 0 and lo_s:
                        cand = 1
                else:
                    if hi_s and not lo_s:
                        cand = -1
                    elif lo_s and not hi_s:
                        cand = 1
                    # if both, ignore (ambiguous)
                if cand == 0:
                    continue
                if last_ext is not None:
                    if cand < 0 and D["h"][j] <= last_ext:
                        continue
                    if cand > 0 and D["l"][j] >= last_ext:
                        continue
                side = cand
                sweep_on = True
                sweep_i = j
                sweep_ext = float(D["h"][j] if side < 0 else D["l"][j])
                scanned_from = scanned_limit = None
            else:
                if side < 0:
                    sweep_ext = max(sweep_ext, float(D["h"][j]))
                else:
                    sweep_ext = min(sweep_ext, float(D["l"][j]))

            width = wr_h - wr_l
            rej = E1.rejection_ok(D, j, side, wr_h, wr_l)
            bos = False
            if not rej:
                bos = E1.bos_ok(D, j, side, sweep_i)
                if bos:
                    if side < 0 and not (D["c"][j] < wr_h):
                        bos = False
                    if side > 0 and not (D["c"][j] > wr_l):
                        bos = False
            if not (rej or bos):
                continue
            if j + 1 >= D["n"] or j + 1 >= z:
                continue
            nxt = D["o"][j + 1]
            if (not E2.cap_ok(D["c"][j], sweep_ext, width, atr, p, y)
                    or not E2.correct_half(D["c"][j], mid, side)
                    or not E2.cap_ok(nxt, sweep_ext, width, atr, p, y)
                    or not E2.correct_half(nxt, mid, side)):
                sweep_on, sweep_ext, sweep_i = False, np.nan, -1
                if not use_d1:
                    side = 0
                continue
            m1_i = E2._find_m1(D, D["ts"][j + 1], "left")
            if m1_i >= len(D["m1"]["o"]):
                continue
            raw = float(D["m1"]["o"][m1_i])
            fill_px, i5, slip0, sp1 = E2._fill_px_from_raw(D, m1_i, raw, side)  # zero-cost: = raw
            jb = int(min(max(i5, j), D["n"] - 1))
            wr_h, wr_l, mid = E2._working_range(D, a, jb, an_h, an_l, open_m, minutes)
            width = wr_h - wr_l
            atr_f = D["atr"][jb] if np.isfinite(D["atr"][jb]) and D["atr"][jb] > 0 else atr
            if (not E2.cap_ok(fill_px, sweep_ext, width, atr_f, p, y)) or (not E2.correct_half(fill_px, mid, side)):
                sweep_on, sweep_ext, sweep_i = False, np.nan, -1
                if not use_d1:
                    side = 0
                continue
            if side < 0:
                stop = sweep_ext + stop_k * atr_f
            else:
                stop = sweep_ext - stop_k * atr_f
            dist0 = (fill_px - stop) * side
            if not np.isfinite(dist0) or dist0 <= 0 or dist0 < 0.3 * atr_f:
                sweep_on, sweep_ext, sweep_i = False, np.nan, -1
                if not use_d1:
                    side = 0
                continue
            if n_day >= MAX_LEGS or m1_i in used_i:
                continue
            out.append(dict(
                i=int(jb), side=int(side), stop=float(stop), ex=int(z),
                trail="ch", k_atr=3.0, day_id=int(day_id),
                wr_high=float(wr_h), wr_low=float(wr_l), mid=float(mid),
                sweep_ext=float(sweep_ext), fill_m1=int(m1_i), fill_raw=float(raw),
                fill_px=float(fill_px), atr=float(atr_f),
                mode="rejection" if rej else "bos",
                ch_long=D["ch_long"], ch_short=D["ch_short"],
                session=sess,
            ))
            used_i.add(m1_i)
            n_day += 1
            last_ext = sweep_ext
            sweep_on, sweep_ext, sweep_i = False, np.nan, -1
            if not use_d1:
                side = 0
            if n_day >= MAX_LEGS:
                break
        used_day[day_id] = {"n": n_day, "used_i": used_i}
    return out


# ----- simulation ------------------------------------------------------------

def run_sims(D, s):
    news = 1 if D["news"][int(s["i"])] else 0
    r0 = E2.sim_from_fill(D, s, 0.0, sp=D["sp"], maxcost=1e9)
    if r0 is None:
        return None
    rgen = E2.sim_from_fill(D, s, 1.0, sp=D["sp_gen"], maxcost=1e9)
    r_gen = rgen[0] if rgen is not None else float("nan")
    # r1/r15 aliases: official E3 is zero-cost, so r1 == r0. Keep columns for DT.metrics.
    return r0[0], r0[0], r0[0], r_gen, r0[1], news, r0[2], r0[4], r0[5], r0[3]


def simulate_list(D, signals):
    rows, last_dte, last_day, n_day = [], -1, None, 0
    for s in signals:
        day = int(s.get("day_id") or 0)
        if day != last_day:
            last_day, n_day, last_dte = day, 0, -1
        if n_day >= MAX_LEGS:
            continue
        dts = int(D["m1"]["ts"][int(s["fill_m1"])])
        if dts <= last_dte:
            continue
        r = run_sims(D, s)
        if r is None:
            continue
        r0, r1, r15, r_gen, cost, news, mfe, dte, overnight, cls = r
        half = 1 if E2.correct_half(s["fill_px"], s["mid"], s["side"]) else 0
        atrd = E2.entry_atr_dist(s["fill_px"], s["sweep_ext"], s["atr"])
        rows.append((
            int(D["year"][s["i"]]), dts, int(dte), float(r0), float(r1), float(r15),
            float(r_gen) if r_gen is not None else float("nan"),
            float(cost), int(s["side"]), int(news), int(overnight),
            float(mfe), day, n_day,
            float(s["wr_high"]), float(s["wr_low"]), float(s["mid"]),
            float(s["sweep_ext"]), float(s["fill_px"]), float(s["atr"]),
            float(atrd), int(half), str(s.get("mode") or ""), int(cls),
            str(s.get("session") or ""),
        ))
        last_dte = int(dte)
        n_day += 1
    return rows


def to_df(rows, inst, cell):
    cols = ROW_COLS
    if not rows:
        return pd.DataFrame(columns=cols + ["inst", "cell"])
    df = pd.DataFrame(rows, columns=cols)
    df["inst"] = inst
    df["cell"] = cell
    df["year"] = df["year"].astype(int)
    return df


def job(args):
    inst, start, end = args
    TR.AMB.clear()
    if E1.prep._cal is None:
        E1.prep._cal = E1._load_cal()
    D = prep(inst, start, end)
    hunts = session_hunts(D)
    t0 = pd.Timestamp(start, tz="UTC")
    hunts = [h for h in hunts if D["index"][h[1]] >= t0]
    n_days = len({h[4] for h in hunts})
    res = {"_n_days": n_days, "E3": {}}
    for cname, cell in E3_CELLS.items():
        sigs = sig_e3(D, cell, hunts, inst)
        sigs.sort(key=lambda s: (int(s["fill_m1"]), str(s.get("session") or "")))
        res["E3"][cname] = simulate_list(D, sigs)
    return inst, res


def walk_forward_pooled(frames):
    oos, picks = [], {}
    for y in TEST_YEARS:
        best, bs = None, -1e18
        for cname in E3_CELLS:
            parts = []
            for inst in MARKETS:
                df = frames.get(inst, {}).get(cname)
                if df is None or len(df) == 0:
                    continue
                parts.append(df[(df.year >= y - 4) & (df.year < y)])
            if not parts:
                continue
            t = pd.concat(parts, ignore_index=True)
            if len(t) < 30:
                continue
            r = t.r0.to_numpy(float)
            se = r.std(ddof=1) / math.sqrt(len(r)) if len(r) > 1 else 0.0
            sc = r.mean() - se
            if sc > bs:
                best, bs = cname, sc
        picks[y] = best
        if best is None:
            continue
        for inst in MARKETS:
            df = frames.get(inst, {}).get(best)
            if df is None or len(df) == 0:
                continue
            sl = df[df.year == y]
            if len(sl):
                oos.append(sl.assign(pick=best, inst=inst))
    O = pd.concat(oos, ignore_index=True) if oos else pd.DataFrame()
    return O, picks


def _run_window(start, end, label, unlock=False):
    V.guard(start, end, unlock, label)
    if E1.prep._cal is None:
        E1.prep._cal = E1._load_cal()
    jobs = [(i, start, end) for i in MARKETS]
    with Pool(min(5, len(MARKETS))) as pool:
        raw = dict(pool.map(job, jobs))
    frames, n_days = {}, {}
    for inst, res in raw.items():
        n_days[inst] = res.get("_n_days")
        frames[inst] = {c: to_df(res["E3"][c], inst, c) for c in E3_CELLS}
    return frames, n_days


def enrich_metrics(po, O):
    """Add generic-spread expectancy onto a DT.metrics dict."""
    if O is not None and len(O) and "r_gen" in O:
        po["avgR_gen"] = float(np.nanmean(O["r_gen"].to_numpy(float))) if O["r_gen"].notna().any() else None
    else:
        po["avgR_gen"] = None
    return po


def location_stats(O):
    return E2.location_stats(O)


def collect_prior_81():
    """Official E2 N=81, then the four E3 cells bring BH N to 85."""
    prior = list(E2.collect_prior_77())  # pads to E2.N_PRIOR (77)
    extra = []
    if E2_OFFICIAL.exists():
        try:
            d = json.loads(E2_OFFICIAL.read_text())
            for fam in d.get("families", {}).values():
                po = fam.get("pooled") or {}
                if po.get("p_one_sided") is not None:
                    extra.append(float(po["p_one_sided"]))
        except Exception:
            pass
    # If official E2 is missing, pad so N_prior is still 81 (dummy p=1.0).
    prior = (prior + extra)[:N_PRIOR]
    if len(prior) < N_PRIOR:
        prior = prior + [1.0] * (N_PRIOR - len(prior))
    return prior


def per_session_block(O, **kw):
    rows = []
    for sess in SESSIONS:
        g = O[O.session == sess] if len(O) and "session" in O else O.iloc[0:0]
        m = DT.metrics(g, 1, **kw)
        enrich_metrics(m, g)
        m["market"] = sess
        m["session"] = sess
        rows.append(m)
    return rows


def block(O, **kw):
    rows, pooled = DT.per_market_block(O, MARKETS, **kw)
    for m, inst in zip(rows, MARKETS):
        g = O[O.inst == inst] if len(O) else O
        enrich_metrics(m, g)
    enrich_metrics(pooled, O)
    pooled.update(location_stats(O))
    return rows, pooled


def verdict_of(po):
    # Official pass is zero-cost only (r1 == r0).
    reasons = []
    if not po.get("n"):
        reasons.append("no OOS trades")
    if not ((po.get("avgR") or po.get("avgR_0x") or -1) > 0):
        reasons.append("zero-cost avgR <= 0")
    if not ((po.get("PF") or 0) >= 1.15):
        reasons.append(f"PF {po.get('PF')} < 1.15")
    if not ((po.get("years_positive") or 0) >= 4):
        reasons.append(f"years+ {po.get('years_positive')}/{po.get('n_years', 6)}")
    if not ((po.get("q_bh") or 1) < 0.10):
        reasons.append(f"BH q={po.get('q_bh')} >= 0.10")
    if not ((po.get("mean_td") or 0) >= 4.0):
        reasons.append(f"mean trades/day {po.get('mean_td')} < 4 (basket)")
    passed = bool(
        po.get("n")
        and (po.get("avgR") or po.get("avgR_0x") or -1) > 0
        and (po.get("PF") or 0) >= 1.15
        and (po.get("years_positive") or 0) >= 4
        and (po.get("q_bh") or 1) < 0.10
        and (po.get("mean_td") or 0) >= 4.0
    )
    po["pass"] = passed
    po["verdict"] = ("PASS" if passed else "FAIL") + ("" if passed else " (" + "; ".join(reasons) + ")")
    return po


def official():
    print("E3 official start, prereg", PREREG_SHA, flush=True)
    frames, n_days = _run_window(
        "2012-01-01", "2022-01-01",
        "E3 official 2012-2021 (hold-out locked)", unlock=False,
    )
    O, picks = walk_forward_pooled(frames)
    rows, pooled = block(O, year_lo=2016, year_hi=2021)
    sess_rows = per_session_block(O, year_lo=2016, year_hi=2021)
    p = pooled.get("p_one_sided", 1.0) if pooled.get("n") else 1.0
    prior = collect_prior_81()
    q_all = DT.bh_q(prior + [p, 1.0, 1.0, 1.0])
    pooled["p_one_sided"] = p
    pooled["q_bh"] = float(q_all[len(prior)])
    pooled["p_bonf"] = min(1.0, (p or 1) * N_TOTAL)
    verdict_of(pooled)
    cell_books = {}
    for cname in E3_CELLS:
        parts = []
        for inst in MARKETS:
            df = frames[inst][cname]
            if df is None or len(df) == 0:
                continue
            parts.append(df[(df.year >= 2016) & (df.year <= 2021)].assign(inst=inst, cell=cname))
        C = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
        rws, po = block(C, year_lo=2016, year_hi=2021)
        po.update(location_stats(C))
        cell_books[cname] = {
            "n": int(len(C)), "pooled": po, "markets": rws,
            "sessions": per_session_block(C, year_lo=2016, year_hi=2021),
        }
    report = {
        "prereg_sha": PREREG_SHA, "n_prior": N_PRIOR, "n_total": N_TOTAL,
        "zero_cost": True, "generic_spread": GENERIC_SPREAD,
        "window": ["2012-01-01", "2022-01-01"], "oos_years": TEST_YEARS,
        "n_days": n_days, "picks": picks,
        "families": {"E3": {
            "markets": rows, "sessions": sess_rows, "pooled": pooled,
            "n": int(len(O)), "location": location_stats(O), "cells": cell_books,
        }},
    }
    if len(O):
        O.assign(family="E3").to_csv(TRADES / "E3_oos.csv", index=False)
        for inst, g in O.groupby("inst"):
            g.to_csv(TRADES / f"E3_oos_{inst}.csv", index=False)
    print(
        "E3", "n", pooled.get("n"), "exp0", pooled.get("avgR"),
        "gen", pooled.get("avgR_gen"), "PF", pooled.get("PF"),
        "yrs", pooled.get("years_positive"), "mean_td", pooled.get("mean_td"),
        "half%", (report["families"]["E3"]["location"] or {}).get("pct_correct_half"),
        "picks", picks, "VERDICT", pooled["verdict"], flush=True,
    )
    (RUNS / "official.json").write_text(json.dumps(report, indent=1, default=float))
    write_md(report, official=True)
    print("WROTE", RUNS / "official.json", flush=True)
    return report


def holdout():
    os.environ.setdefault("FXBT_HOLDOUT_NOTE", "E3 previously-seen 2022-2026 confirmation only")
    off = RUNS / "official.json"
    if not off.exists():
        raise SystemExit("official results must be written before the previously-seen check")
    official_rep = json.loads(off.read_text())
    pick = official_rep.get("picks", {}).get(2021) or official_rep.get("picks", {}).get("2021")
    frames, n_days = _run_window(
        "2022-01-01", "2026-11-14",
        "E3 previously-seen 2022-2026 (confirmation only, not for tuning)",
        unlock=True,
    )
    parts = []
    if pick:
        for inst in MARKETS:
            df = frames[inst].get(pick)
            if df is None or len(df) == 0:
                continue
            parts.append(df.assign(pick=pick, inst=inst))
    O = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    rows, pooled = block(O, year_lo=2022, year_hi=2026, end_date="2026-11-13")
    sess_rows = per_session_block(O, year_lo=2022, year_hi=2026, end_date="2026-11-13")
    pooled["verdict"] = "previously-seen (confirmation only, not a pass gate)"
    report = {
        "prereg_sha": PREREG_SHA, "window": ["2022-01-01", "2026-11-13"],
        "label": "previously-seen", "n_days": n_days, "pick": pick,
        "zero_cost": True, "generic_spread": GENERIC_SPREAD,
        "families": {"E3": {
            "markets": rows, "sessions": sess_rows, "pooled": pooled,
            "n": int(len(O)), "location": location_stats(O),
        }},
    }
    if len(O):
        O.assign(family="E3").to_csv(TRADES / "E3_holdout.csv", index=False)
    print(
        "E3 holdout n", pooled.get("n"), "exp0", pooled.get("avgR"),
        "gen", pooled.get("avgR_gen"), "PF", pooled.get("PF"),
        "yrs", pooled.get("years_positive"), "mean_td", pooled.get("mean_td"),
        flush=True,
    )
    (RUNS / "holdout.json").write_text(json.dumps(report, indent=1, default=float))
    write_md(report, official=False)
    print("WROTE", RUNS / "holdout.json", flush=True)
    return report


def _table(L, b, n_years, name_key="market"):
    L += [
        "| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 0× | Exp generic | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    items = b["markets"] + [b["pooled"]]
    for m in items:
        name = m.get(name_key) or m.get("market") or "POOLED"
        if name == "POOLED":
            name = "**Basket**"
        ny = m.get("n_years", n_years)
        if not m.get("n"):
            L.append(
                f"| {name} | 0 | — | — | — | — | — | — | 0 | — | 0/{ny} | "
                f"{DT.fmt(m.get('mean_td'), 3)} | {DT.fmt(m.get('median_td'), 3)} | "
                f"{DT.fmt(m.get('pct_lt4'), 1, pct=True)} |"
            )
            continue
        L.append(
            f"| {name} | {m['n']} | {DT.fmt(100*m['wr'], 1, pct=True)} | "
            f"{DT.fmt(m.get('avg_win'), 3, signed=True)} | {DT.fmt(m.get('avg_loss'), 3, signed=True)} | "
            f"{DT.fmt(m.get('avgR'), 3, signed=True)} | {DT.fmt(m.get('avgR_gen'), 3, signed=True)} | "
            f"{DT.fmt(m.get('PF'), 2)} | {DT.fmt(m.get('totalR'), 1, signed=True)} | {DT.fmt(m.get('maxDD_R'), 1)} | "
            f"{m.get('years_positive')}/{ny} | {DT.fmt(m.get('mean_td'), 3)} | "
            f"{DT.fmt(m.get('median_td'), 3)} | {DT.fmt(m.get('pct_lt4'), 1, pct=True)} |"
        )
    L.append("")


def write_md(report, official=True):
    dest_repo = REPO_OUT / "results.md"
    dest_out = RUNS / ("official.md" if official else "holdout.md")
    L = []
    if official:
        po = report["families"]["E3"]["pooled"]
        loc = report["families"]["E3"].get("location") or {}
        L += [
            "# E3 — multi-session sweep at the extreme — official 2012–2021 results",
            "",
            f"Pre-registration: `reports/e3/prereg.md`, commit **`{PREREG_SHA}`** "
            "(committed before any E3 engine or run).",
            "**Main result is zero-cost** (no spread, commission, slippage, or cost cap). "
            "A secondary **generic broker-neutral estimate** row applies the pre-registered typical retail ECN "
            "one-way spreads as a round-turn (see the prereg for figures and sources). It is not a pass gate.",
            "Five markets (EURUSD, GBPUSD, USDJPY, XAUUSD, USDCAD). Three sessions (AS, LN, NY). "
            f"Walk-forward OOS 2016–2021, pooled train pick, BH N = {N_TOTAL} (81 prior + 4 cells). "
            "Pass requires zero-cost exp > 0, PF ≥ 1.15, ≥ 4/6 years positive, BH q < 0.10, and mean trades/day ≥ 4.",
            "",
            f"## E3 — {po.get('verdict', '')}",
            "",
            f"Basket: **{po.get('n', 0)}** trades, mean **{DT.fmt(po.get('mean_td'), 3)}** /day, "
            f"median **{DT.fmt(po.get('median_td'), 3)}**, "
            f"**{DT.fmt(po.get('pct_lt4'), 1, pct=True)}** of weekdays have fewer than 4 trades. "
            f"Zero-cost exp **{DT.fmt(po.get('avgR'), 3, signed=True)}**, "
            f"generic-spread exp **{DT.fmt(po.get('avgR_gen'), 3, signed=True)}**, "
            f"PF **{DT.fmt(po.get('PF'), 2)}**, years+ {po.get('years_positive')}/{po.get('n_years', 6)}, "
            f"max DD {DT.fmt(po.get('maxDD_R'), 1)}. "
            f"Entry location: median |fill − sweep| = {DT.fmt(loc.get('median_entry_atr'), 3)} ATR, "
            f"{DT.fmt(loc.get('pct_correct_half'), 1, pct=True)} in the correct half. "
            f"Walk-forward picks: {report.get('picks')}.",
            "",
            "### By market (zero-cost official OOS)",
            "",
        ]
        _table(L, report["families"]["E3"], 6)
        L += ["### By session (zero-cost official OOS)", ""]
        _table(L, {"markets": report["families"]["E3"].get("sessions") or [],
                   "pooled": po}, 6)
        L += ["## Per-cell 2016–2021 books (descriptive, zero-cost, not a separate pass gate)", "",
              "| Cell | Trades | WR | Exp 0× | Exp generic | PF | Years + | Mean t/d | Med t/d | % days <4 | Avg win | Avg loss | Max DD | % correct half |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for cname, blk in (report["families"]["E3"].get("cells") or {}).items():
            cpo = blk["pooled"]
            if not cpo.get("n"):
                L.append(f"| {cname} | 0 | — | — | — | — | 0/{cpo.get('n_years', 6)} | "
                         f"{DT.fmt(cpo.get('mean_td'), 3)} | {DT.fmt(cpo.get('median_td'), 3)} | "
                         f"{DT.fmt(cpo.get('pct_lt4'), 1, pct=True)} | — | — | — | — |")
                continue
            L.append(
                f"| {cname} | {cpo['n']} | {DT.fmt(100*cpo['wr'], 1, pct=True)} | "
                f"{DT.fmt(cpo.get('avgR'), 3, signed=True)} | {DT.fmt(cpo.get('avgR_gen'), 3, signed=True)} | "
                f"{DT.fmt(cpo.get('PF'), 2)} | {cpo.get('years_positive')}/{cpo.get('n_years', 6)} | "
                f"{DT.fmt(cpo.get('mean_td'), 3)} | {DT.fmt(cpo.get('median_td'), 3)} | "
                f"{DT.fmt(cpo.get('pct_lt4'), 1, pct=True)} | {DT.fmt(cpo.get('avg_win'), 3, signed=True)} | "
                f"{DT.fmt(cpo.get('avg_loss'), 3, signed=True)} | {DT.fmt(cpo.get('maxDD_R'), 1)} | "
                f"{DT.fmt(cpo.get('pct_correct_half'), 1, pct=True)} |"
            )
        L.append("")
        text = "\n".join(L) + "\n"
        dest_repo.write_text(text)
        dest_out.write_text(text)
    else:
        po = report["families"]["E3"]["pooled"]
        loc = report["families"]["E3"].get("location") or {}
        L += [
            "## Previously-seen 2022-01-01 to 2026-11-13 (confirmation only)",
            "",
            f"Cell frozen from the official walk-forward pick for OOS year 2021: **{report.get('pick')}**. "
            "Not used for tuning or for a pass. Data ends 13 Nov 2026. Main result remains zero-cost.",
            "",
            f"Basket: **{po.get('n', 0)}** trades, mean **{DT.fmt(po.get('mean_td'), 3)}** /day, "
            f"median **{DT.fmt(po.get('median_td'), 3)}**, "
            f"**{DT.fmt(po.get('pct_lt4'), 1, pct=True)}** of weekdays have fewer than 4 trades. "
            f"Exp 0× {DT.fmt(po.get('avgR'), 3, signed=True)}, "
            f"generic {DT.fmt(po.get('avgR_gen'), 3, signed=True)}, "
            f"PF {DT.fmt(po.get('PF'), 2)}, years+ {po.get('years_positive')}/{po.get('n_years', 5)}, "
            f"max DD {DT.fmt(po.get('maxDD_R'), 1)}. "
            f"Entry location: median |fill − sweep| = {DT.fmt(loc.get('median_entry_atr'), 3)} ATR, "
            f"{DT.fmt(loc.get('pct_correct_half'), 1, pct=True)} in the correct half.",
            "",
            "### By market",
            "",
        ]
        _table(L, report["families"]["E3"], 5)
        L += ["### By session", ""]
        _table(L, {"markets": report["families"]["E3"].get("sessions") or [],
                   "pooled": po}, 5)
        extra = "\n".join(L) + "\n"
        dest_out.write_text(extra)
        if dest_repo.exists():
            dest_repo.write_text(dest_repo.read_text().rstrip() + "\n\n" + extra)
        else:
            dest_repo.write_text(extra)
    print("WROTE markdown", dest_out, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["official", "holdout"])
    a = ap.parse_args()
    if a.cmd == "official":
        official()
    else:
        holdout()


if __name__ == "__main__":
    main()
