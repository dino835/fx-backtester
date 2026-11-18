#!/usr/bin/env python
"""Round 2 for boss's Session Sweep Strategy. TUNING WINDOW ONLY (2012-2021; BTC 2014-2021). Hold-out stays locked.

Two tracks, same round-2 switches:
  spec   spec filters (D1+H4 agree, weekly veto|ignore, <=2 closes, non-strict structure, premium/discount on the
         session range, cost filter). min_rr=0 (not in the spec; round 1 found it harmful).
  loose  round-1 RELAXED diagnostic (D1 bias only, no weekly, no close limit, no location, no min RR).
Switches (full factorial per instrument/track, every combination run once over the whole tuning window):
  exit     mid | r1.5 | r2   (+ spec = round-1 exit, run for reference, never selectable)
  sess     both | ny
  stop     r1 (0.5 ATR buffer, FVG >= 0.1 ATR) | r2 (1.0 ATR, FVG >= 0.25 ATR)
  news     off | block30 (no entries/fills +/-30 min of NFP/CPI/FOMC/ECB/BOE/BOJ for the pair's currencies) |
           skipny (skip the whole NY session on USD NFP/CPI/FOMC days)
  weekly   veto | ignore                       (spec track only)
  anchor   boss | cash (NY at 09:30 New York)  (SPX500 only)
  frame    fx | fx7 | utc7 | cme               (BTCUSD only, see FRAMES)
Walk-forward: rolling 4y train / 1y test on the cached trades (each run is causal, so slicing by year is valid);
the combo with the best train expectancy (>= MIN_TRAIN trades) is applied to the next year. Costs x1; the chosen
combos are re-run at x1.5 with the cost filter pinned at base costs (same trade set, higher costs).

  python scripts/session_sweep_round2.py [--only r1ref grid wf final] [--procs 7]
"""
import os, sys, json, copy, argparse, itertools, hashlib, pickle, math
from pathlib import Path
from statistics import NormalDist
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("FXBT_SPREAD_DIR", str(ROOT / "data" / "spread_r2"))   # frozen spread snapshot (EURUSD model only)
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd

OUT = ROOT / "reports" / "session_sweep"
CACHE = ROOT / "data" / "r2cache"
INSTS = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "SPX500", "BTCUSD"]
END = "2022-01-01"
MIN_TRAIN = 10
TRACKS = {"spec": ("session_sweep", {"min_rr": 0.0}), "loose": ("session_sweep_relaxed", {})}
EXITS = ["mid", "r1.5", "r2"]
STOPS = {"r1": {"atr_mult": 0.5, "fvg_min_atr": 0.1}, "r2": {"atr_mult": 1.0, "fvg_min_atr": 0.25}}
FRAMES = {  # BTC framings
    "fx":   {},                                                                   # round 1: boss clock, weekdays
    "fx7":  {"weekdays_only": False},                                             # boss clock, 7 days
    "utc7": {"clock": "utc", "weekdays_only": False, "d1_offset_h": 0},           # UTC-day, 7 days, D1 at 00:00 UTC
    "cme":  {"ny_open": "cash"},                                                  # CME/equity hours: NY at 09:30 ET, weekdays
}
DEFAULT = {"exit": "r1.5", "sess": "both", "stop": "r1", "news": "off", "weekly": "veto", "anchor": "boss", "frame": "fx"}
NEWS_CATS = ["NFP", "CPI", "FOMC", "ECB", "BOE", "BOJ"]


def start_for(inst):
    return "2014-01-01" if inst == "BTCUSD" else "2012-01-01"


def dims_for(inst, track):
    d = {"exit": ["spec"] + EXITS, "sess": ["both", "ny"], "stop": list(STOPS), "news": ["off", "block30", "skipny"]}
    if track == "spec":
        d["weekly"] = ["veto", "ignore"]
    if inst == "SPX500":
        d["anchor"] = ["boss", "cash"]
    if inst == "BTCUSD":
        d["frame"] = list(FRAMES)
    return d


def combos(inst, track):
    d = dims_for(inst, track)
    return [dict(zip(d, v)) for v in itertools.product(*d.values())]


def ckey(c):
    return "|".join(f"{k}={c[k]}" for k in sorted(c))


