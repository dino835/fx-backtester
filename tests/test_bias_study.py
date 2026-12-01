"""Unit tests for the E1 bias-accuracy study helpers (no market data needed)."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import bias_study as B


def test_asia_call_neutral_threshold_and_sign():
    aw = dict(o=100.0, c=100.5, atr=1.0, h=101, l=99)
    assert B.asia_call(aw) == 1
    assert B.asia_call(dict(aw, c=99.5)) == -1
    assert B.asia_call(dict(aw, c=100.29)) == 0       # |move| < 0.3 ATR is neutral
    assert B.asia_call(dict(aw, c=100.0)) == 0
    assert B.asia_call(dict(aw, atr=float("nan"))) == 0
    assert B.asia_call(None) == 0


def test_combine_requires_agreement():
    assert B.combine_asia_d1(1, 1) == 1
    assert B.combine_asia_d1(-1, -1) == -1
    assert B.combine_asia_d1(1, -1) == 0
    assert B.combine_asia_d1(1, 0) == 0
    assert B.combine_asia_d1(0, 1) == 0


def test_range_half_dir():
    assert B.range_half_dir(100, 110, 97) == 1
    assert B.range_half_dir(100, 103, 90) == -1
    assert B.range_half_dir(100, 105, 95) == 0


def test_wilson_and_binomial():
    lo, hi = B.wilson(50, 100)
    assert lo < 0.5 < hi and abs((lo + hi) / 2 - 0.5) < 0.01
    assert B.binom_p(50, 100) == pytest.approx(1.0)
    # exact two-sided: n=100, k=60 -> 0.0569; k=61 -> 0.0352
    assert B.binom_p(60, 100) == pytest.approx(0.0569, abs=2e-4)
    assert B.binom_p(61, 100) == pytest.approx(0.0352, abs=2e-4)
    assert B.binom_p(40, 100) == pytest.approx(B.binom_p(60, 100))
    assert np.isnan(B.binom_p(0, 0))


def test_hit_stats_drops_no_call_and_flat_days():
    call = np.array([1, 1, -1, 0, 1, -1])
    act = np.array([1, -1, -1, 1, 0, -1])
    s = B.hit_stats(call, act)
    assert s["n"] == 4 and s["hits"] == 3


def test_expanding_big_flag_has_no_lookahead():
    rng = np.random.default_rng(1)
    r = rng.random(400)
    f1 = B.expanding_big_flag(r, min_hist=50)
    r2 = r.copy()
    r2[300:] = 99.0                                  # change the future
    f2 = B.expanding_big_flag(r2, min_hist=50)
    assert (f1[:300] == f2[:300]).all()              # earlier labels unchanged
    assert not f1[:50].any()
    assert 0.15 < f1[50:].mean() < 0.35              # roughly the top quarter


def test_big_flag_threshold_excludes_current_day():
    r = np.r_[np.ones(60), 5.0]
    f = B.expanding_big_flag(r, min_hist=50)
    assert f[-1] and not f[:50].any()


def test_coin_band_is_seeded_and_centred():
    act = np.where(np.random.default_rng(3).random(500) > 0.5, 1, -1)
    m = np.ones(500, bool)
    b1 = B.coin_band(act, m, np.random.default_rng(B.SEED), sims=300)
    b2 = B.coin_band(act, m, np.random.default_rng(B.SEED), sims=300)
    assert b1 == b2
    assert b1[1] < 0.5 < b1[2]


def test_mcnemar_and_two_prop():
    x = np.array([True] * 10 + [False] * 2)
    y = np.array([False] * 10 + [True] * 2)
    b, c, p = B.mcnemar_p(x, y)
    assert (b, c) == (10, 2) and p < 0.05
    assert B.two_prop_p(50, 100, 50, 100) == pytest.approx(1.0)
