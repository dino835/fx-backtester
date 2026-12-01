#!/usr/bin/env python
"""Session-open families O1–O3 + portfolio P. Pre-registered in reports/session_open/prereg.md
(commit 06eea53, before this engine existed). Official run: 2012-2021 walk-forward, hold-out locked.
  python scripts/session_open_prereg.py official
  python scripts/session_open_prereg.py holdout     # previously-seen 2022-2026, once, after official results exist
  python scripts/session_open_prereg.py daycheck    # 26-27 Nov 2026 gold, if bars exist
"""
from __future__ import annotations
import os, sys, json, math, argparse, copy
from pathlib import Path
from zoneinfo import ZoneInfo
from multiprocessing import Pool
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.chdir(ROOT)

import numpy as np, pandas as pd, yaml
from fxbt import runner, validation as V
from fxbt.config import instruments, load_yaml
from fxbt.data.store import load_bars
from fxbt.artifacts import artifact_dir, ensure_dirs
from fxbt.costs import apply_cost_profile
import tick_resolver as TR

OUT = artifact_dir("session_open_5599357", "/workspace/session_open_5599357")
REPO_OUT = ROOT / "reports" / "session_open"
RUNS = OUT / "results"
TRADES = OUT / "trades"


def _ensure_out():
    ensure_dirs(OUT, RUNS, TRADES, REPO_OUT)

PREREG_SHA = "06eea5309a305689e8bd34bd499c384c121495d5"
CORE = ["XAUUSD", "NAS100", "SPX500"]
MAJORS = ["EURUSD", "GBPUSD", "USDJPY"]
TEST_YEARS = list(range(2016, 2022))
WEEKS = len(pd.bdate_range("2016-01-01", "2021-12-31")) / 5
N_PRIOR = 66
N_TESTS = 4
N_TOTAL = N_PRIOR + N_TESTS
NY = ZoneInfo("America/New_York")
LON = ZoneInfo("Europe/London")
P = dict(maxcost=0.10, part=0.5, part_at=2.0, be_at=2.0, tR=4.0)
COSTS = yaml.safe_load((ROOT / "config" / "costs.yaml").read_text())
NEWS_WIN = 30  # minutes, as prereg

# Disable network tick fetches (cached ticks only).
TR.fetch_hour = lambda *a, **k: "skip-no-network"

O1_CELLS = {
    "O1-A": dict(range_min=15, stop="opp"),
    "O1-B": dict(range_min=15, stop="1x"),
    "O1-C": dict(range_min=30, stop="opp"),
    "O1-D": dict(range_min=30, stop="1x"),
}
O2_CELLS = {
    "O2-A": dict(prior="asia_or_last2h", k=1.5),
    "O2-B": dict(prior="asia_or_last2h", k=2.0),
    "O2-C": dict(prior="prev_day", k=1.5),
    "O2-D": dict(prior="prev_day", k=2.0),
}
O3_CELLS = {
    "O3-A": dict(drive_min=30, anchor="vwap"),
    "O3-B": dict(drive_min=30, anchor="ema20"),
    "O3-C": dict(drive_min=60, anchor="vwap"),
    "O3-D": dict(drive_min=60, anchor="ema20"),
}
FAMILIES = {"O1": O1_CELLS, "O2": O2_CELLS, "O3": O3_CELLS}
COLS = ["year", "dts", "r0", "r1", "r15", "r1_dk", "cost", "side", "sess", "news", "cell"]


def lot_comm_per_million(entry, price, inst):
    if "commission_per_lot_side" not in entry:
        return float(entry.get("commission_per_million") or 0.0)
    lot = float(entry["commission_per_lot_side"])
    cs = float(entry.get("contract_size") or 100000)
    if inst.endswith("JPY") or not price or price <= 0:
        return lot * 1e6 / cs
    return lot * 1e6 / (cs * price)


def overlay_exness(ic, inst, price, sp_arr):
    profiles = COSTS["profiles"]["exness_raw"]["instruments"]
    entry = dict(profiles.get(inst) or {})
    out = copy.deepcopy(ic)
    for k, v in entry.items():
        if k in ("src", "unverified", "note", "broker_symbol", "swap_long", "swap_short"):
            continue
        out[k] = v
    if "commission_per_lot_side" in entry:
        out["commission_per_lot_side"] = float(entry["commission_per_lot_side"])
        out["contract_size"] = float(entry.get("contract_size") or out.get("contract_size") or 100000)
        out["commission_per_million"] = lot_comm_per_million(entry, price, inst)
    if "spread" in entry:
        sp_ex = np.full(len(sp_arr), float(entry["spread"]), dtype=float)
    else:
        sp_ex = sp_arr.copy()
    return out, sp_ex


def news_mask(index, inst):
    cal = pd.read_csv(ROOT / "data" / "calendar" / "economic_calendar.csv")
    cal = cal[cal.impact.isin(["high"]) & (cal.all_day.astype(str) != "True")]
    if inst in ("XAUUSD", "NAS100", "SPX500"):
        ccys = ["USD"]
    else:
        ccys = [inst[:3], inst[3:6]]
    t = pd.to_datetime(cal[cal.currency.isin(ccys)].time_utc, utc=True)
    t = t[(t >= "2011-12-01") & (t < "2027-01-01")]
    if t.empty:
        return np.zeros(len(index), dtype=bool)
    ev = np.sort(pd.DatetimeIndex(t).asi8)
    ts = index.asi8
    # ±30 min
    w = 30 * 60 * 10**9
    i = np.searchsorted(ev, ts)
    m = np.zeros(len(ts), dtype=bool)
    for k in range(len(ts)):
        j = i[k]
        if j < len(ev) and ev[j] - ts[k] <= w:
            m[k] = True
        elif j > 0 and ts[k] - ev[j - 1] <= w:
            m[k] = True
    return m


