#!/usr/bin/env python
"""Background Dukascopy tick downloader (free datafeed) into data/raw/dukascopy_ticks (outside git).
Input: JSON list of [inst, hour_ns] in priority order. Polite single stream, retries 503s in later passes.
  python scripts/tick_fetch.py reports/ignition_prereg/runs/tick_hours.json"""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tick_resolver as TR

hours = [tuple(x) for x in json.load(open(sys.argv[1]))]
todo = [h for h in hours if not TR.tick_path(*h).exists()]
print(f"{len(hours)} hours, {len(todo)} to fetch", flush=True)
t0, done, npass = time.time(), 0, 0
while todo and npass < 50:
    npass += 1; fail = []
    for k, (inst, h) in enumerate(todo):
        r = TR.fetch_hour(inst, h)
        if r.startswith("fail"): fail.append((inst, h)); time.sleep(1.0)
        else: done += 1
        if (k + 1) % 50 == 0:
            print(f"pass {npass} {k+1}/{len(todo)} ok_total {done} fails_this_pass {len(fail)} elapsed {(time.time()-t0)/60:.1f} min last {r}", flush=True)
    print(f"pass {npass} done: ok_total {done}, still failing {len(fail)}", flush=True)
    todo = fail
    if todo: time.sleep(120)
print("TICKS_DONE", done, "missing", len(todo), flush=True)
