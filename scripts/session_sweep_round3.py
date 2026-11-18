#!/usr/bin/env python
"""Round 3: sweep core + researched confluences + extra setups. TUNING WINDOW ONLY (2012-2021; BTC 2014-2021).

Base per instrument = round-2 loose core + round-2 carry candidates (see BASE). Every candidate "move" changes ONE switch.
Selection = forward stepwise inside each walk-forward train window (4y train / 1y test, rolling): at each step try every
remaining single move, keep the best by score = mean R - 1 SE (>= MIN_TRAIN train trades), stop when nothing beats the
current score or after MAX_STEPS. The chosen config is applied to the next (unseen) year. Costs x1; chosen configs re-run
at x1.5 with the cost filter pinned (same trades, higher costs). The 2018-2021 selection is the carry-forward config.

  python scripts/session_sweep_round3.py [--only steps final m1] [--procs 7]
"""
import os, sys, json, copy, argparse, hashlib, pickle, math
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("FXBT_SPREAD_DIR", str(ROOT / "data" / "spread_r2"))
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import numpy as np
import pandas as pd
from session_sweep_round2 import rstats, year_slice, deflated_sr, bdays, start_for, INSTS, END

OUT = ROOT / "reports" / "session_sweep"
CACHE = ROOT / "data" / "r3cache"
MIN_TRAIN, MAX_STEPS = 30, 4
NEWS30 = {"enabled": True, "categories": ["NFP", "CPI", "FOMC", "ECB", "BOE", "BOJ"], "impacts": [], "before_min": 30, "after_min": 30}
ROUND_GRID = {"EURUSD": 0.005, "GBPUSD": 0.005, "USDJPY": 0.5, "XAUUSD": 10.0, "SPX500": 25.0, "BTCUSD": 500.0}
COMMON = {"setups": 1, "bias": "hard", "lv_pd": False, "lv_nbar": False, "lv_round": False, "lv_orb": False, "trigger": "mss_fvg",
          "sess": "both", "news": "block30", "h4": False, "closes": 99, "f_kz": "none", "f_ote": "none", "f_rsi": "none",
          "f_twap": "none", "f_adr": "none", "f_smt": False}
BASE = {  # round-2 carry candidates (proposal 4)
    "EURUSD": {**COMMON, "exit": "r1.5", "stop": "r2"},
    "GBPUSD": {**COMMON, "exit": "r1.5", "stop": "r1", "sess": "ny"},
    "USDJPY": {**COMMON, "exit": "r1.5", "stop": "r2"},
    "XAUUSD": {**COMMON, "exit": "r2", "stop": "r1"},
    "SPX500": {**COMMON, "exit": "spec", "stop": "r1"},
    "BTCUSD": {**COMMON, "exit": "spec", "stop": "r1"},
}
OPTIONS = {"setups": [1, 3], "bias": ["hard", "soft", "none"], "lv_pd": [False, True], "lv_nbar": [False, True],
           "lv_round": [False, True], "lv_orb": [False, True], "trigger": ["mss_fvg", "reclaim", "3bar", "pin", "orb"],
           "sess": ["both", "ny"], "exit": ["r1.5", "r2", "spec", "mid"], "stop": ["r1", "r2"], "news": ["block30", "off"],
           "h4": [False, True], "closes": [99, 2, 1], "f_kz": ["none", "main", "sb"], "f_ote": ["none", "half", "band"],
           "f_rsi": ["none", "rsi2", "rsi4"], "f_twap": ["none", "1.5", "2"], "f_adr": ["none", "late", "exh"], "f_smt": [False, True]}
GROUP = {k: ("setup generation" if k in ("setups", "bias", "lv_pd", "lv_nbar", "lv_round", "lv_orb", "trigger", "sess") else
             "exit/stop" if k in ("exit", "stop") else "confluence filter") for k in OPTIONS}


def options_for(inst):
    o = dict(OPTIONS)
    if inst not in ("EURUSD", "GBPUSD"):
        o.pop("f_smt")
    return o


def skey(st):
    return "|".join(f"{k}={st[k]}" for k in sorted(st))


