#!/usr/bin/env python
"""E2 zero-cost EXPLORATORY re-run. Not a pass test. Does not add to BH N.

  python scripts/e2_zero_cost.py official
  python scripts/e2_zero_cost.py holdout
"""
from __future__ import annotations
import os, sys, json, argparse
from pathlib import Path
from multiprocessing import Pool

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.chdir(ROOT)

import numpy as np, pandas as pd
from fxbt import validation as V
import day_trend_prereg as DT
import e1_prereg as E1
import e2_prereg as E2
from fxbt.artifacts import artifact_dir, ensure_dirs
import tick_resolver as TR

OUT = artifact_dir("e2_zero_cost", "/workspace/e2_zero_cost")
REPO_OUT = ROOT / "reports" / "e2_zero_cost"
RUNS = OUT / "results"
TRADES = OUT / "trades"


def _ensure_out():
    ensure_dirs(OUT, RUNS, TRADES, REPO_OUT)

PROTOCOL_SHA = "PENDING"  # filled after the protocol commit, or read from env
MARKETS = E2.MARKETS
TEST_YEARS = E2.TEST_YEARS
MAXCOST = E2.MAXCOST  # used only for the Exness counterfactual count
TR.fetch_hour = lambda *a, **k: "skip-no-network"

# Helpers used by sig_zc (same objects as official E2).
_minutes = E2._minutes
d1_dir_at_open = E2.d1_dir_at_open
last_m15_swings = E2.last_m15_swings
_cutoff_15_ny = E2._cutoff_15_ny
_working_range = E2._working_range
limit_price = E2.limit_price
_limit_fill_m1 = E2._limit_fill_m1
cap_ok = E2.cap_ok
correct_half = E2.correct_half
_find_m1 = E2._find_m1
_fill_px_from_raw = E2._fill_px_from_raw
MAX_LEGS = E2.MAX_LEGS

LABEL = "EXPLORATORY zero-cost (not a pass test; not added to BH N)"


def _read_protocol_sha():
    env = os.environ.get("E2_ZC_PROTOCOL_SHA")
    if env:
        return env
    try:
        import subprocess
        out = subprocess.check_output(
            ["git", "log", "-1", "--format=%H", "--", "reports/e2_zero_cost/protocol.md"],
            cwd=ROOT, text=True,
        ).strip()
        return out or "PENDING"
    except Exception:
        return "PENDING"


def would_fail_exness_cap(D, fill_raw, fill_px, stop, side, m1_i) -> bool:
    """True if 1× Exness raw costs would exceed 10% of this (zero-cost) stop distance."""
    ic = D.get("ic_ex") or {}
    sp_arr = D.get("sp_off_ex")
    if not ic or sp_arr is None:
        return False
    raw = float(fill_raw)
    slip0 = float(ic.get("slippage") or 0.0) + raw * float(ic.get("slippage_pct") or 0.0)
    comm0 = float(ic.get("commission_per_million") or 0.0) / 1e6 * raw
    i5 = int(D["m1"]["i5"][min(int(m1_i), len(D["m1"]["i5"]) - 1)])
    sp1 = float(sp_arr[min(i5, D["n"] - 1)])
    cost1 = sp1 + 2 * slip0 + 2 * comm0
    dist0 = (float(fill_px) - float(stop)) * int(side)
    if not np.isfinite(dist0) or dist0 <= 0:
        return False
    return cost1 / dist0 > MAXCOST


def prep_zc(inst, start, end):
    """Official E2 prep, then zero live costs while keeping Exness figures for the cap count."""
    D = E2.prep(inst, start, end)
    D["ic_ex"] = dict(D["ic"])
    D["sp_off_ex"] = np.array(D["sp"], copy=True)
    D["cost_unit_ex"] = float(D["cost_unit"])
    D["ic"] = {
        **D["ic"],
        "slippage": 0.0,
        "slippage_pct": 0.0,
        "commission_per_million": 0.0,
    }
    z = np.zeros(int(D["n"]), dtype=float)
    D["sp"] = z
    D["sp_ex"] = z
    D["sp_dk"] = z
    D["cost_unit"] = 0.0
    return D


def sig_zc(D, cell, days, inst, skip_counts=None):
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
            otherwise += 1
            would = would_fail_exness_cap(D, raw, fill_px, stop, side, m1_i)
            if would:
                cap_skip += 1
            # 10% cost cap is OFF in this exploratory run; the 0.3×ATR floor already applied.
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
                would_cap=1 if would else 0,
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



