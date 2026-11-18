#!/usr/bin/env python
"""Run a backtest and write a report.

  python scripts/run_backtest.py EURUSD                          # tuning window from config/validation.yaml
  python scripts/run_backtest.py EURUSD GBPUSD --start 2015-01-01 --end 2020-01-01
  python scripts/run_backtest.py EURUSD --params '{"fast":10,"slow":40}' --config config/backtest.yaml
  python scripts/run_backtest.py EURUSD --holdout --unlock-holdout   # FINAL eval only (needs env var)
"""
import sys, argparse, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fxbt import runner, report, validation as V
from fxbt.config import load_yaml

ap = argparse.ArgumentParser()
ap.add_argument("names", nargs="+")
ap.add_argument("--start"); ap.add_argument("--end")
ap.add_argument("--holdout", action="store_true", help="run on the hold-out window")
ap.add_argument("--unlock-holdout", action="store_true")
ap.add_argument("--config", default="config/backtest.yaml")
ap.add_argument("--params", default="{}")
ap.add_argument("--tag", default="")
ap.add_argument("--note", default="")
a = ap.parse_args()
vc = V.vcfg()
if a.holdout:
    start, end = vc["holdout"]["start"], vc["holdout"]["end"]
else:
    start, end = a.start or vc["tuning"]["start"], a.end or vc["tuning"]["end"]
cfg = load_yaml(a.config)
for n in a.names:
    s, res = runner.run(n, start, end, cfg, json.loads(a.params), a.unlock_holdout)
    stem = f"{n}_{cfg['strategy']['name']}{('_' + a.tag) if a.tag else ''}_{start[:4]}_{(end or 'now')[:4]}"
    ph = " [PLACEHOLDER strategy - not boss's]" if cfg["strategy"]["name"] == "ema_cross" else ""
    md, png = report.write(res, s, n, f"{cfg['strategy']['name']}{' +news filter' if cfg.get('news_filter',{}).get('enabled') else ''} {start}..{end or 'today'}{ph}", stem, a.note)
    print(n, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items()}))
    print("  ->", md, png)
