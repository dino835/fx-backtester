"""Yahoo Finance via yfinance — no account, no API key.

Symbols (tested 1 Dec 2026 from this box):
  EURUSD, GBPUSD, USDJPY, USDCAD: {PAIR}=X  (do not use EUR=X; that series is inverted)
  XAUUSD: GC=F (COMEX gold futures; XAUUSD=X is not listed)

Quirks, also documented in docs/live_signals.md:
  * FX 5-minute bars are typically ~0–5 minutes delayed once the just-closed bar is kept;
    1-minute bars were ~0–15 seconds on the same test.
  * Gold (GC=F) was ~10–15 minutes behind FX and has Globex session gaps.
  * GC=F is a futures contract, not spot XAUUSD (basis can differ).
  * Intraday FX indexes are Europe/London; gold is America/New_York. We convert to UTC.
  * Daily bars include the in-progress day; the E3 D1 filter uses only completed days.
  * Intraday history is capped by Yahoo (about 7 days of 1-minute, 60 days of 5-minute).
  * Yahoo mid/last prices, not a broker bid/ask book.
"""
from __future__ import annotations
import pandas as pd
from .source import DataSource, LiveBars, to_utc_ohlc, drop_incomplete, weekdays_only

YAHOO_SYMBOLS = {
    "EURUSD": "EURUSD=X",
    "GBPUSD": "GBPUSD=X",
    "USDJPY": "USDJPY=X",
    "USDCAD": "USDCAD=X",
    "XAUUSD": "GC=F",
}

DELAY_NOTE = (
    "Yahoo Finance via yfinance (no account). FX {PAIR}=X: just-closed M5 typically "
    "0–5 minutes delayed; M1 was near-live (~seconds) when tested. Gold uses COMEX "
    "futures GC=F (XAUUSD=X is not listed), often 10–15 minutes behind, with session "
    "gaps and a futures-vs-spot basis. Intraday stamps are converted from Europe/London "
    "(FX) or America/New_York (gold) to UTC."
)


class YahooSource(DataSource):
    name = "yahoo"
    delay_note = DELAY_NOTE

    def fetch(self, inst: str, now=None) -> LiveBars:
        import yfinance as yf  # imported here so unit tests need no yfinance
        if inst not in YAHOO_SYMBOLS:
            raise KeyError(f"no Yahoo symbol mapped for {inst}")
        sym = YAHOO_SYMBOLS[inst]
        t = yf.Ticker(sym)
        def hist(period, interval):
            df = t.history(period=period, interval=interval, auto_adjust=False, actions=False)
            return to_utc_ohlc(df)

        m5 = weekdays_only(drop_incomplete(hist("60d", "5m"), "5min", now))
        m1 = weekdays_only(drop_incomplete(hist("7d", "1m"), "1min", now))
        d1 = to_utc_ohlc(hist("2y", "1d"))  # keep the in-progress day; EMA uses completed bars
        if m5 is None or len(m5) < 40:
            raise RuntimeError(f"{inst} ({sym}): not enough Yahoo M5 bars")
        if m1 is None or len(m1) < 10:
            # fall back: treat M5 as the fill path (next M5 open)
            m1 = m5.copy()
        if d1 is None or len(d1) < 200:
            raise RuntimeError(f"{inst} ({sym}): not enough Yahoo D1 bars for EMA200")
        return LiveBars(inst=inst, m5=m5, m1=m1, d1=d1, source=self.name, delay_note=self.delay_note)