def job(args):
    inst, start, end = args
    TR.AMB.clear()
    if E1.prep._cal is None:
        E1.prep._cal = E1._load_cal()
    D = prep_zc(inst, start, end)
    days = DT.day_slices(D, inst)
    t0 = pd.Timestamp(start, tz="UTC")
    days = [d for d in days if D["index"][d[0]] >= t0]
    res = {"_n_days": len(days), "_cap_skip": 0, "_otherwise": 0, "_would_cap_trades": 0}
    res["E2"] = {}
    for cname, cell in E2.E2_CELLS.items():
        counts = {}
        sigs = sig_zc(D, cell, days, inst, skip_counts=counts)
        rows = E2.simulate_list(D, sigs)
        res["E2"][cname] = rows
        res["_cap_skip"] += counts.get("cap", 0)
        res["_otherwise"] += counts.get("otherwise", 0)
        res["_would_cap_trades"] += sum(int(s.get("would_cap") or 0) for s in sigs)
    return inst, res


def _run_window(start, end, label, unlock=False):
    V.guard(start, end, unlock, label)
    if E1.prep._cal is None:
        E1.prep._cal = E1._load_cal()
    jobs = [(i, start, end) for i in MARKETS]
    with Pool(min(6, len(MARKETS))) as pool:
        raw = dict(pool.map(job, jobs))
    frames, n_days = {}, {}
    cap_skip = otherwise = would_tr = 0
    for inst, res in raw.items():
        n_days[inst] = res.get("_n_days")
        cap_skip += int(res.get("_cap_skip") or 0)
        otherwise += int(res.get("_otherwise") or 0)
        would_tr += int(res.get("_would_cap_trades") or 0)
        frames[inst] = {c: E2.to_df(res["E2"][c], inst, c) for c in E2.E2_CELLS}
    return frames, n_days, {
        "cap_would_fail": cap_skip,
        "otherwise_valid": otherwise,
        "added_back": cap_skip,
        "would_cap_signals": would_tr,
    }


