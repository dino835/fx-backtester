#!/usr/bin/env python
"""Day-trend families D1–D3 + portfolio P.

Pre-registered in reports/day_trend/prereg.md (commit 21b2b90) and amended
in c468545 (4 trades/day basket gate) before any D1/D2/D3 run.

  python scripts/day_trend_prereg.py official
  python scripts/day_trend_prereg.py holdout    # previously-seen 2022-2026, once
  python scripts/day_trend_prereg.py daycheck   # 26-27 Nov 2026 gold, if bars exist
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
from fxbt import validation as V
from fxbt.config import instruments, load_yaml
from fxbt.data.store import load_bars
from fxbt.news import news_mask_for_instrument, load_calendar, _asi8_ns
from fxbt.artifacts import artifact_dir, ensure_dirs
from fxbt.indicators import supertrend, chandelier_stops, wilder_atr_np, ema
import tick_resolver as TR

OUT = artifact_dir("day_trend_3ec2ecb", "/workspace/day_trend_3ec2ecb")
REPO_OUT = ROOT / "reports" / "day_trend"
RUNS = OUT / "results"
TRADES = OUT / "trades"


def _ensure_out():
    ensure_dirs(OUT, RUNS, TRADES, REPO_OUT)

PREREG_SHA = "21b2b9019a9ff0ac95769f7db21f67ebc3c0edac"
AMENDMENT_SHA = "c46854504de48172a7b4be5623d6710be40e7af1"
MARKETS = ["XAUUSD", "NAS100", "SPX500", "EURUSD", "GBPUSD", "USDJPY"]
INDEX = {"NAS100", "SPX500"}
TEST_YEARS = list(range(2016, 2022))
N_PRIOR = 70
N_TESTS = 4
N_TOTAL = N_PRIOR + N_TESTS
NY = ZoneInfo("America/New_York")
LON = ZoneInfo("Europe/London")
MAXCOST = 0.10
K_ATR_TRAIL = 3.0
EXIT_TRAIL = 1
EXIT_TIME = 2
COSTS = yaml.safe_load((ROOT / "config" / "costs.yaml").read_text())
CAL_PATH = ROOT / "data" / "calendar" / "economic_calendar.csv"

TR.fetch_hour = lambda *a, **k: "skip-no-network"

D1_CELLS = {
    "D1-A": dict(bias="prior_hl", entry="pullback", trail="atr"),
    "D1-B": dict(bias="prior_hl", entry="bos", trail="structure"),
    "D1-C": dict(bias="h4_ema", entry="pullback", trail="atr"),
    "D1-D": dict(bias="asia", entry="pullback", trail="atr"),
}
D2_CELLS = {
    "D2-A": dict(detect="expand_1.5", max_legs=2),
    "D2-B": dict(detect="expand_1.5", max_legs=3),
    "D2-C": dict(detect="close_ext", max_legs=2),
    "D2-D": dict(detect="close_ext", max_legs=3),
}
D3_CELLS = {
    "D3-A": dict(kind="st", period=10, mult=2.0),
    "D3-B": dict(kind="st", period=14, mult=3.0),
    "D3-C": dict(kind="ch", n=22, mult=3.0),
    "D3-D": dict(kind="ch", n=22, mult=4.0),
}
FAMILIES = {"D1": D1_CELLS, "D2": D2_CELLS, "D3": D3_CELLS}
ROW_COLS = ["year", "dts", "dte", "r0", "r1", "r15", "r1_dk", "cost", "side",
            "news", "overnight", "mfe", "day_id", "leg"]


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


def confirmed_swings(h, l, left=2, right=2):
    n = len(h)
    sh = np.full(n, np.nan)
    sl = np.full(n, np.nan)
    for i in range(left, n - right):
        if h[i] > np.max(h[i - left:i]) and h[i] > np.max(h[i + 1:i + 1 + right]):
            sh[i + right] = h[i]
        if l[i] < np.min(l[i - left:i]) and l[i] < np.min(l[i + 1:i + 1 + right]):
            sl[i + right] = l[i]
    return sh, sl


def last_confirmed(arr, lo, hi):
    """Last finite value in arr[lo:hi+1], or nan."""
    if hi < lo or lo < 0:
        return np.nan
    sl = arr[lo:hi + 1]
    idx = np.flatnonzero(np.isfinite(sl))
    if len(idx) == 0:
        return np.nan
    return float(sl[idx[-1]])


def pack_synthetic(df15, df1, spread=0.0):
    """Minimal D dict for unit tests (no calendar, no broker profile)."""
    o, h, l, c = (df15[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    atr = wilder_atr_np(h, l, c, 14)
    ema20 = pd.Series(c).ewm(span=20, adjust=False).mean().to_numpy()
    ts = _asi8_ns(df15.index)
    t1 = _asi8_ns(df1.index)
    i5 = np.clip(np.searchsorted(ts, t1, "right") - 1, 0, max(len(ts) - 1, 0))
    sp = np.full(len(c), float(spread))
    sh, sl = confirmed_swings(h, l)
    ny = df15.index.tz_convert(NY)
    D = dict(
        inst="SYN",
        ic={"commission_per_million": 0.0, "slippage": 0.0, "slippage_pct": 0.0},
        o=o, h=h, l=l, c=c, atr=atr, ema20=ema20,
        sp=sp, sp_ex=sp, sp_dk=sp, news=np.zeros(len(c), dtype=bool),
        ts=ts, index=df15.index, n=len(c),
        year=df15.index.year.to_numpy(),
        m1=dict(ts=t1, o=df1.open.to_numpy(float), h=df1.high.to_numpy(float),
                l=df1.low.to_numpy(float), c=df1.close.to_numpy(float), i5=i5),
        swing_hi=sh, swing_lo=sl,
        ny_date=ny.normalize(),
    )
    return D


def sim_trail(D, s, cm, sp=None, maxcost=MAXCOST):
    """Market entry at next M15 open; ATR / structure / indicator trail; EOD flatten.

    Returns (rr, cost_R, mfe, cls, dte_ns, overnight) or None if skipped.
    """
    ic = D["ic"]
    sp5 = D["sp"] if sp is None else sp
    m1 = D["m1"]
    side, i, ex = int(s["side"]), int(s["i"]), int(s["ex"])
    if i + 1 >= ex or i + 1 >= D["n"]:
        return None
    slip0 = lambda p: float(ic.get("slippage") or 0.0) + p * float(ic.get("slippage_pct") or 0.0)
    comm0 = float(ic.get("commission_per_million") or 0.0) / 1e6
    slip = lambda p: slip0(p) * cm
    comm = comm0 * cm
    e0 = D["o"][i + 1]
    dist0 = (e0 - s["stop"]) * side
    if not np.isfinite(dist0) or dist0 <= 0:
        return None
    if D["atr"][i] > 0 and dist0 < 0.3 * D["atr"][i]:
        return None
    stop = e0 - side * dist0
    if (sp5[i] + 2 * slip0(e0) + 2 * comm0 * e0) / dist0 > maxcost:
        return None
    T1, o1, h1, l1, i5 = m1["ts"], m1["o"], m1["h"], m1["l"], m1["i5"]
    a = int(np.searchsorted(T1, D["ts"][i + 1]))
    zx = int(np.searchsorted(T1, D["ts"][min(ex, D["n"] - 1)]))
    if a >= len(o1) or a >= zx:
        return None
    fill = o1[a] + sp5[i5[a]] * cm + slip(o1[a]) if side > 0 else o1[a] - slip(o1[a])
    risk = (fill - stop) * side
    if not np.isfinite(risk) or risk <= 0:
        return None
    trail = stop
    extreme = fill
    k_atr = float(s.get("k_atr", K_ATR_TRAIL))
    kind = s.get("trail", "atr")
    st_line = s.get("st_line")
    ch_long, ch_short = s.get("ch_long"), s.get("ch_short")
    mfe = 0.0
    last_closed = i
    exit_j = zx - 1
    cls = EXIT_TIME
    hit = False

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
            if kind == "structure":
                sw = last_confirmed(D["swing_lo"] if side > 0 else D["swing_hi"], i + 1, closed)
                if np.isfinite(sw):
                    pad = 0.0
                    trail = tighter(sw - side * pad, trail)
            if kind == "st" and st_line is not None and closed < len(st_line):
                trail = tighter(float(st_line[closed]), trail)
            if kind == "ch":
                band = (ch_long if side > 0 else ch_short)
                if band is not None and closed < len(band):
                    trail = tighter(float(band[closed]), trail)
            last_closed = closed
        spj = sp5[int(i5[j])] * cm
        lo_ = l1[j] if side > 0 else l1[j] + spj
        hi_ = h1[j] if side > 0 else h1[j] + spj
        fav = hi_ if side > 0 else lo_
        mfe = max(mfe, (fav - fill) * side / risk)
        extreme = max(extreme, hi_) if side > 0 else min(extreme, lo_)
        if (lo_ <= trail) if side > 0 else (hi_ >= trail):
            px = (min(o1[j] if side > 0 else (o1[j] + spj), trail) - slip(trail)) if side > 0 else (
                max(o1[j] + spj, trail) + slip(trail)
            )
            # Gap through the trail: fill at the worse of open and trail, plus slippage out.
            if side > 0:
                px = min(o1[j], trail) - slip(trail)
            else:
                px = max(o1[j] + spj, trail) + slip(trail)
            rr = (px - fill) * side / risk - comm * 2 * fill / risk
            dte = int(T1[j])
            overnight = 1 if _overnight(D, i + 1, dte) else 0
            return rr, (sp5[int(i5[a])] * cm + slip(fill) + comm * 2 * fill) / risk, mfe, EXIT_TRAIL, dte, overnight
    # Time stop at the open of the first M1 of the time-stop M15 (index zx, or last).
    jx = min(zx, len(o1) - 1)
    spx = sp5[int(i5[jx])] * cm
    px = (o1[jx] - slip(o1[jx])) if side > 0 else (o1[jx] + spx + slip(o1[jx]))
    rr = (px - fill) * side / risk - comm * 2 * fill / risk
    dte = int(T1[jx])
    overnight = 1 if _overnight(D, i + 1, dte) else 0
    return rr, (sp5[int(i5[a])] * cm + slip(fill) + comm * 2 * fill) / risk, mfe, EXIT_TIME, dte, overnight


def _overnight(D, entry_i, dte_ns):
    try:
        ent = pd.Timestamp(int(D["ts"][entry_i]), unit="ns", tz="UTC").tz_convert(NY)
        exi = pd.Timestamp(int(dte_ns), unit="ns", tz="UTC").tz_convert(NY)
    except Exception:
        return True
    # Same NY calendar date, or the exit is still at/before 16:30 NY that session, is fine.
    if exi.normalize() <= ent.normalize():
        return False
    # A hold past 16:30 NY on a later NY date is overnight.
    return (exi.hour * 60 + exi.minute) > 16 * 60 + 30 or (exi.normalize() - ent.normalize()).days > 1


def run_sims(D, s):
    """(r0, r1, r15, r1_dk, cost, news, mfe, dte, overnight, cls) or None. List decided at official 1×."""
    news = 1 if D["news"][int(s["i"])] else 0
    r1 = sim_trail(D, s, 1.0, sp=D["sp"], maxcost=MAXCOST)
    if r1 is None:
        return None
    r0 = sim_trail(D, s, 0.0, sp=D["sp"], maxcost=1e9)
    r15 = sim_trail(D, s, 1.5, sp=D["sp"], maxcost=1e9)
    rdk = sim_trail(D, s, 1.0, sp=D["sp_dk"], maxcost=1e9)
    if r0 is None or r15 is None:
        return None
    r1_dk = rdk[0] if rdk is not None else np.nan
    return r0[0], r1[0], r15[0], r1_dk, r1[1], news, r1[2], r1[4], r1[5], r1[3]


def day_slices(D, inst):
    """(start, end, first_hour_end, day_id) for each trading day. end is the 16:00 NY bar."""
    out = []
    ny_m = D["ny_m"]
    lon_m = D["lon_m"]
    ny_d = D["ny_date_i"]
    lon_d = D["lon_date_i"]
    stop = 16 * 60
    is_idx = inst in INDEX
    open_m = (9 * 60 + 30) if is_idx else (8 * 60)
    minutes = ny_m if is_idx else lon_m
    dates = ny_d if is_idx else lon_d
    seen = set()
    n = D["n"]
    for i in range(n):
        if minutes[i] < open_m:
            continue
        d = int(dates[i])
        if d in seen:
            continue
        seen.add(d)
        j = i
        while j < n and not (ny_m[j] >= stop and j > i):
            j += 1
        if j <= i + 3:
            continue
        # first-hour end: first bar at or after open+60m on this clock
        fh_m = open_m + 60
        fh = i
        while fh < j and minutes[fh] < fh_m:
            fh += 1
        if fh <= i:
            fh = min(i + 4, j)
        # day_id: NY calendar date of the session start, YYYYMMDD
        ny_ts = D["index"][i].tz_convert(NY)
        day_id = int(ny_ts.strftime("%Y%m%d"))
        out.append((i, j, fh, day_id))
    return out


def prep(inst, start, end):
    ic0 = instruments()[inst]
    ws = (pd.Timestamp(start, tz="UTC") - pd.Timedelta(days=40)).isoformat()
    b15 = load_bars(inst, "M15", ic0, ws, end)
    b1 = load_bars(inst, "M1", ic0, ws, end)
    b15 = b15[b15.index.day_of_week < 5]
    price = float(np.nanmedian(b15.close.to_numpy()))
    ic, sp_ex = overlay_exness(ic0, inst, price, b15.spread.fillna(0).to_numpy(float))
    sp_dk = b15.spread.fillna(0).to_numpy(float)
    cal = prep._cal
    news = news_mask_for_instrument(b15.index, inst, calendar=cal, before_min=30, after_min=30)
    sp_off = sp_ex.copy()
    sp_off[news] *= 2.0
    o, h, l, c = (b15[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    atr = wilder_atr_np(h, l, c, 14)
    ema20 = pd.Series(c).ewm(span=20, adjust=False).mean().to_numpy()
    ts = _asi8_ns(b15.index)
    t1 = _asi8_ns(b1.index)
    i5 = np.clip(np.searchsorted(ts, t1, "right") - 1, 0, len(ts) - 1)
    m1 = dict(ts=t1, o=b1.open.to_numpy(float), h=b1.high.to_numpy(float),
              l=b1.low.to_numpy(float), c=b1.close.to_numpy(float), i5=i5)
    idx = b15.index
    ny = idx.tz_convert(NY)
    lon = idx.tz_convert(LON)
    sh, slv = confirmed_swings(h, l)
    # H4 UTC-aligned, last *completed* bar before each M15 (no lookahead).
    h4 = b15[["open", "high", "low", "close"]].resample("4h", label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}
    ).dropna()
    h4_e20 = ema(h4["close"], 20)
    h4_e50 = ema(h4["close"], 50)
    h4_dir_s = pd.Series(0, index=h4.index, dtype=int)
    rise = h4_e20 > h4_e20.shift(1)
    fall = h4_e20 < h4_e20.shift(1)
    h4_dir_s[(h4_e20 > h4_e50) & rise] = 1
    h4_dir_s[(h4_e20 < h4_e50) & fall] = -1
    # Map last completed H4 (the bar that *ended* at or before this timestamp).
    # A left-labelled 08:00 H4 covers 08:00–12:00 and completes at 12:00, so at time T
    # the last completed start is (T.floor('4h') - 4h).
    h4_starts = (idx.floor("4h") - pd.Timedelta(hours=4))
    mapped = h4_dir_s.reindex(h4_starts).to_numpy()
    h4_dir = np.nan_to_num(mapped, nan=0).astype(int)
    D = dict(
        inst=inst, ic=ic, o=o, h=h, l=l, c=c, atr=atr, ema20=ema20,
        sp=sp_off, sp_ex=sp_ex, sp_dk=sp_dk, news=news,
        ts=ts, m1=m1, index=idx, year=idx.year.to_numpy(), n=len(c),
        ny_h=ny.hour.to_numpy(),
        ny_m=ny.minute.to_numpy() + ny.hour.to_numpy() * 60,
        lon_m=lon.minute.to_numpy() + lon.hour.to_numpy() * 60,
        ny_date=ny.normalize(),
        lon_date=lon.normalize(),
        ny_date_i=ny.normalize().asi8,
        lon_date_i=lon.normalize().asi8,
        swing_hi=sh, swing_lo=slv, h4_dir=h4_dir,
    )
    return D


def _load_cal():
    if CAL_PATH.exists():
        return load_calendar(CAL_PATH)
    return pd.DataFrame(columns=["time_utc", "currency", "impact", "all_day"])


prep._cal = None


def asia_window(D, a):
    t = D["index"][a].tz_convert(NY)
    start = (t.normalize() - pd.Timedelta(days=1)).replace(hour=19, minute=0)
    ts0 = int(start.value)
    ts1 = int(D["ts"][a])
    m = (D["ts"] >= ts0) & (np.arange(D["n"]) < a)
    # ts is ns; start.value is ns. Good.
    if m.sum() < 3:
        return None
    o0 = float(D["o"][m][0])
    c1 = float(D["c"][np.flatnonzero(m)[-1]])
    atr = float(D["atr"][a]) if np.isfinite(D["atr"][a]) else np.nan
    return o0, c1, atr


def sig_d1(D, cell, days):
    bias, entry, trail = cell["bias"], cell["entry"], cell["trail"]
    out = []
    prev_hl = None
    for a, z, fh, day_id in days:
        if z - a < 5:
            prev_hl = (float(D["h"][a:z].max()), float(D["l"][a:z].min()))
            continue
        side, search = 0, a
        if bias == "prior_hl":
            if prev_hl is None:
                prev_hl = (float(D["h"][a:z].max()), float(D["l"][a:z].min()))
                continue
            ph, pl = prev_hl
            for j in range(a, z - 1):
                if D["c"][j] > ph:
                    side, search = 1, j + 1
                    break
                if D["c"][j] < pl:
                    side, search = -1, j + 1
                    break
        elif bias == "h4_ema":
            side = int(D["h4_dir"][a])
            search = a
        elif bias == "asia":
            aw = asia_window(D, a)
            if aw is None:
                prev_hl = (float(D["h"][a:z].max()), float(D["l"][a:z].min()))
                continue
            o0, c1, atr = aw
            if not np.isfinite(atr) or abs(c1 - o0) < 0.3 * atr or c1 == o0:
                prev_hl = (float(D["h"][a:z].max()), float(D["l"][a:z].min()))
                continue
            side, search = (1 if c1 > o0 else -1), a
        prev_hl = (float(D["h"][a:z].max()), float(D["l"][a:z].min()))
        if side == 0 or search >= z - 1:
            continue
        sess_open = D["o"][a]
        taken = False
        for j in range(search, z - 1):
            if not np.isfinite(D["atr"][j]) or D["atr"][j] <= 0:
                continue
            if entry == "pullback":
                anc = D["ema20"][j]
                if not np.isfinite(anc):
                    continue
                if side > 0:
                    ok = D["l"][j] <= anc and D["c"][j] > anc and D["c"][j] > sess_open
                    stop = D["l"][j] - 1.0 * D["atr"][j]
                else:
                    ok = D["h"][j] >= anc and D["c"][j] < anc and D["c"][j] < sess_open
                    stop = D["h"][j] + 1.0 * D["atr"][j]
                if ok:
                    out.append(dict(i=j, side=side, stop=float(stop), ex=z, trail=trail,
                                    k_atr=K_ATR_TRAIL, day_id=day_id, leg=0))
                    taken = True
                    break
            else:  # bos
                sw = last_confirmed(D["swing_hi"] if side > 0 else D["swing_lo"], max(0, a - 5), j)
                if not np.isfinite(sw):
                    continue
                if side > 0 and D["c"][j] > sw:
                    stop = sw - 0.2 * D["atr"][j]
                    out.append(dict(i=j, side=side, stop=float(stop), ex=z, trail=trail,
                                    k_atr=K_ATR_TRAIL, day_id=day_id, leg=0))
                    taken = True
                    break
                if side < 0 and D["c"][j] < sw:
                    stop = sw + 0.2 * D["atr"][j]
                    out.append(dict(i=j, side=side, stop=float(stop), ex=z, trail=trail,
                                    k_atr=K_ATR_TRAIL, day_id=day_id, leg=0))
                    taken = True
                    break
        _ = taken
    return out


def sig_d2(D, cell, days):
    detect, cap = cell["detect"], int(cell["max_legs"])
    r1s = []
    meta = []
    for a, z, fh, day_id in days:
        if fh <= a + 1 or fh >= z:
            r1s.append(np.nan)
            meta.append(None)
            continue
        hi, lo = float(D["h"][a:fh].max()), float(D["l"][a:fh].min())
        r1 = hi - lo
        o0, c1 = float(D["o"][a]), float(D["c"][fh - 1])
        r1s.append(r1 if r1 > 0 else np.nan)
        meta.append(dict(a=a, z=z, fh=fh, day_id=day_id, hi=hi, lo=lo, o0=o0, c1=c1, r1=r1))
    r1s = np.asarray(r1s, float)
    out = []
    for i, m in enumerate(meta):
        if m is None or not np.isfinite(r1s[i]):
            continue
        prev = r1s[max(0, i - 20):i]
        prev = prev[np.isfinite(prev)]
        if len(prev) < 10:
            continue
        m20 = float(np.median(prev))
        if m20 <= 0:
            continue
        r1, hi, lo, c1, o0 = m["r1"], m["hi"], m["lo"], m["c1"], m["o0"]
        if c1 == o0:
            continue
        side = 1 if c1 > o0 else -1
        if detect == "expand_1.5":
            if r1 < 1.5 * m20:
                continue
        else:
            if r1 < 1.0 * m20:
                continue
            if side > 0 and c1 < hi - 0.25 * r1:
                continue
            if side < 0 and c1 > lo + 0.25 * r1:
                continue
        a, z, fh, day_id = m["a"], m["z"], m["fh"], m["day_id"]
        # Plan legs on mid prices (next open, close marks) so the trade list is frozen.
        legs = []
        for j in range(fh, z - 1):
            if D["ny_m"][j] >= 15 * 60:
                break
            if not np.isfinite(D["atr"][j]) or D["atr"][j] <= 0:
                continue
            if not legs:
                broke = (D["c"][j] > hi) if side > 0 else (D["c"][j] < lo)
                if not broke:
                    continue
                stop_opp = lo if side > 0 else hi
                stop_atr = (D["l"][j] - 1.0 * D["atr"][j]) if side > 0 else (D["h"][j] + 1.0 * D["atr"][j])
                # tighter of opposite first-hour side and 1x ATR beyond the signal extreme
                if side > 0:
                    stop = max(stop_opp, stop_atr)
                else:
                    stop = min(stop_opp, stop_atr)
                e = D["o"][j + 1]
                risk = (e - stop) * side
                if risk <= 0:
                    continue
                legs.append(dict(i=j, side=side, stop=float(stop), ex=z, trail="atr",
                                 k_atr=K_ATR_TRAIL, day_id=day_id, leg=0, _e=e, _risk=risk))
                continue
            if len(legs) >= cap:
                break
            anc = D["ema20"][j]
            if not np.isfinite(anc):
                continue
            if side > 0:
                ok = D["l"][j] <= anc and D["c"][j] > anc
                stop = D["l"][j] - 1.0 * D["atr"][j]
            else:
                ok = D["h"][j] >= anc and D["c"][j] < anc
                stop = D["h"][j] + 1.0 * D["atr"][j]
            if not ok:
                continue
            # 0.5R gate on already-planned legs, marked to this close (prereg).
            blocked = False
            for L in legs:
                mtm = (D["c"][j] - L["_e"]) * L["side"] / L["_risk"]
                if mtm < -0.99:
                    continue  # treat as already stopped, ignore
                if mtm < 0.5:
                    blocked = True
                    break
            if blocked:
                continue
            e = D["o"][j + 1]
            risk = (e - stop) * side
            if risk <= 0:
                continue
            legs.append(dict(i=j, side=side, stop=float(stop), ex=z, trail="atr",
                             k_atr=K_ATR_TRAIL, day_id=day_id, leg=len(legs), _e=e, _risk=risk))
        for L in legs:
            L.pop("_e", None)
            L.pop("_risk", None)
            out.append(L)
    return out


def sig_d3(D, cell, days):
    out = []
    if cell["kind"] == "st":
        st, dirc = supertrend(D["h"], D["l"], D["c"], period=int(cell["period"]), mult=float(cell["mult"]))
        for a, z, fh, day_id in days:
            if a <= 0 or a >= z - 1:
                continue
            # Enter at first session open if already on the trend side of the last completed ST.
            entered = False
            if np.isfinite(st[a - 1]) and dirc[a - 1] != 0:
                side = int(dirc[a - 1])
                if (D["o"][a] - st[a - 1]) * side > 0:
                    out.append(dict(i=a - 1, side=side, stop=float(st[a - 1]), ex=z, trail="st",
                                    k_atr=K_ATR_TRAIL, day_id=day_id, leg=0, st_line=st))
                    entered = True
            if entered:
                continue
            for j in range(a, z - 1):
                if not np.isfinite(st[j]) or dirc[j] == dirc[j - 1]:
                    continue
                side = int(dirc[j])
                out.append(dict(i=j, side=side, stop=float(st[j]), ex=z, trail="st",
                                k_atr=K_ATR_TRAIL, day_id=day_id, leg=0, st_line=st))
                break
    else:
        n, mult = int(cell["n"]), float(cell["mult"])
        ch_l, ch_s, _ = chandelier_stops(D["h"], D["l"], D["c"], n=n, mult=mult)
        for a, z, fh, day_id in days:
            for j in range(a, z - 1):
                if j < n:
                    continue
                prior_h = float(np.max(D["h"][j - n:j]))
                prior_l = float(np.min(D["l"][j - n:j]))
                if D["c"][j] > prior_h and np.isfinite(ch_l[j]):
                    out.append(dict(i=j, side=1, stop=float(ch_l[j]), ex=z, trail="ch",
                                    k_atr=mult, day_id=day_id, leg=0, ch_long=ch_l, ch_short=ch_s))
                    break
                if D["c"][j] < prior_l and np.isfinite(ch_s[j]):
                    out.append(dict(i=j, side=-1, stop=float(ch_s[j]), ex=z, trail="ch",
                                    k_atr=mult, day_id=day_id, leg=0, ch_long=ch_l, ch_short=ch_s))
                    break
    return out


SIG = {"D1": sig_d1, "D2": sig_d2, "D3": sig_d3}


def simulate_list(D, signals):
    rows = []
    last_i = -1
    last_day = None
    for s in signals:
        # D1/D3: one campaign per day. D2: multiple legs allowed (same day, later i).
        if s.get("leg", 0) == 0 and s["i"] <= last_i and s.get("day_id") == last_day:
            continue
        if s.get("leg", 0) == 0:
            last_i, last_day = s["i"], s.get("day_id")
        r = run_sims(D, s)
        if r is None:
            continue
        r0, r1, r15, r1_dk, cost, news, mfe, dte, overnight, cls = r
        rows.append((
            int(D["year"][s["i"] if s["i"] >= 0 else 0]),
            int(D["ts"][min(s["i"] + 1, D["n"] - 1)]),
            int(dte), float(r0), float(r1), float(r15),
            float(r1_dk) if r1_dk is not None else float("nan"),
            float(cost), int(s["side"]), int(news), int(overnight),
            float(mfe), int(s.get("day_id") or 0), int(s.get("leg") or 0),
        ))
    return rows


def job(args):
    inst, start, end = args
    TR.AMB.clear()
    if prep._cal is None:
        prep._cal = _load_cal()
    D = prep(inst, start, end)
    days = day_slices(D, inst)
    res = {"_n_days": len(days), "_stats": dict(TR.STATS)}
    for fam, cells in FAMILIES.items():
        res[fam] = {}
        for cname, cell in cells.items():
            S = SIG[fam](D, cell, days)
            res[fam][cname] = simulate_list(D, S)
    return inst, res


def to_df(rows, inst, cell):
    if not rows:
        return pd.DataFrame(columns=ROW_COLS + ["inst", "cell"])
    df = pd.DataFrame(rows, columns=ROW_COLS)
    df["inst"] = inst
    df["cell"] = cell
    df["year"] = df["year"].astype(int)
    return df


def walk_forward(frames):
    oos, picks = [], {}
    for inst, cells in frames.items():
        for y in TEST_YEARS:
            best, bs = None, -1e18
            for cname, df in cells.items():
                t = df[(df.year >= y - 4) & (df.year < y)]
                if len(t) < 30:
                    continue
                r = t.r1.to_numpy()
                sc = r.mean() - (r.std(ddof=1) / math.sqrt(len(r)) if len(r) > 1 else 0.0)
                if sc > bs:
                    best, bs = cname, sc
            picks[f"{inst}|{y}"] = best
            if best is not None:
                d = cells[best]
                oos.append(d[d.year == y].assign(pick=best))
    O = pd.concat(oos, ignore_index=True) if oos else pd.DataFrame()
    return O, picks


def freeze_picks(frames, train_lo=2018, train_hi=2021):
    picks = {}
    for inst, cells in frames.items():
        best, bs = None, -1e18
        for cname, df in cells.items():
            t = df[(df.year >= train_lo) & (df.year <= train_hi)]
            if len(t) < 30:
                continue
            r = t.r1.to_numpy()
            sc = r.mean() - (r.std(ddof=1) / math.sqrt(len(r)) if len(r) > 1 else 0.0)
            if sc > bs:
                best, bs = cname, sc
        picks[inst] = best
    return picks


def daily_frequency(O, year_lo, year_hi, end_date=None):
    """Mean, median trades/day and % of weekdays with fewer than 4, zeros included."""
    end = end_date or f"{year_hi}-12-31"
    days = pd.bdate_range(f"{year_lo}-01-01", end)
    if O is None or len(O) == 0:
        return dict(mean_td=0.0, median_td=0.0, pct_lt4=100.0, n_days=int(len(days)),
                    days_lt4=int(len(days)))
    dts = pd.to_datetime(O["dts"].astype("int64"), unit="ns", utc=True)
    ny_d = dts.dt.tz_convert(NY).dt.tz_localize(None).dt.normalize()
    vc = ny_d.value_counts()
    # bdate_range is midnight naive; align to that.
    s = vc.reindex(days, fill_value=0).astype(float)
    # Trades whose NY date is a weekend shouldn't happen often; add them to the nearest
    # or leave them out of the reindex (they still sit in the total n / len(days) mean).
    mean = float(len(O) / len(days)) if len(days) else 0.0
    median = float(s.median()) if len(s) else 0.0
    lt4 = int((s < 4).sum())
    return dict(mean_td=mean, median_td=median, pct_lt4=float(100.0 * lt4 / len(days)) if len(days) else 100.0,
                n_days=int(len(days)), days_lt4=lt4)


def metrics(O, nmk, year_lo=2016, year_hi=2021, end_date=None):
    freq = daily_frequency(O, year_lo, year_hi, end_date=end_date)
    n_years = year_hi - year_lo + 1
    days = freq["n_days"]
    if O is None or len(O) == 0:
        return {**freq, "n": 0, "trades_day": 0.0, "years_positive": 0, "n_years": n_years,
                "wr": None, "avgR": None, "avgR_15x": None, "avg_win": None, "avg_loss": None,
                "PF": None, "totalR": 0.0, "maxDD_R": None, "p_one_sided": 1.0,
                "overnight_n": 0, "news_share": None}
    O = O.sort_values("dts")
    r1 = O["r1"].to_numpy(float)
    r15 = O["r15"].to_numpy(float)
    cum = np.cumsum(r1)
    peak = np.maximum.accumulate(np.r_[0.0, cum])[1:]
    dd = float(np.min(cum - peak))
    yr = O.groupby("year")["r1"].agg(["sum"])
    years_pos = int((yr["sum"] > 0).sum())
    t = r1.mean() / (r1.std(ddof=1) / math.sqrt(len(r1))) if len(r1) > 2 and r1.std(ddof=1) > 0 else 0.0
    pos, neg = r1[r1 > 0].sum(), -r1[r1 < 0].sum()
    pf = float(pos / neg) if neg > 0 else (float("inf") if pos > 0 else None)
    wins = r1[r1 > 0]
    losses = r1[r1 < 0]
    out = dict(
        n=int(len(O)), wr=float((r1 > 0).mean()),
        avgR=float(r1.mean()), avgR_15x=float(np.nanmean(r15)),
        avgR_0x=float(O.r0.mean()) if "r0" in O else None,
        avgR_dk=float(np.nanmean(O.r1_dk)) if "r1_dk" in O and O.r1_dk.notna().any() else None,
        avg_win=float(wins.mean()) if len(wins) else None,
        avg_loss=float(losses.mean()) if len(losses) else None,
        PF=pf, totalR=float(r1.sum()), maxDD_R=dd,
        years_positive=years_pos, n_years=n_years,
        yearly_sumR={int(k): float(v) for k, v in yr["sum"].items()},
        trades_day=float(len(O) / days) if days else 0.0,
        p_one_sided=float(1 - NormalDist().cdf(t)) if t else 1.0, t=float(t),
        news_share=float(O.news.mean()) if "news" in O else None,
        overnight_n=int(O.overnight.sum()) if "overnight" in O else 0,
        max_win=float(wins.max()) if len(wins) else None,
        p95_win=float(np.percentile(wins, 95)) if len(wins) else None,
        share_win_ge3=float((wins >= 3).mean()) if len(wins) else 0.0,
        share_win_ge5=float((wins >= 5).mean()) if len(wins) else 0.0,
        **freq,
    )
    return out


def bh_q(ps):
    ps = np.asarray(ps, float)
    n = len(ps)
    o = np.argsort(ps)
    q = np.empty(n)
    q[o] = np.minimum.accumulate((ps[o] * n / np.arange(1, n + 1))[::-1])[::-1]
    return np.minimum(q, 1.0)


def collect_prior_ps():
    ps = []
    for p in [
        ROOT / "reports/swing_prereg/runs/main.json",
        ROOT / "reports/swing_prereg/runs/fix_S1_S2_S3.json",
        ROOT / "reports/ignition_prereg/runs/core_resolver.json",
        ROOT / "reports/entry_loop/trials.json",
        ROOT / "reports/portfolio_loop/trials.json",
        ROOT / "reports/session_open/results.md",
    ]:
        if p.suffix == ".json" and p.exists():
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
    # Also pull official.json from the previous session-open run if present.
    so = Path("/workspace/session_open_5599357/results/official.json")
    if so.exists():
        try:
            d = json.loads(so.read_text())
            for fam in d.get("families", {}).values():
                po = fam.get("pooled") or {}
                if po.get("p_one_sided") is not None:
                    ps.append(float(po["p_one_sided"]))
        except Exception:
            pass
    if len(ps) >= N_PRIOR:
        return ps[:N_PRIOR]
    return ps + [1.0] * (N_PRIOR - len(ps))


def per_market_block(O, markets, **kw):
    rows = []
    for inst in markets:
        g = O[O.inst == inst] if len(O) else O
        # Per-market frequency is descriptive; the pass gate uses the pooled basket.
        m = metrics(g, 1, **kw)
        m["market"] = inst
        rows.append(m)
    pooled = metrics(O, len(markets), **kw)
    pooled["market"] = "POOLED"
    return rows, pooled


def combine_portfolio(Os):
    if not Os:
        return pd.DataFrame()
    T = pd.concat(Os, ignore_index=True, sort=False)
    if len(T) == 0:
        return T
    T = T.sort_values(["dts", "inst", "leg"])
    keep = []
    busy_until = {}
    accepted = set()
    for rec in T.itertuples(index=False):
        inst = rec.inst
        camp = (rec.family, inst, int(rec.day_id))
        dts, dte = int(rec.dts), int(rec.dte)
        if camp in accepted:
            keep.append(rec)
            busy_until[inst] = max(busy_until.get(inst, 0), dte)
            continue
        if busy_until.get(inst, 0) > dts:
            continue
        accepted.add(camp)
        keep.append(rec)
        busy_until[inst] = dte
    return pd.DataFrame(keep)


def verdict_of(po):
    reasons = []
    if not po.get("n"):
        reasons.append("no OOS trades")
    if not ((po.get("avgR_15x") or -1) > 0):
        reasons.append("1.5x avgR <= 0")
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
        and (po.get("avgR_15x") or -1) > 0
        and (po.get("PF") or 0) >= 1.15
        and (po.get("years_positive") or 0) >= 4
        and (po.get("q_bh") or 1) < 0.10
        and (po.get("mean_td") or 0) >= 4.0
    )
    po["pass"] = passed
    po["verdict"] = ("PASS" if passed else "FAIL") + ("" if passed else " (" + "; ".join(reasons) + ")")
    return po


def _run_window(start, end, label, unlock=False):
    V.guard(start, end, unlock, label)
    if prep._cal is None:
        prep._cal = _load_cal()
    # Workers need a fresh calendar load; job() loads if needed.
    jobs = [(i, start, end) for i in MARKETS]
    nproc = min(6, len(MARKETS))
    with Pool(nproc) as pool:
        raw = dict(pool.map(job, jobs))
    frames = {fam: {} for fam in FAMILIES}
    n_days = {}
    for inst, res in raw.items():
        n_days[inst] = res.get("_n_days")
        for fam in FAMILIES:
            frames[fam][inst] = {}
            for cname in FAMILIES[fam]:
                frames[fam][inst][cname] = to_df(res[fam][cname], inst, cname)
    return frames, n_days


def official():
    print("day_trend official start, prereg", PREREG_SHA, "amendment", AMENDMENT_SHA, flush=True)
    frames, n_days = _run_window("2012-01-01", "2022-01-01",
                                 "day_trend official 2012-2021 (hold-out locked)", unlock=False)
    report = {
        "prereg_sha": PREREG_SHA, "amendment_sha": AMENDMENT_SHA,
        "n_prior": N_PRIOR, "n_total": N_TOTAL,
        "window": ["2012-01-01", "2022-01-01"], "oos_years": TEST_YEARS,
        "n_days": n_days, "families": {}, "picks": {},
    }
    Os, new_ps = [], []
    prior_ps = collect_prior_ps()
    for fam in ("D1", "D2", "D3"):
        O, picks = walk_forward(frames[fam])
        report["picks"][fam] = picks
        rows, pooled = per_market_block(O, MARKETS, year_lo=2016, year_hi=2021)
        report["families"][fam] = {"markets": rows, "pooled": pooled, "n": int(len(O))}
        if len(O):
            O.assign(family=fam).to_csv(TRADES / f"{fam}_oos.csv", index=False)
            Os.append(O.assign(family=fam))
        new_ps.append(pooled.get("p_one_sided", 1.0) if pooled.get("n") else 1.0)
        print(fam, "n", pooled.get("n"), "avgR", pooled.get("avgR"), "1.5x", pooled.get("avgR_15x"),
              "PF", pooled.get("PF"), "yrs", pooled.get("years_positive"),
              "mean_td", pooled.get("mean_td"), "median_td", pooled.get("median_td"),
              "pct_lt4", pooled.get("pct_lt4"), flush=True)
    Ptf = combine_portfolio(Os)
    rows, pooled = per_market_block(Ptf, MARKETS, year_lo=2016, year_hi=2021)
    report["families"]["P"] = {"markets": rows, "pooled": pooled, "n": int(len(Ptf))}
    if len(Ptf):
        Ptf.to_csv(TRADES / "P_oos.csv", index=False)
    new_ps.append(pooled.get("p_one_sided", 1.0) if pooled.get("n") else 1.0)
    q = bh_q(prior_ps + new_ps)[len(prior_ps):]
    for fam, qq, p in zip(("D1", "D2", "D3", "P"), q, new_ps):
        po = report["families"][fam]["pooled"]
        po["q_bh"] = float(qq)
        po["p_one_sided"] = p
        po["p_bonf"] = min(1.0, (p or 1) * N_TOTAL)
        verdict_of(po)
        print("VERDICT", fam, po["verdict"], "overnight", po.get("overnight_n"), flush=True)
    (RUNS / "official.json").write_text(json.dumps(report, indent=1, default=float))
    write_md(report, official=True)
    print("WROTE", RUNS / "official.json", flush=True)
    return report


def holdout():
    os.environ.setdefault("FXBT_HOLDOUT_NOTE", "day_trend previously-seen 2022-2026 confirmation only")
    print("day_trend holdout start (previously seen)", flush=True)
    # Official frames on 2018-2021 to freeze cells, then hold-out bars.
    # Re-use official picks if official.json exists; otherwise compute from 2012-2021 first.
    off = RUNS / "official.json"
    if not off.exists():
        raise SystemExit("official results must be written before the previously-seen check")
    official_rep = json.loads(off.read_text())
    # Last train window 2018-2021: take the official pick used for OOS year 2021, per market.
    freeze = {}
    for fam in ("D1", "D2", "D3"):
        freeze[fam] = {}
        picks = official_rep.get("picks", {}).get(fam, {})
        for inst in MARKETS:
            freeze[fam][inst] = picks.get(f"{inst}|2021")
    frames, n_days = _run_window(
        "2022-01-01", "2026-11-14",
        "day_trend previously-seen 2022-2026 (confirmation only, not for tuning)",
        unlock=True,
    )
    report = {
        "prereg_sha": PREREG_SHA, "amendment_sha": AMENDMENT_SHA,
        "window": ["2022-01-01", "2026-11-13"], "label": "previously-seen",
        "n_days": n_days, "families": {}, "picks": freeze,
    }
    Os = []
    kw = dict(year_lo=2022, year_hi=2026, end_date="2026-11-13")
    for fam in ("D1", "D2", "D3"):
        parts = []
        for inst in MARKETS:
            cell = freeze[fam].get(inst)
            if not cell:
                continue
            df = frames[fam][inst][cell]
            parts.append(df.assign(pick=cell, inst=inst))
        O = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
        rows, pooled = per_market_block(O, MARKETS, **kw)
        # No pass/fail on previously-seen.
        pooled["verdict"] = "previously-seen (confirmation only, not a pass gate)"
        report["families"][fam] = {"markets": rows, "pooled": pooled, "n": int(len(O))}
        if len(O):
            O.assign(family=fam).to_csv(TRADES / f"{fam}_holdout.csv", index=False)
            Os.append(O.assign(family=fam))
        print(fam, "holdout n", pooled.get("n"), "avgR", pooled.get("avgR"),
              "1.5x", pooled.get("avgR_15x"), "mean_td", pooled.get("mean_td"), flush=True)
    Ptf = combine_portfolio(Os)
    rows, pooled = per_market_block(Ptf, MARKETS, **kw)
    pooled["verdict"] = "previously-seen (confirmation only, not a pass gate)"
    report["families"]["P"] = {"markets": rows, "pooled": pooled, "n": int(len(Ptf))}
    if len(Ptf):
        Ptf.to_csv(TRADES / "P_holdout.csv", index=False)
    (RUNS / "holdout.json").write_text(json.dumps(report, indent=1, default=float))
    write_md(report, official=False)
    print("WROTE", RUNS / "holdout.json", flush=True)
    return report


def fmt(x, nd=3, signed=False, pct=False):
    if x is None:
        return "—"
    if isinstance(x, float) and (math.isnan(x) or (math.isinf(x) and not math.isinf(x))):
        return "—"
    if isinstance(x, float) and math.isnan(x):
        return "—"
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    if pct:
        return f"{x:.1f}%"
    if signed or (isinstance(x, (int, float)) and x < 0):
        return f"{x:+.{nd}f}"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def _table(L, b, n_years):
    L += [
        "| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 1× | Exp 1.5× | Dukascopy 1× | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 | Max win R | P95 win | ≥3R | ≥5R |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for m in b["markets"] + [b["pooled"]]:
        name = m.get("market") or "POOLED"
        if name == "POOLED":
            name = "**Basket**"
        ny = m.get("n_years", n_years)
        if not m.get("n"):
            L.append(f"| {name} | 0 | — | — | — | — | — | — | — | 0 | — | 0/{ny} | "
                     f"{fmt(m.get('mean_td'), 3)} | {fmt(m.get('median_td'), 3)} | {fmt(m.get('pct_lt4'), 1, pct=True)} | — | — | — | — |")
            continue
        L.append(
            f"| {name} | {m['n']} | {fmt(100*m['wr'], 1, pct=True)} | {fmt(m.get('avg_win'), 3, signed=True)} | "
            f"{fmt(m.get('avg_loss'), 3, signed=True)} | {fmt(m.get('avgR'), 3, signed=True)} | "
            f"{fmt(m.get('avgR_15x'), 3, signed=True)} | {fmt(m.get('avgR_dk'), 3, signed=True)} | "
            f"{fmt(m.get('PF'), 2)} | {fmt(m.get('totalR'), 1, signed=True)} | {fmt(m.get('maxDD_R'), 1)} | "
            f"{m.get('years_positive')}/{ny} | {fmt(m.get('mean_td'), 3)} | {fmt(m.get('median_td'), 3)} | "
            f"{fmt(m.get('pct_lt4'), 1, pct=True)} | {fmt(m.get('max_win'), 2)} | {fmt(m.get('p95_win'), 2)} | "
            f"{fmt(100*(m.get('share_win_ge3') or 0), 1, pct=True)} | {fmt(100*(m.get('share_win_ge5') or 0), 1, pct=True)} |"
        )
    L.append("")


def write_md(report, official=True):
    L = []
    dest_repo = REPO_OUT / "results.md"
    dest_out = RUNS / ("official.md" if official else "holdout.md")
    if official:
        L += [
            "# Day-trend D1–D3 — official 2012–2021 results",
            "",
            f"Pre-registration: `reports/day_trend/prereg.md`, commit **`{PREREG_SHA}`** (before any D1/D2/D3 run).",
            f"Amendment (4 trades/day basket gate): commit **`{AMENDMENT_SHA}`**, also before any run.",
            "Walk-forward OOS 2016–2021, six markets, Exness raw, 2× spread on news (units fixed), "
            "tick/M1 path with trailing stop, no intended swap, flatten at 16:00 America/New_York.",
            "Pass requires 1.5× avg R > 0, PF at 1× ≥ 1.15, ≥ 4/6 years positive, BH q < 0.10 at N = 74 "
            "(70 prior + 4), **and mean trades/day across the six-market basket ≥ 4**.",
            "",
        ]
        for fam in ("D1", "D2", "D3", "P"):
            b = report["families"][fam]
            po = b["pooled"]
            L += [f"## {fam} — {po.get('verdict', '')}", ""]
            L += [
                f"Basket frequency: mean **{fmt(po.get('mean_td'), 3)}** trades/day, "
                f"median **{fmt(po.get('median_td'), 3)}**, "
                f"**{fmt(po.get('pct_lt4'), 1, pct=True)}** of weekdays have fewer than 4 trades. "
                f"Overnight holds: {po.get('overnight_n', 0)}. News-tag share: {fmt(po.get('news_share'), 3)}.",
                "",
            ]
            _table(L, b, 6)
        text = "\n".join(L) + "\n"
        dest_repo.write_text(text)
        dest_out.write_text(text)
    else:
        # Append previously-seen section to existing results.md
        L += [
            "## Previously-seen 2022-01-01 to 2026-11-13 (confirmation only)",
            "",
            "Cells frozen from the official 2018–2021 train pick (the cell used for OOS year 2021). "
            "Not used for tuning or for a pass. Data ends 13 Nov 2026. Frequency numbers use weekdays "
            "through 13 Nov 2026.",
            "",
        ]
        for fam in ("D1", "D2", "D3", "P"):
            b = report["families"][fam]
            po = b["pooled"]
            L += [f"### {fam} — previously seen", ""]
            L += [
                f"Basket: mean **{fmt(po.get('mean_td'), 3)}** trades/day, "
                f"median **{fmt(po.get('median_td'), 3)}**, "
                f"**{fmt(po.get('pct_lt4'), 1, pct=True)}** of weekdays have fewer than 4 trades. "
                f"Exp 1× {fmt(po.get('avgR'), 3, signed=True)}, 1.5× {fmt(po.get('avgR_15x'), 3, signed=True)}, "
                f"PF {fmt(po.get('PF'), 2)}, years+ {po.get('years_positive')}/{po.get('n_years', 5)}.",
                "",
            ]
            _table(L, b, 5)
        extra = "\n".join(L) + "\n"
        dest_out.write_text(extra)
        if dest_repo.exists():
            dest_repo.write_text(dest_repo.read_text().rstrip() + "\n\n" + extra)
        else:
            dest_repo.write_text(extra)
    print("WROTE markdown", dest_out, flush=True)


def daycheck():
    x = Path("/workspace/fx-backtester/data/m1/XAUUSD/2026.parquet")
    if not x.exists():
        note = {"verdict": "MISSING", "reason": "no 2026 parquet"}
        (RUNS / "daycheck.json").write_text(json.dumps(note, indent=1))
        print("daycheck MISSING", note, flush=True)
        return note
    df = pd.read_parquet(x)
    lo = pd.Timestamp("2026-11-26", tz="UTC")
    hi = pd.Timestamp("2026-11-28", tz="UTC")
    sl = df[(df.index >= lo) & (df.index < hi)]
    note = {
        "bars_26_27": int(len(sl)),
        "data_end": str(df.index[-1]),
        "verdict": "MISSING" if len(sl) == 0 else "HAS_BARS",
    }
    text = (
        "\n## 26–27 Nov 2026 gold (the screenshot day)\n\n"
        "Cached HistData still ends on **13 Nov 2026**. There are no M1 bars for 26–27 Nov, "
        "so no family can be checked against the ~3565–3684 long. This is a data gap, not a skip.\n"
        if len(sl) == 0 else
        f"\n## 26–27 Nov 2026 gold\n\nUnexpectedly found {len(sl)} bars ending {df.index[-1]}.\n"
    )
    (RUNS / "daycheck.json").write_text(json.dumps(note, indent=1))
    p = REPO_OUT / "results.md"
    if p.exists():
        p.write_text(p.read_text().rstrip() + "\n" + text)
    else:
        p.write_text(text)
    print("daycheck", note, flush=True)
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
