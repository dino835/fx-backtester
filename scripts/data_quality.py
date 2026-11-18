#!/usr/bin/env python
"""python scripts/data_quality.py [NAMES...]  -> reports/data_quality.md"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fxbt.data.quality import report
report(sys.argv[1:] or None)
print(open(Path(__file__).resolve().parents[1] / "reports/data_quality.md").read()[:6000])
