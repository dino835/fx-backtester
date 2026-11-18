#!/usr/bin/env python
"""Rolling walk-forward inside the TUNING window (hold-out never touched).

  python scripts/walk_forward.py EURUSD --grid '{"fast":[10,20],"slow":[50,100]}' [--objective profit_factor]
Writes reports/<NAME>_walkforward.md
"""
import sys, argparse, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from fxbt import runner, validation as V, metrics as M
from fxbt.config import load_yaml, REPORTS

ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--grid", default='{"fast":[10,20],"slow":[50,100]}')
ap.add_argument("--objective", default="profit_factor"); ap.add_argument("--config", default="config/backtest.yaml")
ap.add_argument("--min-trades", type=int, default=30)
a = ap.parse_args()
vc = V.vcfg(); cfg = load_yaml(a.config)
run_fn = lambda p, s, e: runner.run(a.name, s, e, cfg, p, label="walk-forward")
table, oos = V.walk_forward(run_fn, json.loads(a.grid), vc["tuning"]["start"], vc["tuning"]["end"], a.objective,
                            a.min_trades, **vc["walk_forward"])
md = [f"# Walk-forward: {a.name} ({cfg['strategy']['name']})", "", f"Grid: `{a.grid}`, objective: {a.objective}, windows: {vc['walk_forward']}", "",
      table.to_markdown(index=False, floatfmt=".3f"), ""]
if len(oos):
    md += ["## Stitched out-of-sample trades", "", pd.Series(M.trade_stats(oos)).to_frame("value").to_markdown(floatfmt=".3f")]
out = REPORTS / f"{a.name}_walkforward.md"; out.write_text("\n".join(md)); print("\n".join(md)); print("->", out)
