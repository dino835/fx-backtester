"""Run frozen E3-B on just-closed live bars and collect new setups."""
from __future__ import annotations
import pandas as pd

from fxbt.signals.e3b import e3b_cell, session_hunts, sig_e3
from fxbt.signals.trend_filters import active_trend
from fxbt.signals.e3_refine import active_entry
from .book import pack_book
from .format import Signal, flatten_times
from .state import signal_id
from .source import LiveBars

FRESH_MINUTES = 20  # cron can lag 5–15 min; keep a little extra
CELL = "E3-B"


def _bar_iso(ts) -> str:
    t = pd.Timestamp(ts)
    if t.tzinfo is None:
        t = t.tz_localize("UTC")
    else:
        t = t.tz_convert("UTC")
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def signals_from_bars(bars: LiveBars, now=None, fresh_minutes: int = FRESH_MINUTES) -> list[Signal]:
    now = pd.Timestamp(now) if now is not None else pd.Timestamp.now(tz="UTC")
    if now.tzinfo is None:
        now = now.tz_localize("UTC")
    else:
        now = now.tz_convert("UTC")
    D = pack_book(bars.inst, bars.m5, bars.m1, bars.d1)
    hunts = session_hunts(D)
    # Only the last couple of NY dates — enough for a just-fired setup.
    cut = now - pd.Timedelta(days=2)
    hunts = [h for h in hunts if D["index"][h[1]] >= cut]
    # Direction filter from the config switch (config/e3_trend.yaml or env FXBT_E3_TREND).
    # Entry switch (config/e3_refine.yaml or env FXBT_E3_ENTRY); default 'market' = unchanged.
    raw = sig_e3(D, e3b_cell(active_trend(), active_entry()), hunts, bars.inst)
    out: list[Signal] = []
    fresh = now - pd.Timedelta(minutes=fresh_minutes)
    for s in raw:
        m1_i = int(s["fill_m1"])
        if m1_i >= len(D["m1"]["ts"]):
            continue
        fill_ts = pd.Timestamp(int(D["m1"]["ts"][m1_i]), unit="ns", tz="UTC")
        if fill_ts < fresh or fill_ts > now + pd.Timedelta(minutes=1):
            continue
        bar_ts = D["index"][int(s["i"])]
        side = int(s["side"])
        entry = float(s["fill_px"])
        stop = float(s["stop"])
        risk = (entry - stop) * side
        if not risk or risk <= 0:
            continue
        target = entry + side * risk  # 1R reference (the backtest has no hard TP)
        sess = str(s.get("session") or "")
        day = pd.Timestamp(bar_ts).tz_convert("America/New_York").strftime("%Y-%m-%d")
        sid = signal_id(bars.inst, sess, side, _bar_iso(bar_ts), day)
        flat_ny, flat_lag = flatten_times(sess, fill_ts)
        out.append(Signal(
            inst=bars.inst, session=sess, side=side, entry=entry, stop=stop,
            target_1r=float(target), bar_ts=pd.Timestamp(bar_ts), fill_ts=fill_ts,
            flatten_ny=flat_ny, flatten_lagos=flat_lag,
            atr=float(s.get("atr") or 0.0), sid=sid,
        ))
    return out
