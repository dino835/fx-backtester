# BTCUSD: session_sweep round3

**Round 3 carry-forward config for BTCUSD** (base + (base); selected by forward stepwise on 2018-2021). Whole tuning window - IN-SAMPLE for this config; the honest number is the walk-forward OOS in round3.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 27 |
| win_rate | 59.26% |
| profit_factor | 1.728 |
| expectancy_r | 0.237 |
| expectancy_usd | 118.730 |
| avg_win_r | 0.953 |
| avg_loss_r | -0.805 |
| net_pnl | 3,205.702 |
| total_costs | 862.280 |
| sum_r | 6.396 |
| start | 2014-01-01 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 103,205.702 |
| total_return | 3.21% |
| cagr | 0.40% |
| max_drawdown | -3.09% |
| max_dd_duration_days | 2579 |
| sharpe | 0.387 |
| sortino | 0.101 |
| trades_per_day | 0.009 |
| calmar | 0.128 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2014 |        6 |      0.500 |           1.197 |          0.037 |   109.295 |   0.222 |           0.001 |
|   2015 |        3 |      0.667 |           1.249 |          0.093 |   137.391 |   0.280 |           0.001 |
|   2016 |        1 |      0.000 |           0.000 |         -1.044 |  -523.042 |  -1.044 |          -0.005 |
|   2017 |        7 |      0.429 |           0.339 |         -0.407 | -1416.192 |  -2.847 |          -0.014 |
|   2018 |        2 |      0.500 |           0.239 |         -0.417 |  -410.911 |  -0.835 |          -0.004 |
|   2021 |        8 |      0.875 |          57.845 |          1.327 |  5309.160 |  10.619 |           0.054 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |       11 |      0.455 |           1.221 |          0.086 |   499.382 |   0.941 |
| ny        |       16 |      0.688 |           2.263 |          0.341 |  2706.319 |   5.455 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |        4 |      1.000 |         inf     |          1.210 |  2404.427 |   4.841 |
| trend          |       23 |      0.522 |           1.182 |          0.068 |   801.274 |   1.555 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       22 |      0.682 |           2.649 |          0.407 |  4462.832 |   8.945 |
| low_vol      |        5 |      0.200 |           0.261 |         -0.510 | -1257.130 |  -2.549 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |        3 |      1.000 |         inf     |          1.316 |  1961.266 |   3.949 |
| range/low_vol  |        1 |      1.000 |         inf     |          0.892 |   443.161 |   0.892 |
| trend/high_vol |       19 |      0.632 |           1.924 |          0.263 |  2501.566 |   4.996 |
| trend/low_vol  |        4 |      0.000 |           0.000 |         -0.860 | -1700.291 |  -3.441 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       14 |      0.500 |           1.004 |          0.002 |    11.924 |   0.030 |
| short       |       13 |      0.692 |           3.210 |          0.490 |  3193.778 |   6.366 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |        6 |      0.833 |           9.532 |          0.999 |  2960.916 |   5.995 |
| Monday    |        3 |      0.667 |           0.694 |         -0.112 |  -164.926 |  -0.337 |
| Thursday  |        3 |      1.000 |         inf     |          1.322 |  1997.596 |   3.967 |
| Tuesday   |        7 |      0.143 |           0.155 |         -0.460 | -1600.967 |  -3.220 |
| Wednesday |        8 |      0.625 |           1.008 |         -0.001 |    13.084 |  -0.010 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| friday_flat   |        5 |      0.800 |           8.255 |          1.021 |  2517.754 |   5.103 |
| sl            |        7 |      0.000 |           0.000 |         -1.081 | -3759.146 |  -7.569 |
| time_exit     |       11 |      0.727 |           8.879 |          0.429 |  2365.459 |   4.718 |
| tp            |        4 |      1.000 |         inf     |          1.036 |  2081.634 |   4.144 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.016 |       -0.026 |       -0.031 |       0.032 |        0.032 |       0.000 |
| bootstrap |       -0.016 |       -0.033 |       -0.046 |      -0.013 |        0.033 |       0.131 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_sweep         |     1204 |  959 |    2163 |
| sweep_wrong_side |      430 |  547 |     977 |
| no_mss           |      170 |  233 |     403 |
| cost             |      105 |  112 |     217 |
| breakout         |       87 |  115 |     202 |
| no_fvg           |       43 |   54 |      97 |
| no_bias          |       28 |   28 |      56 |
| target_only      |       11 |   20 |      31 |
| runner           |        6 |   14 |      20 |
| no_ref_range     |        0 |    1 |       1 |
| target_behind    |        0 |    1 |       1 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |        4 |   10 |
| expired                |        2 |    8 |
| filled                 |       11 |   16 |
| placed                 |       17 |   34 |

![equity](BTCUSD_round3_equity.png)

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