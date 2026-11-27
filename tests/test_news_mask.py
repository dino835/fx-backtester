"""The session-open news tag used a nanosecond window against microsecond asi8 values."""
import numpy as np
import pandas as pd
from fxbt.news import event_window_mask, news_mask_for_instrument, _asi8_ns


def test_asi8_ns_converts_microsecond_index():
    idx = pd.date_range("2016-01-06 12:00", periods=3, freq="5min", tz="UTC")
    # Pandas 2 stores this as datetime64[us, UTC] on this box.
    ns = _asi8_ns(idx)
    assert ns[0] == idx[0].value
    assert ns[0] > 1e17


def test_window_is_thirty_minutes_not_twenty_days():
    # Microsecond-resolution index, the unit combination that produced the bug.
    idx = pd.date_range("2016-01-06 00:00", periods=24 * 12, freq="5min", tz="UTC")
    event = pd.Timestamp("2016-01-06 12:30", tz="UTC")
    m = event_window_mask(idx, [event], before_min=30, after_min=30)
    inside = (idx >= event - pd.Timedelta(minutes=30)) & (idx <= event + pd.Timedelta(minutes=30))
    assert m[inside].all()
    assert not m[~inside].any()
    # A bar two weeks later must be False (the bug tagged a ~20.8 day window).
    later = pd.date_range("2016-01-20 12:00", periods=5, freq="5min", tz="UTC")
    m2 = event_window_mask(later, [event], 30, 30)
    assert not m2.any()


def test_inclusive_edges():
    idx = pd.to_datetime(["2016-01-06 12:00:00", "2016-01-06 13:00:00", "2016-01-06 13:00:01"], utc=True, format="mixed")
    event = pd.Timestamp("2016-01-06 12:30", tz="UTC")
    m = event_window_mask(idx, [event], 30, 30)
    assert m.tolist() == [True, True, False]


def test_news_mask_for_instrument_filters_currency():
    idx = pd.date_range("2016-01-06 12:00", periods=20, freq="5min", tz="UTC")
    cal = pd.DataFrame({
        "time_utc": [pd.Timestamp("2016-01-06 12:20", tz="UTC")],
        "currency": ["EUR"],
        "impact": ["high"],
        "all_day": [False],
    })
    usd = news_mask_for_instrument(idx, "XAUUSD", calendar=cal)
    eur = news_mask_for_instrument(idx, "EURUSD", calendar=cal)
    assert not usd.any()
    assert eur.any()
    assert eur.sum() < len(idx)
