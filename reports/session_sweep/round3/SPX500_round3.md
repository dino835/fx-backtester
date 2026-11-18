# SPX500: session_sweep round3

**Round 3 carry-forward config for SPX500** (base + f_adr=late, f_twap=2, stop=r2; selected by forward stepwise on 2018-2021). Whole tuning window - IN-SAMPLE for this config; the honest number is the walk-forward OOS in round3.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 68 |
| win_rate | 63.24% |
| profit_factor | 2.354 |
| expectancy_r | 0.464 |
| expectancy_usd | 248.516 |
| avg_win_r | 1.267 |
| avg_loss_r | -0.918 |
| net_pnl | 16,899.093 |
| total_costs | 0.000 |
| sum_r | 31.527 |
| start | 2012-01-03 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 116,899.093 |
| total_return | 16.90% |
| cagr | 1.57% |
| max_drawdown | -1.83% |
| max_dd_duration_days | 895 |
| sharpe | 0.899 |
| sortino | 0.665 |
| trades_per_day | 0.022 |
| calmar | 0.860 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2013 |        1 |      0.000 |           0.000 |         -1.037 |  -518.387 |  -1.037 |          -0.005 |
|   2014 |        4 |      0.750 |           4.161 |          0.816 |  1625.596 |   3.263 |           0.016 |
|   2015 |        2 |      1.000 |         inf     |          1.365 |  1383.388 |   2.730 |           0.014 |
|   2016 |        5 |      1.000 |         inf     |          0.939 |  2426.700 |   4.696 |           0.024 |
|   2018 |        9 |      0.444 |           0.816 |         -0.102 |  -493.873 |  -0.914 |          -0.005 |
|   2019 |        6 |      0.833 |          11.179 |          0.523 |  1646.180 |   3.139 |           0.016 |
|   2020 |       12 |      0.583 |           3.209 |          0.759 |  4894.049 |   9.110 |           0.046 |
|   2021 |       29 |      0.586 |           1.929 |          0.363 |  5935.440 |  10.539 |           0.053 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |       26 |      0.731 |           3.817 |          0.783 | 11031.272 |  20.354 |
| ny        |       42 |      0.571 |           1.685 |          0.266 |  5867.821 |  11.173 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       42 |      0.690 |           3.320 |          0.658 | 14838.691 |  27.655 |
| trend          |       26 |      0.538 |           1.339 |          0.149 |  2060.402 |   3.871 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       36 |      0.722 |           3.225 |          0.628 | 12176.306 |  22.620 |
| low_vol      |       32 |      0.531 |           1.674 |          0.278 |  4722.787 |   8.906 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       16 |      0.875 |           9.829 |          1.103 |  9592.374 |  17.649 |
| range/low_vol  |       26 |      0.577 |           1.988 |          0.385 |  5246.317 |  10.006 |
| trend/high_vol |       20 |      0.600 |           1.589 |          0.249 |  2583.932 |   4.971 |
| trend/low_vol  |        6 |      0.333 |           0.692 |         -0.183 |  -523.530 |  -1.100 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       43 |      0.558 |           1.595 |          0.236 |  5493.716 |  10.134 |
| short       |       25 |      0.760 |           4.516 |          0.856 | 11405.377 |  21.393 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       13 |      0.692 |           3.584 |          0.664 |  4680.494 |   8.634 |
| Monday    |       12 |      0.750 |           2.994 |          0.548 |  3360.352 |   6.581 |
| Thursday  |       17 |      0.529 |           2.138 |          0.429 |  3899.884 |   7.296 |
| Tuesday   |       16 |      0.500 |           1.155 |          0.073 |   689.113 |   1.172 |
| Wednesday |       10 |      0.800 |           4.797 |          0.784 |  4269.249 |   7.844 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| friday_flat   |        2 |      0.500 |           6.546 |          0.875 |    896.880 |   1.749 |
| sl            |       22 |      0.000 |           0.000 |         -1.022 | -12233.877 | -22.494 |
| time_exit     |        6 |      0.667 |          27.528 |          0.699 |   2299.096 |   4.192 |
| tp            |       14 |      1.000 |         inf     |          1.316 |   9959.626 |  18.426 |
| trail_or_be   |       24 |      1.000 |         inf     |          1.236 |  15977.367 |  29.654 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.020 |       -0.033 |       -0.040 |       0.169 |        0.169 |       0.000 |
| bootstrap |       -0.020 |       -0.035 |       -0.047 |       0.083 |        0.167 |       0.001 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_sweep         |      909 | 1005 |    1914 |
| sweep_wrong_side |      781 |  788 |    1569 |
| no_mss           |      273 |  192 |     465 |
| breakout         |      238 |  195 |     433 |
| cost             |      203 |  108 |     311 |
| no_fvg           |       58 |  113 |     171 |
| twap             |       31 |   67 |      98 |
| runner           |       30 |   49 |      79 |
| target_only      |       23 |   21 |      44 |
| adr              |        8 |   17 |      25 |
| no_bias          |       11 |   12 |      23 |
| no_ref_range     |        6 |    6 |      12 |
| target_behind    |        1 |    5 |       6 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| blocked_filter         |        0 |    2 |
| cancelled_target_first |        6 |   21 |
| expired                |       21 |    5 |
| filled                 |       26 |   42 |
| placed                 |       53 |   68 |

![equity](SPX500_round3_equity.png)

## Run config

```json
{
 "initial_equity": 100000,
 "risk_pct": 0.5,
 "max_leverage": 30,
 "max_trades_per_day": 6,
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
  "enabled": true,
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