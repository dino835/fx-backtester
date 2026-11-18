#!/usr/bin/env python
"""Save annotated M5 charts of example session-sweep trades and skipped setups.
  python scripts/plot_examples.py EURUSD --start 2016-01-01 --end 2018-01-01 --n 3 [--params '{}']"""
import sys, argparse, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from fxbt import runner
from fxbt.config import load_yaml, REPORTS
from fxbt.plotting import plot_setup

ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--start", default="2016-01-01"); ap.add_argument("--end", default="2018-01-01")
ap.add_argument("--n", type=int, default=3); ap.add_argument("--params", default="{}"); ap.add_argument("--config", default="config/session_sweep.yaml")
ap.add_argument("--out", default=str(REPORTS / "session_sweep" / "examples")); ap.add_argument("--skips", nargs="*", default=["location", "no_fvg", "breakout", "cost"])
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
s, res = runner.run(a.name, a.start, a.end, load_yaml(a.config), json.loads(a.params))
j, tr, bars = res.journal, res.trades, res.bars
made = []
if len(tr):
    picks = pd.concat([tr[tr.pnl > 0].head(a.n), tr[tr.pnl <= 0].head(a.n)])
    for _, t in picks.iterrows():
        rec = j[(j.date == t.m_date) & (j.session == t.m_session) & (j.outcome == "signal")].iloc[0].to_dict()
        f = out / f"{a.name}_{t.m_date}_{t.m_session}_trade_{'win' if t.pnl > 0 else 'loss'}.png"
        plot_setup(bars, rec, t.to_dict(), f, f"{a.name} {t.m_date} {t.m_session}: {'SHORT' if t.side < 0 else 'LONG'} trade, exit {t.exit_reason}, {t.r:+.2f}R (rr {t.m_rr}, runner={t.m_runner})")
        made.append(f)
for reason in a.skips:
    for _, rec in j[j.reason == reason].head(max(1, a.n // 2)).iterrows():
        f = out / f"{a.name}_{rec.date}_{rec.session}_skip_{reason}.png"
        plot_setup(bars, rec.to_dict(), None, f, f"{a.name} {rec.date} {rec.session}: SKIPPED - {reason} (bias {rec.bias:+d})")
        made.append(f)
print("\n".join(map(str, made)))
