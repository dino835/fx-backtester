#!/usr/bin/env python
"""Write server-time CSVs (epoch seconds) for the MQL core harness from UTC CSVs.
  make_inputs.py <in_utc.csv> <out.csv> <mode: utc|eu|us>
mode eu: server = UTC+2 (winter) / UTC+3 while Europe/London is on DST (HeadWay style)
mode us: server = UTC+2 (winter) / UTC+3 while America/New_York is on DST (NY-close style)
mode utc: server = UTC (Exness)
Offsets come from zoneinfo, independent of the MQL code under test.
"""
import sys
import pandas as pd
src, dst, mode = sys.argv[1:4]
df = pd.read_csv(src, index_col=0)
idx = pd.DatetimeIndex(pd.to_datetime(df.index, utc=True))
if mode == "utc":
    off = pd.Series(0, index=idx)
else:
    zone = "Europe/London" if mode == "eu" else "America/New_York"
    loc = idx.tz_convert(zone)
    dst_on = pd.Series([bool(t.dst()) and t.dst().total_seconds() > 0 for t in loc], index=idx)
    off = 7200 + dst_on.astype(int) * 3600
sec = pd.Series(idx.as_unit("s").asi8, index=idx)
out = pd.DataFrame({"t": sec.values + off.values, "o": df.iloc[:, 0].values, "h": df.iloc[:, 1].values,
                    "l": df.iloc[:, 2].values, "c": df.iloc[:, 3].values})
out.to_csv(dst, index=False, header=False, float_format="%.10f")
