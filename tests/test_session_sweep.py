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


# ---------------------------------------------------------------- round-2 switches
def test_exit_modes_mid_and_fixed_r():
    df = _session_day(True)
    _, s = _run(df, exit_mode="mid")
    lon = pd.DataFrame(s.journal).query("session == 'london'").iloc[0]
    asian_hi, asian_lo = lon.ref_high, lon.ref_low
    assert lon.tp == pytest.approx((asian_hi + asian_lo) / 2)
    _, s = _run(df, exit_mode="r2")
    lon = pd.DataFrame(s.journal).query("session == 'london'").iloc[0]
    assert lon.tp == pytest.approx(lon.entry - 2 * (lon.sl - lon.entry))
    assert lon.reason == "exit_r2"


def test_fixed_r_exit_takes_partial_then_breakeven():
    res, s = _run(_session_day(True), exit_mode="r1.5")
    t = res.trades.iloc[0]
    assert bool(t.partial_taken)
    assert t.r > 0


def test_ny_cash_open_is_dst_aware():
    from fxbt.strategies.session_sweep import SessionSweep, NY
    for day, utc_open in [("2020-01-07", 14.5), ("2020-07-07", 13.5)]:
        idx = pd.date_range(f"{day} 00:00", f"{day} 21:00", freq="5min", tz="UTC", inclusive="left")
        b = pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "spread": 0.0}, index=idx)
        s = SessionSweep(ny_open="cash"); s.ic = {}; s.rc = {}
        s.prepare(b)
        first_ny = idx[np.argmax(s.sess == NY)]
        assert first_ny.hour + first_ny.minute / 60 == utc_open
        s2 = SessionSweep(); s2.ic = {}; s2.rc = {}
        s2.prepare(b)
        assert idx[np.argmax(s2.sess == NY)].hour == 13        # boss clock: 14:00 UTC+1 all year


def test_utc_clock_shifts_sessions():
    from fxbt.strategies.session_sweep import SessionSweep, LONDON
    idx = pd.date_range("2020-01-07", "2020-01-08", freq="5min", tz="UTC", inclusive="left")
    b = pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "spread": 0.0}, index=idx)
    s = SessionSweep(clock="utc"); s.ic = {}; s.rc = {}
    s.prepare(b)
    assert idx[np.argmax(s.sess == LONDON)].hour == 9


def test_confluence_registry_plugin_filter_and_errors():
    from fxbt import confluence as CF

    @CF.register_filter
    class NoShorts(CF.Filter):
        name = "test_no_shorts"
        hook = "setup"
        defaults = {}
        def check(self, strat, i, S, info):
            return "no_shorts" if info["side"] < 0 else None

    res, s = _run(_session_day(True), filters=["test_no_shorts"])
    lon = pd.DataFrame(s.journal).query("session == 'london'").iloc[0]
    assert lon.reason == "no_shorts" and len(res.trades) == 0
    with pytest.raises(KeyError):
        CF.build("does_not_exist", CF.FILTERS)
    with pytest.raises(ValueError):
        CF.build({"name": "location", "bogus": 1}, CF.FILTERS)
    assert "mss_fvg" in CF.TRIGGERS and {"location", "news_day"} <= set(CF.FILTERS)


def test_catalog_consumption():
    from fxbt import confluence as CF
    from pathlib import Path
    if not (Path(__file__).resolve().parents[1] / CF.DEFAULT_CATALOG).exists():
        pytest.skip("no research catalog")
    cat = CF.load_catalog()
    st = {r["id"]: r["status"] for r in CF.catalog_status(cat)}
    assert st["htf_bias_agree"] == "core" and len(cat) >= 20

    f = CF.build({"catalog": "rsi_extreme", "rsi_oversold": 5}, CF.FILTERS)
    assert f.p["rsi_oversold"] == 5
    assert f.p["rsi_length"] == cat["rsi_extreme"]["default_params"]["rsi_length"]
    with pytest.raises(NotImplementedError):
        CF.build({"catalog": "unicorn_overlap"}, CF.TRIGGERS)


# ---------------------------------------------------------------- round-3 triggers / filters / setup generation
def test_reclaim_close_trigger_is_market_entry():
    res, s = _run(_session_day(True), trigger="reclaim_close", exit_mode="r1.5")
    lon = pd.DataFrame(s.journal).query("session == 'london'").iloc[0]
    assert lon.outcome == "signal" and lon.entry == pytest.approx(1.1001)   # reclaim close of the 08:25 sweep bar
    t = res.trades.iloc[0]
    assert t.entry_time == pd.Timestamp("2020-01-07 08:30", tz="UTC")       # fills at the next bar's open


def test_three_bar_reversal_trigger():
    res, s = _run(_session_day(True), trigger="three_bar_reversal", exit_mode="r1.5")
    lon = pd.DataFrame(s.journal).query("session == 'london'").iloc[0]
    assert lon.outcome == "signal" and lon.entry == pytest.approx(1.0991)   # first close below the sweep bar's low


def test_killzone_filter_blocks_outside_window():
    _, s = _run(_session_day(True), filters=[{"name": "killzone_window", "window_set": ["sb_ny_pm"]}])
    assert pd.DataFrame(s.journal).query("session == 'london'").iloc[0].reason == "killzone"
    _, s = _run(_session_day(True), filters=[{"name": "killzone_window", "window_set": ["london_kz"]}])   # 03:35 NY
    assert pd.DataFrame(s.journal).query("session == 'london'").iloc[0].outcome == "signal"


def test_bias_none_builds_both_sides_and_rearm_journals_setups():
    from fxbt.strategies.session_sweep import SessionSweep
    df = _session_day(True)
    s = SessionSweep(min_ref_bars=12, atr_n=3, fvg_min_atr=0.0, max_cost_to_risk=1.0, min_rr=0.0, fib_range="none",
                     bias_mode="none", max_setups=3, levels=["session", "pd"])
    s.ic = {}; s.rc = {}
    s.prepare(df)
    for i in range(len(df) - 1):
        s.on_bar(i, None, {})
    j = pd.DataFrame(s.journal)
    assert (j.outcome == "signal").any()
    assert "setup_n" in j.columns
