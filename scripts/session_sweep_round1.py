#!/usr/bin/env python
"""Round 1 for boss's Session Sweep Strategy. TUNING WINDOW ONLY (2012-2021; BTC 2014-2021).

Outputs to reports/session_sweep/:
  baseline/ and relaxed/   per-instrument reports (+ equity PNG, trades CSV, skip journal CSV)
  round1_results.json      every number used in round1.md
  sensitivity_*.csv, walkforward_*.md, ablation.csv
  python scripts/session_sweep_round1.py [--only baseline relaxed ablation sens wf]
"""
import sys, json, copy, argparse, itertools
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "reports" / "session_sweep"
INSTS = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "SPX500", "BTCUSD"]
END = "2022-01-01"
KEYS = ["trades", "trades_per_day", "win_rate", "profit_factor", "expectancy_r", "max_drawdown", "max_dd_duration_days", "sharpe", "sortino", "total_return", "net_pnl", "total_costs"]


def start_for(inst):
    return "2014-01-01" if inst == "BTCUSD" else "2012-01-01"


def cfg_for(name, costm=1.0):
    from fxbt.config import load_yaml
    cfg = load_yaml(f"config/{name}.yaml")
    cfg.update(spread_mult=costm, slippage_mult=costm, commission_mult=costm)
    return cfg


