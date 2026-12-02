"""Frozen E3 signal functions (multi-session sweep at the extreme).

This is the same logic the official E3 backtest uses. It does not create
directories or read market data at import. Helper routines still live in the
pre-registration scripts and are loaded only when a signal is computed.
"""
from __future__ import annotations
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from fxbt.news import _asi8_ns
from fxbt.signals.trend_filters import trend_dir

# Identical to the pre-registered E3 cells. Do not retune.
MAX_LEGS = 4
CAP_P, CAP_Y = 0.15, 0.35
E3_CELLS = {
    "E3-A": dict(d1=False, stop_atr=0.15),
    "E3-B": dict(d1=True,  stop_atr=0.15),
    "E3-C": dict(d1=False, stop_atr=0.30),
    "E3-D": dict(d1=True,  stop_atr=0.30),
}


def e3b_cell(trend: str = "d1_ema", entry: str = "market") -> dict:
    """E3-B with a selectable direction filter (fxbt/signals/trend_filters.py) and entry
    mode (fxbt/signals/e3_refine.py). Defaults = frozen E3-B."""
    return {**E3_CELLS["E3-B"], "trend": trend, "entry": entry}


def _deps():
    root = Path(__file__).resolve().parents[2]
    scripts = str(root / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import e1_htf_prereg as HTF
    import e1_prereg as E1
    import e2_prereg as E2
    return E1, E2, HTF


def _first_at_or_after(minutes, start, end, thresh):
    for k in range(start, end):
        if minutes[k] >= thresh:
            return k
    return end


def prior_ny_ohlc(D, a):
    """Previous weekday 08:00–16:00 America/New_York."""
    E1, _, _ = _deps()
    t = D["index"][a].tz_convert(E1.NY)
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
    E1, _, _ = _deps()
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
    E1, _, _ = _deps()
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
        ny_ts = D["index"][a_lon].tz_convert(E1.NY)
        day_id = int(ny_ts.strftime("%Y%m%d"))
        if z_ny - a_lon >= 8:
            out.append(("AS", a_lon, z_ny, cut_as, day_id, 8 * 60, lon_m))
            out.append(("LN", a_lon, z_ny, cut_as, day_id, 8 * 60, lon_m))
        if z_ny < n and z_flat - z_ny >= 8:
            out.append(("NY", z_ny, z_flat, cut_ny, day_id, 8 * 60, ny_m))
        i = z_flat if z_flat > a_lon else a_lon + 1
    return out


def _anchor(D, sess, a, inst):
    E1, E2, _ = _deps()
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


def sig_e3(D, cell, hunts, inst):
    E1, E2, HTF = _deps()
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
        # Direction filter. Default "d1_ema" is the frozen D1 EMA50/200 path (unchanged).
        trend = cell.get("trend", "d1_ema")
        if trend == "d1_ema":
            d1_side = int(HTF.d1_ema_dir(D["d1"], t_open)) if use_d1 else 0
        else:
            d1_side = int(trend_dir(D, t_open, trend)) if use_d1 else 0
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
    # Entry switch. Default "market" (or no key) = frozen entry, returned untouched.
    entry = cell.get("entry", "market")
    if entry not in (None, "", "market"):
        from fxbt.signals.e3_refine import refine_signals
        out = refine_signals(D, out, entry)
    return out
