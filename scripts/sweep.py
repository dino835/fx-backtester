#!/usr/bin/env python
"""Parameter-sensitivity sweep on the tuning window (or --start/--end inside it).

  python scripts/sweep.py EURUSD --grid '{"atr_sl":[1,1.5,2,3],"tp_r":[1,1.5,2,3]}'
Writes reports/<NAME>_sweep.md (+ .csv). Look for broad plateaus, not single peaks.
"""
import sys, argparse, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fxbt import runner, validation as V
from fxbt.config import load_yaml, REPORTS

ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--grid", required=True)
ap.add_argument("--start"); ap.add_argument("--end"); ap.add_argument("--config", default="config/backtest.yaml")
a = ap.parse_args()
vc = V.vcfg(); cfg = load_yaml(a.config)
s, e = a.start or vc["tuning"]["start"], a.end or vc["tuning"]["end"]
df = V.sensitivity(lambda p, s_, e_: runner.run(a.name, s_, e_, cfg, p, label="sweep"), cfg["strategy"].get("params", {}), json.loads(a.grid), s, e)
df.to_csv(REPORTS / f"{a.name}_sweep.csv", index=False)
md = f"# Sensitivity sweep: {a.name} ({cfg['strategy']['name']}) {s}..{e}\n\nGrid `{a.grid}`\n\n" + df.to_markdown(index=False, floatfmt=".3f")
(REPORTS / f"{a.name}_sweep.md").write_text(md); print(md)
