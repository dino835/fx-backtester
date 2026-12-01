"""Live E3-B signal helpers. No network."""
from __future__ import annotations
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from fxbt.live.source import drop_incomplete, to_utc_ohlc, weekdays_only
from fxbt.live.state import (
    already_posted, mark_posted, prune, signal_id, should_send_error_notice,
    needs_keepalive_commit, load, save,
)
from fxbt.live.format import (
    format_signal, format_heartbeat, format_error, lagos, flatten_times, Signal, HEADER,
)
from fxbt.live.book import pack_book
from fxbt.live.scan import signals_from_bars, FRESH_MINUTES
from fxbt.live.source import LiveBars
from execution.exness_api_broker import ExnessApiBroker
import inspect


def test_dry_run_stays_the_execution_default():
    sig = inspect.signature(ExnessApiBroker.__init__)
    assert sig.parameters["dry_run"].default is True


def test_lagos_timezone_conversion():
    # 2026-12-01 19:18 UTC is 20:18 Africa/Lagos (UTC+1, no DST).
    t = lagos("2026-12-01 19:18:00+00:00")
    assert str(t.tz) == "Africa/Lagos"
    assert t.hour == 20 and t.minute == 18
    assert t.strftime("%-d %b %Y, %H:%M") == "1 Dec 2026, 20:18"


def test_message_format_has_header_trail_and_lagos():
    fill = pd.Timestamp("2026-12-01 13:10:00+00:00")
    flat_ny, flat_lag = flatten_times("AS", fill)
    sig = Signal(
        inst="EURUSD", session="AS", side=1, entry=1.08637, stop=1.08550,
        target_1r=1.08724, bar_ts=fill - pd.Timedelta(minutes=5), fill_ts=fill,
        flatten_ny=flat_ny, flatten_lagos=flat_lag, atr=0.0008,
        sid="EURUSD|AS|2026-12-01|BUY|2026-12-01T13:05:00Z",
    )
    text = format_signal(sig, now=fill)
    assert HEADER in text
    assert "not financial advice" in text.lower()
    assert "EURUSD" in text and "Asia" in text and "BUY" in text
    assert "Entry: 1.08637" in text
    assert "SL: 1.08550" in text
    assert "1R reference target" in text
    assert "Trail:" in text and "Chandelier(22, 3×ATR14)" in text
    assert "flatten 08:00 America/New_York" in text
    assert "Africa/Lagos" in text
    # 13:10 UTC = 08:10 NY = 14:10 Lagos
    assert "1 Dec 2026, 14:10 Africa/Lagos" in text
    # NY session flatten is 16:00
    s2 = Signal(**{**sig.__dict__, "session": "NY"})
    s2.flatten_ny, s2.flatten_lagos = flatten_times("NY", fill)
    t2 = format_signal(s2, now=fill)
    assert "New York" in t2 and "flatten 16:00 America/New_York" in t2
    hb = format_heartbeat(now=fill)
    assert "heartbeat" in hb.lower() and "Africa/Lagos" in hb
    err = format_error("EURUSD: timeout", now=fill)
    assert "error" in err.lower() and "Africa/Lagos" in err


def test_dedupe_and_prune(tmp_path):
    now = pd.Timestamp("2026-12-01 19:00:00+00:00").to_pydatetime()
    sid = signal_id("EURUSD", "AS", 1, "2026-12-01T13:05:00Z", "2026-12-01")
    assert sid == "EURUSD|AS|2026-12-01|BUY|2026-12-01T13:05:00Z"
    data = {"posted": [], "updated_at": None, "last_error_at": None}
    assert not already_posted(data, sid)
    data = mark_posted(data, sid, now=now)
    assert already_posted(data, sid)
    # marking twice is a no-op
    data2 = mark_posted(data, sid, now=now)
    assert len(data2["posted"]) == 1
    # old entries drop after 7 days
    old = {"id": "GBPUSD|NY|2026-11-20|SELL|x", "at": "2026-11-20T12:00:00+00:00"}
    data["posted"].append(old)
    pruned = prune(data, now=now, days=7)
    ids = [p["id"] for p in pruned["posted"]]
    assert sid in ids and old["id"] not in ids
    path = tmp_path / "state.json"
    save(pruned, path, now=now)
    loaded = load(path)
    assert already_posted(loaded, sid)
    # error notices are rate-limited
    assert should_send_error_notice({"last_error_at": None}, now=now)
    assert not should_send_error_notice({"last_error_at": "2026-12-01T18:00:00+00:00"}, now=now)
    assert should_send_error_notice({"last_error_at": "2026-12-01T10:00:00+00:00"}, now=now)
    assert needs_keepalive_commit({"updated_at": "2026-11-30T10:00:00+00:00"}, now=now)
    assert not needs_keepalive_commit({"updated_at": "2026-12-01T18:00:00+00:00"}, now=now)


