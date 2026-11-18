# fx-backtester

Strategy-agnostic, event-driven backtester for FX / multi-asset intraday strategies.
Instruments: **EURUSD, GBPUSD, USDJPY, XAUUSD, SPX500 (S&P 500 CFD), BTCUSD**, 2012 → today (BTC from 2014-01-01).

> The only strategy included (`ema_cross`) is a **placeholder** used to prove the pipeline end to end.
> It is not the strategy that will be researched.

## Layout

```
config/
  instruments.yaml   data source, price scale, spread/commission/slippage defaults per instrument
  backtest.yaml      equity, risk %, max trades/day, sessions, cost stress multipliers, strategy + params, news filter
  validation.yaml    tuning window (2012-2021), LOCKED hold-out (2022 -> today), walk-forward + Monte Carlo settings
fxbt/
  data/histdata.py   HistData.com M1 downloader (FX, gold, S&P 500)         -> data/m1/<NAME>/<YEAR>.parquet
  data/bitstamp.py   Bitstamp public API M1 downloader (BTCUSD)
  data/dukascopy.py  Dukascopy M1 bid/ask downloader (optional) + hourly bid/ask spread model -> data/spread/<NAME>.parquet
  data/store.py      load M1, resample (M5/M15/M30/H1/H4/D1, D1 rolls at 22:00 UTC), attach spread
  data/quality.py    gap / missing-day / bad-tick report
  engine/backtester.py  bar-by-bar engine (Signal, Position, Backtester)
  strategies/        base.py (interface + registry), ema_cross.py (placeholder)
  indicators.py      causal EMA / ATR / ADX / rolling percentile
  sessions.py        UTC session windows (asia 00-07, london 07-12, overlap 12-16, ny 16-21)
  metrics.py         win rate, PF, DD % + duration, expectancy R/$, Sharpe/Sortino, trades/day, breakdowns
  validation.py      hold-out lock, walk-forward, Monte Carlo shuffle/bootstrap, sensitivity sweep
  news.py            economic calendar (ForexFactory) + NewsFilter blackout
  report.py          markdown report + equity/drawdown PNG
  runner.py          config -> data -> strategy -> engine -> metrics glue
scripts/             download.py, patch_gaps.py, resample.py, build_calendar.py, data_quality.py,
                     run_backtest.py, walk_forward.py, sweep.py, monte_carlo.py
reports/             generated reports (committed; small)
data/                market data + caches (git-ignored; rebuild with the scripts)
tests/               engine sanity tests (fills, SL-before-TP, gaps, spread side, partials, hold-out lock)
```

## Setup and run

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/download.py                 # all instruments (resumable; re-run to continue/refresh)
.venv/bin/python scripts/download.py --spread-only   # Dukascopy hourly bid/ask -> spread model (slow when throttled)
.venv/bin/python scripts/patch_gaps.py --years 2023  # fill HistData's 2023 hourly holes from Dukascopy
.venv/bin/python scripts/build_calendar.py           # economic calendar -> data/calendar/economic_calendar.csv
.venv/bin/python scripts/data_quality.py             # -> reports/data_quality.md
.venv/bin/python -m pytest -q tests

