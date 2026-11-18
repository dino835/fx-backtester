# USDJPY: session_sweep round2 spec

**Round 2, spec track, carry-forward setting `exit=r1.5|news=off|sess=both|stop=r1|weekly=veto`** (chosen on 2018-2021 by the walk-forward rule). Whole tuning window 2012-01-01 to 2021-12-31 - this is IN-SAMPLE for the chosen setting; the honest number is the walk-forward OOS in round2.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 1 |
| win_rate | 100.00% |
| profit_factor | inf |
| expectancy_r | 1.225 |
| expectancy_usd | 612.475 |
| avg_win_r | 1.225 |
| avg_loss_r | 0.000 |
| net_pnl | 612.475 |
| total_costs | 14.493 |
| sum_r | 1.225 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 100,612.475 |
| total_return | 0.61% |
| cagr | 0.06% |
| max_drawdown | -0.85% |
| max_dd_duration_days | 0 |
| sharpe | 0.311 |
| sortino | 0.000 |
| trades_per_day | 0.000 |
| calmar | 0.072 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2019 |        1 |      1.000 |             inf |          1.225 |   612.475 |   1.225 |           0.006 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |        1 |      1.000 |             inf |          1.225 |   612.475 |   1.225 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| trend          |        1 |      1.000 |             inf |          1.225 |   612.475 |   1.225 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |        1 |      1.000 |             inf |          1.225 |   612.475 |   1.225 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| trend/high_vol |        1 |      1.000 |             inf |          1.225 |   612.475 |   1.225 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| short       |        1 |      1.000 |             inf |          1.225 |   612.475 |   1.225 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Thursday  |        1 |      1.000 |             inf |          1.225 |   612.475 |   1.225 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| tp            |        1 |      1.000 |             inf |          1.225 |   612.475 |   1.225 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |        0.000 |        0.000 |        0.000 |       0.006 |        0.006 |       0.000 |
| bootstrap |        0.000 |        0.000 |        0.000 |       0.006 |        0.006 |       0.000 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_bias          |     1756 | 1756 |    3512 |
| no_sweep         |      409 |  271 |     680 |
| sweep_wrong_side |      239 |  270 |     509 |
| breakout         |      132 |  218 |     350 |
| location         |       28 |   46 |      74 |
| no_mss           |       11 |    9 |      20 |
| no_fvg           |        3 |   16 |      19 |
| cost             |        8 |    3 |      11 |
| no_ref_range     |        2 |    2 |       4 |
| exit_r1.5        |        2 |    1 |       3 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |        1 |    1 |
| filled                 |        1 |    0 |
| placed                 |        2 |    1 |

![equity](USDJPY_spec_equity.png)

## Run config

```json
{
 "initial_equity": 100000,
 "risk_pct": 0.5,
 "max_leverage": 30,
 "max_trades_per_day": 2,
 "max_open": 1,
 "daily_loss_limit_pct": 1.0,
 "sessions": null,
 "session_defs": {},
 "close_outside_session": false,
 "flat_on_friday_utc_hour": 20,
 "spread_mult": 1.0,
 "slippage_mult": 1.0,
 "commission_mult": 1.0,
 "regime_tf": "D1",
 "strategy": {
  "name": "session_sweep",
  "timeframe": "M5",
  "params": {}
 },
 "news_filter": {
  "enabled": false,
  "categories": [
   "NFP",
   "CPI",
   "FOMC",
   "ECB",
   "BOE",
   "BOJ"
  ],
  "impacts": [],
  "before_min": 30,
  "after_min": 30
 }
}
```