def build(inst, track, combo, costm):
    from fxbt.config import load_yaml
    cfgname, tparams = TRACKS[track]
    cfg = load_yaml(f"config/{cfgname}.yaml")
    cfg.update(spread_mult=costm, slippage_mult=costm, commission_mult=costm)
    p = dict(tparams)
    p["exit_mode"] = combo["exit"]
    p["trade_sessions"] = ["ny"] if combo["sess"] == "ny" else ["london", "ny"]
    p.update(STOPS[combo["stop"]])
    if combo["news"] == "block30":
        cfg["news_filter"] = {"enabled": True, "categories": NEWS_CATS, "impacts": [], "before_min": 30, "after_min": 30}
    elif combo["news"] == "skipny":
        p["news_skip_ny"] = True
    if "weekly" in combo:
        p["weekly_mode"] = combo["weekly"]
    if combo.get("anchor") == "cash":
        p["ny_open"] = "cash"
    if "frame" in combo:
        p.update(FRAMES[combo["frame"]])
        if combo["frame"] in ("fx7", "utc7"):
            cfg["flat_on_friday_utc_hour"] = None
    if costm != 1.0:
        p["cost_filter_base_costs"] = True
    return cfg, p


def run_one(args):
    inst, track, combo, costm = args
    key = f"{inst}|{track}|{ckey(combo)}|x{costm}"
    f = CACHE / (hashlib.md5(key.encode()).hexdigest() + ".pkl")
    if f.exists():
        return key, pickle.loads(f.read_bytes())
    from fxbt import runner
    cfg, p = build(inst, track, combo, costm)
    s, res = runner.run(inst, start_for(inst), END, cfg, p, label="round2")
    t = res.trades
    cols = ["entry_time", "exit_time", "side", "r", "tag", "exit_reason", "partial_taken"]
    out = {"summary": {k: s.get(k) for k in ["trades", "trades_per_day", "win_rate", "profit_factor", "expectancy_r", "max_drawdown", "sharpe"]},
           "trades": t[cols].copy() if len(t) else pd.DataFrame(columns=cols),
           "skips": res.journal.reason.value_counts().to_dict() if len(res.journal) else {},
           "orders": res.order_log.event.value_counts().to_dict() if len(res.order_log) else {}}
    f.write_bytes(pickle.dumps(out))
    return key, out


# ------------------------------------------------------------------ stats on R series
def bdays(start, end):
    return max(len(pd.bdate_range(start, end, inclusive="left")), 1)


def rstats(t, start, end):
    r = t["r"].to_numpy(float) if len(t) else np.array([])
    n = len(r)
    if n == 0:
        return {"trades": 0, "tpd": 0.0, "wr": None, "pf": None, "exp": None, "sum_r": 0.0, "maxdd_r": 0.0, "sr_trade": None}
    cum = np.cumsum(r)
    dd = float(np.min(cum - np.maximum.accumulate(np.concatenate([[0], cum]))[1:])) if n else 0.0
    pos, neg = r[r > 0].sum(), -r[r < 0].sum()
    return {"trades": n, "tpd": n / bdays(start, end), "wr": float((r > 0).mean()), "pf": float(pos / neg) if neg > 0 else float("inf"),
            "exp": float(r.mean()), "sum_r": float(r.sum()), "maxdd_r": dd, "sr_trade": float(r.mean() / r.std(ddof=1)) if n > 1 and r.std(ddof=1) > 0 else None}


def year_slice(t, y0, y1):
    if not len(t):
        return t
    yr = pd.to_datetime(t["entry_time"], utc=True).dt.year
    return t[(yr >= y0) & (yr < y1)]


def deflated_sr(best_r, trial_srs):
    """Bailey & Lopez de Prado deflated Sharpe ratio on per-trade R (prob. true SR > 0 after N trials)."""
    nd = NormalDist()
    srs = np.array([x for x in trial_srs if x is not None and np.isfinite(x)])
    N = len(srs)
    r = np.asarray(best_r, float); T = len(r)
    if N < 2 or T < 10 or r.std(ddof=1) == 0:
        return None, None
    sr = r.mean() / r.std(ddof=1)
    g = 0.5772156649
    sr0 = math.sqrt(srs.var(ddof=1)) * ((1 - g) * nd.inv_cdf(1 - 1 / N) + g * nd.inv_cdf(1 - 1 / (N * math.e)))
    z = (r - r.mean()) / r.std(ddof=0)
    skew, kurt = float((z ** 3).mean()), float((z ** 4).mean())
    den = math.sqrt(max(1 - skew * sr + (kurt - 1) / 4 * sr ** 2, 1e-9))
    return float(nd.cdf((sr - sr0) * math.sqrt(T - 1) / den)), float(sr0)


