# fx-backtester

Strategy-agnostic, event-driven backtester for FX / multi-asset intraday strategies.
Instruments: **EURUSD, GBPUSD, USDJPY, XAUUSD, SPX500 (S&P 500 CFD), BTCUSD**, 2012 → today (BTC from 2014-01-01).

> Strategies: `session_sweep` - boss's **Session Sweep Strategy** (spec in `/workspace/shared/session-sweep-strategy.md`,
> round-1 results in `reports/session_sweep/round1.md`); `ema_cross` - a placeholder used only to prove the pipeline.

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
  structure.py       fractal swings, swing-structure bias, FVG detection
  plotting.py        annotated candlestick charts of setups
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
Every hold-out run is logged to `reports/holdout_access_log.md`. On GitHub that file is produced only by the manual `holdout` workflow and uploaded as an artifact; it is not committed back.

## Engine rules (no look-ahead)
* Strategy sees bar *i* only after it closes; orders fill at the **open of bar i+1**.
* Stored prices are **bid**; ask = bid + spread. Longs buy at ask/sell at bid; shorts the reverse,
  so long stops trigger on bid lows and short stops on ask highs.
* If stop and target are both touched in one bar, the **stop is assumed first**. Gaps through a level fill at the open.
* Trailing stop / break-even updates use the closed bar and apply from the next bar.
* Supported per signal: market or resting **limit** entry (expiry, cancel-if-target-first; limit fills get no slippage,
  and a stop inside the fill bar's range counts as hit while the target is never credited on the fill bar), absolute or distance stop,
  absolute or R-multiple target, trailing stop (optionally after X R or after a partial), break-even at X R or after a partial,
  partial take-profits at R multiples or prices, time stop (bars) and hard exit time.
* Run-level: risk-%-of-equity sizing with leverage cap, max trades/day, daily loss limit, max open positions,
  entry session windows (UTC), optional close outside session, Friday flat hour, news blackout filter.
* Costs: spread (real/modelled per year-month-hour, else default), commission per $1M notional per side,
  slippage per fill (market orders and stops; limit targets get no slippage). Stress them with
  `spread_mult`, `slippage_mult`, `commission_mult`. JPY-quoted P&L is converted to USD.

## Session Sweep Strategy (boss's)
```bash
.venv/bin/python scripts/run_backtest.py EURUSD --config config/session_sweep.yaml          # spec baseline, tuning window
.venv/bin/python scripts/run_backtest.py XAUUSD --config config/session_sweep.yaml --params '{"atr_mult":1.0}'
.venv/bin/python scripts/plot_examples.py EURUSD --start 2016-01-01 --end 2018-01-01          # annotated M5 charts
.venv/bin/python scripts/session_sweep_round1.py                                             # full round-1 study
```
Every judgment call is a parameter in `SessionSweep.default_params` (documented inline and in round1.md).
Round 2 (`scripts/session_sweep_round2.py`, report `reports/session_sweep/round2.md`) adds switchable exits
(`exit_mode` spec|mid|r1.5|r2 with a 1R partial + break-even), NY-only, a news filter (engine +/-30 min blackout or the
`news_day` filter), the S&P NY session at the 09:30 New York cash open (`ny_open: cash`) and BTC framings
(`clock: utc`, `weekdays_only`, `d1_offset_h`).

### Plug-in confluences (filters and triggers)
`fxbt/confluence.py` holds a registry of named, switchable **filters** (hooks: `session` = once at the session open,
`setup` = once an entry is proposed) and entry **triggers** (what to do after the sweep). Switch them on from params/YAML:
```yaml
strategy:
  name: session_sweep
  params:
    trigger: mss_fvg                        # or {name: mss_fvg, entry_at: mid}
    filters: [news_day, {name: location, range: ref}]
```
A new confluence is one small class with `@register_filter` / `@register_trigger`, a `defaults` dict, an optional
causal `prepare(strat, bars)` and `check(...)` (returns a skip reason or None) / `step(...)`. Skips are journaled
under the returned reason, so every confluence shows up in the per-session funnel automatically.
The research catalog `research/confluences.yaml` plugs in directly: `filters: [{catalog: rsi_extreme, rsi_length: 2}]`
builds the plug-in registered under that id with the catalog's `default_params` plus overrides;
`confluence.catalog_status(confluence.load_catalog())` lists which ids are a plug-in, covered by the core, or pending. The strategy
journals the outcome of every London/NY session (`*_journal.csv`: signal or skip reason) and the engine logs every limit-order
event (placed / filled / expired / cancelled_target_first / blocked_*).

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

## Slow candidates: `trend_d1`

Every intraday family died on costs (stops a few spreads wide). `trend_d1` tests the opposite end: D1 bars, 3 x ATR stops,
holds of weeks. Two candidates with canonical parameters and a pre-registered pass rule: `reports/trend_d1/prereg.md`.

- `config/trend_d1_donchian.yaml` (T1, Donchian-50 breakout with a trailing stop) and `config/trend_d1_tsmom.yaml`
  (T2, sign of the 252-bar return, rolled every 21 bars).
- Overnight financing is now a cost: run-config key `financing_pct_per_year` (default `0`, so every earlier result is
  unchanged). It charges that % per year on open notional, on every position, with no credit for the receiving side.
  In R terms the drag is `rate x days_held / 365 / stop_as_fraction_of_price`, so low-volatility markets pay the most.
- Overnight costs are charged **once**. If a `costs.yaml` profile with per-symbol `swap_long` / `swap_short` is
  applied (`cost_profile:` in the run config), those swap rates are used and `financing_pct_per_year` is forced to 0.
  Otherwise the flat `financing_pct_per_year` is used. The engine raises if both would be charged. `trend_d1` does
  not set `cost_profile`, so it stays on the official 3%/yr flat charge; the runner never applies `active_profile` by
  default. See `fxbt/costs.py` and `config/costs.yaml`.
- `scripts/trend_d1_summary.py` writes a small digest per instrument; `scripts/trend_d1_pool.py` pools them and applies the
  pass rule. The `trend-d1` workflow runs both and prints the verdict on the run summary page.

## GitHub Actions (free tier only)

Private repo on GitHub Free: **2,000 Linux minutes/month** and **500 MB** of Actions storage (artifacts and caches share it). Backtest, data-build, hold-out and test workflows stay `workflow_dispatch` only (no `push` or pull-request trigger). The one approved exception is `live-signals` (`.github/workflows/live_signals.yml`): it runs on a 5-minute cron plus `workflow_dispatch`, posts E3-B **signals only** (no broker, no orders), and commits a small de-dupe state file back. GitHub cron can lag 5–15 minutes, and scheduled workflows auto-disable after 60 days of no repo activity — committing that state (at least daily) avoids the disable. Details: `docs/live_signals.md`. Each workflow has its own concurrency group and will not cancel a run that is already going (a cancel still burns the minutes already used). Every job sets `timeout-minutes`. Runners are `ubuntu-latest` only.

Price data never goes into git. `data/`, `*.parquet`, and `*.tar.zst` are ignored. `build-data` publishes one compressed asset per instrument on a **private Release** (default tag `data-v1`, `--latest=false`). The tag points at a code commit; the bytes live in the release assets. Each asset is the yearly M1 parquet plus the raw cache, so the next run downloads the asset and continues. Pass `refresh_from` (`YYYY-MM-DD`) to drop cached files from that date forward and rebuild them. Assets at or over 1.9 GiB are refused (GitHub's limit is 2 GB).

| Workflow | What it does | Typical minutes |
|---|---|---|
| `build-data` | HistData M1 for EURUSD, GBPUSD, USDJPY, XAUUSD, SPX500; Bitstamp for BTCUSD. Dukascopy hourly spread and the ForexFactory calendar run only after a one-request probe, and stop instead of retrying for hours if the runner is blocked. | 90–180 for a full first build; 8–20 to refresh one instrument. See `scripts/estimate_minutes.md`. |
| `backtest` | Inputs: config file, instruments, `mode=tuning\|walkforward`. Downloads that instrument's release asset (Actions cache keyed by tag + asset id, best effort). Uploads new `md`/`json`/`png` only, `retention-days: 7`. Matrix, `max-parallel: 2`. Never unlocks the hold-out. | 8–15 for one tuning run of the placeholder config. |
| `trend-d1` | Inputs: `instruments` (default the five core markets), `tag`. Runs both `trend_d1` candidates per instrument (matrix, `max-parallel: 2`), then a `pool` job applies the pre-registered rule and writes the verdict to the run summary page. Never unlocks the hold-out. | About 5 per instrument plus 1 for the pool job (estimate, not measured). |
| `holdout` | Same shape, but the confirm box must be exactly `UNLOCK-HOLDOUT`. Only then does the job set `FXBT_HOLDOUT_UNLOCK` and pass `--holdout --unlock-holdout`. The access line, including the run URL, is written to `reports/holdout_access_log.md` and uploaded with the report. `max-parallel: 1`. | 8–15 for one instrument. |
| `tests` | `pytest` on the engine suite. No market data. | 2–4. |
| `live-signals` | Cron every 5 minutes plus manual dispatch. Fetches Yahoo M5/M1/D1, runs frozen E3-B, posts new setups to Telegram. Commits `reports/live_signals/state.json`. Secrets: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`. See `docs/live_signals.md`. | About 1–2 per run (roughly 300–600 minutes/month if it fires all day). |

How to run one: Actions tab → the workflow → Run workflow. For a smoke test use `backtest` with `config/backtest.yaml`, instrument `EURUSD`, mode `tuning`, after `build-data` has published `EURUSD.tar.zst`. Walk-forward's empty grid is the `ema_cross` example (`fast`/`slow`); pass a JSON grid for any other strategy.

If a source blocks GitHub's runners the job fails on the probe (or, for the calendar, after three bad weeks) and says so. Build that piece locally, then re-run `build-data`; it resumes from the asset already on the release. A red `calendar` job does not delete price assets that already uploaded.

What is deliberately off, because it can cost money or blow the free quota:

- Larger runners, macOS, Windows. Linux minutes are 1×; the others multiply.
- Pip caching and a "cache every instrument" bundle. One instrument cache can already be most of the 500 MB. If the cache save is rejected, the backtest still runs from the release download.
- Artifact retention above 7 days, and uploading trade csv or parquet as artifacts.
- Any spending-limit change. These workflows do not raise it. With the account spending limit left at $0, GitHub blocks over-quota use instead of billing. Confirm that in Settings → Billing before the first `build-data`.

Detail and the minute table: `scripts/estimate_minutes.md`.
