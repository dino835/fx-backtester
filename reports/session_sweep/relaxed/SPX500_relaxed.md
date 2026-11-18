# SPX500: session_sweep relaxed x1.0 costs

**RELAXED DIAGNOSTIC variant (R0)** - judgment filters loosened to get a usable sample; not the spec baseline. Tuning window only (2012-01-01 to 2021-12-31); 2022+ hold-out locked. Costs x1.0.

## Headline

| metric | value |
|---|---|
| trades | 89 |
| win_rate | 49.44% |
| profit_factor | 1.361 |
| expectancy_r | 0.188 |
| expectancy_usd | 95.574 |
| avg_win_r | 1.407 |
| avg_loss_r | -1.004 |
| net_pnl | 8,506.104 |
| total_costs | 0.000 |
| sum_r | 16.753 |
| start | 2012-01-03 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 108,506.104 |
| total_return | 8.51% |
| cagr | 0.82% |
| max_drawdown | -3.91% |
| max_dd_duration_days | 653 |
| sharpe | 0.399 |
| sortino | 0.329 |
| trades_per_day | 0.029 |
| calmar | 0.210 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |        1 |      0.000 |           0.000 |         -0.486 |  -243.217 |  -0.486 |          -0.002 |
|   2014 |        2 |      0.500 |           1.076 |          0.042 |    39.252 |   0.084 |           0.000 |
|   2015 |        4 |      1.000 |         inf     |          1.314 |  2647.691 |   5.256 |           0.027 |
|   2016 |        6 |      0.833 |           3.439 |          0.425 |  1308.026 |   2.548 |           0.013 |
|   2018 |       15 |      0.400 |           1.043 |          0.030 |   193.075 |   0.445 |           0.002 |
|   2019 |        5 |      0.600 |           0.516 |         -0.198 |  -515.770 |  -0.988 |          -0.005 |
|   2020 |       22 |      0.409 |           1.287 |          0.192 |  2121.612 |   4.222 |           0.021 |
|   2021 |       34 |      0.471 |           1.319 |          0.167 |  2955.435 |   5.673 |           0.028 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |       31 |      0.484 |           1.426 |          0.239 |  3868.116 |   7.398 |
| ny        |       58 |      0.500 |           1.320 |          0.161 |  4637.988 |   9.354 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       50 |      0.520 |           1.664 |          0.314 |  8029.034 |  15.681 |
| trend          |       39 |      0.462 |           1.042 |          0.027 |   477.070 |   1.071 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       50 |      0.560 |           1.560 |          0.262 |  6717.006 |  13.086 |
| low_vol      |       39 |      0.410 |           1.155 |          0.094 |  1789.098 |   3.666 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       16 |      0.688 |           2.830 |          0.586 |  4874.351 |   9.381 |
| range/low_vol  |       34 |      0.441 |           1.335 |          0.185 |  3154.683 |   6.301 |
| trend/high_vol |       34 |      0.500 |           1.197 |          0.109 |  1842.655 |   3.705 |
| trend/low_vol  |        5 |      0.200 |           0.363 |         -0.527 | -1365.585 |  -2.634 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       51 |      0.451 |           1.110 |          0.061 |  1542.725 |   3.122 |
| short       |       38 |      0.553 |           1.730 |          0.359 |  6963.378 |  13.630 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       17 |      0.588 |           2.044 |          0.434 |  3820.891 |   7.373 |
| Monday    |       16 |      0.562 |           1.795 |          0.365 |  2971.072 |   5.834 |
| Thursday  |       21 |      0.381 |           0.963 |         -0.017 |  -237.871 |  -0.349 |
| Tuesday   |       20 |      0.400 |           0.782 |         -0.131 | -1405.423 |  -2.627 |
| Wednesday |       15 |      0.600 |           2.042 |          0.435 |  3357.436 |   6.521 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| friday_flat   |        1 |      0.000 |           0.000 |         -0.486 |   -243.217 |  -0.486 |
| sl            |       42 |      0.000 |           0.000 |         -1.048 | -22967.456 | -43.996 |
| time_exit     |        8 |      0.750 |          11.981 |          0.941 |   3932.842 |   7.529 |
| tp            |       15 |      1.000 |         inf     |          1.486 |  11570.633 |  22.296 |
| trail_or_be   |       23 |      1.000 |         inf     |          1.366 |  16213.302 |  31.410 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.040 |       -0.064 |       -0.077 |       0.085 |        0.085 |       0.000 |
| bootstrap |       -0.041 |       -0.081 |       -0.098 |      -0.027 |        0.088 |       0.110 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_sweep         |      909 | 1005 |    1914 |
| sweep_wrong_side |      781 |  788 |    1569 |
| no_mss           |      273 |  192 |     465 |
| cost             |      256 |  188 |     444 |
| breakout         |      238 |  195 |     433 |
| no_fvg           |       42 |   89 |     131 |
| runner           |       24 |   60 |      84 |
| target_only      |       31 |   38 |      69 |
| no_bias          |       11 |   12 |      23 |
| no_ref_range     |        6 |    4 |      10 |
| target_behind    |        1 |    5 |       6 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |        4 |   32 |
| expired                |       20 |    8 |
| filled                 |       31 |   58 |
| placed                 |       55 |   98 |

![equity](SPX500_relaxed_equity.png)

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
  "params": {
   "bias_strict": false,
   "require_h4": false,
   "weekly_mode": "ignore",
   "max_closes_outside": 99,
   "fib_range": "none",
   "min_rr": 0
  }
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