#!/usr/bin/env python
"""Fill holes in HistData M1 with Dukascopy M1 (bid) for days that have abnormal gaps.

HistData's 2023 files (Feb-Jul) miss roughly every other hour for all instruments. This finds
weekdays with >= MIN_GAPS holes of > 30 min, downloads those days from Dukascopy (resumable raw
cache) and inserts only the missing minutes. Re-run any time; it is idempotent.
  python scripts/patch_gaps.py [NAMES...] [--years 2023] [--min-gaps 3]
"""
import sys, argparse, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from fxbt.config import PARQUET, instruments
from fxbt.data import dukascopy as D
from fxbt.data.store import available_years

ap = argparse.ArgumentParser(); ap.add_argument("names", nargs="*"); ap.add_argument("--years", nargs="*", type=int)
ap.add_argument("--min-gaps", type=int, default=3)
a = ap.parse_args()
log = lambda m: print(time.strftime("%Y-%m-%d %H:%M:%S"), m, flush=True)
inst = instruments()
for n in a.names or [k for k, v in inst.items() if v["source"] == "histdata"]:
    cfg = inst[n]
    for y in a.years or available_years(n):
        p = PARQUET / n / f"{y}.parquet"
        df = pd.read_parquet(p)
        gap = df.index.to_series().diff().dt.total_seconds() / 60
        g = gap[(gap > 30) & (gap < 600) & (df.index.day_of_week < 5)]
        per_day = g.groupby(g.index.normalize()).size()
        days = [d.date() for d in per_day[per_day >= a.min_gaps].index]
        if not days:
            continue
        log(f"[{n}] {y}: {len(days)} days to patch from Dukascopy")
        added, failed = 0, 0
        for d in days:
            if D.fetch_day(cfg["symbol"], d, "BID") == "fail":
                failed += 1; continue
            dk = D.decode(D.raw_path(cfg["symbol"], d, "BID"), d, cfg["point"]).set_index("time")
            dk = dk[dk.volume > 0]
            new = dk[~dk.index.isin(df.index)]
            if len(new):
                new = new.reindex(columns=df.columns)
                df = pd.concat([df, new]); added += len(new)
        df = df[~df.index.duplicated()].sort_index()
        df.to_parquet(p, compression="zstd")
        log(f"[{n}] {y}: added {added} Dukascopy bars, {failed} days failed (re-run to retry)")