def run_ref(args):
    """Round-1 configs exactly as run in round 1 (frozen spread snapshot), full trades kept."""
    inst, cfgname, costm = args
    key = f"R1|{inst}|{cfgname}|x{costm}"
    f = CACHE / (hashlib.md5(key.encode()).hexdigest() + ".pkl")
    if f.exists():
        return key, pickle.loads(f.read_bytes())
    from fxbt import runner
    from fxbt.config import load_yaml
    cfg = load_yaml(f"config/{cfgname}.yaml"); cfg.update(spread_mult=costm, slippage_mult=costm, commission_mult=costm)
    s, res = runner.run(inst, start_for(inst), END, cfg, {"cost_filter_base_costs": True} if costm != 1 else {}, label="round2-r1ref")
    t = res.trades
    cols = ["entry_time", "exit_time", "side", "r", "tag", "exit_reason", "partial_taken"]
    out = {"summary": {k: s.get(k) for k in ["trades", "trades_per_day", "win_rate", "profit_factor", "expectancy_r", "max_drawdown", "sharpe"]},
           "trades": t[cols].copy() if len(t) else pd.DataFrame(columns=cols)}
    f.write_bytes(pickle.dumps(out))
    return key, out


def default_for(inst, track):
    d = dims_for(inst, track)
    return {k: DEFAULT[k] for k in d}


def windows_for(inst):
    y0 = int(start_for(inst)[:4])
    return [(y - 4, y) for y in range(y0 + 4, 2022)]


