#!/usr/bin/env python
"""Write resampled bars to data/bars/<NAME>/<TF>.parquet (M5 M15 H1 H4 D1) for faster loading.
  python scripts/resample.py EURUSD [--tf M5 M15 H1 H4 D1]"""
import sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fxbt.config import DATA, instruments
from fxbt.data.store import load_m1, resample

ap = argparse.ArgumentParser(); ap.add_argument("names", nargs="*"); ap.add_argument("--tf", nargs="*", default=["M5", "M15", "H1", "H4", "D1"])
a = ap.parse_args()
for n in a.names or list(instruments()):
    try:
        m1 = load_m1(n)
    except FileNotFoundError as e:
        print(e); continue
    for tf in a.tf:
        out = DATA / "bars" / n / f"{tf}.parquet"; out.parent.mkdir(parents=True, exist_ok=True)
        resample(m1, tf).to_parquet(out, compression="zstd"); print("wrote", out)
