#!/usr/bin/env python
"""Show background download progress (Dukascopy spread model + 2023 gap patch) and data coverage."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fxbt.config import RAW, DATA, instruments
from fxbt.data.store import available_years
h1 = RAW / "dukascopy_h1"; m1 = RAW / "dukascopy"
for n, c in instruments().items():
    yrs = available_years(n)
    sp = len(list((h1 / c["symbol"]).glob("*.bi5"))) if (h1 / c["symbol"]).exists() else 0
    pd_ = len(list((m1 / c["symbol"]).rglob("*_BID.bi5"))) if (m1 / c["symbol"]).exists() else 0
    print(f"{n:7s} M1 years {yrs[0] if yrs else '-'}-{yrs[-1] if yrs else '-'}  spread-model files {sp:4d}"
          f"{'' if c['source'] != 'histdata' else ' /120'}  2023-patch days {pd_}  model={'yes' if (DATA/'spread'/f'{n}.parquet').exists() else 'no'}")