def prep(inst, start, end):
    """M5 + M1 path, dual spreads, news mask, session clocks. Hold-out is the caller's job."""
    ic0 = instruments()[inst]
    # Load a little warmup for EMA/ATR
    ws = (pd.Timestamp(start, tz="UTC") - pd.Timedelta(days=10)).isoformat()
    b5 = load_bars(inst, "M5", ic0, ws, end)
    b1 = load_bars(inst, "M1", ic0, ws, end)
    # weekday only (indices already thinner)
    b5 = b5[b5.index.dayofweek < 5]
    price = float(np.nanmedian(b5.close.to_numpy()))
    ic, sp_ex = overlay_exness(ic0, inst, price, b5.spread.fillna(0).to_numpy(float))
    sp_dk = b5.spread.fillna(0).to_numpy(float)
    news = news_mask(b5.index, inst)
    sp_off = sp_ex.copy()
    sp_off[news] *= 2.0  # official: 2× spread on news bars
    o, h, l, c = (b5[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    atr = pd.Series(tr).ewm(span=14, adjust=False).mean().shift(1).bfill().to_numpy()
    typ = (h + l + c) / 3.0
    ema20 = pd.Series(c).ewm(span=20, adjust=False).mean().shift(1).to_numpy()  # causal: prior EMA
    ts = b5.index.asi8.copy()
    if ts.max() < 1e17:
        ts = ts * 1000
    # M1 aligned
    t1 = b1.index.asi8.copy()
    if t1.max() < 1e17:
        t1 = t1 * 1000
    i5 = np.clip(np.searchsorted(ts, t1, "right") - 1, 0, len(ts) - 1)
    m1 = dict(ts=t1, o=b1.open.to_numpy(float), h=b1.high.to_numpy(float),
              l=b1.low.to_numpy(float), c=b1.close.to_numpy(float), i5=i5)
    idx = b5.index
    ny = idx.tz_convert(NY)
    lon = idx.tz_convert(LON)
    year = idx.year.to_numpy()
    D = dict(inst=inst, ic=ic, o=o, h=h, l=l, c=c, atr=atr, typ=typ, ema20=ema20,
             sp=sp_off, sp_ex=sp_ex, sp_dk=sp_dk, news=news,
             ts=ts, m1=m1, index=idx, year=year,
             ny_h=ny.hour.to_numpy(), ny_m=ny.minute.to_numpy() + ny.hour.to_numpy() * 60,
             lon_h=lon.hour.to_numpy(), lon_m=lon.minute.to_numpy() + lon.hour.to_numpy() * 60,
             ny_date=ny.normalize().asi8, lon_date=lon.normalize().asi8,
             dow=idx.dayofweek.to_numpy(), n=len(c))
    return D


def session_slices(D, inst):
    """List of (name, start_idx, end_idx) for official sessions. end is time-stop bar (16:00 NY)."""
    out = []
    ny_m, lon_m = D["ny_m"], D["lon_m"]
    ny_d, lon_d = D["ny_date"], D["lon_date"]
    # 16:00 NY = 960 minutes
    stop = 16 * 60
    # Gold: London 08:00 Europe/London and NY 08:00 America/New_York
    if inst == "XAUUSD":
        # London
        starts = np.flatnonzero((lon_m == 8 * 60) | ((lon_m > 8 * 60) & (lon_m < 8 * 60 + 5) & np.r_[True, lon_d[1:] != lon_d[:-1]]))
        # first bar at or after 08:00 London each London date
        seen = set()
        for i in range(D["n"]):
            if lon_m[i] < 8 * 60:
                continue
            d = int(lon_d[i])
            if d in seen:
                continue
            if lon_m[i] >= stop and False:
                continue
            seen.add(d)
            # end: first bar at or after 16:00 NY on the overlapping NY calendar... use 16:00 NY same UTC timeline
            # find last bar before 16:00 NY after i
            j = i
            while j < D["n"] and not (D["ny_m"][j] >= stop and j > i):
                j += 1
            if j <= i + 3:
                continue
            out.append(("London", i, j))
        seen = set()
        for i in range(D["n"]):
            if ny_m[i] < 8 * 60:
                continue
            d = int(ny_d[i])
            if d in seen:
                continue
            seen.add(d)
            j = i
            while j < D["n"] and not (D["ny_m"][j] >= stop and j > i):
                j += 1
            if j <= i + 3:
                continue
            out.append(("NY", i, j))
    else:
        # NY cash 09:30
        seen = set()
        for i in range(D["n"]):
            if ny_m[i] < 9 * 60 + 30:
                continue
            d = int(ny_d[i])
            if d in seen:
                continue
            seen.add(d)
            j = i
            while j < D["n"] and not (D["ny_m"][j] >= stop and j > i):
                j += 1
            if j <= i + 3:
                continue
            out.append(("NY", i, j))
    return out


def sim_mkt_resolved(D, s, P, cm, sp=None):
    """Market entry at next M5 open, M1 path, ticks on same-bar ambiguity. Same cost cap as entry_loop."""
    ic = D["ic"]
    sp5 = D["sp"] if sp is None else sp
    m1 = D["m1"]
    side, i, ex = s["side"], s["i"], s["ex"]
    if i + 1 >= ex or i + 1 >= len(D["o"]):
        return None
    slip0 = lambda p: ic.get("slippage", 0.0) + p * ic.get("slippage_pct", 0.0)
    comm0 = ic.get("commission_per_million", 0.0) / 1e6
    slip = lambda p: slip0(p) * cm
    comm = comm0 * cm
    e0 = D["o"][i + 1]
    dist0 = (e0 - s["stop"]) * side
    if dist0 <= 0 or dist0 < 0.3 * D["atr"][i]:
        return None
    stop = e0 - side * dist0
    if (sp5[i] + 2 * slip0(e0) + 2 * comm0 * e0) / dist0 > P["maxcost"]:
        return None
    T1, o, h, l, i5 = m1["ts"], m1["o"], m1["h"], m1["l"], m1["i5"]
    a = np.searchsorted(T1, D["ts"][i + 1])
    zx = np.searchsorted(T1, D["ts"][min(ex, len(D["ts"]) - 1)])
    if a >= len(o) or a >= zx:
        return None
    # fill at first M1 of the next M5 (plus spread for buys)
    fill = o[a] + sp5[i5[a]] * cm + slip(o[a]) if side > 0 else o[a] - slip(o[a])
    j0 = a
    risk = (fill - stop) * side
    if risk <= 0:
        return None
    tR = P["tR"]
    tp = fill + side * tR * risk
    pa, pf_, be_at = P["part_at"], P["part"], P["be_at"]
    S = dict(rem=1.0, rr=0.0, st=stop, mfe=0.0, part=False, be=False, cls=1, done=False)

    def step(op, lo_, hi_):
        if (lo_ <= S["st"]) if side > 0 else (hi_ >= S["st"]):
            px = (min(op, S["st"]) - slip(S["st"])) if side > 0 else (max(op, S["st"]) + slip(S["st"]))
            S["rr"] += S["rem"] * (px - fill) * side / risk
            S["cls"] = 2 if S["mfe"] < 0.5 else 3 if S["mfe"] < 1.0 else 4
            S["done"] = True
            return
        fav = hi_ if side > 0 else lo_
        S["mfe"] = max(S["mfe"], (fav - fill) * side / risk)
        if pf_ > 0 and not S["part"] and S["mfe"] >= pa:
            S["rr"] += pf_ * pa
            S["rem"] -= pf_
            S["part"] = True
        if be_at is not None and not S["be"] and S["mfe"] >= be_at:
            S["st"] = fill
            S["be"] = True
        if (fav - tp) * side >= 0:
            S["rr"] += S["rem"] * (tp - fill) * side / risk
            S["cls"] = 0
            S["done"] = True

    xi = zx
    for j in range(j0, zx):
        spj = sp5[i5[j]] * cm
        lo_, hi_ = (l[j], h[j]) if side > 0 else (l[j] + spj, h[j] + spj)
        hit = (lo_ <= S["st"]) if side > 0 else (hi_ >= S["st"])
        fav = hi_ if side > 0 else lo_
        mf = (fav - fill) * side / risk
        nxt = min([x for x, on in ((pa, pf_ > 0 and not S["part"]), (be_at if be_at is not None else 1e9, not S["be"]), (tR, True)) if on])
        if hit and mf >= nxt:
            TR.STATS["m1_amb"] = TR.STATS.get("m1_amb", 0) + 1
            hr = T1[j] - T1[j] % (3600 * 10**9)
            Tk = TR.load_ticks(D["inst"], hr)
            if Tk is not None and len(Tk[0]):
                k = (Tk[0] >= T1[j]) & (Tk[0] < T1[j] + 60 * 10**9)
                if k.any():
                    TR.STATS["tick_resolved"] = TR.STATS.get("tick_resolved", 0) + 1
                    px = Tk[1][k] if side > 0 else Tk[2][k]
                    for p_ in px:
                        step(p_, p_, p_)
                        if S["done"]:
                            break
                    if not S["done"]:
                        step(o[j] + (0 if side > 0 else spj), lo_, hi_)
                    if S["done"]:
                        xi = j
                        break
                    continue
            TR.AMB.append((D["inst"], int(T1[j])))
        step(o[j] + (0 if side > 0 else spj), lo_, hi_)
        if S["done"]:
            xi = j
            break
    if not S["done"]:
        jx = min(zx, len(o) - 1)
        spx = sp5[i5[jx]] * cm
        px = (o[jx] - slip(o[jx])) if side > 0 else (o[jx] + spx + slip(o[jx]))
        S["rr"] += S["rem"] * (px - fill) * side / risk
    rr = S["rr"] - comm * 2 * fill / risk
    return rr, (sp5[i5[j0]] * cm + slip(fill) + comm * 2 * fill) / risk, S["mfe"], S["cls"]


def sim_lim(D, s, P, cm, sp=None):
    if sp is not None:
        old = D["sp"]
        D["sp"] = sp
        try:
            r = TR.sim_resolved(D, s, P, cm)
        finally:
            D["sp"] = old
    else:
        r = TR.sim_resolved(D, s, P, cm)
    if r is None:
        return None
    return r[0], r[1], r[2], r[3]


def run_sims(D, s, P, official_cap=True):
    """Return (r0, r1, r15, r1_dk, cost, news) or None. Trade list decided on official 1× cap."""
    news = 1 if D["news"][s["i"]] else 0
    kind = s.get("etype", "mkt")
    fn = sim_lim if kind == "lim" else sim_mkt_resolved
    # official cap at 1× with official spreads (exness + news 2× already in D["sp"])
    if not official_cap:
        P = {**P, "maxcost": 1e9}
    r1 = fn(D, s, P, 1.0)
    if r1 is None:
        return None
    r0 = fn(D, s, {**P, "maxcost": 1e9}, 0.0)
    r15 = fn(D, s, {**P, "maxcost": 1e9}, 1.5)
    rdk = fn(D, s, {**P, "maxcost": 1e9}, 1.0, sp=D["sp_dk"])
    if r0 is None or r15 is None:
        return None
    r1_dk = rdk[0] if rdk is not None else np.nan
    return r0[0], r1[0], r15[0], r1_dk, r1[1], news


# ---------------- signals ----------------
def sig_o1(D, cell, sessions):
    rng, stopm = cell["range_min"], cell["stop"]
    out = []
    for sn, a, z in sessions:
        # range bars: [a, a + n) covering rng minutes; M5 so n = rng/5
        n = max(1, rng // 5)
        b = a + n
        if b + 1 >= z:
            continue
        rh, rl = D["h"][a:b].max(), D["l"][a:b].min()
        width = rh - rl
        if not np.isfinite(width) or width <= 0:
            continue
        side = 0
        sig = None
        for j in range(b, z - 1):
            if D["c"][j] > rh:
                side, sig = 1, j
                break
            if D["c"][j] < rl:
                side, sig = -1, j
                break
        if not side:
            continue
        if stopm == "opp":
            stop = rl if side > 0 else rh
        else:
            stop = D["c"][sig] - side * width
        out.append(dict(i=sig, side=side, etype="mkt", stop=stop, tgt=("R", 4.0),
                        ex=z, sess=sn, exp=sig + 2, lim=D["o"][min(sig + 1, z - 1)]))
    return out


def window_hl(D, start_m, end_m, minutes_arr, date_arr, before_i):
    """High/low of bars with start_m <= minute < end_m on the most recent date strictly before bar before_i."""
    # find last bar < before_i in that window
    i = before_i - 1
    if i < 0:
        return None
    # walk back to find a completed window
    target_dates = []
    # previous date relative to this bar's date on the same clock
    d0 = int(date_arr[i])
    # search previous occurrences
    j = i
    last_d = None
    hs, ls = [], []
    # Use vectorized mask up to i
    sl = slice(0, i + 1)
    m = minutes_arr[sl]
    in_w = (m >= start_m) & (m < end_m)
    if not in_w.any():
        return None
    dates = date_arr[sl][in_w]
    # most recent date that is complete, i.e. date < current session date or same date if window already ended
    cur_d = int(date_arr[before_i]) if before_i < len(date_arr) else int(date_arr[i])
    cur_m = minutes_arr[before_i] if before_i < len(minutes_arr) else 0
    # if we're already past end_m on cur_d, that window is complete
    complete = dates[dates < cur_d]
    if (cur_m >= end_m) and (dates == cur_d).any():
        duse = cur_d
    elif len(complete):
        duse = int(complete[-1])
    else:
        return None
    mask = in_w & (date_arr[sl] == duse)
    idx = np.flatnonzero(mask)
    if len(idx) < 3:
        return None
    return float(D["h"][idx].max()), float(D["l"][idx].min())


def fvg_at(D, i, side):
    """FVG confirmed at bar i (candle 3 of the 3-candle pattern); displacement is i-1.
    side>0 bullish FVG, side<0 bearish. Returns (near, far) or None."""
    if i < 2 or i >= D["n"]:
        return None
    c1h, c1l = D["h"][i - 2], D["l"][i - 2]
    c3h, c3l = D["h"][i], D["l"][i]
    if side > 0:
        if c1h < c3l:
            near, far = c3l, c1h  # near = top of gap
            if near <= far:
                return None
            return near, far
    else:
        if c1l > c3h:
            near, far = c3h, c1l  # near = bottom of gap
            if near >= far:
                return None
            return near, far
    return None


def displacement(D, i, side, k):
    rng = D["h"][i] - D["l"][i]
    if rng < k * D["atr"][i] or D["atr"][i] <= 0:
        return False
    # close in outer 25% in the trade direction
    if side > 0:
        return D["c"][i] >= D["h"][i] - 0.25 * rng and D["c"][i] > D["o"][i]
    return D["c"][i] <= D["l"][i] + 0.25 * rng and D["c"][i] < D["o"][i]


def sig_o2(D, cell, sessions, inst):
    prior, k = cell["prior"], cell["k"]
    out = []
    for sn, a, z in sessions:
        # prior window H/L just before this session
        if prior == "asia_or_last2h":
            if inst == "XAUUSD":
                hl = window_hl(D, 19 * 60, 24 * 60, D["ny_m"], D["ny_date"], a)
            else:
                hl = window_hl(D, 14 * 60, 16 * 60, D["ny_m"], D["ny_date"], a)
        else:
            if inst == "XAUUSD":
                hl = window_hl(D, 0, 17 * 60, D["lon_m"], D["lon_date"], a)
            else:
                hl = window_hl(D, 9 * 60 + 30, 16 * 60, D["ny_m"], D["ny_date"], a)
        if hl is None:
            continue
        ph, pl = hl
        # entry window: session start to 12:00 of that session clock
        if inst == "XAUUSD" and sn == "London":
            cap_m, marr = 12 * 60, D["lon_m"]
        else:
            cap_m, marr = 12 * 60, D["ny_m"]
        # swept flags
        swept_hi = swept_lo = False
        for j in range(a, min(z, D["n"])):
            if marr[j] >= cap_m:
                break
            if D["h"][j] > ph:
                swept_hi = True
            if D["l"][j] < pl:
                swept_lo = True
            # displacement is bar j, FVG confirmed at j+1
            if j + 2 >= min(z, D["n"]):
                continue
            # short after high sweep
            if swept_hi and displacement(D, j, -1, k) and D["c"][j] < ph:
                i_fvg = j + 1
                fv = fvg_at(D, i_fvg, -1)
                if fv and i_fvg + 1 < z:
                    near, far = fv
                    stop = min(D["l"][j], pl if swept_lo else D["l"][j]) - 0.1 * D["atr"][j]
                    # actually stop beyond displacement extreme AND swept high
                    stop = max(D["h"][j], ph) + 0.1 * D["atr"][j]
                    out.append(dict(i=i_fvg, side=-1, etype="lim", lim=near, stop=stop,
                                    tgt=("R", 4.0), ex=z, sess=sn, exp=i_fvg + 7))
                    break
            if swept_lo and displacement(D, j, 1, k) and D["c"][j] > pl:
                i_fvg = j + 1
                fv = fvg_at(D, i_fvg, 1)
                if fv and i_fvg + 1 < z:
                    near, far = fv
                    stop = min(D["l"][j], pl) - 0.1 * D["atr"][j]
                    out.append(dict(i=i_fvg, side=1, etype="lim", lim=near, stop=stop,
                                    tgt=("R", 4.0), ex=z, sess=sn, exp=i_fvg + 7))
                    break
    return out


def session_vwap(D, a, j):
    """VWAP from session start a through bar j-1 (equal weight typical price)."""
    typ = D["typ"][a:j]
    if len(typ) == 0:
        return np.nan
    return float(typ.mean())


def sig_o3(D, cell, sessions):
    Dmin, anc = cell["drive_min"], cell["anchor"]
    n = max(1, Dmin // 5)
    out = []
    for sn, a, z in sessions:
        b = a + n
        if b + 2 >= z:
            continue
        sess_open = D["o"][a]
        drive_c = D["c"][b - 1]
        move = drive_c - sess_open
        if abs(move) < 0.5 * D["atr"][b - 1] or D["atr"][b - 1] <= 0:
            continue
        side = 1 if move > 0 else -1
        # running typ sum for vwap
        typ_sum = D["typ"][a:b].sum()
        cnt = n
        taken = False
        for j in range(b, z - 1):
            typ_sum += D["typ"][j]
            cnt += 1
            anchor = (typ_sum / cnt) if anc == "vwap" else D["ema20"][j]
            if not np.isfinite(anchor):
                continue
            if side > 0:
                touched = D["l"][j] <= anchor and D["c"][j] > anchor and D["c"][j] > sess_open
                stop = D["l"][j] - 1.0 * D["atr"][j]
            else:
                touched = D["h"][j] >= anchor and D["c"][j] < anchor and D["c"][j] < sess_open
                stop = D["h"][j] + 1.0 * D["atr"][j]
            if touched:
                out.append(dict(i=j, side=side, etype="mkt", stop=stop, tgt=("R", 4.0),
                                ex=z, sess=sn, exp=j + 2, lim=D["o"][min(j + 1, z - 1)]))
                taken = True
                break
    return out


SIG = {"O1": sig_o1, "O2": sig_o2, "O3": sig_o3}


def simulate_list(D, signals, cell_name, P):
    rows, last = [], -1
    for s in signals:
        if s["i"] <= last:
            continue
        r = run_sims(D, s, P)
        if r is None:
            continue
        r0, r1, r15, r1_dk, cost, news = r
        last = s["i"]  # one at a time; session uniqueness already in signal gen
        d = D["year"][s["i"]]
        sess_id = 0 if s["sess"] == "London" else 1
        rows.append((int(d), int(D["ts"][s["i"]]), r0, r1, r15, r1_dk, cost, int(s["side"]),
                     sess_id, news, 0))
    return rows


def job(args):
    inst, start, end = args
    TR.AMB.clear()
    D = prep(inst, start, end)
    sessions = session_slices(D, inst)
    res = {}
    for fam, cells in FAMILIES.items():
        res[fam] = {}
        for cname, cell in cells.items():
            if fam == "O2":
                S = SIG[fam](D, cell, sessions, inst)
            else:
                S = SIG[fam](D, cell, sessions)
            rows = simulate_list(D, S, cname, P)
            res[fam][cname] = np.array(rows, float).reshape(-1, len(COLS) - 1) if False else np.array(
                [(*r[:-1], hash(cname) % 10_000) for r in rows], float).reshape(-1, len(COLS))
            # store cell name as sidecar because float hash is ugly — keep a python list too
            res[fam][cname] = rows  # list of tuples; add cell as string later
            res[fam][cname + "_name"] = cname
        res["_n_sessions"] = len(sessions)
        res["_amb"] = list(TR.AMB)
        res["_stats"] = dict(TR.STATS)
    return inst, res


def to_df(rows, inst, cell):
    if not rows:
        return pd.DataFrame(columns=COLS + ["inst"])
    df = pd.DataFrame(rows, columns=["year", "dts", "r0", "r1", "r15", "r1_dk", "cost", "side", "sess", "news", "_x"][:len(rows[0])])
    # rows don't include _x
    if "r1_dk" not in df.columns:
        # 10-tuple without _x
        df = pd.DataFrame(rows, columns=["year", "dts", "r0", "r1", "r15", "r1_dk", "cost", "side", "sess", "news"])
    df["inst"] = inst
    df["cell"] = cell
    df["year"] = df["year"].astype(int)
    return df


def walk_forward(frames):
    """frames: inst -> cell_name -> DataFrame. Pick per inst, per year on train mean-SE, >=30 trades."""
    oos, picks = [], {}
    for inst, cells in frames.items():
        for y in TEST_YEARS:
            best, bs, bm = None, -1e18, None
            for cname, df in cells.items():
                t = df[(df.year >= y - 4) & (df.year < y)]
                if len(t) < 30:
                    continue
                r = t.r1.to_numpy()
                sc = r.mean() - r.std(ddof=1) / math.sqrt(len(r))
                if sc > bs:
                    best, bs, bm = cname, sc, float(r.mean())
            picks[f"{inst}|{y}"] = best
            if best is not None:
                d = cells[best]
                oos.append(d[d.year == y].assign(pick=best))
    O = pd.concat(oos, ignore_index=True) if oos else pd.DataFrame()
    return O, picks


def metrics(O, nmk, weeks=WEEKS, year_lo=2016, year_hi=2021, rcol="r1", r15col="r15"):
    if O is None or len(O) == 0:
        return {"n": 0, "trades_day": 0.0, "winners_wk": 0.0, "winners_wk_pair": 0.0}
    O = O.sort_values("dts")
    r1, r15 = O[rcol].to_numpy(), O[r15col].to_numpy()
    days = len(pd.bdate_range(f"{year_lo}-01-01", f"{year_hi}-12-31"))
    weeks = days / 5.0
    cum = np.cumsum(r1)
    dd = float(np.min(cum - np.maximum.accumulate(np.r_[0, cum])[1:])) if len(r1) else None
    yr = O.groupby("year")[rcol].agg(["mean", "sum", "size"])
    # ensure all years present
    years_pos = int((yr["sum"] > 0).sum())
    n_years = year_hi - year_lo + 1
    # missing years count as not positive
    t = r1.mean() / (r1.std(ddof=1) / math.sqrt(len(r1))) if len(r1) > 2 and r1.std(ddof=1) > 0 else 0
    pos, neg = r1[r1 > 0].sum(), -r1[r1 < 0].sum()
    pf = float(pos / neg) if neg > 0 else (float("inf") if pos > 0 else None)
    wins = int((r1 > 0).sum())
    out = dict(n=int(len(O)), wr=float((r1 > 0).mean()), avgR=float(r1.mean()),
               avgR_15x=float(np.nanmean(r15)), avgR_0x=float(O.r0.mean()) if "r0" in O else None,
               avgR_dk=float(np.nanmean(O.r1_dk)) if "r1_dk" in O and O.r1_dk.notna().any() else None,
               PF=pf, totalR=float(r1.sum()), maxDD_R=dd,
               years_positive=years_pos, n_years=n_years,
               yearly_sumR={int(k): float(v) for k, v in yr["sum"].items()},
               trades_day=len(O) / days, trades_wk=len(O) / weeks,
               winners_wk=wins / weeks, winners_wk_pair=wins / weeks / max(nmk, 1),
               p_one_sided=float(1 - NormalDist().cdf(t)) if t else 1.0, t=float(t),
               news_share=float(O.news.mean()) if "news" in O else None)
    return out


def bh_q(ps):
    ps = np.asarray(ps, float)
    n = len(ps)
    o = np.argsort(ps)
    q = np.empty(n)
    q[o] = np.minimum.accumulate((ps[o] * n / np.arange(1, n + 1))[::-1])[::-1]
    return np.minimum(q, 1.0)


def collect_prior_ps():
    """Best-effort prior p-values, padded to N_PRIOR with 1.0 (conservative for new tests)."""
    ps = []
    for p in [
        ROOT / "reports/swing_prereg/runs/main.json",
        ROOT / "reports/swing_prereg/runs/fix_S1_S2_S3.json",
        ROOT / "reports/ignition_prereg/runs/core_resolver.json",
        ROOT / "reports/entry_loop/trials.json",
        ROOT / "reports/portfolio_loop/trials.json",
    ]:
        if not p.exists():
            continue
        try:
            d = json.loads(p.read_text())
        except Exception:
            continue
        def walk(x):
            if isinstance(x, dict):
                if "p_one_sided" in x and x["p_one_sided"] is not None:
                    ps.append(float(x["p_one_sided"]))
                if "p" in x and isinstance(x["p"], (int, float)):
                    ps.append(float(x["p"]))
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
        walk(d)
    # unique-ish keep all (overcount is ok; we then truncate/pad to N_PRIOR)
    if len(ps) >= N_PRIOR:
        return ps[:N_PRIOR]
    return ps + [1.0] * (N_PRIOR - len(ps))


def per_market_block(O, markets, **kw):
    rows = []
    for inst in markets:
        g = O[O.inst == inst] if len(O) else O
        m = metrics(g, 1, **kw)
        m["market"] = inst
        rows.append(m)
    pooled = metrics(O, len(markets), **kw)
    pooled["market"] = "POOLED"
    return rows, pooled


def combine_portfolio(Os):
    """Earlier signal wins if the same market would be in two trades at once.
    Use dts as entry ns, and approximate occupancy until... we don't have exit ts easily.
    Approximate: one trade per market per calendar day (sess already one per session).
    For P, drop a later trade on the same inst with dts in the same NY session / same day+sess.
    """
    if not Os:
        return pd.DataFrame()
    T = pd.concat(Os, ignore_index=True, sort=False)
    if len(T) == 0:
        return T
    T = T.sort_values(["dts", "inst"])
    keep = []
    last = {}
    for rec in T.itertuples(index=False):
        key = (rec.inst, int(rec.year), int(getattr(rec, "sess", 0)))
        # also block if dts is close to last on this inst (within 6 hours)
        dts = int(rec.dts)
        prev = last.get(rec.inst)
        if prev is not None and dts - prev < 6 * 3600 * 10**9:
            continue
        keep.append(rec)
        last[rec.inst] = dts
    return pd.DataFrame(keep)


def official():
    V.guard("2012-01-01", "2022-01-01", False, "session_open official 2012-2021 (hold-out locked)")
    print("session_open official start, prereg", PREREG_SHA, flush=True)
    jobs = [(i, "2012-01-01", "2022-01-01") for i in CORE]
    with Pool(3) as pool:
        raw = dict(pool.map(job, jobs))
    frames = {fam: {} for fam in FAMILIES}
    n_sess = {}
    for inst, res in raw.items():
        n_sess[inst] = res.get("_n_sessions")
        for fam in FAMILIES:
            frames[fam][inst] = {}
            for cname in FAMILIES[fam]:
                frames[fam][inst][cname] = to_df(res[fam][cname], inst, cname)
    # walk-forward
    report = {"prereg_sha": PREREG_SHA, "n_prior": N_PRIOR, "n_total": N_TOTAL,
              "window": ["2012-01-01", "2022-01-01"], "oos_years": TEST_YEARS,
              "n_sessions": n_sess, "families": {}, "picks": {}}
    Os = []
    prior_ps = collect_prior_ps()
    new_ps = []
    for fam in ("O1", "O2", "O3"):
        O, picks = walk_forward(frames[fam])
        report["picks"][fam] = picks
        rows, pooled = per_market_block(O, CORE)
        report["families"][fam] = {"markets": rows, "pooled": pooled, "n": int(len(O))}
        if len(O):
            O.assign(family=fam).to_csv(TRADES / f"{fam}_oos.csv", index=False)
            Os.append(O.assign(family=fam))
        new_ps.append(pooled.get("p_one_sided", 1.0) if pooled.get("n") else 1.0)
        print(fam, "n", pooled.get("n"), "avgR", pooled.get("avgR"), "1.5x", pooled.get("avgR_15x"),
              "PF", pooled.get("PF"), "yrs", pooled.get("years_positive"), flush=True)
    Ptf = combine_portfolio(Os)
    rows, pooled = per_market_block(Ptf, CORE)
    report["families"]["P"] = {"markets": rows, "pooled": pooled, "n": int(len(Ptf))}
    if len(Ptf):
        Ptf.to_csv(TRADES / "P_oos.csv", index=False)
    new_ps.append(pooled.get("p_one_sided", 1.0) if pooled.get("n") else 1.0)
    q = bh_q(prior_ps + new_ps)[len(prior_ps):]
    for fam, qq, p in zip(("O1", "O2", "O3", "P"), q, new_ps):
        po = report["families"][fam]["pooled"]
        po["q_bh"] = float(qq)
        po["p_one_sided"] = p
        po["p_bonf"] = min(1.0, (p or 1) * N_TOTAL)
        po["pass"] = bool(
            po.get("n") and (po.get("avgR_15x") or -1) > 0 and (po.get("PF") or 0) >= 1.15
            and (po.get("years_positive") or 0) >= 4 and qq < 0.10
        )
        # reasons
        reasons = []
        if not po.get("n"):
            reasons.append("no OOS trades")
        if not ((po.get("avgR_15x") or -1) > 0):
            reasons.append("1.5x avgR <= 0")
        if not ((po.get("PF") or 0) >= 1.15):
            reasons.append(f"PF {po.get('PF')} < 1.15")
        if not ((po.get("years_positive") or 0) >= 4):
            reasons.append(f"years+ {po.get('years_positive')}/6")
        if not (qq < 0.10):
            reasons.append(f"BH q={qq:.3f} >= 0.10")
        po["verdict"] = ("PASS" if po["pass"] else "FAIL") + ("" if po["pass"] else " (" + "; ".join(reasons) + ")")
        print("VERDICT", fam, po["verdict"], flush=True)
    (RUNS / "official.json").write_text(json.dumps(report, indent=1, default=float))
    write_md(report, official=True)
    print("WROTE", RUNS / "official.json", flush=True)
    return report


def fmt(x, nd=3, signed=False):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x)) and not math.isinf(x) if isinstance(x, float) else False):
        return "—"
    if x is None:
        return "—"
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    if isinstance(x, float) and math.isnan(x):
        return "—"
    if signed or (isinstance(x, (int, float)) and x < 0):
        return f"{x:+.{nd}f}"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def write_md(report, official=True, extra=""):
    L = []
    if official:
        L += [
            "# Session-open O1–O3 — official 2012–2021 results",
            "",
            f"Pre-registration: `reports/session_open/prereg.md`, commit **`{PREREG_SHA}`** (committed before any O1/O2/O3 run).",
            "Walk-forward OOS 2016–2021, Exness raw costs, 2× spread on news, tick/M1 resolver, no swap. Hold-out locked.",
            "Pass requires 1.5× avg R > 0, PF at 1× ≥ 1.15, ≥ 4/6 years positive, and BH q < 0.10 at N = 70 (66 prior + 4).",
            "",
        ]
    for fam in ("O1", "O2", "O3", "P"):
        b = report["families"][fam]
        po = b["pooled"]
        L += [f"## {fam} — {po.get('verdict', '')}", ""]
        L += ["| Market | Trades | Trades/day | Win rate | Avg R 1× | Avg R 1.5× | Avg R Dukascopy 1× | PF | Max DD R | Years + | Winners/wk |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for m in b["markets"] + [po]:
            name = m.get("market") or m.get("label") or "POOLED"
            if name == "POOLED":
                name = "**Pooled**"
            if not m.get("n"):
                L.append(f"| {name} | 0 | 0 | — | — | — | — | — | — | 0/{m.get('n_years',6)} | 0 |")
                continue
            L.append(
                f"| {name} | {m['n']} | {m['trades_day']:.3f} | {m['wr']*100:.0f}% | "
                f"{fmt(m['avgR'], signed=True)} | {fmt(m['avgR_15x'], signed=True)} | {fmt(m.get('avgR_dk'), signed=True)} | "
                f"{fmt(m['PF'], 2)} | {fmt(m['maxDD_R'], 1)} | {m['years_positive']}/{m['n_years']} | "
                f"{m['winners_wk']:.2f} |"
            )
        L.append("")
        if fam != "P":
            L.append(f"Pooled trades/day across 3 markets: **{po.get('trades_day', 0):.3f}** vs ~4/day aim.")
        else:
            L.append(f"Portfolio trades/day across 3 markets (overlap reduced): **{po.get('trades_day', 0):.3f}** vs ~4/day aim.")
        L.append("")
    L.append(extra)
    text = "\n".join(L)
    (REPO_OUT / "results.md").write_text(text)
    (OUT / "results" / "official.md").write_text(text)
    return text


def holdout():
    # require official results
    off = RUNS / "official.json"
    if not off.exists():
        raise SystemExit("run official first")
    official = json.loads(off.read_text())
    os.environ[V.UNLOCK_ENV] = V.UNLOCK_VALUE
    V.guard("2022-01-01", "2027-01-01", True,
            "PREVIOUSLY SEEN hold-out: one-time 2022-2026 confirmation of frozen session_open O1-O3 (no tuning)")
    print("session_open holdout (previously seen) start", flush=True)
    # last train window 2018-2021 picks: from official picks for year 2021
    picks = official["picks"]
    last = {fam: {k.split("|")[0]: v for k, v in picks[fam].items() if k.endswith("|2021")} for fam in FAMILIES}
    jobs = [(i, "2018-01-01", "2026-11-14") for i in CORE]  # include 2018-2021 to build nothing; signals 2022+
    with Pool(3) as pool:
        raw = dict(pool.map(job, jobs))
    Os = []
    report = {"label": "previously_seen_2022_2026", "cutoff": "2026-11-13 (HistData cache)", "families": {}}
    for fam in ("O1", "O2", "O3"):
        parts = []
        for inst in CORE:
            cell = last[fam].get(inst)
            if not cell:
                continue
            df = to_df(raw[inst][fam][cell], inst, cell)
            df = df[df.year >= 2022]
            parts.append(df)
        O = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
        rows, pooled = per_market_block(O, CORE, year_lo=2022, year_hi=2026)
        # 2026 is only through 13 Nov — label it
        pooled["note"] = "2026 only through 13 Nov; previously seen, not for tuning"
        report["families"][fam] = {"markets": rows, "pooled": pooled, "n": int(len(O)),
                                   "frozen_cells": last[fam]}
        if len(O):
            O.assign(family=fam).to_csv(TRADES / f"{fam}_holdout.csv", index=False)
            Os.append(O.assign(family=fam))
        print("holdout", fam, pooled, flush=True)
    Ptf = combine_portfolio(Os)
    rows, pooled = per_market_block(Ptf, CORE, year_lo=2022, year_hi=2026)
    report["families"]["P"] = {"markets": rows, "pooled": pooled, "n": int(len(Ptf))}
    (RUNS / "holdout.json").write_text(json.dumps(report, indent=1, default=float))
    # append to results.md
    md = (REPO_OUT / "results.md").read_text() if (REPO_OUT / "results.md").exists() else ""
    L = ["", "## Previously-seen check: 2022-01-01 to 2026-11-13 (confirmation only, not a pass gate)",
         "", "Cells frozen from the 2018–2021 train window (the 2021 OOS pick). NAS100 2022–2026 was fetched from free HistData after pre-registration. Data ends 13 Nov 2026 for all three markets.",
         ""]
    for fam in ("O1", "O2", "O3", "P"):
        b = report["families"][fam]
        po = b["pooled"]
        L += [f"### {fam} (previously seen)",
              "| Market | Trades | Trades/day | Win rate | Avg R 1× | Avg R 1.5× | PF | Max DD R | Years + |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for m in b["markets"] + [po]:
            name = "**Pooled**" if m.get("market") == "POOLED" else m.get("market")
            if not m.get("n"):
                L.append(f"| {name} | 0 | 0 | — | — | — | — | — | 0/{m.get('n_years',5)} |")
                continue
            L.append(f"| {name} | {m['n']} | {m['trades_day']:.3f} | {m['wr']*100:.0f}% | "
                     f"{fmt(m['avgR'], signed=True)} | {fmt(m['avgR_15x'], signed=True)} | {fmt(m['PF'], 2)} | "
                     f"{fmt(m['maxDD_R'], 1)} | {m['years_positive']}/{m['n_years']} |")
        L.append("")
    (REPO_OUT / "results.md").write_text(md.rstrip() + "\n" + "\n".join(L) + "\n")
    print("WROTE holdout", flush=True)


def daycheck():
    """Replay frozen 2021-pick cells on 26-27 Nov 2026 gold if bars exist."""
    x = Path("/workspace/fx-backtester/data/m1/XAUUSD/2026.parquet")
    df = pd.read_parquet(x)
    lo = pd.Timestamp("2026-11-26", tz="UTC")
    hi = pd.Timestamp("2026-11-28", tz="UTC")
    sl = df[(df.index >= lo) & (df.index < hi)]
    note = {
        "bars_26_27": int(len(sl)),
        "data_end": str(df.index[-1]),
        "histData_november_zip_ends": "2026-11-13 16:58 EST-no-DST (21:58 UTC)",
        "verdict": "MISSING" if len(sl) == 0 else "HAS_BARS",
    }
    if len(sl) == 0:
        note["r"] = None
        note["taken"] = {}
        text = (
            "\n## 26–27 Nov 2026 gold (the screenshot day)\n\n"
            "Cached HistData, including a free refresh of the November 2026 zip fetched on 27 Nov 2026 "
            "after pre-registration, **still ends on 13 Nov 2026**. There are no M1 bars for 26–27 Nov, "
            "so no family can be checked against the ~3565–3684 long. This is a data gap, not a skip.\n"
        )
        (RUNS / "daycheck.json").write_text(json.dumps(note, indent=1))
        p = REPO_OUT / "results.md"
        p.write_text(p.read_text().rstrip() + "\n" + text if p.exists() else text)
        print("daycheck MISSING", note, flush=True)
        return note
    # If bars exist, would simulate here with frozen cells.
    print("daycheck unexpected bars", len(sl), flush=True)
    return note


def main():
    _ensure_out()
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["official", "holdout", "daycheck"])
    a = ap.parse_args()
    if a.cmd == "official":
        official()
    elif a.cmd == "holdout":
        holdout()
    else:
        daycheck()


if __name__ == "__main__":
    main()
