# Trend D1 candidates T1 and T2: pre-registration

Written and committed **before either candidate is run on real data**. Each candidate is run once.
Verdicts are mechanical. Any later deviation is reported as a deviation, not silently applied.

## Why this test exists
Every family tested so far traded M5-M30 and was flat by 16:00 NY. All of them died on costs: stops were a few spreads
wide, so spread, slippage and commission ate 0.1-0.2R per trade (see `reports/round4_final_breakdown.md`, section 3).
Nothing slower has been tested: `research/strategies_30.md` holds only ICT, sweep and short-term reversion ideas.

On D1 bars a 3 x ATR stop is about 150 pips on EURUSD, so spread and commission are about 1% of risk.
The cost that takes their place is **overnight financing (swap)**, which the engine did not model until now.
In R terms the drag is `rate x days_held / 365 / stop_as_fraction_of_price`. A 3% rate, a 35-day hold and a 1.65% stop
cost about 0.2R per trade. It is biggest in low-volatility markets (FX) and smallest in volatile ones (BTC, indices).
That is why the financing stress is part of the test and not an afterthought.

## Guards
- Discovery window **2012-01-01 to 2022-01-01** only. The hold-out stays locked. No `--unlock-holdout`.
- Parameters are canonical and fixed before the run. Nothing is fitted on this data, so there is no walk-forward here.
- Markets: the core five, EURUSD, GBPUSD, USDJPY, XAUUSD, SPX500. No BTC, as in the earlier rounds.
  Adding markets later is a new hypothesis and is counted.
- Costs: `config/instruments.yaml` as it stands (spread, slippage, commission), x1.
  D1 bars roll at 22:00 UTC, so entries pay the 22:00 spread (the rollover hour), which is conservative.
- Financing: `financing_pct_per_year: 3.0`, a flat charge on open notional, on every position, with no credit for the
  receiving side. This is a stress, not a measurement. 2012-2021 rates were near zero for most of the sample, so it is
  pessimistic for FX and about right for index/gold CFD longs. Current rates are higher, which matters for the forward test.

## Candidates
| id | config | rule |
|---|---|---|
| T1 | `config/trend_d1_donchian.yaml` | Close above the highest high of the prior 50 D1 bars goes long, close below the lowest low goes short. Fill at the next open. Initial stop 3 x ATR(20), then a trailing stop 3 x ATR(20) behind the best price. One position per market. No re-entry until it is out and a fresh breakout happens. |
| T2 | `config/trend_d1_tsmom.yaml` | Sign of the 252-bar return (time-series momentum). Fill at the next open, initial stop 3 x ATR(20), exit by time after 21 bars, then roll: re-enter at once if the sign still says trade. No signal until 252 bars exist (about January 2013). |

Both use 0.5% risk per trade, `max_open: 1` per market, no session gating and no Friday flat.

## Pass rule (all four must hold, pooled over the five markets, costs x1 and 3% financing)
1. Pooled average R is above 0 (trade-weighted).
2. Pooled total R is above 0 in at least 6 of the calendar years in which the candidate can trade (10 for T1, 9 for T2).
3. At least 3 of the 5 markets have total R above 0.
4. No single market supplies more than 60% of the summed total R of the profitable markets.

Reported, not gating: trades per year, win rate and PF per market, max drawdown, Monte Carlo from the reports, and p
(one-sided t on mean R).

## What a pass means
- Multiple testing: N = 54 earlier candidates (`reports/ignition_prereg/prereg.md`) + 2 here = **56**.
  If the four sensitivity runs below are made, N = 60.
- Power: about 500 trades and an R standard deviation of about 1.3 give a standard error of about 0.06R on the mean.
  Bonferroni significance at N = 56 needs an average R of roughly 0.2 or more. A pass will not reach it.
  **A pass therefore means "not refuted", not "profitable".** Nothing is promoted to live trading.
- The hold-out is already spent (round 4 plus two weaker checks, see `reports/holdout_access_log.md`).
  The next step after a pass is a forward paper test whose start date is set before any result is read, logging the
  broker's real swap rate at each signal, not a model.

## Stage 2 (only after a pass)
Costs x1.5 and financing 6% per year. Gate 1 must still hold. If it does not, the edge depends on cheap carry and is
reported as financing-limited.

## Sensitivity (descriptive only, never used to pick a parameter)
T1 with `entry_n` 20 and 100, T2 with `lookback` 126 and 63. Run them with `--params` and `--tag`, for example:
`python scripts/run_backtest.py EURUSD --config config/trend_d1_donchian.yaml --params '{"entry_n":20}' --tag n20`

## If it fails
The slow trend family is finished on this universe and these costs. Do not add filters or parameters to rescue it.