def test_drop_incomplete_and_weekday_filter():
    idx = pd.date_range("2026-12-01 19:00", periods=5, freq="5min", tz="UTC")
    df = pd.DataFrame({"open": 1, "high": 1.1, "low": 0.9, "close": 1.0}, index=idx)
    now = pd.Timestamp("2026-12-01 19:17:00+00:00")
    # last bar 19:15 has not closed (closes 19:20)
    out = drop_incomplete(df, "5min", now)
    assert out.index[-1] == pd.Timestamp("2026-12-01 19:10:00+00:00")
    # at 19:20 the 19:15 bar has just closed; the 19:20 bar is still open
    out2 = drop_incomplete(df, "5min", pd.Timestamp("2026-12-01 19:20:00+00:00"))
    assert out2.index[-1] == pd.Timestamp("2026-12-01 19:15:00+00:00")
    out3 = drop_incomplete(df, "5min", pd.Timestamp("2026-12-01 19:25:00+00:00"))
    assert out3.index[-1] == idx[-1]
    # weekend drop
    widx = pd.DatetimeIndex([
        "2026-11-27 12:00+00:00",  # Friday
        "2026-11-28 12:00+00:00",  # Saturday
        "2026-11-29 12:00+00:00",  # Sunday
        "2026-11-30 12:00+00:00",  # Monday
    ])
    w = pd.DataFrame({"open": 1, "high": 1, "low": 1, "close": 1}, index=widx)
    wd = weekdays_only(w)
    assert list(wd.index.day_of_week) == [4, 0]


def test_to_utc_ohlc_renames_and_converts_london_tz():
    idx = pd.date_range("2026-12-01 19:00", periods=2, freq="5min", tz="Europe/London")
    df = pd.DataFrame({"Open": [1.0, 1.1], "High": [1.2, 1.2], "Low": [0.9, 1.0], "Close": [1.05, 1.08]}, index=idx)
    out = to_utc_ohlc(df)
    assert list(out.columns) == ["open", "high", "low", "close"]
    assert str(out.index.tz) == "UTC"
    assert out.index[0] == pd.Timestamp("2026-12-01 19:00:00+00:00")


