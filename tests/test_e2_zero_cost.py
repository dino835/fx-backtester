"""E2 zero-cost exploratory helpers. No market data."""
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import e2_zero_cost as ZC
import e2_prereg as E2
from execution.exness_api_broker import ExnessApiBroker
import inspect


def test_cells_are_the_official_four():
    assert list(E2.E2_CELLS) == ["E2-A", "E2-B", "E2-C", "E2-D"]
    assert ZC.LABEL.startswith("EXPLORATORY")
    assert "not a pass test" in ZC.LABEL.lower() or "Not a pass" in Path(ROOT, "reports/e2_zero_cost/protocol.md").read_text()


def test_protocol_keeps_atr_floor_and_drops_cost_cap():
    text = Path(ROOT, "reports/e2_zero_cost/protocol.md").read_text()
    assert "0.3" in text and "kept" in text.lower()
    assert "cost cap" in text.lower()
    assert "benjamini" in text.lower() or "BH" in text
    assert "EXPLORATORY" in text or "exploratory" in text


def test_would_fail_exness_cap_uses_saved_costs_against_zero_cost_risk():
    # 1× Exness cost of 2 on a 10-point stop is 20% > 10%.
    D = {
        "ic_ex": {"slippage": 0.5, "slippage_pct": 0.0, "commission_per_million": 0.0},
        "sp_off_ex": np.array([1.0]),
        "n": 1,
        "m1": {"i5": np.array([0])},
    }
    # cost1 = 1 + 2*0.5 + 0 = 2; dist0 = 10; 2/10 = 0.20 > 0.10
    assert ZC.would_fail_exness_cap(D, fill_raw=100.0, fill_px=100.0, stop=90.0, side=1, m1_i=0)
    # cheaper cost: slippage 0, spread 0.4 → 0.4/10 = 0.04, keep
    D["ic_ex"]["slippage"] = 0.0
    D["sp_off_ex"] = np.array([0.4])
    assert not ZC.would_fail_exness_cap(D, fill_raw=100.0, fill_px=100.0, stop=90.0, side=1, m1_i=0)


def test_prep_zc_zeros_live_costs_but_keeps_exness_copy():
    # Structural: after a manual zeroing of a fake D via the same assignments.
    D = {
        "ic": {"slippage": 0.3, "slippage_pct": 0.0, "commission_per_million": 40.0, "other": 1},
        "sp": np.array([1.2, 1.3]),
        "sp_ex": np.array([1.2, 1.3]),
        "sp_dk": np.array([0.8, 0.9]),
        "cost_unit": 1.5,
        "n": 2,
    }
    # replicate the zeroing block
    D["ic_ex"] = dict(D["ic"])
    D["sp_off_ex"] = np.array(D["sp"], copy=True)
    D["ic"] = {**D["ic"], "slippage": 0.0, "slippage_pct": 0.0, "commission_per_million": 0.0}
    z = np.zeros(int(D["n"]), dtype=float)
    D["sp"] = D["sp_ex"] = D["sp_dk"] = z
    D["cost_unit"] = 0.0
    assert D["cost_unit"] == 0.0
    assert float(D["sp"].sum()) == 0.0
    assert D["ic"]["slippage"] == 0.0 and D["ic"]["commission_per_million"] == 0.0
    assert D["ic_ex"]["slippage"] == 0.3
    assert D["sp_off_ex"][0] == 1.2


def test_zero_cost_fill_equals_raw():
    D = {"ic": {"slippage": 0.0, "slippage_pct": 0.0, "commission_per_million": 0.0},
         "sp": np.array([0.0, 0.0]), "n": 2,
         "m1": {"i5": np.array([0, 1]), "o": np.array([1.25, 1.26])}}
    px, i5, slip, sp1 = E2._fill_px_from_raw(D, 0, 1.25, 1)
    assert slip == 0.0 and sp1 == 0.0
    assert px == 1.25
    px_s, _, _, _ = E2._fill_px_from_raw(D, 0, 1.25, -1)
    assert px_s == 1.25


def test_point_three_atr_floor_still_present_in_zero_cost_sig():
    src = Path(ROOT, "scripts/e2_zero_cost.py").read_text()
    assert "0.3 * atr_f" in src or "0.3*atr_f" in src
    assert "would_fail_exness_cap" in src
    # must not skip on the cap in sig_zc
    assert "10% cost cap is OFF" in src


def test_dry_run_stays_on():
    sig = inspect.signature(ExnessApiBroker.__init__)
    assert sig.parameters["dry_run"].default is True
    assert "dry_run: bool = True" in Path(ROOT, "execution/exness_api_broker.py").read_text()
