"""Synthetic tests for swings, bias, FVG, and the session-sweep state machine (sweep -> MSS -> FVG)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fxbt import structure as ST
from fxbt.engine.backtester import Backtester, Signal


def test_fractal_swings():
    h = np.array([1, 2, 3, 2, 1, 2, 5, 2, 1.0])
    l = h - 0.5
    sh, sl = ST.fractal_swings(h, l, 2)
    assert list(np.where(sh)[0]) == [2, 6]
    assert list(np.where(sl)[0]) == [4]


def _bars(closes, wick=0.2):
    c = np.array(closes, float)
    o = c.copy()
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) + wick, "low": np.minimum(o, c) - wick, "close": c},
                        index=pd.date_range("2020-01-01", periods=len(c), freq="D", tz="UTC"))


def test_bias_uptrend_downtrend_and_flip():
    up = [10, 12, 11, 13, 12, 14, 13, 15, 14, 16, 15, 17, 16, 18]
    s = ST.structure_state(_bars(up), n=1)
    assert s.iloc[-1] == 1
    down = [18, 16, 17, 15, 16, 14, 15, 13, 14, 12, 13, 11, 12, 10]
    assert ST.structure_state(_bars(down), n=1).iloc[-1] == -1
    # uptrend then a single close below the last swing low: direction flips, pattern not yet LH+LL -> mixed (0)
    s2 = ST.structure_state(_bars(up + [14.5]), n=1)
    assert s2.iloc[-1] == 0
    assert ST.structure_state(_bars(up + [14.5]), n=1, strict=False).iloc[-1] == -1


def test_bias_no_flip_without_close_through_swing():
    up = [10, 12, 11, 13, 12, 14, 13, 15, 14, 16, 15, 17, 16, 18]
    b = _bars(up + [16.5])        # pullback that holds above the last swing low (16-0.2)
    assert ST.structure_state(b, n=1).iloc[-1] == 1


def test_combine_bias():
    assert ST.combine_bias(1, 1, 0) == 1
    assert ST.combine_bias(1, -1, 0) == 0           # D1/H4 mixed
    assert ST.combine_bias(1, 1, -1, "veto") == 0
    assert ST.combine_bias(1, 1, -1, "override") == -1
    assert ST.combine_bias(1, 0, 0, require_h4=False) == 1


def test_find_fvg_bearish_and_bullish():
    h = np.array([10, 10.5, 9.0, 8.5, 8.6]); l = np.array([9.8, 9.6, 8.0, 8.0, 8.2])
    f = ST.find_fvg(h, l, -1, 1, 3, last_bar=4)
    assert f is not None and f[0] == 2 and f[1] == pytest.approx(8.5) and f[2] == pytest.approx(9.6)  # most recent gap
    # filled gap is ignored
    h2 = h.copy(); h2[4] = 9.9
    assert ST.find_fvg(h2, l, -1, 1, 3, last_bar=4) is None
    hb = np.array([10, 10.2, 11.5, 11.8]); lb = np.array([9.5, 9.9, 10.5, 11.2])
    f = ST.find_fvg(hb, lb, 1, 1, 2, last_bar=3)
    assert f is not None and f[1] == pytest.approx(10.2) and f[2] == pytest.approx(11.2)


def test_min_size_filter():
    h = np.array([10, 10.5, 9.0, 8.5]); l = np.array([9.8, 9.6, 8.0, 8.0])
    assert ST.find_fvg(h, l, -1, 1, 2, min_size=1.5, last_bar=3) is None


# ---------------- end-to-end synthetic session: Asian range, London sweep of the high, MSS, FVG -------------
def _session_day(sweep_closes_inside=True):
    """M5 bars for one Tuesday. Bias is forced short by monkeypatching after prepare()."""
    idx = pd.date_range("2020-01-07 00:00", "2020-01-07 12:00", freq="5min", tz="UTC", inclusive="left")
    px = np.full(len(idx), 1.1000)
    rows = []
    for t, p0 in zip(idx, px):
        hr = t.hour + t.minute / 60
        o = 1.1000 + 0.0002 * np.sin(hr * 3)  # Asian chop 1.0998-1.1002
        rows.append([o, o + 0.0001, o - 0.0001, o])
    df = pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=idx)
    a = idx.get_loc(pd.Timestamp("2020-01-07 03:00", tz="UTC"))
    df.iloc[a] = [1.1000, 1.1001, 1.0960, 1.1000]   # Asian low (the target for a short)
    t0 = idx.get_loc(pd.Timestamp("2020-01-07 08:00", tz="UTC"))
    # pre-sweep small swing low at 08:10 (1.0997), rally, sweep above Asian high (~1.10031)
    seq = [  # (open, high, low, close)
        (1.1000, 1.1001, 1.0999, 1.1000),
        (1.1000, 1.1000, 1.0998, 1.0998),
        (1.0998, 1.0998, 1.0994, 1.0995),  # swing low 1.0994 @08:10
        (1.0995, 1.0999, 1.0995, 1.0999),
        (1.0999, 1.1002, 1.0998, 1.1001),
        (1.1001, 1.1008 if sweep_closes_inside else 1.1010, 1.1000, 1.1001 if sweep_closes_inside else 1.1009),  # sweep
        (1.1001, 1.1002, 1.0999, 1.1000) if sweep_closes_inside else (1.1009, 1.1014, 1.1008, 1.1013),
        (1.1000, 1.1000, 1.0990, 1.0991) if sweep_closes_inside else (1.1013, 1.1018, 1.1012, 1.1017),  # displacement / MSS
        (1.0991, 1.0992, 1.0985, 1.0986),
        (1.0986, 1.0995, 1.0985, 1.0994),  # retrace into the FVG
        (1.0994, 1.0994, 1.0975, 1.0976),
    ]
    for k, r in enumerate(seq):
        df.iloc[t0 + k] = r
    after = df.index[t0 + len(seq):]
    df.loc[after] = np.array([[1.0976, 1.0977, 1.0970, 1.0971]] * len(after))
    df["spread"] = 0.00001
    return df


def _run(df, **params):
    from fxbt.strategies.session_sweep import SessionSweep
    s = SessionSweep(min_ref_bars=12, atr_n=3, fvg_min_atr=0.0, max_cost_to_risk=1.0, min_rr=0.0, fib_range="none", **params)
    s.ic = {"slippage": 0.0, "commission_per_million": 0.0, "quote_ccy": "USD"}; s.rc = {}
    orig = s.prepare
    def prep(b):
        out = orig(b); s.bias[:] = -1; return out
    s.prepare = prep
    rc = {"initial_equity": 10000, "risk_pct": 1.0, "max_trades_per_day": 2, "max_open": 1, "sessions": None}
    return Backtester(df, s, {"quote_ccy": "USD", "commission_per_million": 0.0, "slippage": 0.0}, rc).run(), s


def test_sweep_mss_fvg_short_trade():
    res, s = _run(_session_day(True))
    j = pd.DataFrame(s.journal)
    lon = j[j.session == "london"].iloc[0]
    assert lon.outcome == "signal", lon.to_dict()
    assert lon.entry == pytest.approx(1.0992)        # edge of the bearish FVG left by the MSS candle (08:35)
    assert lon.sl > 1.1008                           # beyond the sweep wick + ATR buffer
    assert lon.tp == pytest.approx(1.0960)
    assert len(res.trades) == 1 and res.trades.iloc[0].side == -1
    assert res.trades.iloc[0].pnl > 0


def test_breakout_is_not_traded():
    res, s = _run(_session_day(False))
    j = pd.DataFrame(s.journal)
    assert j[j.session == "london"].iloc[0].reason == "breakout"
    assert len(res.trades) == 0
