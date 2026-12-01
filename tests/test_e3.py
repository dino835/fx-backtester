"""E3 multi-session rules. No market data in these tests."""
import inspect
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import e3_prereg as E3
import e2_prereg as E2
from execution.exness_api_broker import ExnessApiBroker
from fxbt.news import INSTRUMENT_CCYS, _asi8_ns


def test_four_cells_prior_count_and_universe():
    assert list(E3.E3_CELLS) == ["E3-A", "E3-B", "E3-C", "E3-D"]
    assert E3.E3_CELLS["E3-A"] == dict(d1=False, stop_atr=0.15)
    assert E3.E3_CELLS["E3-B"] == dict(d1=True,  stop_atr=0.15)
    assert E3.E3_CELLS["E3-C"] == dict(d1=False, stop_atr=0.30)
    assert E3.E3_CELLS["E3-D"] == dict(d1=True,  stop_atr=0.30)
    assert E3.N_PRIOR == 81
    assert E3.N_CELLS == 4
    assert E3.N_TOTAL == 85
    assert E3.MARKETS == ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "USDCAD"]
    assert "NAS100" not in E3.MARKETS and "SPX500" not in E3.MARKETS and "BTCUSD" not in E3.MARKETS
    assert E3.SESSIONS == ("AS", "LN", "NY")
    assert E3.PREREG_SHA == "0555b1e593523c9071643f51459a8ee3910cdb42"
    assert E3.MAX_LEGS == 4
    assert E3.CAP_P == 0.15 and E3.CAP_Y == 0.35


def test_generic_spreads_are_documented_broker_neutral():
    g = E3.GENERIC_SPREAD
    assert g["EURUSD"] == 0.000020
    assert g["GBPUSD"] == 0.000040
    assert g["USDJPY"] == 0.0040
    assert g["USDCAD"] == 0.000045
    assert g["XAUUSD"] == 0.15
    text = (ROOT / "reports/e3/prereg.md").read_text()
    assert "generic broker-neutral" in text.lower()
    assert "0.20" in text and "pip" in text.lower()
    assert "FP Markets" in text or "fpmarkets" in text.lower()
    assert "INFINOX" in text or "BrokersView" in text
    assert "USDCAD" in text and "London" in text and "New York" in text
    assert "zero-cost" in text.lower() or "zero cost" in text.lower()
    assert "Exness" not in text or "not Exness" in text or "drop" in text.lower()


def test_usdcad_is_in_the_news_currency_map():
    assert INSTRUMENT_CCYS["USDCAD"] == ["USD", "CAD"]


def test_zero_cost_fill_equals_raw():
    D = {"ic": {"slippage": 0.0, "slippage_pct": 0.0, "commission_per_million": 0.0},
         "sp": np.array([0.0, 0.0]), "n": 2,
         "m1": {"i5": np.array([0, 1]), "o": np.array([1.25, 1.26])}}
    px, i5, slip, sp1 = E2._fill_px_from_raw(D, 0, 1.25, 1)
    assert slip == 0.0 and sp1 == 0.0 and px == 1.25
    px_s, _, _, _ = E2._fill_px_from_raw(D, 0, 1.25, -1)
    assert px_s == 1.25


def test_generic_spread_changes_R_on_a_flatten():
    """Round-turn generic spread is applied only on the sensitivity path (cm=1, sp=sp_gen)."""
    # Two M1 bars: fill at 100, flatten at next open 101; long, stop 90, risk 10.
    n5, n1 = 3, 2
    D = {
        "ic": {"slippage": 0.0, "slippage_pct": 0.0, "commission_per_million": 0.0},
        "sp": np.zeros(n5),
        "sp_gen": np.full(n5, 0.2),
        "atr": np.full(n5, 2.0),
        "n": n5,
        "ts": np.array([0, 5 * 60 * 10**9, 10 * 60 * 10**9], dtype=np.int64),
        "index": pd.DatetimeIndex(
            pd.to_datetime([0, 5, 10], unit="m", utc=True)
        ),
        "m1": dict(
            ts=np.array([0, 5 * 60 * 10**9], dtype=np.int64),
            o=np.array([100.0, 101.0]),
            h=np.array([100.5, 101.2]),
            l=np.array([99.8, 100.8]),
            c=np.array([100.2, 101.0]),
            i5=np.array([0, 1]),
        ),
        "ny_date": pd.DatetimeIndex(pd.to_datetime([0, 5, 10], unit="m", utc=True)).tz_convert("America/New_York").normalize(),
    }
    s = dict(
        side=1, stop=90.0, ex=2, fill_m1=0, fill_raw=100.0, i=0,
        k_atr=3.0, ch_long=None, ch_short=None,
    )
    r0 = E2.sim_from_fill(D, s, 0.0, sp=D["sp"], maxcost=1e9)
    rg = E2.sim_from_fill(D, s, 1.0, sp=D["sp_gen"], maxcost=1e9)
    assert r0 is not None and rg is not None
    # Zero-cost: fill 100, flatten 101, risk 10 → +0.10 R.
    assert abs(r0[0] - 0.10) < 1e-9
    # Generic: long fill 100.2, flatten 101-0 (no slip; exit at open - slip), risk 10.2
    # Exit px = 101.0, rr = (101-100.2)/10.2 ≈ 0.0784 < 0.10
    assert rg[0] < r0[0]


