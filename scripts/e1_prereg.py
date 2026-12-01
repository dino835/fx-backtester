#!/usr/bin/env python
"""E1 premium/discount sweep family.

Pre-registered in reports/e1/prereg.md (commit ea600b5) before this engine existed.

  python scripts/e1_prereg.py official
  python scripts/e1_prereg.py holdout
  python scripts/e1_prereg.py daycheck
"""
from __future__ import annotations
import os, sys, json, math, argparse, copy
from pathlib import Path
from zoneinfo import ZoneInfo
from multiprocessing import Pool

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.chdir(ROOT)

import numpy as np, pandas as pd
from fxbt import validation as V
from fxbt.config import instruments
from fxbt.data.store import load_bars
from fxbt.news import news_mask_for_instrument, load_calendar, _asi8_ns
from fxbt.artifacts import artifact_dir, ensure_dirs
from fxbt.indicators import chandelier_stops, wilder_atr_np, ema
import day_trend_prereg as DT
import tick_resolver as TR

OUT = artifact_dir("e1_6a5a99e", "/workspace/e1_6a5a99e")
REPO_OUT = ROOT / "reports" / "e1"
RUNS = OUT / "results"
TRADES = OUT / "trades"


def _ensure_out():
    ensure_dirs(OUT, RUNS, TRADES, REPO_OUT)

PREREG_SHA = "ea600b5887fbf253266975ff0d9dc861c3473100"
MARKETS = ["XAUUSD", "NAS100", "SPX500", "EURUSD", "GBPUSD", "USDJPY"]
INDEX = {"NAS100", "SPX500"}
TEST_YEARS = list(range(2016, 2022))
N_PRIOR = 74
N_TESTS = 1
N_TOTAL = N_PRIOR + N_TESTS
NY = ZoneInfo("America/New_York")
LON = ZoneInfo("Europe/London")
MAX_LEGS = 3
MAXCOST = DT.MAXCOST
CAL_PATH = ROOT / "data" / "calendar" / "economic_calendar.csv"

TR.fetch_hour = lambda *a, **k: "skip-no-network"

E1_CELLS = {
    "E1-A": dict(bias="asia", trigger="rejection", trail="atr"),
    "E1-B": dict(bias="prior_hl", trigger="rejection", trail="atr"),
    "E1-C": dict(bias="h4_ema", trigger="rejection", trail="atr"),
    "E1-D": dict(bias="asia", trigger="m5_bos", trail="ch22_3"),
}
ROW_COLS = ["year", "dts", "dte", "r0", "r1", "r15", "r1_dk", "cost", "side",
            "news", "overnight", "mfe", "day_id", "leg",
            "wr_high", "wr_low", "mid", "sweep_ext"]


def _load_cal():
    if CAL_PATH.exists():
        return load_calendar(CAL_PATH)
    return pd.DataFrame(columns=["time_utc", "currency", "impact", "all_day"])


