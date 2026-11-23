"""The pooling script applies the pre-registered pass rule.  Run: python -m pytest -q tests/test_trend_d1_pool.py"""
import importlib.util
import json
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("trend_d1_pool", ROOT / "scripts" / "trend_d1_pool.py")
pool = importlib.util.module_from_spec(spec)
sys.modules["trend_d1_pool"] = pool
spec.loader.exec_module(pool)

YEARS = [str(y) for y in range(2012, 2022)]


def digest(inst, cand, per_year_r, trades_per_year=4):
    """per_year_r: R contributed per year; spread evenly over trades_per_year trades."""
    r, by_year = [], {}
    for y, tot in zip(YEARS, per_year_r):
        rs = [tot / trades_per_year] * trades_per_year
        r += rs
        by_year[y] = {"n": trades_per_year, "sum_r": tot}
    return {"instrument": inst, "cand": cand, "trades": len(r), "sum_r": sum(r), "avg_r": sum(r) / len(r),
            "win_rate": 0.4, "pf_r": 1.0, "cost_r_per_trade": 0.1, "avg_bars": 30.0, "by_year": by_year, "r": r}


def build(per_market):
    return {(m, "t1"): digest(m, "t1", ys) for m, ys in per_market.items()}


GOOD = [1.0, -0.5, 1.0, -0.5, 1.0, -0.5, 1.0, -0.5, 1.0, 1.0]          # 6 of 10 years positive, total +3.0 per market


def rows(data):
    return [d for d in data.values()]


def test_pass_when_all_four_gates_hold():
    e = pool.evaluate(rows(build({m: GOOD for m in pool.CORE})))
    assert e["verdict"].startswith("PASS") and all(e["gates"]) and e["pos_years"] == 6


def test_fail_on_negative_pooled_mean():
    e = pool.evaluate(rows(build({m: [-x for x in GOOD] for m in pool.CORE})))
    assert e["verdict"] == "FAIL" and not e["gates"][0]


def test_fail_when_too_few_positive_years():
    ys = [1.0, -2.0, 1.0, -2.0, 1.0, -2.0, 1.0, -2.0, -2.0, 20.0]      # positive total (+12) but only 5 positive years
    e = pool.evaluate(rows(build({m: ys for m in pool.CORE})))
    assert e["gates"][0] and not e["gates"][1] and e["verdict"] == "FAIL"


def test_fail_when_fewer_than_three_markets_profitable():
    mk = {"EURUSD": GOOD, "GBPUSD": GOOD, "USDJPY": [-0.2] * 10, "XAUUSD": [-0.2] * 10, "SPX500": [-0.2] * 10}
    e = pool.evaluate(rows(build(mk)))
    assert not e["gates"][2] and e["verdict"] == "FAIL"


def test_fail_when_one_market_carries_the_profit():
    big = [3.0] * 10
    mk = {"EURUSD": big, "GBPUSD": [0.1] * 10, "USDJPY": [0.1] * 10, "XAUUSD": [0.1] * 10, "SPX500": [-0.1] * 10}
    e = pool.evaluate(rows(build(mk)))
    assert e["top_share"] > 0.6 and not e["gates"][3] and e["verdict"] == "FAIL"


def test_incomplete_when_a_core_market_is_missing():
    e = pool.evaluate(rows(build({m: GOOD for m in pool.CORE[:4]})))
    assert e["verdict"] == "INCOMPLETE" and e["missing"] == ["SPX500"]


def test_render_and_cli(tmp_path, capsys):
    data = build({m: GOOD for m in pool.CORE})
    for (m, c), d in data.items():
        (tmp_path / f"ci_{m}_{c}.json").write_text(json.dumps(d))
    pool.main(["trend_d1_pool.py", str(tmp_path)])
    out = capsys.readouterr().out
    assert "PASS (not refuted)" in out and "T2 tsmom-252" in out and "NO DATA" in out and "EURUSD" in out
