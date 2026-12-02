"""E3-B direction filters: baseline unchanged, no lookahead, config switch."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from fxbt.signals import trend_filters as TF
from fxbt.signals.e3b import E3_CELLS, e3b_cell, session_hunts, sig_e3
from fxbt.live.book import pack_book
from tests.test_live_signals import _session_frames

NEW = [f for f in TF.TREND_FILTERS if f != "d1_ema"]


def _walk(n=4000, seed=7, drift=0.0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-01-01", periods=n, freq="5min", tz="UTC")
    idx = idx[idx.day_of_week < 5]
    c = 100 + np.cumsum(rng.normal(drift, 0.05, len(idx)))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) + rng.uniform(0, 0.03, len(idx))
    l = np.minimum(o, c) - rng.uniform(0, 0.03, len(idx))
    return dict(index=idx, o=o, h=h, l=l, c=c)


def _cut(D, t):
    m = D["index"] < t
    return {k: (v[m] if k in ("index", "o", "h", "l", "c") else v) for k, v in D.items() if k != "_trend_cache"}


@pytest.mark.parametrize("name", NEW)
def test_no_lookahead_future_bars_do_not_change_direction(name):
    D = _walk()
    for t in D["index"][1500::97][:25]:
        full = TF.trend_dir(D, t, name)
        past = TF.trend_dir(_cut(D, t), t, name)
        assert full == past, (name, t)


@pytest.mark.parametrize("name", NEW)
def test_forming_htf_bar_is_ignored(name):
    D = _walk()
    # t in the middle of an H4/H1 bar: wild prices inside the forming bar must not matter
    t = pd.Timestamp("2024-01-10 10:30", tz="UTC")
    base = TF.trend_dir(_cut(D, t), t, name)
    E = _cut(D, t + pd.Timedelta(hours=1, minutes=25))
    m = E["index"] >= pd.Timestamp("2024-01-10 08:00", tz="UTC")
    E["c"] = np.where(m, E["c"] * 1.5, E["c"]); E["h"] = np.where(m, E["h"] * 1.5, E["h"])
    if name.endswith("h1") or name == "ema_stack":
        E = _cut(D, t)  # H1 bar 10:00-11:00 still forming at 10:30: only bars before t exist
        mm = E["index"] >= pd.Timestamp("2024-01-10 10:00", tz="UTC")
        E["c"] = np.where(mm, E["c"] * 1.5, E["c"]); E["h"] = np.where(mm, E["h"] * 1.5, E["h"])
    assert TF.trend_dir(E, t, name) == base


def test_supertrend_and_adx_follow_a_clear_trend():
    up, dn = _walk(drift=0.02, seed=1), _walk(drift=-0.02, seed=2)
    t = up["index"][-1]
    for name in ("st_h4", "st_h1", "ema_stack", "adx_h4_20"):
        assert TF.trend_dir(up, t, name) == 1, name
        assert TF.trend_dir(dn, dn["index"][-1], name) == -1, name


def test_ema_stack_disagreement_gives_zero():
    D = _walk(drift=0.02, seed=3)
    n = len(D["c"])
    # sharp drop over the last ~10 hours flips H1 but not H4
    k = n - 120
    D["c"] = D["c"].copy(); D["c"][k:] = D["c"][k] - np.linspace(0, 6, n - k)
    D["o"] = np.r_[D["c"][0], D["c"][:-1]]
    D["h"] = np.maximum(D["o"], D["c"]) + 0.01; D["l"] = np.minimum(D["o"], D["c"]) - 0.01
    t = D["index"][-1]
    s = TF._series(D, "ema_stack")[1]
    a = TF._at(*s[0], int(t.value)); b = TF._at(*s[1], int(t.value))
    assert TF.trend_dir(D, t, "ema_stack") == (a if a == b else 0)


def test_baseline_cell_is_identical_to_frozen_e3b():
    m5, m1, d1, _ = _session_frames()
    D = pack_book("EURUSD", m5, m1, d1)
    h = session_hunts(D)
    a = sig_e3(D, E3_CELLS["E3-B"], h, "EURUSD")
    b = sig_e3(D, e3b_cell("d1_ema"), h, "EURUSD")
    strip = lambda L: [{k: v for k, v in s.items() if k not in ("ch_long", "ch_short")} for s in L]
    assert strip(a) == strip(b) and len(a) > 0


def test_config_switch(monkeypatch):
    monkeypatch.delenv(TF.ENV_KEY, raising=False)
    assert TF.active_trend() in TF.TREND_FILTERS
    monkeypatch.setenv(TF.ENV_KEY, "st_h4")
    assert TF.active_trend() == "st_h4"
    monkeypatch.setenv(TF.ENV_KEY, "nope")
    with pytest.raises(ValueError):
        TF.active_trend()