def wf_select(runs, cands, wins, fallback):
    """runs: ckey -> trades df. Returns per-window choices and stitched OOS trades."""
    rows, oos = [], []
    for (tr0, te) in wins:
        best, bexp, bn = None, -np.inf, 0
        for c in cands:
            t = year_slice(runs[ckey(c)], tr0, te)
            if len(t) >= MIN_TRAIN and t.r.mean() > bexp:
                best, bexp, bn = c, float(t.r.mean()), len(t)
        fb = best is None
        if fb:
            best = fallback
        tt = year_slice(runs[ckey(best)], te, te + 1)
        oos.append(tt)
        rows.append({"train": f"{tr0}-{te - 1}", "test": te, "chosen": ckey(best), "fallback": fb, "train_trades": bn,
                     "train_exp": None if fb else round(bexp, 3), "test_trades": len(tt), "test_exp": round(float(tt.r.mean()), 3) if len(tt) else None,
                     "test_wr": round(float((tt.r > 0).mean()), 3) if len(tt) else None})
    oos = pd.concat([o for o in oos if len(o)]) if any(len(o) for o in oos) else pd.DataFrame(columns=["r", "entry_time"])
    return rows, oos


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--only", nargs="*"); ap.add_argument("--procs", type=int, default=7)
    a = ap.parse_args()
    todo = set(a.only or ["r1ref", "grid", "wf", "final"])
    OUT.mkdir(parents=True, exist_ok=True); CACHE.mkdir(parents=True, exist_ok=True)
    resf = OUT / "round2_results.json"
    results = json.loads(resf.read_text()) if resf.exists() else {}
    results["meta"] = {"spread_dir": os.path.relpath(os.environ["FXBT_SPREAD_DIR"], ROOT), "min_train": MIN_TRAIN, "end": END,
                       "default_combo": DEFAULT, "exits_selectable": EXITS}
    pool = Pool(a.procs)

    def save():
        resf.write_text(json.dumps(results, indent=1, default=str))

    if "r1ref" in todo:
        jobs = [(i, c, m) for i in INSTS for c in ("session_sweep", "session_sweep_relaxed") for m in (1.0, 1.5)]
        r = dict(pool.map(run_ref, jobs))
        for (i, c, m) in jobs:
            out = r[f"R1|{i}|{c}|x{m}"]
            tr = "spec" if c == "session_sweep" else "loose"
            ws = windows_for(i)
            results.setdefault("r1ref", {}).setdefault(i, {})[f"{tr}_x{m}"] = {
                "full": rstats(out["trades"], start_for(i), END),
                "oos_years": rstats(year_slice(out["trades"], ws[0][1], 2022), f"{ws[0][1]}-01-01", END)}
        save()

    if "grid" in todo:
        jobs = [(i, tr, c, 1.0) for tr in TRACKS for i in INSTS for c in combos(i, tr)]
        jobs.sort(key=lambda j: (j[2]["exit"], j[0]))   # interleave instruments across workers
        print(f"grid: {len(jobs)} runs", flush=True)
        done = 0
        for _ in pool.imap_unordered(run_one, jobs, chunksize=2):
            done += 1
            if done % 50 == 0:
                print(f"  {done}/{len(jobs)}", flush=True)

    if "wf" in todo:
        n_tried_total = 0
        for i in INSTS:
            for tr in TRACKS:
                cs = combos(i, tr)
                n_tried_total += len(cs)
                runs = {ckey(c): run_one((i, tr, c, 1.0))[1]["trades"] for c in cs}
                sel = [c for c in cs if c["exit"] != "spec"]
                wins = windows_for(i)
                dflt = default_for(i, tr)
                rows, oos = wf_select(runs, sel, wins, dflt)
                oos_start = f"{wins[0][1]}-01-01"
                # in-sample best on the whole window (what naive tuning would report) + deflated Sharpe
                full = {ckey(c): rstats(runs[ckey(c)], start_for(i), END) for c in sel}
                elig = {k: v for k, v in full.items() if v["trades"] >= 2 * MIN_TRAIN}
                isb = max(elig, key=lambda k: elig[k]["exp"]) if elig else None
                dsr, sr0 = deflated_sr(runs[isb]["r"], [v["sr_trade"] for v in elig.values()]) if isb else (None, None)
                # carry-forward setting = best on the last 4 tuning years (what would go into the hold-out)
                cf_rows, _ = wf_select(runs, sel, [(2018, 2022)], dflt)
                carry = cf_rows[0]["chosen"]
                # switch-level walk-forward: vary one switch, others at default
                sw = {}
                d = dims_for(i, tr)
                for dim, opts in d.items():
                    opts = EXITS if dim == "exit" else opts
                    cands = [{**dflt, dim: o} for o in opts]
                    r_, o_ = wf_select(runs, cands, wins, dflt)
                    picks = pd.Series([json.loads(json.dumps(x["chosen"])) for x in r_]).map(lambda k: dict(kv.split("=") for kv in k.split("|"))[dim]).value_counts().to_dict()
                    sw[dim] = {"oos": rstats(o_, oos_start, END), "picks": picks,
                               "in_sample": {o: rstats(runs[ckey({**dflt, dim: o})], start_for(i), END) for o in (["spec"] + EXITS if dim == "exit" else opts)}}
                base_oos = rstats(year_slice(runs[ckey(dflt)], wins[0][1], 2022), oos_start, END)
                results.setdefault("wf", {}).setdefault(i, {})[tr] = {
                    "n_variants": len(sel), "windows": rows, "oos_x1": rstats(oos, oos_start, END), "oos_trades_r": oos["r"].round(4).tolist(),
                    "oos_entry_times": pd.to_datetime(oos["entry_time"], utc=True).astype(str).tolist() if len(oos) else [],
                    "in_sample_best": {"combo": isb, **(full[isb] if isb else {})}, "dsr": dsr, "dsr_sr0": sr0,
                    "carry_forward": carry, "carry_in_sample": full.get(carry), "switch_wf": sw, "default": ckey(dflt),
                    "default_oos": base_oos, "fallback_windows": int(sum(r_["fallback"] for r_ in rows))}
                print(i, tr, "OOS", results["wf"][i][tr]["oos_x1"], flush=True)
        results["meta"]["variants_run_round2"] = n_tried_total
        save()
        # x1.5 stress for every combo the walk-forward used (plus carry-forward)
        jobs = []
        for i in INSTS:
            for tr in TRACKS:
                w = results["wf"][i][tr]
                keys = {r_["chosen"] for r_ in w["windows"]} | {w["carry_forward"]}
                for k in keys:
                    jobs.append((i, tr, dict(kv.split("=") for kv in k.split("|")), 1.5))
        pool.map(run_one, jobs)
        for i in INSTS:
            for tr in TRACKS:
                w = results["wf"][i][tr]
                parts = []
                for r_ in w["windows"]:
                    c = dict(kv.split("=") for kv in r_["chosen"].split("|"))
                    parts.append(year_slice(run_one((i, tr, c, 1.5))[1]["trades"], r_["test"], r_["test"] + 1))
                o = pd.concat([x for x in parts if len(x)]) if any(len(x) for x in parts) else pd.DataFrame(columns=["r"])
                w["oos_x1.5"] = rstats(o, f"{w['windows'][0]['test']}-01-01", END)
                c = dict(kv.split("=") for kv in w["carry_forward"].split("|"))
                w["carry_in_sample_x1.5"] = rstats(run_one((i, tr, c, 1.5))[1]["trades"], start_for(i), END)
        save()

    pool.close()

    if "final" in todo:
        final_reports(results)
        save()