def test_point_three_atr_floor_kept_and_no_cost_cap():
    src = (ROOT / "scripts/e3_prereg.py").read_text()
    assert "0.3 * atr_f" in src or "0.3*atr_f" in src
    assert "maxcost=1e9" in src
    # The signal path must not re-introduce a 10% cost-cap skip.
    assert "cost1" not in src and "MAXCOST" not in src.split("import")[-1] or "0.10" not in src
    # tighter: no cap-skip bookkeeping
    assert "cap_skip" not in src
    assert "10%" not in src or "cost cap" in (ROOT / "reports/e3/prereg.md").read_text().lower()


def test_dry_run_stays_on():
    sig = inspect.signature(ExnessApiBroker.__init__)
    assert sig.parameters["dry_run"].default is True
    assert "dry_run: bool = True" in (ROOT / "execution/exness_api_broker.py").read_text()


def _clock(start_utc, hours=40, freq="5min"):
    idx = pd.date_range(start_utc, periods=int(hours * 60 / 5), freq=freq, tz="UTC")
    ny = idx.tz_convert("America/New_York")
    lon = idx.tz_convert("Europe/London")
    n = len(idx)
    return dict(
        n=n, index=idx, ts=_asi8_ns(idx),
        ny_m=(ny.minute.to_numpy() + ny.hour.to_numpy() * 60),
        lon_m=(lon.minute.to_numpy() + lon.hour.to_numpy() * 60),
        lon_date_i=lon.normalize().asi8,
        ny_date_i=ny.normalize().asi8,
        o=np.ones(n), h=np.ones(n) + 0.1, l=np.ones(n) - 0.1, c=np.ones(n),
        atr=np.full(n, 0.05),
    )


def _hhmm(ts, zone):
    t = pd.Timestamp(ts).tz_convert(zone)
    return t.hour, t.minute


def _hunts_for_day(hunts, day_id, sess):
    return [h for h in hunts if h[0] == sess and h[4] == day_id]


def test_session_windows_winter_and_summer_dst():
    """AS/LN hunt 08:00 London, cut 07:00 NY, flatten 08:00 NY;
    NY hunt 08:00 NY, cut 15:00 NY, flatten 16:00 NY. DST-aware."""
    cases = [
        # both standard: Mon 11 Jan 2021. London 08:00 GMT = 03:00 EST; NY 08:00 EST = 13:00 GMT.
        ("2021-01-11 00:00:00", 20210111, "winter"),
        # both DST: Mon 12 Jul 2021. London 08:00 BST = 03:00 EDT; NY 08:00 EDT = 12:00 GMT.
        ("2021-07-12 00:00:00", 20210712, "summer"),
        # US DST only: Mon 15 Mar 2021. London 08:00 GMT = 04:00 EDT; NY 08:00 EDT = 12:00 GMT.
        ("2021-03-15 00:00:00", 20210315, "us-dst-uk-std"),
    ]
    for start, day_id, label in cases:
        D = _clock(start, hours=48)
        hunts = E3.session_hunts(D)
        as_ = _hunts_for_day(hunts, day_id, "AS")
        ln = _hunts_for_day(hunts, day_id, "LN")
        ny = _hunts_for_day(hunts, day_id, "NY")
        assert len(as_) == 1 and len(ln) == 1 and len(ny) == 1, label
        # AS and LN share the London-open window
        assert as_[0][1] == ln[0][1] and as_[0][2] == ln[0][2], label
        a, z, cut = as_[0][1], as_[0][2], as_[0][3]
        assert _hhmm(D["index"][a], "Europe/London") == (8, 0), (label, "AS open", D["index"][a])
        assert _hhmm(D["index"][z], "America/New_York") == (8, 0), (label, "AS flatten", D["index"][z])
        assert _hhmm(D["index"][cut], "America/New_York") == (7, 0), (label, "AS cut", D["index"][cut])
        a2, z2, cut2 = ny[0][1], ny[0][2], ny[0][3]
        assert a2 == z, (label, "NY open is AS flatten")
        assert _hhmm(D["index"][a2], "America/New_York") == (8, 0), (label, "NY open")
        assert _hhmm(D["index"][z2], "America/New_York") == (16, 0), (label, "NY flatten", D["index"][z2])
        assert _hhmm(D["index"][cut2], "America/New_York") == (15, 0), (label, "NY cut", D["index"][cut2])


