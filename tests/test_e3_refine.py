"""E3-B refinements: exact baseline reproduction, exit math, filters, no lookahead."""
import sys, copy
from pathlib import Path
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))

from fxbt.signals import e3_refine as R
from fxbt.signals.e3b import E3_CELLS, session_hunts, sig_e3
from fxbt.live.book import pack_book
from tests.test_live_signals import _session_frames
import e2_prereg as E2


def _book():
    m5, m1, d1, _ = _session_frames()
    D = pack_book("EURUSD", m5, m1, d1)
    h = session_hunts(D)
    return D, h, sig_e3(D, E3_CELLS["E3-B"], h, "EURUSD")


def test_default_sim_matches_official_zero_cost_path():
    D, _, sigs = _book()
    assert sigs
    for s in sigs:
        a = E2.sim_from_fill(D, s, 0.0, sp=D["sp"], maxcost=1e9)
        b = R.sim_refined(D, s)
        assert (a is None) == (b is None)
        if a is not None:
            assert abs(a[0] - b[0]) < 1e-12 and a[4] == b[1]


def _toy(path, side=1, stop=99.0, fill=100.0):
    n = len(path)
    ts = np.arange(n, dtype=np.int64) * 60_000_000_000
    o = np.array([p[0] for p in path], float); h = np.array([p[1] for p in path], float)
    l = np.array([p[2] for p in path], float); c = np.array([p[3] for p in path], float)
    D = dict(n=n, ts=ts, atr=np.full(n, np.nan), o=o, h=h, l=l, c=c,
             m1=dict(ts=ts, o=o, h=h, l=l, c=c, i5=np.arange(n)))
    s = dict(side=side, ex=n - 1, fill_m1=0, stop=stop, fill_raw=fill, ch_long=None, ch_short=None, i=0)
    return D, s


def test_tp_and_partial_math():
    path = [(100, 100.5, 99.8, 100.4), (100.4, 102.1, 100.3, 102.0), (102, 102.2, 101.0, 101.2), (101.2, 101.3, 101.1, 101.2)]
    D, s = _toy(path)
    assert R.sim_refined(D, s, tp=2.0)[0] == pytest.approx(2.0)
    # 50% at 1R, rest to the time exit at the last open (101.2 -> +1.2R) => 0.5 + 0.6
    assert R.sim_refined(D, s, part=1.0)[0] == pytest.approx(0.5 + 0.5 * 1.2)


def test_stop_beats_tp_in_same_bar():
    D, s = _toy([(100, 102.5, 98.5, 100), (100, 100, 100, 100), (100, 100, 100, 100)])
    assert R.sim_refined(D, s, tp=2.0)[0] == pytest.approx(-1.0)


def test_partial_moves_stop_to_breakeven():
    path = [(100, 101.2, 99.9, 101.0), (101.0, 101.1, 99.5, 99.6), (99.6, 99.7, 99.5, 99.6), (99.6, 99.6, 99.6, 99.6)]
    D, s = _toy(path)
    assert R.sim_refined(D, s, part=1.0)[0] == pytest.approx(0.5)


def test_filters():
    m = dict(session="LN", mode="bos", ea=1.2, mins_to_cut=20, news30=True, news60=True)
    assert not R.passes_filters(m, R.SPECS["rej_only"]) and R.passes_filters(m, R.SPECS["bos_only"])
    assert not R.passes_filters(m, R.SPECS["noLN"]) and R.passes_filters(m, R.SPECS["noAS"])
    assert not R.passes_filters(m, R.SPECS["cut30"])
    assert not R.passes_filters(m, R.SPECS["ea_le1.0"]) and R.passes_filters(m, R.SPECS["ea_le1.5"])
    assert not R.passes_filters(m, R.SPECS["news30"])
    assert R.passes_filters(m, R.SPECS["base"])
    assert all(len(v) <= 3 for v in R.FAMILIES.values()) and len(R.FAMILIES) == 12