def diff(st, base):
    return {k: v for k, v in st.items() if base.get(k) != v}


def build(inst, st, costm=1.0, tf="M5"):
    from fxbt.config import load_yaml
    cfg = load_yaml("config/session_sweep_relaxed.yaml")
    cfg.update(spread_mult=costm, slippage_mult=costm, commission_mult=costm, max_trades_per_day=6)
    cfg["news_filter"] = NEWS30 if st["news"] == "block30" else {"enabled": False}
    if tf != "M5":
        cfg["strategy"]["timeframe"] = tf
    p = {"exit_mode": st["exit"], "trade_sessions": ["ny"] if st["sess"] == "ny" else ["london", "ny"],
         "atr_mult": 1.0 if st["stop"] == "r2" else 0.5, "fvg_min_atr": 0.25 if st["stop"] == "r2" else 0.1,
         "bias_mode": st["bias"], "require_h4": bool(st["h4"]), "max_closes_outside": int(st["closes"])}
    if st["setups"] > 1:
        p.update(max_setups=st["setups"], sweep_window_min=240, entry_deadline_min=300)
    lv = ["session"] + [k for k, f in (("pd", "lv_pd"), ("nbar", "lv_nbar"), ("round", "lv_round"), ("orb", "lv_orb")) if st[f] or (f == "lv_orb" and st["trigger"] == "orb")]
    p["levels"] = lv
    if "round" in lv:
        p["round_grid"] = ROUND_GRID[inst]
    p["trigger"] = {"mss_fvg": "mss_fvg", "reclaim": "reclaim_close", "3bar": "three_bar_reversal", "pin": "pin_bar_at_level",
                    "orb": "failed_orb_reclaim"}[st["trigger"]]
    f = []
    if st["f_kz"] != "none":
        ws = ["london_kz", "ny_am_kz"] if st["f_kz"] == "main" else ["sb_london", "sb_ny_am", "sb_ny_pm"]
        if inst == "SPX500":
            ws = ws + ["spx_cash"]
        f.append({"catalog": "killzone_window", "window_set": ws})
    if st["f_ote"] != "none":
        f.append({"catalog": "ote_premium_discount", "ote_only": st["f_ote"] == "band"})
    if st["f_rsi"] == "rsi2":
        f.append({"catalog": "rsi_extreme"})
    elif st["f_rsi"] == "rsi4":
        f.append({"catalog": "rsi_extreme", "rsi_timeframe": "M5", "rsi_length": 4, "rsi_oversold": 25, "rsi_overbought": 75})
    if st["f_twap"] != "none":
        f.append({"catalog": "vwap_twap_extension", "k_sigma": float(st["f_twap"]), "session_reset": "22:00_UTC"})
    if st["f_adr"] == "late":
        f.append({"catalog": "adr_exhaustion", "mode": "skip_late", "p": 1.0})
    elif st["f_adr"] == "exh":
        f.append({"catalog": "adr_exhaustion", "mode": "require_exhaustion", "p": 0.8})
    if st.get("f_smt"):
        f.append({"catalog": "smt_divergence"})
    p["filters"] = f
    if tf == "M1":   # bar-count params expressed in minutes stay comparable
        p.update(min_ref_bars=60, atr_tf="M5", max_closes_outside=int(st["closes"]) * 5 if st["closes"] != 99 else 99)
    if costm != 1.0:
        p["cost_filter_base_costs"] = True
    return cfg, p


def run_one(args):
    inst, st, costm, tf = args
    key = f"{inst}|{skey(st)}|x{costm}|{tf}"
    f = CACHE / (hashlib.md5(key.encode()).hexdigest() + ".pkl")
    if f.exists():
        return key, pickle.loads(f.read_bytes())
    from fxbt import runner
    cfg, p = build(inst, st, costm, tf)
    s, res = runner.run(inst, start_for(inst), END, cfg, p, label="round3")
    t = res.trades
    cols = ["entry_time", "exit_time", "side", "r", "tag", "exit_reason", "partial_taken"]
    out = {"summary": {k: s.get(k) for k in ["trades", "trades_per_day", "win_rate", "profit_factor", "expectancy_r", "max_drawdown", "sharpe"]},
           "trades": t[cols].copy() if len(t) else pd.DataFrame(columns=cols),
           "skips": res.journal.reason.value_counts().to_dict() if len(res.journal) else {}}
    f.write_bytes(pickle.dumps(out))
    return key, out


