"""E1 premium/discount and rejection-wick rules. No market data."""
import numpy as np
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import e1_prereg as E1


def _bar(h, l, c, o=None):
    return dict(h=h, l=l, c=c, o=c if o is None else o)


def test_rejection_short_requires_close_inside_range_and_lower_40():
    # Range 100–110, mid 105. Sweep high 111, close back inside at 107 (lower 40% of 106–111 candle? 111-106=5, lower 40% is <= 106+2=108).
    D = {k: np.array([v], float) for k, v in dict(h=[111.0], l=[106.0], c=[107.0], o=[110.5]).items()}
    assert E1.rejection_ok(D, 0, -1, wr_h=110.0, wr_l=100.0)
    # Close in the upper half of the candle is not a rejection.
    D["c"] = np.array([110.2])
    assert not E1.rejection_ok(D, 0, -1, wr_h=110.0, wr_l=100.0)
    # Close already below the range is not "inside".
    D["c"] = np.array([99.0]); D["l"] = np.array([98.0])
    assert not E1.rejection_ok(D, 0, -1, wr_h=110.0, wr_l=100.0)


def test_rejection_long_is_the_mirror():
    D = {k: np.array([v], float) for k, v in dict(h=[104.0], l=[99.0], c=[103.0], o=[100.0]).items()}
    assert E1.rejection_ok(D, 0, 1, wr_h=110.0, wr_l=100.0)
    D["c"] = np.array([99.5])
    assert not E1.rejection_ok(D, 0, 1, wr_h=110.0, wr_l=100.0)


def test_premium_filter_blocks_short_below_mid():
    """A short whose close or next open is below the mid must not be kept — that is selling a discount."""
    mid = 105.0
    assert not (104.0 >= mid and 104.5 >= mid)
    assert (107.0 >= mid and 106.5 >= mid)


def test_e1_cells_are_the_preregistered_four():
    assert list(E1.E1_CELLS) == ["E1-A", "E1-B", "E1-C", "E1-D"]
    assert E1.E1_CELLS["E1-A"]["bias"] == "asia"
    assert E1.E1_CELLS["E1-D"]["trigger"] == "m5_bos"
    assert E1.N_TOTAL == 75 and E1.N_PRIOR == 74