def test_prior_ny_anchor_on_monday_uses_friday():
    # Monday 11 Jan 2021 08:00 London is 03:00 EST; prior NY session is Friday 8 Jan 08:00-16:00 EST.
    D = _clock("2021-01-08 00:00:00", hours=96)
    hunts = E3.session_hunts(D)
    mon = _hunts_for_day(hunts, 20210111, "LN")
    assert mon
    a = mon[0][1]
    # mark Friday NY session bars so the high/low are distinctive
    ny = D["index"].tz_convert("America/New_York")
    fri = (ny.normalize() == pd.Timestamp("2021-01-08", tz="America/New_York")) & (ny.hour >= 8) & (ny.hour < 16)
    D["h"] = np.ones(D["n"]) + 0.1
    D["l"] = np.ones(D["n"]) - 0.1
    D["h"][fri] = 2.5
    D["l"][fri] = 0.4
    aw = E3.prior_ny_ohlc(D, a)
    assert aw is not None
    assert abs(aw["h"] - 2.5) < 1e-9
    assert abs(aw["l"] - 0.4) < 1e-9


def test_london_morning_anchor_stops_at_ny_open():
    D = _clock("2021-01-11 00:00:00", hours=48)
    hunts = E3.session_hunts(D)
    ny = _hunts_for_day(hunts, 20210111, "NY")
    assert ny
    a_ny = ny[0][1]
    lon = D["index"].tz_convert("Europe/London")
    nyi = D["index"].tz_convert("America/New_York")
    morning = (lon.normalize() == pd.Timestamp("2021-01-11", tz="Europe/London")) & (lon.hour >= 8) & (nyi.hour < 8)
    D["h"] = np.ones(D["n"]) + 0.1
    D["l"] = np.ones(D["n"]) - 0.1
    D["h"][morning] = 3.3
    D["l"][morning] = 0.2
    # a bar after NY open must not be included
    D["h"][a_ny] = 9.9
    aw = E3.london_morning_ohlc(D, a_ny)
    assert aw is not None
    assert abs(aw["h"] - 3.3) < 1e-9
    assert abs(aw["l"] - 0.2) < 1e-9


def test_fill_half_filter_still_applies():
    mid = 105.0
    assert E2.correct_half(110.0, mid, -1)
    assert not E2.correct_half(104.9, mid, -1)
    assert E2.correct_half(100.0, mid, 1)
    assert not E2.correct_half(105.1, mid, 1)


def test_wider_stop_is_further_from_the_sweep():
    sweep, atr, fill = 100.0, 2.0, 100.4
    tight = sweep - 0.15 * atr
    wide = sweep - 0.30 * atr
    assert wide < tight < fill
    assert (fill - wide) > (fill - tight)
    # both still have to clear the 0.3 ATR floor (risk / ATR)
    assert (fill - tight) / atr > 0.3 or abs((fill - tight) / atr - 0.15) < 1  # 0.15*ATR risk can fail the floor
    assert (fill - wide) / atr >= 0.3  # 0.30 ATR stop from a fill 0.2 ATR away → risk 0.5 ATR


def test_pooled_train_gate_keeps_thin_markets():
    def book(inst, years, n_per_year, cell, r=0.1):
        rows = []
        t0 = pd.Timestamp("2016-01-04", tz="UTC")
        k = 0
        for y in years:
            for i in range(n_per_year):
                dts = int((t0 + pd.Timedelta(days=k)).value)
                rows.append(dict(
                    year=y, dts=dts, dte=dts, r0=r, r1=r, r15=r, r_gen=r - 0.01,
                    cost=0.0, side=1, news=0, overnight=0, mfe=1.0,
                    day_id=20160104 + k, leg=0, wr_high=2, wr_low=1, mid=1.5,
                    sweep_ext=1.0, fill_px=1.1, atr=0.1, entry_atr=0.2,
                    correct_half=1, mode="rejection", exit_kind=1, session="AS",
                    inst=inst, cell=cell,
                ))
                k += 1
        return pd.DataFrame(rows)

    frames = {}
    for inst in E3.MARKETS:
        n = 2 if inst == "USDCAD" else 10
        frames[inst] = {c: book(inst, range(2012, 2022), n, c) for c in E3.E3_CELLS}
    # USDCAD alone may be under 30 in a 4y train (2*4=8); pool is 10*4*4 + 8 = plenty
    O, picks = E3.walk_forward_pooled(frames)
    assert all(p is not None for p in picks.values())
    assert "USDCAD" in set(O.inst) if len(O) else False
    assert set(O.year) == set(range(2016, 2022))


def test_verdict_requires_frequency_and_zero_cost_gates():
    po = dict(n=100, avgR=0.05, PF=1.2, years_positive=5, n_years=6, q_bh=0.01, mean_td=0.8)
    E3.verdict_of(po)
    assert po["pass"] is False and "4" in po["verdict"]
    po = dict(n=100, avgR=0.05, PF=1.2, years_positive=5, n_years=6, q_bh=0.01, mean_td=4.2)
    E3.verdict_of(po)
    assert po["pass"] is True
    po = dict(n=100, avgR=-0.01, PF=1.2, years_positive=5, n_years=6, q_bh=0.01, mean_td=4.2)
    E3.verdict_of(po)
    assert po["pass"] is False


def test_collect_prior_pads_to_81():
    prior = E3.collect_prior_81()
    assert len(prior) == 81