def _table(L, b, n_years):
    L += [
        "| Market | Trades | Win rate | Avg win R | Avg loss R | Exp (0×) | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for m in b["markets"] + [b["pooled"]]:
        name = m.get("market") or "POOLED"
        if name == "POOLED":
            name = "**Basket**"
        ny = m.get("n_years", n_years)
        if not m.get("n"):
            L.append(
                f"| {name} | 0 | — | — | — | — | — | 0 | — | 0/{ny} | "
                f"{DT.fmt(m.get('mean_td'), 3)} | {DT.fmt(m.get('median_td'), 3)} | "
                f"{DT.fmt(m.get('pct_lt4'), 1, pct=True)} |"
            )
            continue
        exp = m.get("avgR_0x") if m.get("avgR_0x") is not None else m.get("avgR")
        L.append(
            f"| {name} | {m['n']} | {DT.fmt(100*m['wr'], 1, pct=True)} | "
            f"{DT.fmt(m.get('avg_win'), 3, signed=True)} | {DT.fmt(m.get('avg_loss'), 3, signed=True)} | "
            f"{DT.fmt(exp, 3, signed=True)} | {DT.fmt(m.get('PF'), 2)} | "
            f"{DT.fmt(m.get('totalR'), 1, signed=True)} | {DT.fmt(m.get('maxDD_R'), 1)} | "
            f"{m.get('years_positive')}/{ny} | {DT.fmt(m.get('mean_td'), 3)} | "
            f"{DT.fmt(m.get('median_td'), 3)} | {DT.fmt(m.get('pct_lt4'), 1, pct=True)} |"
        )
    L.append("")


def official():
    sha = _read_protocol_sha()
    print("E2 zero-cost EXPLORATORY official start, protocol", sha, flush=True)
    frames, n_days, skips = _run_window(
        "2012-01-01", "2022-01-01",
        "E2 zero-cost EXPLORATORY 2012-2021 (hold-out locked)",
        unlock=False,
    )
    O, picks = E2.walk_forward_pooled(frames)
    rows, pooled = DT.per_market_block(O, MARKETS, year_lo=2016, year_hi=2021)
    loc = E2.location_stats(O)
    pooled.update(loc)
    pooled["verdict"] = LABEL
    pooled["pass"] = False
    cell_books = {}
    for cname in E2.E2_CELLS:
        parts = []
        for inst in MARKETS:
            df = frames[inst][cname]
            if df is None or len(df) == 0:
                continue
            parts.append(df[(df.year >= 2016) & (df.year <= 2021)].assign(inst=inst, cell=cname))
        C = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
        _r, po = DT.per_market_block(C, MARKETS, year_lo=2016, year_hi=2021)
        po.update(E2.location_stats(C))
        cell_books[cname] = {"n": int(len(C)), "pooled": po, "markets": _r}
    report = {
        "label": LABEL,
        "exploratory": True,
        "protocol_sha": sha,
        "e2_official_sha": "751ee64ab6c29d88485420f35faead878e68a72e",
        "bh_n_unchanged": 81,
        "zero_cost": True,
        "cost_cap_applied": False,
        "atr_floor_kept": True,
        "window": ["2012-01-01", "2022-01-01"],
        "oos_years": TEST_YEARS,
        "n_days": n_days,
        "picks": picks,
        "cost_cap_counterfactual": skips,
        "families": {"E2": {"markets": rows, "pooled": pooled, "n": int(len(O)),
                            "location": loc, "cells": cell_books}},
    }
    if len(O):
        O.assign(family="E2-ZC").to_csv(TRADES / "E2_zc_oos.csv", index=False)
        for inst, g in O.groupby("inst"):
            g.to_csv(TRADES / f"E2_zc_oos_{inst}.csv", index=False)
    for cname in E2.E2_CELLS:
        parts = [frames[inst][cname] for inst in MARKETS if frames[inst][cname] is not None and len(frames[inst][cname])]
        if parts:
            pd.concat(parts, ignore_index=True).to_csv(TRADES / f"{cname}_2012_2021.csv", index=False)
    print(
        "E2-ZC", "n", pooled.get("n"), "exp0", pooled.get("avgR_0x") or pooled.get("avgR"),
        "PF", pooled.get("PF"), "yrs", pooled.get("years_positive"),
        "mean_td", pooled.get("mean_td"), "added_back", skips.get("added_back"),
        "otherwise", skips.get("otherwise_valid"), "picks", picks,
        flush=True,
    )
    (RUNS / "official.json").write_text(json.dumps(report, indent=1, default=float))
    write_md(report, official=True)
    print("WROTE", RUNS / "official.json", flush=True)
    return report


def holdout():
    os.environ.setdefault("FXBT_HOLDOUT_NOTE", "E2 zero-cost EXPLORATORY previously-seen 2022-2026 confirmation only")
    off = RUNS / "official.json"
    if not off.exists():
        raise SystemExit("official zero-cost results must be written before the previously-seen check")
    official_rep = json.loads(off.read_text())
    pick = official_rep.get("picks", {}).get(2021) or official_rep.get("picks", {}).get("2021")
    frames, n_days, skips = _run_window(
        "2022-01-01", "2026-11-14",
        "E2 zero-cost EXPLORATORY previously-seen 2022-2026 (confirmation only, not for tuning)",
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
    loc = E2.location_stats(O)
    pooled.update(loc)
    pooled["verdict"] = "EXPLORATORY previously-seen (confirmation only, not a pass gate)"
    report = {
        "label": LABEL,
        "exploratory": True,
        "protocol_sha": official_rep.get("protocol_sha"),
        "window": ["2022-01-01", "2026-11-13"],
        "pick": pick,
        "cost_cap_counterfactual": skips,
        "families": {"E2": {"markets": rows, "pooled": pooled, "n": int(len(O)), "location": loc}},
    }
    if len(O):
        O.assign(family="E2-ZC").to_csv(TRADES / "E2_zc_holdout.csv", index=False)
    print(
        "E2-ZC holdout n", pooled.get("n"), "exp0", pooled.get("avgR_0x") or pooled.get("avgR"),
        "PF", pooled.get("PF"), "yrs", pooled.get("years_positive"),
        "mean_td", pooled.get("mean_td"), "added_back", skips.get("added_back"),
        flush=True,
    )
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
        cap = report.get("cost_cap_counterfactual") or {}
        sha = report.get("protocol_sha")
        L += [
            "# E2 zero-cost EXPLORATORY re-run — 2012–2021",
            "",
            "**EXPLORATORY. Not a pass test. Not added to the BH count.** Official E2 results stand.",
            f"Protocol: `reports/e2_zero_cost/protocol.md`, commit `{sha}`. "
            "Zero spread, commission and slippage. The 10% cost cap is off. "
            "The 0.3×ATR stop floor is kept (minimum stop-distance / noise filter, not a cost rule). "
            "Walk-forward OOS 2016–2021, six markets, pooled train pick scored on zero-cost R. "
            "Chandelier(22,3), flatten 16:00 America/New_York.",
            "",
            f"Basket: **{po.get('n', 0)}** trades, mean **{DT.fmt(po.get('mean_td'), 3)}** /day, "
            f"median **{DT.fmt(po.get('median_td'), 3)}**, "
            f"**{DT.fmt(po.get('pct_lt4'), 1, pct=True)}** of weekdays have fewer than 4 trades. "
            f"Expectancy **{DT.fmt(po.get('avgR_0x') or po.get('avgR'), 3, signed=True)}**, "
            f"PF **{DT.fmt(po.get('PF'), 2)}**, years+ {po.get('years_positive')}/{po.get('n_years', 6)}, "
            f"max DD {DT.fmt(po.get('maxDD_R'), 1)}. "
            f"Walk-forward picks: {report.get('picks')}.",
            "",
            "Removing the 10% cost cap added back "
            f"**{cap.get('added_back', 0)}** of **{cap.get('otherwise_valid', 0)}** "
            "otherwise-valid official-window setups (those that pass location, half and the 0.3×ATR floor, "
            "but would have failed the cap at 1× Exness raw).",
            "",
            "## Walk-forward OOS 2016–2021 (zero-cost, exploratory)",
            "",
        ]
        _table(L, report["families"]["E2"], 6)
        L += [
            "## Per-cell 2016–2021 books (descriptive, zero-cost, not a pass gate)",
            "",
            "| Cell | Trades | WR | Exp (0×) | PF | Years + | Mean t/d | Med t/d | % days <4 | Avg win R | Avg loss R | Max DD R |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for cname, blk in (report["families"]["E2"].get("cells") or {}).items():
            cpo = blk["pooled"]
            if not cpo.get("n"):
                L.append(
                    f"| {cname} | 0 | — | — | — | 0/{cpo.get('n_years', 6)} | "
                    f"{DT.fmt(cpo.get('mean_td'), 3)} | {DT.fmt(cpo.get('median_td'), 3)} | "
                    f"{DT.fmt(cpo.get('pct_lt4'), 1, pct=True)} | — | — | — |"
                )
                continue
            exp = cpo.get("avgR_0x") if cpo.get("avgR_0x") is not None else cpo.get("avgR")
            L.append(
                f"| {cname} | {cpo['n']} | {DT.fmt(100*cpo['wr'], 1, pct=True)} | "
                f"{DT.fmt(exp, 3, signed=True)} | {DT.fmt(cpo.get('PF'), 2)} | "
                f"{cpo.get('years_positive')}/{cpo.get('n_years', 6)} | {DT.fmt(cpo.get('mean_td'), 3)} | "
                f"{DT.fmt(cpo.get('median_td'), 3)} | {DT.fmt(cpo.get('pct_lt4'), 1, pct=True)} | "
                f"{DT.fmt(cpo.get('avg_win'), 3, signed=True)} | {DT.fmt(cpo.get('avg_loss'), 3, signed=True)} | "
                f"{DT.fmt(cpo.get('maxDD_R'), 1)} |"
            )
        L.append("")
        # per-cell per-market, especially C and D as requested
        for cname in ("E2-C", "E2-D", "E2-A", "E2-B"):
            blk = (report["families"]["E2"].get("cells") or {}).get(cname)
            if not blk:
                continue
            L += [f"### {cname} by market (2016–2021, descriptive, zero-cost)", ""]
            _table(L, {"markets": blk.get("markets") or [], "pooled": blk["pooled"]}, 6)
        text = "\n".join(L) + "\n"
        dest_repo.write_text(text)
        dest_out.write_text(text)
    else:
        po = report["families"]["E2"]["pooled"]
        cap = report.get("cost_cap_counterfactual") or {}
        L += [
            "## Previously-seen 2022-01-01 to 2026-11-13 (EXPLORATORY, confirmation only)",
            "",
            f"Cell frozen from this zero-cost run's official 2021 walk-forward pick: **{report.get('pick')}**. "
            "Not used for tuning or for a pass. Data ends 13 Nov 2026. Costs remain zero; the 10% cap stays off.",
            "",
            f"Basket: **{po.get('n', 0)}** trades, mean **{DT.fmt(po.get('mean_td'), 3)}** /day, "
            f"median **{DT.fmt(po.get('median_td'), 3)}**, "
            f"**{DT.fmt(po.get('pct_lt4'), 1, pct=True)}** of weekdays have fewer than 4 trades. "
            f"Exp **{DT.fmt(po.get('avgR_0x') or po.get('avgR'), 3, signed=True)}**, "
            f"PF {DT.fmt(po.get('PF'), 2)}, years+ {po.get('years_positive')}/{po.get('n_years', 5)}, "
            f"max DD {DT.fmt(po.get('maxDD_R'), 1)}. "
            f"Cap removal added back **{cap.get('added_back', 0)}** of "
            f"**{cap.get('otherwise_valid', 0)}** otherwise-valid setups in this window "
            "(would have failed the 10% cap at 1× Exness raw).",
            "",
        ]
        _table(L, report["families"]["E2"], 5)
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