.venv/bin/python scripts/run_backtest.py EURUSD GBPUSD          # tuning window, report -> reports/
.venv/bin/python scripts/run_backtest.py EURUSD --params '{"fast":10,"slow":30}' --tag fast
.venv/bin/python scripts/sweep.py EURUSD --grid '{"atr_sl":[1,1.5,2],"tp_r":[1,2,3]}'
.venv/bin/python scripts/walk_forward.py EURUSD --grid '{"fast":[10,20],"slow":[50,100]}'
.venv/bin/python scripts/monte_carlo.py reports/EURUSD_ema_cross_2012_2022_trades.csv
```

### The hold-out is locked
`config/validation.yaml` reserves **2022-01-01 → today**. Any run whose period reaches into it raises
`HoldoutLockedError`. For the single final evaluation, after tuning is frozen:

```bash
FXBT_HOLDOUT_UNLOCK=I_HAVE_FINISHED_TUNING .venv/bin/python scripts/run_backtest.py EURUSD --holdout --unlock-holdout
```
Every hold-out run is logged to `reports/holdout_access_log.md`.

## Engine rules (no look-ahead)
* Strategy sees bar *i* only after it closes; orders fill at the **open of bar i+1**.
* Stored prices are **bid**; ask = bid + spread. Longs buy at ask/sell at bid; shorts the reverse,
  so long stops trigger on bid lows and short stops on ask highs.
* If stop and target are both touched in one bar, the **stop is assumed first**. Gaps through a level fill at the open.
* Trailing stop / break-even updates use the closed bar and apply from the next bar.
* Supported per signal: absolute or distance stop, absolute or R-multiple target, trailing stop
  (optionally after X R), break-even at X R, partial take-profits `[(r, fraction), ...]`, time stop.
* Run-level: risk-%-of-equity sizing with leverage cap, max trades/day, max open positions,
  entry session windows (UTC), optional close outside session, Friday flat hour, news blackout filter.
* Costs: spread (real/modelled per year-month-hour, else default), commission per $1M notional per side,
  slippage per fill (market orders and stops; limit targets get no slippage). Stress them with
  `spread_mult`, `slippage_mult`, `commission_mult`. JPY-quoted P&L is converted to USD.

## Adding a strategy
Create `fxbt/strategies/my_strategy.py`:

```python
from .base import Strategy, register
from ..engine.backtester import Signal
from .. import indicators as I

@register
class MyStrategy(Strategy):
    name = "my_strategy"
    timeframe = "M15"
    default_params = {"atr_sl": 1.5, "tp_r": 2.0}

    def prepare(self, bars):                 # vectorised, CAUSAL indicators only
        f = bars.copy(); f["atr"] = I.atr(f, 14)
        self._atr = f["atr"].to_numpy(); return f

    def on_bar(self, i, feats, ctx):         # called after bar i closes
        if ctx["positions"]: return None
        if <long condition at i>:
            return Signal(+1, sl_dist=self.params["atr_sl"] * self._atr[i], tp_r=self.params["tp_r"],
                          partials=[(1.0, 0.5)], breakeven_r=1.0)
```
Import it in `strategies/base.get()` and set `strategy.name: my_strategy` in `config/backtest.yaml`
(or pass `--config` with a copy). Multi-timeframe: resample inside `prepare` with `fxbt.data.store.resample`,
then **shift the higher-TF series by one bar** before aligning, so you only see completed higher-TF bars.

## News filter
`config/backtest.yaml → news_filter.enabled: true` blocks new entries within `before_min`/`after_min`
of events in `categories` (NFP, CPI, FOMC, ECB, BOE, BOJ) and/or all events of given `impacts`, for the
instrument's currencies (gold, S&P and BTC use USD). Calendar: `data/calendar/economic_calendar.csv`
(UTC; columns time_utc, currency, event, impact, actual, forecast, previous, category). Coverage:
`reports/calendar_coverage.md`. Strategies can also use the calendar directly as a feature.

## Data sources (all free, no account)
| instrument | source | notes |
|---|---|---|
| EURUSD, GBPUSD, USDJPY, XAUUSD | HistData.com M1 bid | timestamps EST without DST → UTC (+5h) |
| SPX500 | HistData.com `SPXUSD` M1 | thinner coverage before 2018 (see data-quality report) |
| BTCUSD | Bitstamp public API M1 | from 2014-01-01; Dukascopy BTC M1 only starts mid-2017 |
| spreads | Dukascopy hourly bid/ask candles | median spread by year/month/hour; falls back to config default |
| 2023 holes | Dukascopy M1 bid | HistData Feb-Jul 2023 miss alternate hours; `patch_gaps.py` fills them |
| calendar | ForexFactory weekly pages | exact unix timestamps → UTC; scraped slowly with a cache |

Dukascopy's datafeed is the ideal single source (true M1 bid+ask) but from this machine it throttles bulk
requests and drops Python TLS handshakes, so it is used for the small jobs only (via `curl`).
