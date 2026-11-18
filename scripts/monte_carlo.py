#!/usr/bin/env python
"""Monte Carlo trade shuffle/bootstrap from a trades CSV written by run_backtest.py.
  python scripts/monte_carlo.py reports/EURUSD_ema_cross_2012_2022_trades.csv --risk 0.5 --sims 5000"""
import sys, argparse, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from fxbt import validation as V
ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--risk", type=float, default=0.5); ap.add_argument("--sims", type=int, default=5000)
a = ap.parse_args()
print(json.dumps(V.monte_carlo(pd.read_csv(a.csv), a.sims, a.risk), indent=1))
