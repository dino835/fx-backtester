#!/usr/bin/env python
"""Scrape/refresh the economic calendar (resumable) and write data/calendar/economic_calendar.csv
plus reports/calendar_coverage.md.   python scripts/build_calendar.py [--start 2012-01-01]"""
import sys, argparse, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fxbt import news
from fxbt.config import REPORTS

ap = argparse.ArgumentParser(); ap.add_argument("--start", default="2012-01-01"); ap.add_argument("--end", default=None)
ap.add_argument("--parse-only", action="store_true")
a = ap.parse_args()
log = lambda m: print(time.strftime("%H:%M:%S"), m, flush=True)
if a.parse_only:
    df = news.parse_cache(); df = df[df.impact.isin(["high", "medium"]) | (df.category != "")]
    out = df.copy(); out["time_utc"] = out["time_utc"].dt.strftime("%Y-%m-%dT%H:%M:%SZ"); news.CAL_CSV.parent.mkdir(parents=True, exist_ok=True); out.to_csv(news.CAL_CSV, index=False)
else:
    df = news.build_calendar(a.start, a.end, log)
key = df[df.category != ""]
tab = key.assign(year=key.time_utc.dt.year).pivot_table(index="year", columns="category", values="event", aggfunc="count", fill_value=0)
hi = df[df.impact == "high"].assign(year=lambda d: d.time_utc.dt.year).groupby("year").size().rename("all_high_impact")
tab = tab.join(hi, how="outer").fillna(0).astype(int)
md = ["# Economic calendar coverage", "", f"Source: ForexFactory weekly calendar (public pages), cached and parsed to UTC. File: `data/calendar/economic_calendar.csv` ({len(df)} medium/high-impact events, {df.time_utc.min():%Y-%m-%d} to {df.time_utc.max():%Y-%m-%d}).", "",
      "Counts per year (key categories count every matching line, e.g. FOMC = rate + statement + press conference; CPI includes headline and core lines):", "", tab.to_markdown(), ""]
(REPORTS / "calendar_coverage.md").write_text("\n".join(md))
print(tab)
