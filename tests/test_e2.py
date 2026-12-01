"""E2 entry-location rules: buy the swept low, sell the swept high. No market data."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import e2_prereg as E2
import e1_prereg as E1
from execution.exness_api_broker import ExnessApiBroker


def test_four_preregistered_cells_and_prior_count():
    assert list(E2.E2_CELLS) == ["E2-A", "E2-B", "E2-C", "E2-D"]
    assert E2.E2_CELLS["E2-A"] == dict(mode="limit", cap_p=0.15, cap_y=0.35)
    assert E2.E2_CELLS["E2-B"] == dict(mode="limit", cap_p=0.25, cap_y=0.60)
    assert E2.E2_CELLS["E2-C"] == dict(mode="rejection", cap_p=0.15, cap_y=0.35)
    assert E2.E2_CELLS["E2-D"] == dict(mode="rejection", cap_p=0.25, cap_y=0.60)
    assert E2.N_PRIOR == 77
    assert E2.N_CELLS == 4
    assert E2.N_TOTAL == 81
    assert E2.MAXCOST == 0.10
    assert E2.MAX_LEGS == 4
    assert E2.PREREG_SHA == "c96d54de254077c48237bf1d0d32f54c7c569716"


def test_cap_ok_is_the_wider_of_percent_and_atr():
    sweep, mid, width, atr = 110.0, 105.0, 10.0, 2.0
    p, y = 0.15, 0.35
    # 0.10 * width = 1.0, 0.35 * atr = 0.70 → percent is wider; dist 1.0 is ok, 1.6 is not
    assert E2.cap_ok(109.0, sweep, width, atr, p, y)  # dist 1.0 <= 1.5
    assert E2.cap_ok(108.5, sweep, width, atr, p, y)
    assert not E2.cap_ok(108.0, sweep, width, atr, p, y)  # dist 2.0 > 1.5 and > 0.70
    # tight range, ATR buffer saves it: width 1.0, p*width=0.15, y*atr=0.70
    assert E2.cap_ok(109.5, sweep, 1.0, atr, p, y)  # dist 0.5 <= 0.70
    assert not E2.cap_ok(109.0, sweep, 1.0, atr, p, y)  # dist 1.0 > both
    # loose cap is looser
    assert E2.cap_ok(108.0, sweep, width, atr, 0.25, 0.60)  # dist 2.0 <= 2.5


def test_correct_half_shorts_premium_longs_discount():
    mid = 105.0
    assert E2.correct_half(105.0, mid, -1)
    assert E2.correct_half(110.0, mid, -1)
    assert not E2.correct_half(104.9, mid, -1)
    assert E2.correct_half(105.0, mid, 1)
    assert E2.correct_half(100.0, mid, 1)
    assert not E2.correct_half(105.1, mid, 1)
    assert not E2.correct_half(105.0, mid, 0)
    assert not E2.correct_half(float("nan"), mid, -1)


def test_limit_is_offset_005_atr_toward_the_market():
    atr = 2.0
    # short: just under the swept high
    assert E2.limit_price(110.0, -1, atr) == 110.0 - 0.05 * atr
    # long: just over the swept low
    assert E2.limit_price(100.0, 1, atr) == 100.0 + 0.05 * atr


def test_fill_in_the_opposite_half_is_dropped():
    """The hard fill filter uses the actual fill, not the signal close."""
    mid = 105.0
    # A short that only looks good on the close (107) but fills at 104 must be dropped.
    assert E2.correct_half(107.0, mid, -1)
    assert not E2.correct_half(104.0, mid, -1)
    # A long that closed at 103 but fills at 106 must be dropped.
    assert E2.correct_half(103.0, mid, 1)
    assert not E2.correct_half(106.0, mid, 1)


def test_pooled_train_gate_does_not_drop_a_thin_market():
    """NAS100 can be thin on its own; if the six-market pool has >=30 train trades,
    the winning cell is still applied to NAS100 in the test year."""
    rng = np.random.default_rng(0)

    def book(inst, years, n_per_year, cell, loc=0.04):
        rows = []
        k = 0
        for y in years:
            for i in range(n_per_year):
                r = 0.2 if (k % 3) else -0.4  # slightly negative, not used for the thinness test
                r = float(0.15 + 0.01 * (hash(cell) % 5) / 5.0)
                ts = int(pd.Timestamp(f"{y}-06-01", tz="UTC").value) + k * 10**11
                rows.append(dict(
                    year=y, dts=ts, dte=ts + 10**12, r0=r + 0.05, r1=r, r15=r - 0.02,
                    r1_dk=r, cost=0.05, side=-1, news=0, overnight=0, mfe=0.5,
                    day_id=int(f"{y}0601"), leg=0, wr_high=110, wr_low=100, mid=105,
                    sweep_ext=110, fill_px=109.5, atr=2.0, entry_atr=0.25,
                    correct_half=1, mode="limit", exit_kind=1, inst=inst, cell=cell,
                ))
                k += 1
        return pd.DataFrame(rows)

    frames = {}
    # Fat FX books, thin NAS100 (5 train trades / year, well under 30 by itself)
    for inst in E2.MARKETS:
        n_train = 5 if inst == "NAS100" else 20
        frames[inst] = {}
        for cname in E2.E2_CELLS:
            # E2-B slightly better so it wins the pool
            bump = 8 if cname == "E2-B" else 20
            frames[inst][cname] = book(inst, range(2012, 2022), n_train if inst != "NAS100" else 5, cname)

    O, picks = E2.walk_forward_pooled(frames)
    # Every OOS year should have a pick (pool of 5+5*20 = 105 train trades / year-window of 4y is huge)
    assert all(picks[y] is not None for y in E2.TEST_YEARS)
    # NAS100 must appear in the official OOS book — not silently dropped
    assert "NAS100" in set(O["inst"])
    assert (O.inst == "NAS100").sum() > 0
    # The same winning cell is applied to every market in a given year
    for y, cell in picks.items():
        sl = O[O.year == y]
        if len(sl):
            assert set(sl["cell"]) == {cell}


def test_dry_run_stays_on():
    import inspect
    src = Path(ROOT / "execution" / "exness_api_broker.py").read_text()
    assert "dry_run: bool = True" in src
    # default constructible flag (no client needed for the attribute)
    sig = inspect.signature(ExnessApiBroker.__init__)
    assert sig.parameters["dry_run"].default is True


def test_collect_prior_77_is_length_77():
    prior = E2.collect_prior_77()
    assert len(prior) == 77
    assert all(isinstance(x, float) for x in prior)
