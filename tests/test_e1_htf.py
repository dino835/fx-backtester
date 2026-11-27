"""Unit tests for the E1-HTF amendment (D1 EMA and H4 structure filters)."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import e1_htf_prereg as HTF
import e1_prereg as E1


def _ohlc_up(n=250, start=1.10, step=0.001):
    idx = pd.date_range("2018-01-01", periods=n, freq="1D", tz="UTC")
    close = start + step * np.arange(n)
    open_ = close - 0.0003
    high = close + 0.0004
    low = open_ - 0.0002
    df = pd.DataFrame({"open": open_, "high": high, "low": low, "close": close}, index=idx)
    df["ema50"] = close  # filled later by resample_htf if needed
    df["ema200"] = close
    return df


def test_completed_before_excludes_in_progress_daily_bar():
    idx = pd.date_range("2021-02-01", periods=6, freq="1D", tz="UTC")
    df = pd.DataFrame({"close": np.arange(6, dtype=float)}, index=idx)
    # Session open 08:00 UTC on 5 Feb: the 5 Feb 00:00 bar (ends 6 Feb) is still live.
    t = pd.Timestamp("2021-02-05 08:00:00", tz="UTC")
    sl = HTF.completed_before(df, t, "1D")
    assert sl.index[-1] == pd.Timestamp("2021-02-04", tz="UTC")
    assert pd.Timestamp("2021-02-05", tz="UTC") not in sl.index


def test_completed_before_includes_h4_bar_that_ends_at_session_open():
    idx = pd.date_range("2021-02-05 00:00", periods=3, freq="4h", tz="UTC")
    df = pd.DataFrame({"close": [1.0, 2.0, 3.0]}, index=idx)
    t = pd.Timestamp("2021-02-05 08:00:00", tz="UTC")
    sl = HTF.completed_before(df, t, "4h")
    assert sl.index[-1] == pd.Timestamp("2021-02-05 04:00", tz="UTC")
    assert pd.Timestamp("2021-02-05 08:00", tz="UTC") not in sl.index


def test_d1_ema_filter_blocks_short_when_ema50_above_ema200():
    d1 = _ohlc_up(250)
    d1 = HTF.resample_htf(d1[["open", "high", "low", "close"]])[0]
    t = d1.index[-1] + pd.Timedelta(hours=8)  # session open on the day after last D1 start... 
    # last completed D1 is the last full day; construct t as last_index + 1 day + 8h
    last = d1.index[-1]
    t = last + pd.Timedelta(days=1) + pd.Timedelta(hours=8)
    # After a long uptrend, EMA50 must be above EMA200.
    assert d1.ema50.iloc[-1] > d1.ema200.iloc[-1]
    assert HTF.d1_ema_dir(d1, t) == 1
    sigs = [dict(day_id=1, side=-1), dict(day_id=1, side=1)]
    D = {"htf_d1": {1: 1}}
    kept = HTF.apply_htf(sigs, D, "d1")
    assert [s["side"] for s in kept] == [1]


def _staircase_h4(bull=True, cycles=6):
    """10-bar cycles with a confirmed 3-bar trough then peak, each cycle stepped up (or down)."""
    highs, lows = [], []
    sign = 1 if bull else -1
    for c in range(cycles):
        base = 1.20 + sign * 0.010 * c
        trough = base - sign * 0.005
        peak = base + sign * 0.008
        # mid, mid, trough, mid, mid, climb, climb, peak, pull, pull
        hs = [base + 0.001, base + 0.001, trough + 0.001, base + 0.001, base + 0.002,
              base + 0.003, base + 0.004, peak, peak - 0.003, peak - 0.003]
        ls = [base - 0.001, base - 0.001, trough, trough + 0.002, base - 0.001,
              base + 0.001, base + 0.002, peak - 0.002, base - 0.000, base - 0.000]
        if not bull:
            # mirror: swap high/low around the same mid so peaks/troughs invert cleanly
            hs, ls = ls, hs
        highs.extend(hs)
        lows.extend(ls)
    n = len(highs)
    idx = pd.date_range("2018-10-01", periods=n, freq="4h", tz="UTC")
    h = np.asarray(highs, float)
    l = np.asarray(lows, float)
    # keep high >= low
    h, l = np.maximum(h, l), np.minimum(h, l)
    c = (h + l) / 2
    return pd.DataFrame({"open": c, "high": h, "low": l, "close": c}, index=idx)


def test_h4_structure_hh_hl_is_long_only():
    h4 = _staircase_h4(bull=True)
    t = h4.index[-1] + pd.Timedelta(hours=4)
    d = HTF.h4_struct_dir(h4, t)
    assert d == 1, f"expected HH+HL (1), got {d} {HTF.structure_label(d)}"
    D = {"htf_h4": {7: 1}}
    kept = HTF.apply_htf([dict(day_id=7, side=-1), dict(day_id=7, side=1)], D, "h4")
    assert [s["side"] for s in kept] == [1]


def test_h4_structure_lh_ll_is_short_only():
    h4 = _staircase_h4(bull=False)
    t = h4.index[-1] + pd.Timedelta(hours=4)
    d = HTF.h4_struct_dir(h4, t)
    assert d == -1, f"expected LH+LL (-1), got {d} {HTF.structure_label(d)}"


def test_h4_mixed_structure_is_flat():
    # One higher high and a lower low (HH+LL) should be direction 0, and apply_htf drops both sides.
    D = {"htf_h4": {3: 0}}
    kept = HTF.apply_htf([dict(day_id=3, side=-1), dict(day_id=3, side=1)], D, "h4")
    assert kept == []


def test_two_pre_registered_cells_and_prior_count():
    assert HTF.FAMILIES == ("E1-HTF-A", "E1-HTF-B")
    assert HTF.N_PRIOR == 75
    assert HTF.N_TESTS == 2
    assert HTF.N_TOTAL == 77
    # Underlying E1 entry grid is unchanged
    assert set(E1.E1_CELLS) == {"E1-A", "E1-B", "E1-C", "E1-D"}
