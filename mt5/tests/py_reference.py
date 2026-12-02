#!/usr/bin/env python
"""Reference run of the frozen Python E3-B (fxbt.signals.e3b) on CSV bars, for comparing with the MQL5 core.

  py_reference.py <repo_root> <m5.csv> <h1.csv> <now_utc_epoch> <INST e.g. EURUSD>

CSV: first column UTC timestamp (ISO), then open,high,low,close. Prints one line per signal:
  fill_utc_epoch,sess,side,entry,stop,tp,atr,flat_utc_epoch,rejection
D1 = UTC-day closes built from the H1 file (weekdays only), EMA50/200 computed by fxbt's pack_book.
"""
import sys
import numpy as np
import pandas as pd

root, m5p, h1p, now_s, inst = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
sys.path.insert(0, root)
sys.path.insert(0, root + "/scripts")
from fxbt.live.book import pack_book
from fxbt.signals.e3b import E3_CELLS, session_hunts, sig_e3
from fxbt.live.format import flatten_times

def rd(p):
    df = pd.read_csv(p, index_col=0)
    df.index = pd.DatetimeIndex(pd.to_datetime(df.index, utc=True))
    df.columns = [c.lower() for c in df.columns]
    return df[["open", "high", "low", "close"]].astype(float)

now = pd.Timestamp(now_s, unit="s", tz="UTC")
m5 = rd(m5p)
m5 = m5[m5.index.day_of_week < 5]
m5 = m5[m5.index + pd.Timedelta(minutes=5) <= now]
h1 = rd(h1p)
h1 = h1[h1.index.day_of_week < 5]
h1 = h1[h1.index + pd.Timedelta(hours=1) <= now]
d1 = h1.resample("1D", label="left", closed="left").agg(
    {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
D = pack_book(inst, m5, None, d1)
hunts = [h for h in session_hunts(D) if D["lon_date_i"][h[1]] != D["lon_date_i"][0]]
raw = sig_e3(D, E3_CELLS["E3-B"], hunts, inst)
SESS = {"AS": 0, "LN": 1, "NY": 2}
rows = []
for s in raw:
    j = int(s["i"])
    ts = D["index"][j]
    side = int(s["side"]); entry = float(s["fill_px"]); stop = float(s["stop"])
    risk = (entry - stop) * side
    flat_ny, _ = flatten_times(s["session"], ts)
    rows.append((int(ts.timestamp()), SESS[s["session"]], side, entry, stop, entry + side * risk,
                 float(s["atr"]), int(flat_ny.timestamp()), 1 if s["mode"] == "rejection" else 0))
rows.sort()
for r in rows:
    print("%d,%d,%d,%.10f,%.10f,%.10f,%.10f,%d,%d" % r)