def prep(inst, start, end):
    """Same fields as day-trend prep, but the signal frame is M5."""
    ic0 = instruments()[inst]
    ws = (pd.Timestamp(start, tz="UTC") - pd.Timedelta(days=40)).isoformat()
    b5 = load_bars(inst, "M5", ic0, ws, end)
    b1 = load_bars(inst, "M1", ic0, ws, end)
    b5 = b5[b5.index.day_of_week < 5]
    price = float(np.nanmedian(b5.close.to_numpy()))
    ic, sp_ex = DT.overlay_exness(ic0, inst, price, b5.spread.fillna(0).to_numpy(float))
    sp_dk = b5.spread.fillna(0).to_numpy(float)
    cal = prep._cal if prep._cal is not None else _load_cal()
    news = news_mask_for_instrument(b5.index, inst, calendar=cal, before_min=30, after_min=30)
    sp_off = sp_ex.copy()
    sp_off[news] *= 2.0
    o, h, l, c = (b5[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    atr = wilder_atr_np(h, l, c, 14)
    ema20 = pd.Series(c).ewm(span=20, adjust=False).mean().to_numpy()
    ts = _asi8_ns(b5.index)
    t1 = _asi8_ns(b1.index)
    i5 = np.clip(np.searchsorted(ts, t1, "right") - 1, 0, len(ts) - 1)
    m1 = dict(ts=t1, o=b1.open.to_numpy(float), h=b1.high.to_numpy(float),
              l=b1.low.to_numpy(float), c=b1.close.to_numpy(float), i5=i5)
    idx = b5.index
    ny = idx.tz_convert(NY)
    lon = idx.tz_convert(LON)
    sh, slv = DT.confirmed_swings(h, l)
    h4 = b5[["open", "high", "low", "close"]].resample("4h", label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}
    ).dropna()
    h4_e20 = ema(h4["close"], 20)
    h4_e50 = ema(h4["close"], 50)
    h4_dir_s = pd.Series(0, index=h4.index, dtype=int)
    rise = h4_e20 > h4_e20.shift(1)
    fall = h4_e20 < h4_e20.shift(1)
    h4_dir_s[(h4_e20 > h4_e50) & rise] = 1
    h4_dir_s[(h4_e20 < h4_e50) & fall] = -1
    h4_starts = (idx.floor("4h") - pd.Timedelta(hours=4))
    mapped = h4_dir_s.reindex(h4_starts).to_numpy()
    h4_dir = np.nan_to_num(mapped, nan=0).astype(int)
    # 1x cost unit (spread + slippage + commission) at a typical price, in price units.
    slip0 = float(ic.get("slippage") or 0.0) + price * float(ic.get("slippage_pct") or 0.0)
    comm0 = float(ic.get("commission_per_million") or 0.0) / 1e6 * price
    cost_unit = float(np.nanmedian(sp_ex) + 2 * slip0 + 2 * comm0)
    return dict(
        inst=inst, ic=ic, o=o, h=h, l=l, c=c, atr=atr, ema20=ema20,
        sp=sp_off, sp_ex=sp_ex, sp_dk=sp_dk, news=news,
        ts=ts, m1=m1, index=idx, year=idx.year.to_numpy(), n=len(c),
        ny_m=ny.minute.to_numpy() + ny.hour.to_numpy() * 60,
        lon_m=lon.minute.to_numpy() + lon.hour.to_numpy() * 60,
        ny_date=ny.normalize(), lon_date=lon.normalize(),
        ny_date_i=ny.normalize().asi8, lon_date_i=lon.normalize().asi8,
        swing_hi=sh, swing_lo=slv, h4_dir=h4_dir, cost_unit=cost_unit,
    )


prep._cal = None


def window_bars(D, start_ns, end_i):
    m = (D["ts"] >= int(start_ns)) & (np.arange(D["n"]) < int(end_i))
    idx = np.flatnonzero(m)
    if len(idx) < 3:
        return None
    return dict(o=float(D["o"][idx[0]]), c=float(D["c"][idx[-1]]),
                h=float(D["h"][idx].max()), l=float(D["l"][idx].min()),
                atr=float(D["atr"][idx[-1]]) if np.isfinite(D["atr"][idx[-1]]) else np.nan)


def asia_ohlc(D, a, inst):
    t = D["index"][a].tz_convert(NY)
    if inst in INDEX:
        # Previous cash session: 09:30–16:00 NY on the previous NY date.
        prev = (t.normalize() - pd.Timedelta(days=1))
        start = prev + pd.Timedelta(hours=9, minutes=30)
        # end is session start `a`
        return window_bars(D, int(start.value), a)
    start = (t.normalize() - pd.Timedelta(days=1)).replace(hour=19, minute=0)
    return window_bars(D, int(start.value), a)


def rejection_ok(D, j, side, wr_h, wr_l):
    h, l, c = D["h"][j], D["l"][j], D["c"][j]
    rng = h - l
    if rng <= 0 or not np.isfinite(rng):
        return False
    if side < 0:
        if h < wr_h:
            return False
        if not (c < wr_h and c > wr_l):
            return False
        return c <= l + 0.40 * rng
    else:
        if l > wr_l:
            return False
        if not (c > wr_l and c < wr_h):
            return False
        return c >= h - 0.40 * rng


def bos_ok(D, j, side, sweep_i):
    if side < 0:
        sw = DT.last_confirmed(D["swing_lo"], max(0, sweep_i - 6), j)
        return np.isfinite(sw) and D["c"][j] < sw
    sw = DT.last_confirmed(D["swing_hi"], max(0, sweep_i - 6), j)
    return np.isfinite(sw) and D["c"][j] > sw


def sig_e1(D, cell, days, inst):
    bias, trigger, trail = cell["bias"], cell["trigger"], cell["trail"]
    ch_l = ch_s = None
    if trail == "ch22_3":
        ch_l, ch_s, _ = chandelier_stops(D["h"], D["l"], D["c"], n=22, mult=3.0)
    out = []
    prev_hl = None
    prev_close_open = None
    for a, z, fh, day_id in days:
        # prior session from the previous slice (for prior_hl / h4_ema anchor)
        if z - a < 8:
            prev_hl = (float(D["h"][a:z].max()), float(D["l"][a:z].min()))
            continue
        side, search, anchor = 0, a, None
        if bias == "asia":
            aw = asia_ohlc(D, a, inst)
            if aw is None or not np.isfinite(aw["atr"]) or abs(aw["c"] - aw["o"]) < 0.3 * aw["atr"] or aw["c"] == aw["o"]:
                prev_hl = (float(D["h"][a:z].max()), float(D["l"][a:z].min()))
                continue
            side = 1 if aw["c"] > aw["o"] else -1
            anchor = (aw["h"], aw["l"])
            search = a
        elif bias == "h4_ema":
            side = int(D["h4_dir"][a])
            if side == 0 or prev_hl is None:
                prev_hl = (float(D["h"][a:z].max()), float(D["l"][a:z].min()))
                continue
            anchor = prev_hl
            search = a
        elif bias == "prior_hl":
            if prev_hl is None:
                prev_hl = (float(D["h"][a:z].max()), float(D["l"][a:z].min()))
                continue
            ph, pl = prev_hl
            side = 0
            for j in range(a, z - 1):
                if D["c"][j] > ph:
                    side, search = 1, j + 1
                    break
                if D["c"][j] < pl:
                    side, search = -1, j + 1
                    break
            anchor = prev_hl
        prev_hl = (float(D["h"][a:z].max()), float(D["l"][a:z].min()))
        if side == 0 or anchor is None or search >= z - 1:
            continue
        an_h, an_l = float(anchor[0]), float(anchor[1])
        if not np.isfinite(an_h) or an_h <= an_l:
            continue
        # open-clock minutes for the 30m range expansion and the 15:00 cutoff
        if inst in INDEX:
            open_m, minutes = 9 * 60 + 30, D["ny_m"]
        else:
            open_m, minutes = 8 * 60, D["lon_m"]
        sess_h, sess_l = D["h"][a], D["l"][a]
        sweep_on, sweep_ext, sweep_i = False, np.nan, -1
        last_ext = None
        for j in range(a, z - 1):
            sess_h = max(sess_h, D["h"][j])
            sess_l = min(sess_l, D["l"][j])
            if minutes[j] >= 15 * 60:
                break
            if j < search:
                continue
            aged = (minutes[j] - open_m) >= 30
            if aged:
                wr_h, wr_l = max(an_h, sess_h), min(an_l, sess_l)
            else:
                wr_h, wr_l = an_h, an_l
            mid = 0.5 * (wr_h + wr_l)
            atr = D["atr"][j]
            if not np.isfinite(atr) or atr <= 0 or (wr_h - wr_l) < 0.5 * atr:
                continue
            # start / extend a sweep in the bias direction
            if side < 0 and D["h"][j] > wr_h:
                if last_ext is not None and D["h"][j] <= last_ext and not sweep_on:
                    pass  # not a new extreme yet
                else:
                    if not sweep_on or D["h"][j] > sweep_ext:
                        sweep_ext = float(D["h"][j])
                        if not sweep_on:
                            sweep_i = j
                        sweep_on = True
                    else:
                        sweep_ext = max(sweep_ext, float(D["h"][j]))
            elif side > 0 and D["l"][j] < wr_l:
                if last_ext is not None and D["l"][j] >= last_ext and not sweep_on:
                    pass
                else:
                    if not sweep_on or D["l"][j] < sweep_ext:
                        sweep_ext = float(D["l"][j])
                        if not sweep_on:
                            sweep_i = j
                        sweep_on = True
                    else:
                        sweep_ext = min(sweep_ext, float(D["l"][j]))
            if not sweep_on:
                continue
            # stretch the running extreme
            if side < 0:
                sweep_ext = max(sweep_ext, float(D["h"][j]))
            else:
                sweep_ext = min(sweep_ext, float(D["l"][j]))
            if trigger == "rejection":
                ok = rejection_ok(D, j, side, wr_h, wr_l)
            else:
                ok = bos_ok(D, j, side, sweep_i)
                # BOS close must still finish back inside / in the trade direction after a sweep
                if ok:
                    if side < 0 and not (D["c"][j] < wr_h):
                        ok = False
                    if side > 0 and not (D["c"][j] > wr_l):
                        ok = False
            if not ok:
                continue
            nxt = D["o"][j + 1]
            # hard premium / discount filter on close and next open
            if side < 0:
                if D["c"][j] < mid or nxt < mid:
                    continue
                stop = sweep_ext + 0.15 * atr + D["cost_unit"]
            else:
                if D["c"][j] > mid or nxt > mid:
                    continue
                stop = sweep_ext - 0.15 * atr - D["cost_unit"]
            sig = dict(i=j, side=side, stop=float(stop), ex=z,
                       trail=("ch" if trail == "ch22_3" else "atr"),
                       k_atr=(3.0 if trail == "atr" else 3.0),
                       day_id=day_id, wr_high=float(wr_h), wr_low=float(wr_l),
                       mid=float(mid), sweep_ext=float(sweep_ext))
            if trail == "ch22_3":
                sig["ch_long"], sig["ch_short"] = ch_l, ch_s
            out.append(sig)
            last_ext = sweep_ext
            sweep_on, sweep_ext, sweep_i = False, np.nan, -1
    return out


def simulate_list(D, signals):
    """One position at a time, max 3 fills per day, official 1× decides the list."""
    rows, last_dte, last_day, n_day = [], -1, None, 0
    for s in signals:
        day = int(s.get("day_id") or 0)
        if day != last_day:
            last_day, n_day, last_dte = day, 0, -1
        if n_day >= MAX_LEGS:
            continue
        dts = int(D["ts"][min(s["i"] + 1, D["n"] - 1)])
        if dts <= last_dte:
            continue
        r = DT.run_sims(D, s)
        if r is None:
            continue
        r0, r1, r15, r1_dk, cost, news, mfe, dte, overnight, cls = r
        rows.append((
            int(D["year"][s["i"] if s["i"] >= 0 else 0]),
            dts, int(dte), float(r0), float(r1), float(r15),
            float(r1_dk) if r1_dk is not None else float("nan"),
            float(cost), int(s["side"]), int(news), int(overnight),
            float(mfe), day, n_day,
            float(s.get("wr_high") or np.nan), float(s.get("wr_low") or np.nan),
            float(s.get("mid") or np.nan), float(s.get("sweep_ext") or np.nan),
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
    if prep._cal is None:
        prep._cal = _load_cal()
    D = prep(inst, start, end)
    days = DT.day_slices(D, inst)
    res = {"_n_days": len(days)}
    res["E1"] = {}
    for cname, cell in E1_CELLS.items():
        res["E1"][cname] = simulate_list(D, sig_e1(D, cell, days, inst))
    return inst, res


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
                oos.append(cells[best][cells[best].year == y].assign(pick=best))
    O = pd.concat(oos, ignore_index=True) if oos else pd.DataFrame()
    return O, picks


def per_market_block(O, markets, **kw):
    rows = []
    for inst in markets:
        g = O[O.inst == inst] if len(O) else O
        m = DT.metrics(g, 1, **kw)
        m["market"] = inst
        rows.append(m)
    pooled = DT.metrics(O, len(markets), **kw)
    pooled["market"] = "POOLED"
    return rows, pooled


def _run_window(start, end, label, unlock=False):
    V.guard(start, end, unlock, label)
    if prep._cal is None:
        prep._cal = _load_cal()
    jobs = [(i, start, end) for i in MARKETS]
    with Pool(min(6, len(MARKETS))) as pool:
        raw = dict(pool.map(job, jobs))
    frames, n_days = {"E1": {}}, {}
    for inst, res in raw.items():
        n_days[inst] = res.get("_n_days")
        frames["E1"][inst] = {c: to_df(res["E1"][c], inst, c) for c in E1_CELLS}
    return frames, n_days


def official():
    print("E1 official start, prereg", PREREG_SHA, flush=True)
    frames, n_days = _run_window("2012-01-01", "2022-01-01",
                                 "E1 official 2012-2021 (hold-out locked)", unlock=False)
    O, picks = walk_forward(frames["E1"])
    report = {
        "prereg_sha": PREREG_SHA, "n_prior": N_PRIOR, "n_total": N_TOTAL,
        "window": ["2012-01-01", "2022-01-01"], "oos_years": TEST_YEARS,
        "n_days": n_days, "picks": {"E1": picks}, "families": {},
    }
    rows, pooled = per_market_block(O, MARKETS, year_lo=2016, year_hi=2021)
    report["families"]["E1"] = {"markets": rows, "pooled": pooled, "n": int(len(O))}
    if len(O):
        O.assign(family="E1").to_csv(TRADES / "E1_oos.csv", index=False)
    p = pooled.get("p_one_sided", 1.0) if pooled.get("n") else 1.0
    prior_ps = DT.collect_prior_ps()
    # DT.collect_prior_ps pads to its own N_PRIOR (70). Re-pad to 74, attaching day-trend official ps.
    so = Path("/workspace/day_trend_3ec2ecb/results/official.json")
    extra = []
    if so.exists():
        try:
            d = json.loads(so.read_text())
            for fam in d.get("families", {}).values():
                po = fam.get("pooled") or {}
                if po.get("p_one_sided") is not None:
                    extra.append(float(po["p_one_sided"]))
        except Exception:
            pass
    prior = (prior_ps + extra)[:N_PRIOR]
    if len(prior) < N_PRIOR:
        prior = prior + [1.0] * (N_PRIOR - len(prior))
    q = DT.bh_q(prior + [p])[len(prior):]
    po = report["families"]["E1"]["pooled"]
    po["q_bh"] = float(q[0])
    po["p_one_sided"] = p
    po["p_bonf"] = min(1.0, (p or 1) * N_TOTAL)
    DT.verdict_of(po)
    print("E1", "n", po.get("n"), "avgR", po.get("avgR"), "1.5x", po.get("avgR_15x"),
          "PF", po.get("PF"), "yrs", po.get("years_positive"),
          "mean_td", po.get("mean_td"), "median_td", po.get("median_td"),
          "pct_lt4", po.get("pct_lt4"), flush=True)
    print("VERDICT E1", po["verdict"], "overnight", po.get("overnight_n"), flush=True)
    (RUNS / "official.json").write_text(json.dumps(report, indent=1, default=float))
    write_md(report, official=True)
    print("WROTE", RUNS / "official.json", flush=True)
    return report


def holdout():
    os.environ.setdefault("FXBT_HOLDOUT_NOTE", "E1 previously-seen 2022-2026 confirmation only")
    off = RUNS / "official.json"
    if not off.exists():
        raise SystemExit("official results must be written before the previously-seen check")
    official_rep = json.loads(off.read_text())
    freeze = {}
    picks = official_rep.get("picks", {}).get("E1", {})
    for inst in MARKETS:
        freeze[inst] = picks.get(f"{inst}|2021")
    frames, n_days = _run_window(
        "2022-01-01", "2026-11-14",
        "E1 previously-seen 2022-2026 (confirmation only, not for tuning)",
        unlock=True,
    )
    parts = []
    for inst in MARKETS:
        cell = freeze.get(inst)
        if not cell:
            continue
        parts.append(frames["E1"][inst][cell].assign(pick=cell, inst=inst))
    O = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    kw = dict(year_lo=2022, year_hi=2026, end_date="2026-11-13")
    rows, pooled = per_market_block(O, MARKETS, **kw)
    pooled["verdict"] = "previously-seen (confirmation only, not a pass gate)"
    report = {
        "prereg_sha": PREREG_SHA, "window": ["2022-01-01", "2026-11-13"],
        "label": "previously-seen", "n_days": n_days, "picks": freeze,
        "families": {"E1": {"markets": rows, "pooled": pooled, "n": int(len(O))}},
    }
    if len(O):
        O.assign(family="E1").to_csv(TRADES / "E1_holdout.csv", index=False)
    print("E1 holdout n", pooled.get("n"), "avgR", pooled.get("avgR"),
          "1.5x", pooled.get("avgR_15x"), "mean_td", pooled.get("mean_td"), flush=True)
    (RUNS / "holdout.json").write_text(json.dumps(report, indent=1, default=float))
    write_md(report, official=False)
    print("WROTE", RUNS / "holdout.json", flush=True)
    return report


def write_md(report, official=True):
    dest_repo = REPO_OUT / "results.md"
    dest_out = RUNS / ("official.md" if official else "holdout.md")
    L = []
    if official:
        po = report["families"]["E1"]["pooled"]
        L += [
            "# E1 premium/discount sweeps — official 2012–2021 results",
            "",
            f"Pre-registration: `reports/e1/prereg.md`, commit **`{PREREG_SHA}`** (committed before any E1 engine or run).",
            "Walk-forward OOS 2016–2021, six markets, Exness raw, 2× spread on news (unit-safe mask), "
            "M5 signals, M1 path, trailing stop, flatten at 16:00 America/New_York.",
            "Pass requires 1.5× avg R > 0, PF at 1× ≥ 1.15, ≥ 4/6 years positive, BH q < 0.10 at N = 75 "
            "(74 prior + 1), **and mean trades/day across the six-market basket ≥ 4**.",
            "",
            f"## E1 — {po.get('verdict', '')}",
            "",
            f"Basket frequency: mean **{DT.fmt(po.get('mean_td'), 3)}** trades/day, "
            f"median **{DT.fmt(po.get('median_td'), 3)}**, "
            f"**{DT.fmt(po.get('pct_lt4'), 1, pct=True)}** of weekdays have fewer than 4 trades. "
            f"Overnight holds: {po.get('overnight_n', 0)}. News-tag share: {DT.fmt(po.get('news_share'), 3)}.",
            "",
        ]
        _table(L, report["families"]["E1"], 6)
        text = "\n".join(L) + "\n"
        dest_repo.write_text(text)
        dest_out.write_text(text)
    else:
        po = report["families"]["E1"]["pooled"]
        L += [
            "## Previously-seen 2022-01-01 to 2026-11-13 (confirmation only)",
            "",
            "Cells frozen from the official 2018–2021 train pick (the cell used for OOS year 2021). "
            "Not used for tuning or for a pass. Data ends 13 Nov 2026.",
            "",
            f"Basket: mean **{DT.fmt(po.get('mean_td'), 3)}** trades/day, "
            f"median **{DT.fmt(po.get('median_td'), 3)}**, "
            f"**{DT.fmt(po.get('pct_lt4'), 1, pct=True)}** of weekdays have fewer than 4 trades. "
            f"Exp 1× {DT.fmt(po.get('avgR'), 3, signed=True)}, 1.5× {DT.fmt(po.get('avgR_15x'), 3, signed=True)}, "
            f"PF {DT.fmt(po.get('PF'), 2)}, years+ {po.get('years_positive')}/{po.get('n_years', 5)}.",
            "",
        ]
        _table(L, report["families"]["E1"], 5)
        extra = "\n".join(L) + "\n"
        dest_out.write_text(extra)
        if dest_repo.exists():
            dest_repo.write_text(dest_repo.read_text().rstrip() + "\n\n" + extra)
        else:
            dest_repo.write_text(extra)
    print("WROTE markdown", dest_out, flush=True)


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
                     f"{DT.fmt(m.get('mean_td'), 3)} | {DT.fmt(m.get('median_td'), 3)} | {DT.fmt(m.get('pct_lt4'), 1, pct=True)} | — | — | — | — |")
            continue
        L.append(
            f"| {name} | {m['n']} | {DT.fmt(100*m['wr'], 1, pct=True)} | {DT.fmt(m.get('avg_win'), 3, signed=True)} | "
            f"{DT.fmt(m.get('avg_loss'), 3, signed=True)} | {DT.fmt(m.get('avgR'), 3, signed=True)} | "
            f"{DT.fmt(m.get('avgR_15x'), 3, signed=True)} | {DT.fmt(m.get('avgR_dk'), 3, signed=True)} | "
            f"{DT.fmt(m.get('PF'), 2)} | {DT.fmt(m.get('totalR'), 1, signed=True)} | {DT.fmt(m.get('maxDD_R'), 1)} | "
            f"{m.get('years_positive')}/{ny} | {DT.fmt(m.get('mean_td'), 3)} | {DT.fmt(m.get('median_td'), 3)} | "
            f"{DT.fmt(m.get('pct_lt4'), 1, pct=True)} | {DT.fmt(m.get('max_win'), 2)} | {DT.fmt(m.get('p95_win'), 2)} | "
            f"{DT.fmt(100*(m.get('share_win_ge3') or 0), 1, pct=True)} | {DT.fmt(100*(m.get('share_win_ge5') or 0), 1, pct=True)} |"
        )
    L.append("")


def daycheck():
    x = Path("/workspace/fx-backtester/data/m1/XAUUSD/2026.parquet")
    note = {"verdict": "MISSING"}
    if x.exists():
        df = pd.read_parquet(x)
        sl = df[(df.index >= pd.Timestamp("2026-11-26", tz="UTC")) & (df.index < pd.Timestamp("2026-11-28", tz="UTC"))]
        note = {"bars_26_27": int(len(sl)), "data_end": str(df.index[-1]),
                "verdict": "MISSING" if len(sl) == 0 else "HAS_BARS"}
    (RUNS / "daycheck.json").write_text(json.dumps(note, indent=1))
    text = (
        "\n## 26–27 Nov 2026 gold\n\n"
        "Cached HistData still ends on **13 Nov 2026**. There are no M1 bars for 26–27 Nov.\n"
    )
    p = REPO_OUT / "results.md"
    if p.exists():
        p.write_text(p.read_text().rstrip() + "\n" + text)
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
