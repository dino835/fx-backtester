#!/usr/bin/env python
"""Download M1 data (+ spread model) for all or selected instruments. Re-runnable: resumes.

  python scripts/download.py                  # everything
  python scripts/download.py EURUSD GBPUSD    # subset
  python scripts/download.py --skip-spread    # M1 bars only
  python scripts/download.py --spread-only
"""
import sys, argparse, datetime as dt, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fxbt.config import instruments
from fxbt.data import dukascopy, bitstamp, histdata


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--end", default=None, help="last day (default yesterday UTC)")
    ap.add_argument("--start", default=None, help="override start date")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--skip-spread", action="store_true")
    ap.add_argument("--spread-only", action="store_true")
    ap.add_argument("--fail-fast", action="store_true",
                    help="exit on the first instrument error instead of continuing (used by CI)")
    a = ap.parse_args()
    inst = instruments()
    names = a.names or list(inst)
    end = dt.date.fromisoformat(a.end) if a.end else (dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1))
    today = end + dt.timedelta(days=1)
    log = lambda m: print(time.strftime("%Y-%m-%d %H:%M:%S"), m, flush=True)
    failed = False
    for n in names:
        cfg = inst[n]
        start = max(dt.date.fromisoformat(cfg["start"]), dt.date.fromisoformat(a.start)) if a.start else dt.date.fromisoformat(cfg["start"])
        try:
            if not a.spread_only:
                if cfg["source"] == "histdata":
                    for y in range(start.year, end.year + 1):
                        histdata.build_year(cfg["histdata_symbol"], n, y, today, log)
                elif cfg["source"] == "dukascopy":  # optional true bid/ask M1 (slow when throttled)
                    for y in range(start.year, end.year + 1):
                        ys, ye = max(start, dt.date(y, 1, 1)), min(end, dt.date(y, 12, 31))
                        log(f"[{n}] {y} {dukascopy.download(cfg['symbol'], ys, ye, a.workers, log)}")
                        dukascopy.build_year(cfg["symbol"], n, y, cfg["point"], end)
                elif cfg["source"] == "bitstamp":
                    bitstamp.download(cfg["symbol"], n, start, today, log)
            if not a.skip_spread and cfg.get("spread_source") == "dukascopy_h1":
                dukascopy.build_spread_model(cfg["symbol"], n, start, end, cfg["point"], log)
        except Exception as e:  # keep going with the other instruments unless --fail-fast
            log(f"[{n}] ERROR {type(e).__name__}: {e}")
            failed = True
            if a.fail_fast:
                log(f"[{n}] FAIL-FAST: not retrying this instrument and not continuing to the next one")
                raise SystemExit(1)
        log(f"[{n}] DONE")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