def score(t):
    if len(t) < MIN_TRAIN:
        return -np.inf
    r = t["r"].to_numpy(float)
    return float(r.mean() - r.std(ddof=1) / math.sqrt(len(r)))


def windows_for(inst):
    y0 = int(start_for(inst)[:4])
    return [(y - 4, y) for y in range(y0 + 4, 2022)]


def day_share(t, start, end):
    if not len(t):
        return 0.0
    d = pd.to_datetime(t["entry_time"], utc=True).dt.normalize().nunique()
    return d / bdays(start, end)


def ostats(t, start, end):
    s = rstats(t, start, end)
    s["day_share"] = day_share(t, start, end)
    s["wins_per_day"] = (float((t["r"] > 0).sum()) / bdays(start, end)) if len(t) else 0.0
    return s


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--only", nargs="*"); ap.add_argument("--procs", type=int, default=7)
    a = ap.parse_args()
    todo = set(a.only or ["steps", "final", "m1"])
    CACHE.mkdir(parents=True, exist_ok=True)
    resf = OUT / "round3_results.json"
    R = json.loads(resf.read_text()) if resf.exists() else {}
    R["meta"] = {"min_train": MIN_TRAIN, "max_steps": MAX_STEPS, "score": "mean R - 1 SE", "base": BASE, "options": OPTIONS,
                 "spread_dir": os.path.relpath(os.environ["FXBT_SPREAD_DIR"], ROOT)}
    save = lambda: resf.write_text(json.dumps(R, indent=1, default=str))
    pool = Pool(a.procs)
    get = lambda inst, st, cm=1.0, tf="M5": run_one((inst, st, cm, tf))[1]["trades"]

    if "steps" in todo:
        # paths[(inst, window)] = list of states; window (2018,2022) is the carry-forward selection
        paths = {}
        for inst in INSTS:
            for w in windows_for(inst) + [(2018, 2022)]:
                paths[(inst, w)] = {"state": dict(BASE[inst]), "used": set(), "log": [], "done": False}
        evaluated = {inst: set() for inst in INSTS}
        for step in range(1, MAX_STEPS + 1):
            jobs, need = [], {}
            for (inst, w), P in paths.items():
                if P["done"]:
                    continue
                cands = []
                for k, opts in options_for(inst).items():
                    if k in P["used"]:
                        continue
                    for v in opts:
                        if v == P["state"][k]:
                            continue
                        st = {**P["state"], k: v}
                        if k == "trigger" and v == "orb":
                            st["lv_orb"] = True
                        cands.append((k, v, st))
                need[(inst, w)] = cands
                for st in [P["state"]] + [c[2] for c in cands]:
                    jobs.append((inst, st, 1.0, "M5"))
            uniq = {f"{j[0]}|{skey(j[1])}": j for j in jobs}
            print(f"step {step}: {len(uniq)} configs", flush=True)
            for _ in pool.imap_unordered(run_one, list(uniq.values()), chunksize=1):
                pass
            for (inst, w), cands in need.items():
                P = paths[(inst, w)]
                tr0, te = w
                evaluated[inst].add(skey(P["state"]))
                cur = score(year_slice(get(inst, P["state"]), tr0, te))
                best = (cur, None)
                for k, v, st in cands:
                    evaluated[inst].add(skey(st))
                    sc = score(year_slice(get(inst, st), tr0, te))
                    if sc > best[0] + 1e-12:
                        best = (sc, (k, v, st))
                if best[1] is None:
                    P["done"] = True
                    P["log"].append({"step": step, "accepted": None, "score": cur})
                else:
                    k, v, st = best[1]
                    P["state"], P["used"] = st, P["used"] | {k}
                    P["log"].append({"step": step, "accepted": f"{k}={v}", "score": best[0], "prev": cur})
        R["paths"] = {f"{i}|{w[0]}-{w[1] - 1}": {"final": skey(P["state"]), "changes": diff(P["state"], BASE[i]), "log": P["log"]}
                      for (i, w), P in paths.items()}
        R["variants"] = {i: len(v) for i, v in evaluated.items()}
        R["evaluated_keys"] = {i: sorted(v) for i, v in evaluated.items()}
        save()

    if "final" in todo:
        evaluated = R["evaluated_keys"]
        parse = lambda k: {kv.split("=")[0]: _cast(kv.split("=")[1]) for kv in k.split("|")}
        # x1.5 for every selected config
        sel = {}
        for inst in INSTS:
            for w in windows_for(inst) + [(2018, 2022)]:
                sel[(inst, w)] = parse(R["paths"][f"{inst}|{w[0]}-{w[1] - 1}"]["final"])
        pool.map(run_one, [(i, st, 1.5, "M5") for (i, w), st in sel.items()] + [(i, BASE[i], 1.5, "M5") for i in INSTS])
        R["final"] = {}
        for inst in INSTS:
            wins = windows_for(inst); s0 = f"{wins[0][1]}-01-01"
            parts1, parts15, rows = [], [], []
            for w in wins:
                st = sel[(inst, w)]
                t1 = year_slice(get(inst, st), w[1], w[1] + 1); t15 = year_slice(get(inst, st, 1.5), w[1], w[1] + 1)
                parts1.append(t1); parts15.append(t15)
                rows.append({"train": f"{w[0]}-{w[1] - 1}", "test": w[1], "changes": ", ".join(f"{k}={v}" for k, v in diff(st, BASE[inst]).items()) or "(base)",
                             "test_trades": len(t1), "test_wr": round(float((t1.r > 0).mean()), 3) if len(t1) else None,
                             "test_exp": round(float(t1.r.mean()), 3) if len(t1) else None})
            cat = lambda ps: pd.concat([p for p in ps if len(p)]) if any(len(p) for p in ps) else pd.DataFrame(columns=["r", "entry_time"])
            o1, o15 = cat(parts1), cat(parts15)
            base_t = get(inst, BASE[inst]); base15 = get(inst, BASE[inst], 1.5)
            carry = sel[(inst, (2018, 2022))]
            ct = get(inst, carry)
            # deflated Sharpe for the carry-forward config vs all variants evaluated for this instrument
            srs = []
            for k in evaluated[inst]:
                t = get(inst, parse(k))
                if len(t) >= MIN_TRAIN and t.r.std(ddof=1) > 0:
                    srs.append(float(t.r.mean() / t.r.std(ddof=1)))
            dsr, sr0 = deflated_sr(ct["r"], srs)
            # single-move walk-forward (base vs base+move, per window, same score rule) using step-1 configs
            single = []
            for k, opts in options_for(inst).items():
                for v in opts:
                    if v == BASE[inst][k]:
                        continue
                    st = {**BASE[inst], k: v}
                    if k == "trigger" and v == "orb":
                        st["lv_orb"] = True
                    tm = get(inst, st)
                    picks, parts = 0, []
                    for w in wins:
                        use = score(year_slice(tm, *w)) > score(year_slice(base_t, *w))
                        picks += use
                        parts.append(year_slice(tm if use else base_t, w[1], w[1] + 1))
                    single.append({"move": f"{k}={v}", "group": GROUP[k], "is": ostats(tm, start_for(inst), END),
                                   "wf_oos": ostats(cat(parts), s0, END), "picked": f"{picks}/{len(wins)}"})
            R["final"][inst] = {"oos_x1": ostats(o1, s0, END), "oos_x1.5": ostats(o15, s0, END), "windows": rows,
                                "oos_trades_r": o1["r"].round(4).tolist(), "oos_entry_times": pd.to_datetime(o1["entry_time"], utc=True).astype(str).tolist() if len(o1) else [],
                                "base_oos": ostats(year_slice(base_t, wins[0][1], 2022), s0, END),
                                "base_oos_x1.5": ostats(year_slice(base15, wins[0][1], 2022), s0, END),
                                "base_is": ostats(base_t, start_for(inst), END),
                                "carry": skey(carry), "carry_changes": diff(carry, BASE[inst]), "carry_is": ostats(ct, start_for(inst), END),
                                "carry_is_x1.5": ostats(get(inst, carry, 1.5), start_for(inst), END),
                                "dsr": dsr, "dsr_sr0": sr0, "variants": R["variants"][inst], "single_moves": single}
            print(inst, "OOS", {k: R["final"][inst]["oos_x1"][k] for k in ("trades", "tpd", "wr", "pf", "exp")}, flush=True)
        save()
        reports(R)
        save()

    pool.close()
    if "m1" in todo:   # M1 entries: base and carry-forward re-run on M1 bars (5x slower, so an ablation, not a stepwise move)
        parse = lambda k: {kv.split("=")[0]: _cast(kv.split("=")[1]) for kv in k.split("|")}
        jobs = []
        for inst in INSTS:
            jobs += [(inst, BASE[inst], 1.0, "M1"), (inst, parse(R["final"][inst]["carry"]), 1.0, "M1")]
        with Pool(4) as p4:
            p4.map(run_one, jobs, chunksize=1)
        R["m1"] = {}
        for inst in INSTS:
            wins = windows_for(inst); s0 = f"{wins[0][1]}-01-01"
            c = parse(R["final"][inst]["carry"])
            R["m1"][inst] = {lab: {"is": ostats(get(inst, st, 1.0, tf), start_for(inst), END),
                                   "oos_years": ostats(year_slice(get(inst, st, 1.0, tf), wins[0][1], 2022), s0, END)}
                             for lab, st, tf in [("base_M5", BASE[inst], "M5"), ("base_M1", BASE[inst], "M1"),
                                                 ("carry_M5", c, "M5"), ("carry_M1", c, "M1")]}
        save()


