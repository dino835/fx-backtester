# GBPUSD: session_sweep relaxed x1.0 costs

**RELAXED DIAGNOSTIC variant (R0)** - judgment filters loosened to get a usable sample; not the spec baseline. Tuning window only (2012-01-01 to 2021-12-31); 2022+ hold-out locked. Costs x1.0.

## Headline

| metric | value |
|---|---|
| trades | 231 |
| win_rate | 45.45% |
| profit_factor | 0.709 |
| expectancy_r | -0.143 |
| expectancy_usd | -67.068 |
| avg_win_r | 0.803 |
| avg_loss_r | -0.932 |
| net_pnl | -15,492.698 |
| total_costs | 3,677.214 |
| sum_r | -33.090 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 84,507.302 |
| total_return | -15.49% |
| cagr | -1.67% |
| max_drawdown | -17.33% |
| max_dd_duration_days | 3635 |
| sharpe | -0.683 |
| sortino | -0.684 |
| trades_per_day | 0.074 |
| calmar | -0.096 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |       30 |      0.300 |           0.155 |         -0.560 | -8085.983 | -16.809 |          -0.081 |
|   2013 |       23 |      0.565 |           1.685 |          0.241 |  2544.599 |   5.541 |           0.028 |
|   2014 |       17 |      0.294 |           0.331 |         -0.433 | -3426.951 |  -7.355 |          -0.036 |
|   2015 |       30 |      0.600 |           1.050 |          0.021 |   255.295 |   0.618 |           0.003 |
|   2016 |       29 |      0.483 |           0.918 |         -0.039 |  -553.573 |  -1.136 |          -0.006 |
|   2017 |       19 |      0.526 |           0.699 |         -0.138 | -1198.953 |  -2.619 |          -0.013 |
|   2018 |       16 |      0.500 |           1.037 |          0.019 |   115.399 |   0.298 |           0.001 |
|   2019 |       19 |      0.474 |           0.949 |         -0.020 |  -193.811 |  -0.386 |          -0.002 |
|   2020 |       28 |      0.321 |           0.313 |         -0.465 | -5665.276 | -13.020 |          -0.063 |
|   2021 |       20 |      0.500 |           1.188 |          0.089 |   716.557 |   1.777 |           0.009 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |      108 |      0.463 |           0.717 |         -0.154 | -7832.098 | -16.651 |
| ny        |      123 |      0.447 |           0.701 |         -0.134 | -7660.600 | -16.440 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |      152 |      0.467 |           0.739 |         -0.123 | -8846.215 | -18.638 |
| trend          |       79 |      0.430 |           0.656 |         -0.183 | -6646.482 | -14.452 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| high_vol     |      122 |      0.451 |           0.615 |         -0.201 | -11247.498 | -24.524 |
| low_vol      |      109 |      0.459 |           0.824 |         -0.079 |  -4245.200 |  -8.566 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       68 |      0.471 |           0.598 |         -0.199 | -6299.339 | -13.502 |
| range/low_vol  |       84 |      0.464 |           0.861 |         -0.061 | -2546.876 |  -5.137 |
| trend/high_vol |       54 |      0.426 |           0.635 |         -0.204 | -4948.159 | -11.022 |
| trend/low_vol  |       25 |      0.440 |           0.706 |         -0.137 | -1698.324 |  -3.430 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |      114 |      0.482 |           0.752 |         -0.117 | -6006.566 | -13.353 |
| short       |      117 |      0.427 |           0.673 |         -0.169 | -9486.132 | -19.737 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       41 |      0.488 |           0.737 |         -0.106 | -2261.199 |  -4.335 |
| Monday    |       39 |      0.436 |           0.837 |         -0.077 | -1481.022 |  -3.019 |
| Thursday  |       52 |      0.462 |           0.723 |         -0.142 | -3286.696 |  -7.400 |
| Tuesday   |       49 |      0.367 |           0.539 |         -0.267 | -6021.077 | -13.080 |
| Wednesday |       50 |      0.520 |           0.770 |         -0.105 | -2442.704 |  -5.256 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| friday_flat   |       12 |      0.667 |           4.472 |          0.308 |   1607.760 |    3.691 |
| sl            |      104 |      0.000 |           0.000 |         -1.048 | -49491.113 | -109.022 |
| time_exit     |       54 |      0.667 |           3.434 |          0.334 |   8066.258 |   18.052 |
| tp            |       32 |      1.000 |         inf     |          1.060 |  15098.097 |   33.913 |
| trail_or_be   |       29 |      1.000 |         inf     |          0.699 |   9226.301 |   20.275 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.175 |       -0.203 |       -0.218 |      -0.155 |       -0.155 |       1.000 |
| bootstrap |       -0.179 |       -0.270 |       -0.304 |      -0.258 |       -0.160 |       0.987 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| sweep_wrong_side |      936 |  684 |    1620 |
| no_sweep         |      504 | 1029 |    1533 |
| no_mss           |      405 |  293 |     698 |
| breakout         |      230 |  167 |     397 |
| cost             |      206 |  134 |     340 |
| runner           |      124 |   88 |     212 |
| target_only      |      100 |  109 |     209 |
| no_fvg           |       69 |   76 |     145 |
| no_bias          |        8 |    8 |      16 |
| target_behind    |        6 |    2 |       8 |
| no_ref_range     |        2 |    2 |       4 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |       82 |   38 |
| expired                |       34 |   36 |
| filled                 |      108 |  123 |
| placed                 |      224 |  197 |

![equity](GBPUSD_relaxed_equity.png)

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