def test_meta_and_entry_ignore_bars_after_the_decision():
    D, h, sigs = _book()
    cuts = {(int(x[4]), x[0]): int(x[3]) for x in h}
    s = sigs[0]
    m0 = R.signal_meta(D, s, cuts, np.zeros(D["n"], bool))
    w0 = R.apply_entry(D, s, "wait1")
    E = copy.deepcopy(D)
    k = int(s["i"]) + 2  # every M5 bar after the wait-one-bar entry decision
    for key in ("o", "h", "l", "c"):
        E[key][k:] = E[key][k:] * 1.05
    t_cut = int(E["ts"][k])
    mm = E["m1"]["ts"] >= t_cut
    for key in ("o", "h", "l", "c"):
        E["m1"][key][mm] = E["m1"][key][mm] * 1.05
    assert R.signal_meta(E, s, cuts, np.zeros(E["n"], bool)) == m0
    w1 = R.apply_entry(E, s, "wait1")
    assert (w0 is None) == (w1 is None)
    if w0 is not None:
        assert w0["fill_m1"] == w1["fill_m1"]


# ---- entry switch wiring (default unchanged) ----
def test_entry_switch_default_is_market(monkeypatch):
    monkeypatch.delenv(R.ENTRY_ENV, raising=False)
    assert R.active_entry() == "market"
    monkeypatch.setenv(R.ENTRY_ENV, "lim50")
    assert R.active_entry() == "lim50"
    monkeypatch.setenv(R.ENTRY_ENV, "bogus")
    with pytest.raises(ValueError):
        R.active_entry()


def test_sig_e3_default_entry_is_frozen_and_lim50_matches_study_path():
    from fxbt.signals.e3b import e3b_cell
    D, h, frozen = _book()
    assert sig_e3(D, e3b_cell(), h, "EURUSD") == frozen
    lim = sig_e3(D, e3b_cell("d1_ema", "lim50"), h, "EURUSD")
    expect = [x for x in (R.apply_entry(D, s, "lim50") for s in frozen) if x is not None]
    assert lim == expect
    for s0 in frozen:
        r = R.apply_entry(D, s0, "lim50")
        if r is None:
            continue
        side, stop = int(s0["side"]), float(s0["stop"])
        lim_px = float(s0["fill_raw"]) - side * 0.5 * (float(s0["fill_raw"]) - stop) * side
        assert (r["fill_raw"] - lim_px) * side <= 1e-12        # filled at the limit or better
        assert r["fill_m1"] - s0["fill_m1"] < 30                 # within the 30-minute window


def test_lim50_cancelled_if_stop_trades_first():
    # long, fill 100, stop 99 -> limit 99.5; bar 1 hits the stop before any 99.5 touch is possible
    D, s = _toy([(100, 100.2, 99.9, 100.1), (100.1, 100.1, 98.9, 99.0), (99.0, 99.6, 99.0, 99.5)])
    D["n"] = 3; s["ex"] = 2
    assert R.apply_entry(D, s, "lim50") is None


def test_lim50_fill_unchanged_when_later_bars_are_removed():
    # limit 99.5 touched on bar 1; truncating everything after bar 1 must give the same fill
    path = [(100, 100.2, 99.9, 100.1), (100.1, 100.1, 99.4, 99.6), (99.6, 103, 99.6, 102.5), (102.5, 104, 102, 103)]
    D, s = _toy(path); s["ex"] = 3
    full = R.apply_entry(D, s, "lim50")
    Dt, st = _toy(path[:2]); st["ex"] = 1
    Dt["n"] = 2
    Dt2, st2 = _toy(path[:3]); st2["ex"] = 2
    cut = R.apply_entry(Dt2, st2, "lim50")
    assert full is not None and cut is not None
    assert full["fill_m1"] == cut["fill_m1"] == 1 and full["fill_raw"] == cut["fill_raw"] == 99.5