def _cast(v):
    if v in ("True", "False"):
        return v == "True"
    try:
        return int(v)
    except ValueError:
        return v


def reports(R):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from fxbt import runner, report, metrics as M
    fig, ax = plt.subplots(figsize=(11, 5))
    for i in INSTS:
        f = R["final"][i]
        if f["oos_trades_r"]:
            t = pd.Series(f["oos_trades_r"], index=pd.to_datetime(f["oos_entry_times"])).sort_index()
            ax.plot(t.index, t.cumsum().values, label=f"{i} (n={len(t)}, WR {100 * (t > 0).mean():.0f}%, {t.mean():+.3f}R)")
    ax.axhline(0, color="k", lw=0.5); ax.set_ylabel("cumulative R (x1 costs)")
    ax.set_title("Round 3: stitched walk-forward OUT-OF-SAMPLE trades (2016-2021; BTC 2018-2021)")
    ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(OUT / "round3_oos_cumR.png", dpi=110); plt.close(fig)
    # carry-forward full reports
    parse = lambda k: {kv.split("=")[0]: _cast(kv.split("=")[1]) for kv in k.split("|")}
    for i in INSTS:
        f = R["final"][i]
        cfg, p = build(i, parse(f["carry"]))
        s, res = runner.run(i, start_for(i), END, cfg, p, label="round3-final")
        ch = ", ".join(f"{k}={v}" for k, v in f["carry_changes"].items()) or "(base)"
        note = (f"**Round 3 carry-forward config for {i}** (base + {ch}; selected by forward stepwise on 2018-2021). "
                f"Whole tuning window - IN-SAMPLE for this config; the honest number is the walk-forward OOS in round3.md. Hold-out locked. Costs x1.")
        report.write(res, s, i, "session_sweep round3", f"{i}_round3", note, out_dir=OUT / "round3", regime_tf="D1")
        if len(res.trades):
            trd = M.enrich(res, regime_tf="D1")
            f["carry_breakdowns"] = {b: M.breakdown(trd, b).round(3).to_dict("records") for b in ["year", "session", "trend_regime", "vol_regime", "side_name", "exit_reason"]}
        f["carry_skips"] = res.journal.reason.value_counts().to_dict() if len(res.journal) else {}


if __name__ == "__main__":
    main()
