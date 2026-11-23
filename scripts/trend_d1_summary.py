#!/usr/bin/env python
"""Per-instrument digest of the two pre-registered trend_d1 candidates (reports/trend_d1/prereg.md).

Run after `scripts/run_backtest.py <INSTRUMENT> --config config/trend_d1_<...>.yaml --tag t1|t2`.
Reads the trades csv those runs wrote, writes reports/trend_d1/ci_<INSTRUMENT>_<tag>.json (small, uploaded as an artifact
and pooled by scripts/trend_d1_pool.py) and, when $GITHUB_STEP_SUMMARY is set, a short table for the job page.

  python scripts/trend_d1_summary.py EURUSD
"""
import sys, os, json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
OUT = REPORTS / "trend_d1"
CANDS = {"t1": "T1 donchian-50", "t2": "T2 tsmom-252"}


def digest(inst: str, tag: str) -> dict:
    files = sorted(REPORTS.glob(f"{inst}_trend_d1_{tag}_*_trades.csv"))
    d = {"instrument": inst, "cand": tag, "trades": 0, "sum_r": 0.0, "avg_r": 0.0, "win_rate": 0.0, "pf_r": 0.0,
         "cost_r_per_trade": 0.0, "avg_bars": 0.0, "by_year": {}, "r": []}
    if not files:                                   # report.write only writes the csv when there is at least one trade
        return d
    tr = pd.read_csv(files[-1])
    if tr.empty:
        return d
    r = tr["r"].to_numpy(float)
    yr = pd.to_datetime(tr["entry_time"], utc=True).dt.year
    wins, losses = r[r > 0].sum(), -r[r <= 0].sum()
    d.update({
        "trades": int(len(tr)), "sum_r": float(r.sum()), "avg_r": float(r.mean()), "win_rate": float((r > 0).mean()),
        "pf_r": float(wins / losses) if losses > 0 else float("inf"),
        "cost_r_per_trade": float((tr["costs"] / tr["risk_amount"]).mean()), "avg_bars": float(tr["bars_held"].mean()),
        "by_year": {str(y): {"n": int((yr == y).sum()), "sum_r": float(r[(yr == y).to_numpy()].sum())} for y in sorted(yr.unique())},
        "r": [round(float(x), 4) for x in r],
    })
    return d


def main(argv):
    if len(argv) != 2:
        raise SystemExit("usage: trend_d1_summary.py INSTRUMENT")
    inst = argv[1]
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for tag, label in CANDS.items():
        d = digest(inst, tag)
        (OUT / f"ci_{inst}_{tag}.json").write_text(json.dumps(d))
        rows.append(f"| {inst} | {label} | {d['trades']} | {d['avg_r']:+.3f} | {d['sum_r']:+.1f} | {d['win_rate']:.0%} | "
                    f"{d['pf_r']:.2f} | {d['cost_r_per_trade']:.3f} | {d['avg_bars']:.0f} |")
    table = ["| market | candidate | trades | avg R | sum R | win | PF (R) | cost R/trade | avg bars |",
             "|---|---|---|---|---|---|---|---|---|", *rows]
    print("\n".join(table))
    gs = os.environ.get("GITHUB_STEP_SUMMARY")
    if gs:
        with open(gs, "a") as f:
            f.write(f"### {inst}: trend_d1 candidates (costs x1, 3%/yr financing)\n\n" + "\n".join(table) + "\n")


if __name__ == "__main__":
    main(sys.argv)