def run_one(args):
    inst, cfgname, costm, params, write = args
    from fxbt import runner, report
    cfg = cfg_for(cfgname, costm)
    s, res = runner.run(inst, start_for(inst), END, cfg, params, label="round1")
    out = {k: s.get(k) for k in KEYS}
    out["skips"] = res.journal.reason.value_counts().to_dict() if len(res.journal) else {}
    out["orders"] = res.order_log.event.value_counts().to_dict() if len(res.order_log) else {}
    t = res.trades
    if len(t):
        out["by_session"] = t.groupby("tag").r.agg(["count", "mean", "sum"]).round(3).to_dict("index")
        out["exit_reasons"] = t.exit_reason.value_counts().to_dict()
        out["gross_r_before_commission"] = float(t.gross_pnl.sum() / t.risk_amount.sum())
        out["avg_commission_r"] = float((t.costs / t.risk_amount).mean())
    if write:
        sub = "baseline" if cfgname == "session_sweep" else "relaxed"
        note = ("**Boss's Session Sweep Strategy - round 1, spec baseline (judgment calls at documented defaults).**"
                if sub == "baseline" else "**RELAXED DIAGNOSTIC variant (R0)** - judgment filters loosened to get a usable sample; not the spec baseline.")
        note += f" Tuning window only ({start_for(inst)} to 2021-12-31); 2022+ hold-out locked. Costs x{costm}."
        report.write(res, s, inst, f"session_sweep {sub} x{costm} costs", f"{inst}_{sub}", note, out_dir=OUT / sub, regime_tf="D1")
        if len(t):
            from fxbt import metrics as M
            tr = M.enrich(res, regime_tf="D1")
            out["breakdowns"] = {b: M.breakdown(tr, b).round(3).to_dict("records") for b in ["year", "session", "trend_regime", "vol_regime", "side_name", "exit_reason"]}
    return (inst, cfgname, costm, json.dumps(params, sort_keys=True)), out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--only", nargs="*"); ap.add_argument("--procs", type=int, default=6)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    resf = OUT / "round1_results.json"
    results = json.loads(resf.read_text()) if resf.exists() else {}
    todo = set(a.only or ["baseline", "relaxed", "ablation", "sens", "wf"])
    pool = Pool(a.procs)

    def run_jobs(jobs):
        return dict(pool.map(run_one, jobs))

    if "baseline" in todo or "relaxed" in todo:
        jobs = []
        for cfgname, tag in [("session_sweep", "baseline"), ("session_sweep_relaxed", "relaxed")]:
            if tag in todo:
                # stress (1.5x) and zero-cost runs keep the cost FILTER at base costs -> same trade set, only P&L changes
                jobs += [(i, cfgname, 1.0, {}, True) for i in INSTS] + [(i, cfgname, m, {"cost_filter_base_costs": True}, False) for i in INSTS for m in (1.5, 0.0)]
        for (inst, cfgname, costm, _), out in run_jobs(jobs).items():
            tag = "baseline" if cfgname == "session_sweep" else "relaxed"
            results.setdefault(tag, {}).setdefault(inst, {})[f"cost_x{costm}"] = out
        resf.write_text(json.dumps(results, indent=1, default=str))

    if "ablation" in todo:
        # From the RELAXED base add each spec filter alone; from the spec BASELINE remove each alone.
        adds = {"+require_h4": {"require_h4": True}, "+weekly_veto": {"weekly_mode": "veto"}, "+bias_strict": {"bias_strict": True},
                "+sweep_max2_closes": {"max_closes_outside": 2}, "+fib_session": {"fib_range": "session"}, "+min_rr1": {"min_rr": 1.0}}
        drops = {"-require_h4": {"require_h4": False}, "-weekly_veto": {"weekly_mode": "ignore"}, "-sweep_limit": {"max_closes_outside": 99},
                 "-fib": {"fib_range": "none"}, "-min_rr": {"min_rr": 0.0}, "-cost_filter": {"max_cost_to_risk": 9.9}}
        jobs = [(i, "session_sweep_relaxed", 1.0, p, False) for i in INSTS for p in [{}] + list(adds.values())]
        jobs += [(i, "session_sweep", 1.0, p, False) for i in INSTS for p in list(drops.values())]
        r = run_jobs(jobs)
        rows = []
        names = {json.dumps(v, sort_keys=True): k for k, v in {**adds, **drops}.items()}
        for (inst, cfgname, costm, pj), out in r.items():
            base = "relaxed" if cfgname.endswith("relaxed") else "baseline"
            rows.append({"instrument": inst, "base": base, "change": names.get(pj, "(base)"), **{k: out.get(k) for k in ["trades", "win_rate", "profit_factor", "expectancy_r", "max_drawdown"]}})
        pd.DataFrame(rows).to_csv(OUT / "ablation.csv", index=False)

    if "sens" in todo:
        oat = {"atr_mult": [0.25, 0.5, 1.0], "fvg_min_atr": [0.0, 0.1, 0.25], "entry_at": ["edge", "mid"],
               "max_closes_outside": [1, 2, 4, 99], "mss_swing_len": [1, 2, 3], "sweep_window_min": [60, 90, 120],
               "fill_expiry_min": [30, 60, 120], "clock": ["fixed", "local"], "max_cost_to_risk": [0.1, 0.15, 0.3],
               "runner_atr": [1.0, 1.5, 99], "partial_frac": [0.3, 0.5, 1.0], "levels": ["session", "session_pd"]}
        jobs = []
        for inst in ["EURUSD", "XAUUSD"]:
            for base in ["session_sweep_relaxed", "session_sweep"]:
                for k, vals in oat.items():
                    jobs += [(inst, base, 1.0, {k: v}, False) for v in vals]
        r = run_jobs(jobs)
        rows = []
        for (inst, cfgname, costm, pj), out in r.items():
            (k, v), = json.loads(pj).items()
            rows.append({"instrument": inst, "base": "relaxed" if cfgname.endswith("relaxed") else "baseline", "param": k, "value": v,
                         **{m: out.get(m) for m in ["trades", "win_rate", "profit_factor", "expectancy_r", "max_drawdown"]}})
        pd.DataFrame(rows).to_csv(OUT / "sensitivity_oat.csv", index=False)
        # 2-D grid on the two parameters that move results most (relaxed base)
        grid = {"atr_mult": [0.25, 0.5, 1.0], "entry_at": ["edge", "mid"], "max_closes_outside": [2, 99]}
        jobs = [(inst, "session_sweep_relaxed", 1.0, dict(zip(grid, v)), False) for inst in ["EURUSD", "XAUUSD"] for v in itertools.product(*grid.values())]
        r = run_jobs(jobs)
        rows = [{"instrument": inst, **json.loads(pj), **{m: out.get(m) for m in ["trades", "profit_factor", "expectancy_r", "max_drawdown"]}} for (inst, _, _, pj), out in r.items()]
        pd.DataFrame(rows).to_csv(OUT / "sensitivity_grid.csv", index=False)

    pool.close()
    if "wf" in todo:
        from fxbt import runner, validation as V, metrics as M
        grid = {"max_closes_outside": [2, 99], "fib_range": ["session", "none"], "entry_at": ["edge", "mid"]}
        for inst in ["EURUSD", "XAUUSD"]:
            cfg = cfg_for("session_sweep_relaxed")
            fn = lambda p, s, e: runner.run(inst, s, e, cfg, p, label="wf")
            table, oos = V.walk_forward(fn, grid, "2012-01-01", END, objective="expectancy_r", min_trades=10, train_years=4, test_years=1, step_years=1)
            md = [f"# Walk-forward: {inst}, session_sweep (relaxed base)", "", f"Grid {grid}; objective expectancy_r (min 10 train trades); 4y train / 1y test, rolling; tuning window only.", "",
                  table.to_markdown(index=False, floatfmt=".3f"), ""]
            if len(oos):
                st = M.trade_stats(oos)
                md += ["Stitched out-of-sample trades:", "", pd.Series(st).to_frame("value").to_markdown(floatfmt=".3f")]
                results.setdefault("walkforward", {})[inst] = {"oos": st, "windows": table.astype(str).to_dict("records")}
            (OUT / f"walkforward_{inst}.md").write_text("\n".join(md))
        resf.write_text(json.dumps(results, indent=1, default=str))


if __name__ == "__main__":
    main()
