#!/usr/bin/env python
"""Live E3-B signals (GitHub Actions). Signals only — no broker, no orders.

  python scripts/live_signals.py --dry-run
  python scripts/live_signals.py --test-message
  python scripts/live_signals.py
"""
from __future__ import annotations
import argparse, os, sys, traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from fxbt.live import MARKETS
from fxbt.live.state import (
    DEFAULT_PATH, load, save, already_posted, mark_posted, mark_error,
    should_send_error_notice, needs_keepalive_commit, prune,
)
from fxbt.live.format import format_signal, format_heartbeat, format_error
from fxbt.live.telegram import send_message, TelegramError
from fxbt.live.scan import signals_from_bars

# dry_run on execution remains the repo default; this script never places orders.


def _source(name: str):
    if name == "yahoo":
        from fxbt.live.yahoo import YahooSource
        return YahooSource()
    raise SystemExit(f"unknown data source {name!r} (built-in: yahoo)")


def _parse():
    ap = argparse.ArgumentParser(description="E3-B live signals (signals only)")
    ap.add_argument("--dry-run", action="store_true",
                    help="Fetch and scan, print what would be posted, do not call Telegram")
    ap.add_argument("--test-message", action="store_true",
                    help="Send a heartbeat/test post and exit")
    ap.add_argument("--source", default="yahoo", help="Bar source (default: yahoo)")
    ap.add_argument("--state", default=str(DEFAULT_PATH), help="De-dupe JSON path")
    ap.add_argument("--markets", nargs="*", default=MARKETS)
    ap.add_argument("--save-state", action="store_true",
                    help="Write the state file even in --dry-run (used by CI after a live run)")
    return ap.parse_args()


def main() -> int:
    a = _parse()
    src = _source(a.source)
    state_path = Path(a.state)
    state = prune(load(state_path))

    if a.test_message:
        text = format_heartbeat(source_note=src.delay_note)
        if a.dry_run:
            print(text)
            print("DRY-RUN: would send heartbeat, telegram skipped")
            return 0
        data = send_message(text)
        print("telegram_ok=", bool(data.get("ok")), sep="")
        return 0

    errors = []
    found = []
    for inst in a.markets:
        try:
            bars = src.fetch(inst)
            sigs = signals_from_bars(bars)
            print(f"[{inst}] {src.name}: m5={len(bars.m5)} m1={len(bars.m1)} d1={len(bars.d1)} "
                  f"fresh_signals={len(sigs)}", flush=True)
            found.extend(sigs)
        except Exception as e:
            msg = f"{inst}: {type(e).__name__}: {e}"
            errors.append(msg)
            print("ERROR", msg, flush=True)
            traceback.print_exc()

    new = []
    for sig in found:
        if already_posted(state, sig.sid):
            print("skip (already posted)", sig.sid, flush=True)
            continue
        new.append(sig)

    for sig in new:
        text = format_signal(sig)
        print("--- signal ---", flush=True)
        print(text, flush=True)
        if a.dry_run:
            print("DRY-RUN: not sent", flush=True)
            continue
        try:
            data = send_message(text)
            print("telegram_ok=", bool(data.get("ok")), " id=", sig.sid, sep="", flush=True)
            state = mark_posted(state, sig.sid)
        except TelegramError as e:
            errors.append(f"telegram {sig.inst}: {e}")
            print("ERROR telegram send failed (token redacted)", flush=True)

    if errors and should_send_error_notice(state):
        notice = format_error("; ".join(errors))
        if a.dry_run:
            print("--- error notice (dry, not sent) ---", flush=True)
            print(notice, flush=True)
        else:
            try:
                send_message(notice)
                state = mark_error(state, "; ".join(errors))
                print("telegram_ok=true error_notice", flush=True)
            except TelegramError:
                print("ERROR could not send error notice", flush=True)

    dirty = bool(new) or needs_keepalive_commit(state) or (errors and "last_error_at" in state)
    if (not a.dry_run or a.save_state) and dirty:
        save(state, state_path)
        print("wrote state", state_path, flush=True)
    elif a.dry_run:
        print("DRY-RUN: state file not written", flush=True)

    if not new and not errors:
        print("no new E3-B setups in the fresh window", flush=True)
    return 1 if errors and not new else 0


if __name__ == "__main__":
    raise SystemExit(main())
