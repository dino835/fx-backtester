#!/usr/bin/env python
"""E2: buy the swept low, sell the swept high.

Pre-registered in reports/e2/prereg.md (commit c96d54d) before this engine existed.

  python scripts/e2_prereg.py official
  python scripts/e2_prereg.py holdout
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
from fxbt.config import instruments
from fxbt.data.store import load_bars
from fxbt.indicators import ema, chandelier_stops
from fxbt import validation as V
from fxbt.artifacts import artifact_dir, ensure_dirs
import day_trend_prereg as DT
import e1_prereg as E1
import e1_htf_prereg as HTF
import tick_resolver as TR

OUT = artifact_dir("e2_c96d54d", "/workspace/e2_c96d54d")
REPO_OUT = ROOT / "reports" / "e2"
RUNS = OUT / "results"
TRADES = OUT / "trades"


def _ensure_out():
    ensure_dirs(OUT, RUNS, TRADES, REPO_OUT)

PREREG_SHA = "c96d54de254077c48237bf1d0d32f54c7c569716"
MARKETS = E1.MARKETS
INDEX = E1.INDEX
TEST_YEARS = E1.TEST_YEARS
N_PRIOR = 77
N_CELLS = 4
N_TOTAL = N_PRIOR + N_CELLS
WARMUP_DAYS = 420
MAX_LEGS = 4
NY = E1.NY
LON = E1.LON
MAXCOST = E1.MAXCOST

TR.fetch_hour = lambda *a, **k: "skip-no-network"

# tight: 15% of range OR 0.35x ATR; loose: 25% OR 0.60x ATR
E2_CELLS = {
    "E2-A": dict(mode="limit", cap_p=0.15, cap_y=0.35),
    "E2-B": dict(mode="limit", cap_p=0.25, cap_y=0.60),
    "E2-C": dict(mode="rejection", cap_p=0.15, cap_y=0.35),
    "E2-D": dict(mode="rejection", cap_p=0.25, cap_y=0.60),
}

E1_OFFICIAL = Path("/workspace/e1_6a5a99e/results/official.json")
HTF_OFFICIAL = Path("/workspace/e1_htf_ced8764/results/official.json")
DT_OFFICIAL = Path("/workspace/day_trend_3ec2ecb/results/official.json")

ROW_COLS = [
    "year", "dts", "dte", "r0", "r1", "r15", "r1_dk", "cost", "side",
    "news", "overnight", "mfe", "day_id", "leg",
    "wr_high", "wr_low", "mid", "sweep_ext", "fill_px", "atr",
    "entry_atr", "correct_half", "mode", "exit_kind",
]


# ----- location rules --------------------------------------------------------

def cap_ok(fill: float, sweep: float, wr_width: float, atr: float, p: float, y: float) -> bool:
    """True if |fill-sweep| is within p*range OR y*ATR (the cap is the wider of the two)."""
    if not all(np.isfinite(x) for x in (fill, sweep, wr_width, atr, p, y)):
        return False
    dist = abs(float(fill) - float(sweep))
    return dist <= float(p) * max(float(wr_width), 0.0) or dist <= float(y) * max(float(atr), 0.0)


def correct_half(fill: float, mid: float, side: int) -> bool:
    """Shorts must fill at or above mid (premium); longs at or below (discount)."""
    if not np.isfinite(fill) or not np.isfinite(mid) or side == 0:
        return False
    return (fill >= mid) if side < 0 else (fill <= mid)


def limit_price(sweep: float, side: int, atr: float, k: float = 0.05) -> float:
    """Limit just inside the wick: toward the market by k*ATR."""
    return float(sweep) - k * float(atr) if side < 0 else float(sweep) + k * float(atr)


def entry_atr_dist(fill: float, sweep: float, atr: float) -> float:
    if not np.isfinite(atr) or atr <= 0:
        return float("nan")
    return abs(float(fill) - float(sweep)) / float(atr)


# ----- prep ------------------------------------------------------------------

def last_m15_swings(m15_sh, m15_sl, m15_index, t_open, lookback=pd.Timedelta(hours=24), right=1,
                    m15_ts=None):
    """Last confirmed 3-bar M15 swing high/low with confirmation ending at or before t_open
    and the pivot itself inside the lookback window.

    Walks only the 24h lookback window (plus the confirmation lag), not the whole history.
    """
    t0 = t_open - lookback
    bar_ns = 15 * 60 * 10**9
    t_open_ns = int(pd.Timestamp(t_open).value)
    t0_ns = int(pd.Timestamp(t0).value)
    ts = m15_ts if m15_ts is not None else np.asarray(pd.DatetimeIndex(m15_index).asi8, dtype=np.int64)
    # confirmation bar starts at ts[i]; it completes at ts[i] + 15m
    # pivot is `right` bars earlier
    end_i = int(np.searchsorted(ts, t_open_ns, side="right"))
    start_i = int(np.searchsorted(ts, t0_ns - bar_ns * int(right), side="left"))
    hi = lo = np.nan
    for i in range(end_i - 1, start_i - 1, -1):
        conf_end = int(ts[i]) + bar_ns
        if conf_end > t_open_ns:
            continue
        pivot_t = int(ts[i]) - bar_ns * int(right)
        if np.isfinite(m15_sh[i]) and not np.isfinite(hi) and pivot_t >= t0_ns:
            hi = float(m15_sh[i])
        if np.isfinite(m15_sl[i]) and not np.isfinite(lo) and pivot_t >= t0_ns:
            lo = float(m15_sl[i])
        if np.isfinite(hi) and np.isfinite(lo):
            break
    return hi, lo


def prep(inst, start, end):
    early = (pd.Timestamp(start, tz="UTC") - pd.Timedelta(days=WARMUP_DAYS)).strftime("%Y-%m-%d")
    D = E1.prep(inst, early, end)
    ohlc = pd.DataFrame(
        {"open": D["o"], "high": D["h"], "low": D["l"], "close": D["c"]},
        index=D["index"],
    )
    d1, _h4 = HTF.resample_htf(ohlc)
    D["d1"] = d1
    # M15 3-bar swings (left=1, right=1) from the M5 book
    m15 = ohlc.resample("15min", label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}
    ).dropna()
    sh, slv = DT.confirmed_swings(m15.high.to_numpy(), m15.low.to_numpy(), left=1, right=1)
    D["m15_index"] = m15.index
    D["m15_ts"] = np.asarray(m15.index.asi8, dtype=np.int64)
    D["m15_sh"] = sh
    D["m15_sl"] = slv
    ch_l, ch_s, _ = chandelier_stops(D["h"], D["l"], D["c"], n=22, mult=3.0)
    D["ch_long"] = ch_l
    D["ch_short"] = ch_s
    return D


def d1_dir_at_open(D, t):
    return HTF.d1_ema_dir(D["d1"], t)


# ----- signals ---------------------------------------------------------------

def _minutes(D, inst):
    if inst in INDEX:
        return 9 * 60 + 30, D["ny_m"]
    return 8 * 60, D["lon_m"]


def _find_m1(D, ts_ns, side="left"):
    t1 = D["m1"]["ts"]
    if side == "left":
        return int(np.searchsorted(t1, int(ts_ns), "left"))
    return int(np.searchsorted(t1, int(ts_ns), "right"))


def _limit_fill_m1(D, start_ns, end_ns, side, limit):
    """First M1 in [start_ns, end_ns) that trades through the limit. Returns (m1_i, raw_px) or None."""
    t1 = D["m1"]["ts"]
    a = int(np.searchsorted(t1, int(start_ns), "left"))
    z = int(np.searchsorted(t1, int(end_ns), "left"))
    o, h, l = D["m1"]["o"], D["m1"]["h"], D["m1"]["l"]
    z = min(z, len(o))
    if a >= z:
        return None
    if side < 0:
        hits = np.flatnonzero(h[a:z] >= limit)
        if len(hits) == 0:
            return None
        j = a + int(hits[0])
        raw = o[j] if o[j] > limit else limit
        return j, float(raw)
    hits = np.flatnonzero(l[a:z] <= limit)
    if len(hits) == 0:
        return None
    j = a + int(hits[0])
    raw = o[j] if o[j] < limit else limit
    return j, float(raw)


def _cutoff_15_ny(D, a, z):
    """Index and timestamp of the first M5 bar at or after 15:00 America/New_York."""
    ny = D["ny_m"]
    for k in range(a, z):
        if ny[k] >= 15 * 60:
            return k, int(D["ts"][k])
    return z, int(D["ts"][min(z, D["n"] - 1)])


def _working_range(D, a, j, an_h, an_l, open_m, minutes):
    sess_h = float(np.max(D["h"][a:j + 1]))
    sess_l = float(np.min(D["l"][a:j + 1]))
    aged = (minutes[j] - open_m) >= 30
    wr_h = max(an_h, sess_h) if aged else an_h
    wr_l = min(an_l, sess_l) if aged else an_l
    return wr_h, wr_l, 0.5 * (wr_h + wr_l)


def _fill_px_from_raw(D, m1_i, raw, side):
    slip0 = float(D["ic"].get("slippage") or 0.0) + raw * float(D["ic"].get("slippage_pct") or 0.0)
    i5 = int(D["m1"]["i5"][min(m1_i, len(D["m1"]["i5"]) - 1)])
    sp1 = float(D["sp"][min(i5, D["n"] - 1)])
    return (raw + sp1 + slip0) if side > 0 else (raw - slip0), i5, slip0, sp1


def sig_e2(D, cell, days, inst, skip_counts=None):
    mode, p, y = cell["mode"], float(cell["cap_p"]), float(cell["cap_y"])
    open_m, minutes = _minutes(D, inst)
    out = []
    cap_skip = 0
    otherwise = 0
    for a, z, fh, day_id in days:
        if z - a < 8:
            continue
        t_open = D["index"][a]
        side = int(d1_dir_at_open(D, t_open))
        if side == 0:
            continue
        aw = E1.asia_ohlc(D, a, inst)
        asia_h = aw["h"] if aw else np.nan
        asia_l = aw["l"] if aw else np.nan
        sw_h, sw_l = last_m15_swings(
            D["m15_sh"], D["m15_sl"], D["m15_index"], t_open, m15_ts=D.get("m15_ts"),
        )
        highs = [x for x in (asia_h, sw_h) if np.isfinite(x)]
        lows = [x for x in (asia_l, sw_l) if np.isfinite(x)]
        if not highs or not lows:
            continue
        an_h, an_l = max(highs), min(lows)
        if an_h <= an_l:
            continue
        cut, cut_ns = _cutoff_15_ny(D, a, z)
        if cut - a < 4:
            continue
        sweep_on, sweep_ext, sweep_i = False, np.nan, -1
        last_ext = None
        used_i = set()
        n_day = 0
        scanned_from = scanned_limit = None
        for j in range(a, cut):
            atr = D["atr"][j]
            wr_h, wr_l, mid = _working_range(D, a, j, an_h, an_l, open_m, minutes)
            if not np.isfinite(atr) or atr <= 0 or (wr_h - wr_l) < 0.5 * atr:
                continue
            # start / extend a sweep in the allowed direction
            if side < 0 and D["h"][j] > wr_h:
                if last_ext is not None and D["h"][j] <= last_ext and not sweep_on:
                    pass
                else:
                    if not sweep_on or not np.isfinite(sweep_ext) or D["h"][j] > sweep_ext:
                        if not sweep_on:
                            sweep_i = j
                            scanned_from = scanned_limit = None
                        sweep_ext = float(D["h"][j])
                        sweep_on = True
                    else:
                        sweep_ext = max(sweep_ext, float(D["h"][j]))
            elif side > 0 and D["l"][j] < wr_l:
                if last_ext is not None and D["l"][j] >= last_ext and not sweep_on:
                    pass
                else:
                    if not sweep_on or not np.isfinite(sweep_ext) or D["l"][j] < sweep_ext:
                        if not sweep_on:
                            sweep_i = j
                            scanned_from = scanned_limit = None
                        sweep_ext = float(D["l"][j])
                        sweep_on = True
                    else:
                        sweep_ext = min(sweep_ext, float(D["l"][j]))
            if not sweep_on:
                continue
            if side < 0:
                sweep_ext = max(sweep_ext, float(D["h"][j]))
            else:
                sweep_ext = min(sweep_ext, float(D["l"][j]))

            width = wr_h - wr_l
            start_ns = int(D["ts"][j + 1]) if (j + 1) < D["n"] else int(D["ts"][j])
            fill_info = None
            why = None
            if mode == "limit":
                lim = limit_price(sweep_ext, side, atr)
                easier = (
                    scanned_from is None
                    or start_ns < scanned_from
                    or (side < 0 and lim > scanned_limit)
                    or (side > 0 and lim < scanned_limit)
                )
                if not easier:
                    continue
                hit = _limit_fill_m1(D, start_ns, cut_ns, side, lim)
                scanned_from, scanned_limit = start_ns, lim
                if hit is None:
                    continue  # keep the sweep alive for a later retrace
                m1_i, raw = hit
                i5 = int(D["m1"]["i5"][m1_i])
                if i5 >= cut:
                    continue
                fill_info = ("limit", m1_i, raw, i5)
                why = "limit"
            else:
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
                if (not cap_ok(D["c"][j], sweep_ext, width, atr, p, y)
                        or not correct_half(D["c"][j], mid, side)
                        or not cap_ok(nxt, sweep_ext, width, atr, p, y)
                        or not correct_half(nxt, mid, side)):
                    sweep_on, sweep_ext, sweep_i = False, np.nan, -1
                    scanned_from = scanned_limit = None
                    continue
                m1_i = _find_m1(D, D["ts"][j + 1], "left")
                if m1_i >= len(D["m1"]["o"]):
                    continue
                raw = float(D["m1"]["o"][m1_i])
                fill_info = ("rejection" if rej else "bos", m1_i, raw, j + 1)
                why = "rejection" if rej else "bos"

            if fill_info is None:
                continue
            why, m1_i, raw, i_bar = fill_info
            fill_px, i5, slip0, sp1 = _fill_px_from_raw(D, m1_i, raw, side)
            jb = int(min(max(i5, j), D["n"] - 1))
            wr_h, wr_l, mid = _working_range(D, a, jb, an_h, an_l, open_m, minutes)
            width = wr_h - wr_l
            atr_f = D["atr"][jb] if np.isfinite(D["atr"][jb]) and D["atr"][jb] > 0 else atr
            if (not cap_ok(fill_px, sweep_ext, width, atr_f, p, y)) or (not correct_half(fill_px, mid, side)):
                sweep_on, sweep_ext, sweep_i = False, np.nan, -1
                scanned_from = scanned_limit = None
                continue
            if side < 0:
                stop = sweep_ext + 0.15 * atr_f + D["cost_unit"]
            else:
                stop = sweep_ext - 0.15 * atr_f - D["cost_unit"]
            dist0 = (fill_px - stop) * side
            if not np.isfinite(dist0) or dist0 <= 0 or dist0 < 0.3 * atr_f:
                sweep_on, sweep_ext, sweep_i = False, np.nan, -1
                scanned_from = scanned_limit = None
                continue
            comm0 = float(D["ic"].get("commission_per_million") or 0.0) / 1e6 * fill_px
            cost1 = sp1 + 2 * slip0 + 2 * comm0
            otherwise += 1
            if cost1 / dist0 > MAXCOST:
                cap_skip += 1
                sweep_on, sweep_ext, sweep_i = False, np.nan, -1
                scanned_from = scanned_limit = None
                continue
            if n_day >= MAX_LEGS or m1_i in used_i:
                continue
            sig = dict(
                i=int(jb),
                side=int(side), stop=float(stop), ex=int(z),
                trail="ch", k_atr=3.0, day_id=int(day_id),
                wr_high=float(wr_h), wr_low=float(wr_l), mid=float(mid),
                sweep_ext=float(sweep_ext), fill_m1=int(m1_i), fill_raw=float(raw),
                fill_px=float(fill_px), atr=float(atr_f), mode=why,
                ch_long=D["ch_long"], ch_short=D["ch_short"],
            )
            out.append(sig)
            used_i.add(m1_i)
            n_day += 1
            last_ext = sweep_ext
            sweep_on, sweep_ext, sweep_i = False, np.nan, -1
            scanned_from = scanned_limit = None
            if n_day >= MAX_LEGS:
                break
    if skip_counts is not None:
        skip_counts["cap"] = skip_counts.get("cap", 0) + cap_skip
        skip_counts["otherwise"] = skip_counts.get("otherwise", 0) + otherwise
    return out


# ----- simulation from a known M1 fill --------------------------------------

def sim_from_fill(D, s, cm, sp=None, maxcost=MAXCOST):
    """Like DT.sim_trail, but the fill is already located on the M1 path.

    The 10% cost cap and the 0.3×ATR stop floor are applied at signal time;
    this path does not re-filter them (maxcost is accepted for API symmetry).
    """
    ic = D["ic"]
    sp5 = D["sp"] if sp is None else sp
    m1 = D["m1"]
    side = int(s["side"])
    ex = int(s["ex"])
    a = int(s["fill_m1"])
    stop = float(s["stop"])
    if a >= len(m1["o"]):
        return None
    raw = float(s["fill_raw"])
    slip0 = lambda p: float(ic.get("slippage") or 0.0) + p * float(ic.get("slippage_pct") or 0.0)
    comm0 = float(ic.get("commission_per_million") or 0.0) / 1e6
    slip = lambda p: slip0(p) * cm
    comm = comm0 * cm
    i5 = m1["i5"]
    sp_e = float(sp5[int(i5[a])]) * cm
    fill = raw + sp_e + slip(raw) if side > 0 else raw - slip(raw)
    risk = (fill - stop) * side
    if not np.isfinite(risk) or risk <= 0:
        return None
    trail = stop
    extreme = fill
    k_atr = float(s.get("k_atr", 3.0))
    ch_long, ch_short = s.get("ch_long"), s.get("ch_short")
    T1, o1, h1, l1 = m1["ts"], m1["o"], m1["h"], m1["l"]
    zx = int(np.searchsorted(T1, D["ts"][min(ex, D["n"] - 1)]))
    if a >= zx:
        return None
    last_closed = int(i5[a])
    mfe = 0.0

    def tighter(cand, cur):
        if not np.isfinite(cand):
            return cur
        return cand if (cand - cur) * side > 0 else cur

    for j in range(a, zx):
        closed = int(i5[j]) - 1
        if closed > last_closed and closed >= 0:
            atr = D["atr"][closed]
            if np.isfinite(atr) and atr > 0:
                cand = extreme - side * k_atr * atr
                trail = tighter(cand, trail)
            band = (ch_long if side > 0 else ch_short)
            if band is not None and closed < len(band):
                trail = tighter(float(band[closed]), trail)
            last_closed = closed
        spj = float(sp5[int(i5[j])]) * cm
        lo_ = l1[j] if side > 0 else l1[j] + spj
        hi_ = h1[j] if side > 0 else h1[j] + spj
        fav = hi_ if side > 0 else lo_
        mfe = max(mfe, (fav - fill) * side / risk)
        extreme = max(extreme, hi_) if side > 0 else min(extreme, lo_)
        if (lo_ <= trail) if side > 0 else (hi_ >= trail):
            if side > 0:
                px = min(o1[j], trail) - slip(trail)
            else:
                px = max(o1[j] + spj, trail) + slip(trail)
            rr = (px - fill) * side / risk - comm * 2 * fill / risk
            dte = int(T1[j])
            overnight = 1 if DT._overnight(D, s["i"], dte) else 0
            cost_R = (sp_e + slip(fill) + comm * 2 * fill) / risk
            return rr, cost_R, mfe, DT.EXIT_TRAIL, dte, overnight
    jx = min(zx, len(o1) - 1)
    spx = float(sp5[int(i5[jx])]) * cm
    px = (o1[jx] - slip(o1[jx])) if side > 0 else (o1[jx] + spx + slip(o1[jx]))
    rr = (px - fill) * side / risk - comm * 2 * fill / risk
    dte = int(T1[jx])
    overnight = 1 if DT._overnight(D, s["i"], dte) else 0
    cost_R = (sp_e + slip(fill) + comm * 2 * fill) / risk
    return rr, cost_R, mfe, DT.EXIT_TIME, dte, overnight


def run_sims(D, s):
    news = 1 if D["news"][int(s["i"])] else 0
    r1 = sim_from_fill(D, s, 1.0, sp=D["sp"], maxcost=MAXCOST)
    if r1 is None:
        return None
    r0 = sim_from_fill(D, s, 0.0, sp=D["sp"], maxcost=1e9)
    r15 = sim_from_fill(D, s, 1.5, sp=D["sp"], maxcost=1e9)
    rdk = sim_from_fill(D, s, 1.0, sp=D["sp_dk"], maxcost=1e9)
    if r0 is None or r15 is None:
        return None
    r1_dk = rdk[0] if rdk is not None else np.nan
    return r0[0], r1[0], r15[0], r1_dk, r1[1], news, r1[2], r1[4], r1[5], r1[3]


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
        r0, r1, r15, r1_dk, cost, news, mfe, dte, overnight, cls = r
        half = 1 if correct_half(s["fill_px"], s["mid"], s["side"]) else 0
        atrd = entry_atr_dist(s["fill_px"], s["sweep_ext"], s["atr"])
        rows.append((
            int(D["year"][s["i"]]), dts, int(dte), float(r0), float(r1), float(r15),
            float(r1_dk) if r1_dk is not None else float("nan"),
            float(cost), int(s["side"]), int(news), int(overnight),
            float(mfe), day, n_day,
            float(s["wr_high"]), float(s["wr_low"]), float(s["mid"]),
            float(s["sweep_ext"]), float(s["fill_px"]), float(s["atr"]),
            float(atrd), int(half), str(s.get("mode") or ""), int(cls),
        ))
        last_dte = int(dte)
        n_day += 1
    return rows


def to_df(rows, inst, cell):
    if not rows:
        return pd.DataFrame(columns=ROW_COLS + ["inst", "cell"])
    df = pd.DataFrame(rows, columns=ROW_COLS)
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
    days = DT.day_slices(D, inst)
    t0 = pd.Timestamp(start, tz="UTC")
    days = [d for d in days if D["index"][d[0]] >= t0]
    res = {"_n_days": len(days), "_cap_skip": 0, "_otherwise": 0}
    res["E2"] = {}
    for cname, cell in E2_CELLS.items():
        counts = {}
        sigs = sig_e2(D, cell, days, inst, skip_counts=counts)
        res["E2"][cname] = simulate_list(D, sigs)
        res["_cap_skip"] += counts.get("cap", 0)
        res["_otherwise"] += counts.get("otherwise", 0)
    return inst, res


def walk_forward_pooled(frames):
    """One cell per OOS year, scored on the pooled six-market train book."""
    oos, picks = [], {}
    for y in TEST_YEARS:
        best, bs = None, -1e18
        for cname in E2_CELLS:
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
            r = t.r1.to_numpy(float)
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
    with Pool(min(6, len(MARKETS))) as pool:
        raw = dict(pool.map(job, jobs))
    frames, n_days = {}, {}
    cap_skip = otherwise = 0
    for inst, res in raw.items():
        n_days[inst] = res.get("_n_days")
        cap_skip += int(res.get("_cap_skip") or 0)
        otherwise += int(res.get("_otherwise") or 0)
        frames[inst] = {c: to_df(res["E2"][c], inst, c) for c in E2_CELLS}
    return frames, n_days, {"cap_skip": cap_skip, "otherwise_valid": otherwise}


def collect_prior_77():
    prior_ps = DT.collect_prior_ps()
    extra = []
    for path in (DT_OFFICIAL, E1_OFFICIAL, HTF_OFFICIAL):
        if not path.exists():
            continue
        try:
            d = json.loads(path.read_text())
            for fam in d.get("families", {}).values():
                po = fam.get("pooled") or {}
                if po.get("p_one_sided") is not None:
                    extra.append(float(po["p_one_sided"]))
        except Exception:
            pass
    prior = (list(prior_ps) + extra)[:N_PRIOR]
    if len(prior) < N_PRIOR:
        prior = prior + [1.0] * (N_PRIOR - len(prior))
    return prior


def location_stats(O):
    if O is None or len(O) == 0 or "entry_atr" not in O:
        return dict(median_entry_atr=None, pct_correct_half=None, n_loc=0)
    atrd = pd.to_numeric(O["entry_atr"], errors="coerce")
    half = pd.to_numeric(O["correct_half"], errors="coerce")
    return dict(
        median_entry_atr=float(atrd.median()) if atrd.notna().any() else None,
        pct_correct_half=float(100.0 * half.mean()) if half.notna().any() else None,
        n_loc=int(half.notna().sum()),
    )


def official():
    print("E2 official start, prereg", PREREG_SHA, flush=True)
    frames, n_days, skips = _run_window(
        "2012-01-01", "2022-01-01",
        "E2 official 2012-2021 (hold-out locked)", unlock=False,
    )
    O, picks = walk_forward_pooled(frames)
    rows, pooled = DT.per_market_block(O, MARKETS, year_lo=2016, year_hi=2021)
    loc = location_stats(O)
    pooled.update(loc)
    pooled["cost_cap_skipped"] = int(skips["cap_skip"])
    pooled["cost_cap_otherwise"] = int(skips["otherwise_valid"])
    p = pooled.get("p_one_sided", 1.0) if pooled.get("n") else 1.0
    prior = collect_prior_77()
    # N=81: 77 prior + 4 pre-registered cells. Dummy p=1.0 keep the BH n at 81
    # without inventing extra discovered tests.
    q_all = DT.bh_q(prior + [p, 1.0, 1.0, 1.0])
    pooled["p_one_sided"] = p
    pooled["q_bh"] = float(q_all[len(prior)])
    pooled["p_bonf"] = min(1.0, (p or 1) * N_TOTAL)
    DT.verdict_of(pooled)
    # Descriptive per-cell 2016-2021 books (no walk-forward pick)
    cell_books = {}
    for cname in E2_CELLS:
        parts = []
        for inst in MARKETS:
            df = frames[inst][cname]
            if df is None or len(df) == 0:
                continue
            parts.append(df[(df.year >= 2016) & (df.year <= 2021)].assign(inst=inst, cell=cname))
        C = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
        _r, po = DT.per_market_block(C, MARKETS, year_lo=2016, year_hi=2021)
        po.update(location_stats(C))
        cell_books[cname] = {"n": int(len(C)), "pooled": po}
    report = {
        "prereg_sha": PREREG_SHA, "n_prior": N_PRIOR, "n_total": N_TOTAL,
        "window": ["2012-01-01", "2022-01-01"], "oos_years": TEST_YEARS,
        "n_days": n_days, "picks": picks, "cost_cap": skips,
        "families": {"E2": {"markets": rows, "pooled": pooled, "n": int(len(O)),
                            "location": loc, "cells": cell_books}},
    }
    if len(O):
        O.assign(family="E2").to_csv(TRADES / "E2_oos.csv", index=False)
        for inst, g in O.groupby("inst"):
            g.to_csv(TRADES / f"E2_oos_{inst}.csv", index=False)
    print("E2", "n", pooled.get("n"), "avgR", pooled.get("avgR"), "1.5x", pooled.get("avgR_15x"),
          "0x", pooled.get("avgR_0x"), "PF", pooled.get("PF"), "yrs", pooled.get("years_positive"),
          "mean_td", pooled.get("mean_td"), "med_td", pooled.get("median_td"),
          "pct_lt4", pooled.get("pct_lt4"), "entryATR", loc.get("median_entry_atr"),
          "half%", loc.get("pct_correct_half"), "cap_skip", skips["cap_skip"],
          "VERDICT", pooled["verdict"], flush=True)
    (RUNS / "official.json").write_text(json.dumps(report, indent=1, default=float))
    write_md(report, official=True)
    print("WROTE", RUNS / "official.json", flush=True)
    return report


def holdout():
    os.environ.setdefault("FXBT_HOLDOUT_NOTE", "E2 previously-seen 2022-2026 confirmation only")
    off = RUNS / "official.json"
    if not off.exists():
        raise SystemExit("official results must be written before the previously-seen check")
    official_rep = json.loads(off.read_text())
    pick = official_rep.get("picks", {}).get(2021) or official_rep.get("picks", {}).get("2021")
    frames, n_days, skips = _run_window(
        "2022-01-01", "2026-11-14",
        "E2 previously-seen 2022-2026 (confirmation only, not for tuning)",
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
    rows, pooled = DT.per_market_block(O, MARKETS, year_lo=2022, year_hi=2026, end_date="2026-11-13")
    loc = location_stats(O)
    pooled.update(loc)
    pooled["verdict"] = "previously-seen (confirmation only, not a pass gate)"
    report = {
        "prereg_sha": PREREG_SHA, "window": ["2022-01-01", "2026-11-13"],
        "label": "previously-seen", "n_days": n_days, "pick": pick,
        "cost_cap": skips,
        "families": {"E2": {"markets": rows, "pooled": pooled, "n": int(len(O)), "location": loc}},
    }
    if len(O):
        O.assign(family="E2").to_csv(TRADES / "E2_holdout.csv", index=False)
    print("E2 holdout n", pooled.get("n"), "avgR", pooled.get("avgR"),
          "1.5x", pooled.get("avgR_15x"), "0x", pooled.get("avgR_0x"),
          "mean_td", pooled.get("mean_td"), "entryATR", loc.get("median_entry_atr"),
          "half%", loc.get("pct_correct_half"), flush=True)
    (RUNS / "holdout.json").write_text(json.dumps(report, indent=1, default=float))
    write_md(report, official=False)
    print("WROTE", RUNS / "holdout.json", flush=True)
    return report


def write_md(report, official=True):
    dest_repo = REPO_OUT / "results.md"
    dest_out = RUNS / ("official.md" if official else "holdout.md")
    L = []
    if official:
        po = report["families"]["E2"]["pooled"]
        loc = report["families"]["E2"].get("location") or {}
        cap = report.get("cost_cap") or {}
        L += [
            "# E2 — buy the swept low, sell the swept high — official 2012–2021 results",
            "",
            f"Pre-registration: `reports/e2/prereg.md`, commit **`{PREREG_SHA}`** "
            "(committed before any E2 engine or run).",
            "Walk-forward OOS 2016–2021, six markets, Exness raw, 2× spread on news, "
            "M5 signals, M1 path, Chandelier(22,3) trail, flatten at 16:00 America/New_York. "
            "D1 EMA50/EMA200 filter always on. Train pick is pooled across markets. "
            f"BH N = {N_TOTAL} (77 prior + 4 cells).",
            "Pass requires 1.5× avg R > 0, PF at 1× ≥ 1.15, ≥ 4/6 years positive, "
            "BH q < 0.10, and mean trades/day across the six-market basket ≥ 4.",
            "",
            f"## E2 — {po.get('verdict', '')}",
            "",
            f"Basket frequency: mean **{DT.fmt(po.get('mean_td'), 3)}** trades/day, "
            f"median **{DT.fmt(po.get('median_td'), 3)}**, "
            f"**{DT.fmt(po.get('pct_lt4'), 1, pct=True)}** of weekdays have fewer than 4 trades. "
            f"Gross (0×) expectancy **{DT.fmt(po.get('avgR_0x'), 3, signed=True)}**. "
            f"Entry location: median |fill − sweep| = **{DT.fmt(loc.get('median_entry_atr'), 3)}** ATR, "
            f"**{DT.fmt(loc.get('pct_correct_half'), 1, pct=True)}** of fills in the correct half. "
            f"10% cost cap skipped **{cap.get('cap_skip', 0)}** otherwise-valid setups "
            f"(out of {cap.get('otherwise_valid', 0)}). "
            f"Walk-forward picks: {report.get('picks')}. Overnight holds: {po.get('overnight_n', 0)}.",
            "",
        ]
        E1._table(L, report["families"]["E2"], 6)
        # per-cell descriptive
        L += ["## Per-cell 2016–2021 books (descriptive, not a separate pass gate)", "",
              "| Cell | Trades | WR | Exp 0× | Exp 1× | Exp 1.5× | PF | Years + | Mean t/d | Median |fill−sweep| ATR | % correct half |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for cname, blk in (report["families"]["E2"].get("cells") or {}).items():
            cpo = blk["pooled"]
            if not cpo.get("n"):
                L.append(f"| {cname} | 0 | — | — | — | — | — | 0/{cpo.get('n_years', 6)} | "
                         f"{DT.fmt(cpo.get('mean_td'), 3)} | — | — |")
                continue
            L.append(
                f"| {cname} | {cpo['n']} | {DT.fmt(100*cpo['wr'], 1, pct=True)} | "
                f"{DT.fmt(cpo.get('avgR_0x'), 3, signed=True)} | {DT.fmt(cpo.get('avgR'), 3, signed=True)} | "
                f"{DT.fmt(cpo.get('avgR_15x'), 3, signed=True)} | {DT.fmt(cpo.get('PF'), 2)} | "
                f"{cpo.get('years_positive')}/{cpo.get('n_years', 6)} | {DT.fmt(cpo.get('mean_td'), 3)} | "
                f"{DT.fmt(cpo.get('median_entry_atr'), 3)} | {DT.fmt(cpo.get('pct_correct_half'), 1, pct=True)} |"
            )
        L.append("")
        text = "\n".join(L) + "\n"
        dest_repo.write_text(text)
        dest_out.write_text(text)
    else:
        po = report["families"]["E2"]["pooled"]
        loc = report["families"]["E2"].get("location") or {}
        L += [
            "## Previously-seen 2022-01-01 to 2026-11-13 (confirmation only)",
            "",
            f"Cell frozen from the official 2018–2021 train pick (OOS year 2021): **{report.get('pick')}**. "
            "Not used for tuning or for a pass. Data ends 13 Nov 2026.",
            "",
            f"Basket: mean **{DT.fmt(po.get('mean_td'), 3)}** trades/day, "
            f"median **{DT.fmt(po.get('median_td'), 3)}**, "
            f"**{DT.fmt(po.get('pct_lt4'), 1, pct=True)}** of weekdays have fewer than 4 trades. "
            f"Exp 0× {DT.fmt(po.get('avgR_0x'), 3, signed=True)}, "
            f"1× {DT.fmt(po.get('avgR'), 3, signed=True)}, "
            f"1.5× {DT.fmt(po.get('avgR_15x'), 3, signed=True)}, "
            f"PF {DT.fmt(po.get('PF'), 2)}, years+ {po.get('years_positive')}/{po.get('n_years', 5)}. "
            f"Entry location: median |fill − sweep| = {DT.fmt(loc.get('median_entry_atr'), 3)} ATR, "
            f"{DT.fmt(loc.get('pct_correct_half'), 1, pct=True)} in the correct half.",
            "",
        ]
        E1._table(L, report["families"]["E2"], 5)
        extra = "\n".join(L) + "\n"
        dest_out.write_text(extra)
        if dest_repo.exists():
            dest_repo.write_text(dest_repo.read_text().rstrip() + "\n\n" + extra)
        else:
            dest_repo.write_text(extra)
    print("WROTE markdown", dest_out, flush=True)


def main():
    _ensure_out()
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["official", "holdout"])
    a = ap.parse_args()
    if a.cmd == "official":
        official()
    else:
        holdout()


if __name__ == "__main__":
    main()