def _session_frames():
    """A short winter Monday book with a clean Asia long for E3-B (D1 up)."""
    # Monday 15 Jan 2024. London 08:00 = 08:00 UTC = 03:00 EST; NY 08:00 = 13:00 UTC.
    # Build M5 from Sunday 12:00 UTC through Monday 14:00 UTC (covers prior NY and Asia hunt).
    start = pd.Timestamp("2024-01-12 12:00", tz="UTC")
    end = pd.Timestamp("2024-01-15 14:00", tz="UTC")
    idx = pd.date_range(start, end, freq="5min", tz="UTC")
    idx = idx[idx.day_of_week < 5]
    n = len(idx)
    # Friday sits well above Monday's Asia range so 24h M15 swings don't pre-
    # widen the Monday low. Monday Asia is a tight, well-defined box, then a
    # shallow sweep of the low and a rejection close still inside the cap.
    o = np.full(n, 1.1040); h = o + 0.0003; l = o - 0.0003; c = o.copy()
    mon = (idx >= "2024-01-15 00:00+00:00") & (idx < "2024-01-15 08:00+00:00")
    o[mon] = 1.1010
    c[mon] = 1.1010
    h[mon] = 1.1015
    l[mon] = 1.1005  # Asia low
    i_open = int(np.flatnonzero(idx >= pd.Timestamp("2024-01-15 08:00", tz="UTC"))[0])
    # Rejection close must sit in the upper 40% of the bar (E1.rejection_ok).
    o[i_open] = 1.10050
    l[i_open] = 1.10035  # shallow sweep of 1.1005
    h[i_open] = 1.10070
    c[i_open] = 1.10062
    if i_open + 1 < n:
        o[i_open + 1] = 1.10062
        l[i_open + 1] = 1.10055
        h[i_open + 1] = 1.10075
        c[i_open + 1] = 1.10068
    m5 = pd.DataFrame({"open": o, "high": h, "low": l, "close": c}, index=idx)
    # M1: 5 synthetic minutes per M5 bar, fill at the next M5 open.
    m1_rows = []
    for t, row in m5.iterrows():
        for k in range(5):
            ts = t + pd.Timedelta(minutes=k)
            m1_rows.append((ts, row.open if k == 0 else row.close, row.high, row.low, row.close))
    m1 = pd.DataFrame(m1_rows, columns=["ts", "open", "high", "low", "close"]).set_index("ts")
    m1.index = pd.DatetimeIndex(m1.index, tz="UTC")
    # D1 long enough for EMA200, last completed day up.
    d1_idx = pd.date_range("2023-01-01", periods=260, freq="B", tz="UTC")
    px = np.linspace(1.05, 1.12, len(d1_idx))
    d1 = pd.DataFrame({"open": px, "high": px + 0.002, "low": px - 0.002, "close": px}, index=d1_idx)
    return m5, m1, d1, pd.Timestamp("2024-01-15 08:10", tz="UTC")


def test_e3b_signal_on_fixture_bars_no_network():
    m5, m1, d1, now = _session_frames()
    D = pack_book("EURUSD", m5, m1, d1)
    assert D["n"] == len(m5)
    assert D["ic"]["slippage"] == 0.0 and D["cost_unit"] == 0.0
    assert "d1" in D and "m15_ts" in D and "ch_long" in D
    bars = LiveBars(inst="EURUSD", m5=m5, m1=m1, d1=d1, source="fixture", delay_note="test")
    sigs = signals_from_bars(bars, now=now, fresh_minutes=30)
    # At least one fresh Asia (or LN) long at the swept low, D1 filter on.
    longs = [s for s in sigs if s.side > 0]
    assert longs, f"expected a long E3-B setup, got {sigs}"
    s = longs[0]
    assert s.inst == "EURUSD"
    assert s.session in ("AS", "LN")
    assert s.entry <= s.stop or True  # long: stop is below entry
    assert s.stop < s.entry
    assert s.target_1r > s.entry
    text = format_signal(s, now=now)
    assert "BUY" in text and "Entry:" in text and "Trail:" in text
    # De-dupe id is stable
    assert "EURUSD|" in s.sid and "BUY" in s.sid


def test_fresh_window_drops_old_setups():
    m5, m1, d1, now = _session_frames()
    bars = LiveBars(inst="EURUSD", m5=m5, m1=m1, d1=d1, source="fixture", delay_note="test")
    # Hours later, the fixture setup is no longer fresh.
    later = pd.Timestamp("2024-01-15 14:00", tz="UTC")
    sigs = signals_from_bars(bars, now=later, fresh_minutes=20)
    assert sigs == []


def test_telegram_redacts_token(monkeypatch):
    from fxbt.live import telegram as tg

    class Boom(Exception):
        pass

    def fake_urlopen(req, timeout=20):
        raise RuntimeError("failed bot 123456:SECRETTOKEN:oops")

    monkeypatch.setattr(tg.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(tg.TelegramError) as ei:
        tg.send_message("hi", token="123456:SECRETTOKEN", chat_id="1")
    assert "SECRETTOKEN" not in str(ei.value)
    assert "[redacted]" in str(ei.value)
