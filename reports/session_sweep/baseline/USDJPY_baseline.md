# USDJPY: session_sweep baseline x1.0 costs

**Boss's Session Sweep Strategy - round 1, spec baseline (judgment calls at documented defaults).** Tuning window only (2012-01-01 to 2021-12-31); 2022+ hold-out locked. Costs x1.0.

## Headline

| metric | value |
|---|---|
| trades | 1 |
| win_rate | 0.00% |
| profit_factor | 0.000 |
| expectancy_r | -1.038 |
| expectancy_usd | -519.026 |
| avg_win_r | 0.000 |
| avg_loss_r | -1.038 |
| net_pnl | -519.026 |
| total_costs | 14.493 |
| sum_r | -1.038 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 99,480.974 |
| total_return | -0.52% |
| cagr | -0.05% |
| max_drawdown | -1.58% |
| max_dd_duration_days | 1093 |
| sharpe | -0.311 |
| sortino | 0.000 |
| trades_per_day | 0.000 |
| calmar | -0.033 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2019 |        1 |      0.000 |           0.000 |         -1.038 |  -519.026 |  -1.038 |          -0.005 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |        1 |      0.000 |           0.000 |         -1.038 |  -519.026 |  -1.038 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| trend          |        1 |      0.000 |           0.000 |         -1.038 |  -519.026 |  -1.038 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |        1 |      0.000 |           0.000 |         -1.038 |  -519.026 |  -1.038 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| trend/high_vol |        1 |      0.000 |           0.000 |         -1.038 |  -519.026 |  -1.038 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| short       |        1 |      0.000 |           0.000 |         -1.038 |  -519.026 |  -1.038 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Thursday  |        1 |      0.000 |           0.000 |         -1.038 |  -519.026 |  -1.038 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| sl            |        1 |      0.000 |           0.000 |         -1.038 |  -519.026 |  -1.038 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.005 |       -0.005 |       -0.005 |      -0.005 |       -0.005 |       1.000 |
| bootstrap |       -0.005 |       -0.005 |       -0.005 |      -0.005 |       -0.005 |       1.000 |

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
| runner           |        1 |    1 |       2 |
| target_only      |        1 |    0 |       1 |

## Limit-order events

| event   |   london |   ny |
|:--------|---------:|-----:|
| expired |        1 |    1 |
| filled  |        1 |    0 |
| placed  |        2 |    1 |

![equity](USDJPY_baseline_equity.png)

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