def final_reports(results):
    """Full per-instrument reports (equity PNG, breakdowns, journal) for each track's carry-forward setting,
    plus the stitched-OOS cumulative-R charts."""
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from fxbt import runner, report, metrics as M
    for tr in TRACKS:
        fig, ax = plt.subplots(figsize=(11, 5))
        for i in INSTS:
            w = results["wf"][i][tr]
            if w["oos_trades_r"]:
                t = pd.Series(w["oos_trades_r"], index=pd.to_datetime(w["oos_entry_times"])).sort_index()
                ax.plot(t.index, t.cumsum().values, label=f"{i} (n={len(t)}, WR {100 * (t > 0).mean():.0f}%, {t.mean():+.2f}R)")
        ax.axhline(0, color="k", lw=0.5); ax.set_ylabel("cumulative R (x1 costs)")
        ax.set_title(f"Round 2 {tr} track: stitched walk-forward OUT-OF-SAMPLE trades (2016-2021; BTC 2018-2021)")
        ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(OUT / f"round2_oos_cumR_{tr}.png", dpi=110); plt.close(fig)
        for i in INSTS:
            w = results["wf"][i][tr]
            c = dict(kv.split("=") for kv in w["carry_forward"].split("|"))
            cfg, p = build(i, tr, c, 1.0)
            s, res = runner.run(i, start_for(i), END, cfg, p, label="round2-final")
            note = (f"**Round 2, {tr} track, carry-forward setting `{w['carry_forward']}`** (chosen on 2018-2021 by the walk-forward rule). "
                    f"Whole tuning window {start_for(i)} to 2021-12-31 - this is IN-SAMPLE for the chosen setting; the honest number is the "
                    f"walk-forward OOS in round2.md. Hold-out locked. Costs x1.")
            report.write(res, s, i, f"session_sweep round2 {tr}", f"{i}_{tr}", note, out_dir=OUT / "round2" / tr, regime_tf="D1")
            out = {"summary": {k: s.get(k) for k in ["trades", "trades_per_day", "win_rate", "profit_factor", "expectancy_r", "max_drawdown", "sharpe"]},
                   "skips": res.journal.reason.value_counts().to_dict() if len(res.journal) else {}}
            if len(res.trades):
                trd = M.enrich(res, regime_tf="D1")
                out["breakdowns"] = {b: M.breakdown(trd, b).round(3).to_dict("records") for b in ["year", "session", "trend_regime", "vol_regime", "side_name", "exit_reason"]}
            results.setdefault("final", {}).setdefault(i, {})[tr] = out
    # round-1 vs round-2 comparison chart (expectancy and win rate)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.5))
    xs = np.arange(len(INSTS)); wdt = 0.2
    for k, (lab, get) in enumerate([("R1 spec (same yrs)", lambda i: results["r1ref"][i]["spec_x1.0"]["oos_years"]),
                                    ("R2 spec WF-OOS", lambda i: results["wf"][i]["spec"]["oos_x1"]),
                                    ("R1 loose (same yrs)", lambda i: results["r1ref"][i]["loose_x1.0"]["oos_years"]),
                                    ("R2 loose WF-OOS", lambda i: results["wf"][i]["loose"]["oos_x1"])]):
        axs[0].bar(xs + (k - 1.5) * wdt, [get(i)["exp"] or 0 for i in INSTS], wdt, label=lab)
        axs[1].bar(xs + (k - 1.5) * wdt, [100 * (get(i)["wr"] or 0) for i in INSTS], wdt, label=lab)
    for ax, t in zip(axs, ["expectancy (R/trade, x1 costs)", "win rate (%)"]):
        ax.set_xticks(xs, INSTS, fontsize=8); ax.set_title(t); ax.axhline(0, color="k", lw=0.5)
    axs[0].legend(fontsize=7); fig.suptitle("Round 1 vs round 2 on the same out-of-sample years (2016-2021; BTC 2018-2021)")
    fig.tight_layout(); fig.savefig(OUT / "round2_vs_round1.png", dpi=110); plt.close(fig)


if __name__ == "__main__":
    main()
