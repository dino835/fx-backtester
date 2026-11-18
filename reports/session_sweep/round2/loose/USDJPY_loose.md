# USDJPY: session_sweep round2 loose

**Round 2, loose track, carry-forward setting `exit=mid|news=off|sess=both|stop=r1`** (chosen on 2018-2021 by the walk-forward rule). Whole tuning window 2012-01-01 to 2021-12-31 - this is IN-SAMPLE for the chosen setting; the honest number is the walk-forward OOS in round2.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 47 |
| win_rate | 51.06% |
| profit_factor | 0.716 |
| expectancy_r | -0.122 |
| expectancy_usd | -61.024 |
| avg_win_r | 0.623 |
| avg_loss_r | -0.899 |
| net_pnl | -2,868.145 |
| total_costs | 737.260 |
| sum_r | -5.733 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 97,131.855 |
| total_return | -2.87% |
| cagr | -0.29% |
| max_drawdown | -5.38% |
| max_dd_duration_days | 3567 |
| sharpe | -0.302 |
| sortino | -0.104 |
| trades_per_day | 0.015 |
| calmar | -0.054 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |        1 |      0.000 |           0.000 |         -1.051 |  -525.581 |  -1.051 |          -0.005 |
|   2013 |        9 |      0.333 |           0.194 |         -0.398 | -1772.529 |  -3.584 |          -0.018 |
|   2014 |        6 |      0.500 |           0.730 |         -0.111 |  -328.403 |  -0.664 |          -0.003 |
|   2015 |        5 |      0.400 |           0.179 |         -0.359 |  -872.760 |  -1.795 |          -0.009 |
|   2016 |        8 |      0.750 |           2.165 |          0.312 |  1201.873 |   2.492 |           0.012 |
|   2017 |        8 |      0.250 |           0.176 |         -0.651 | -2518.411 |  -5.205 |          -0.026 |
|   2018 |        5 |      0.600 |           1.141 |          0.062 |   141.482 |   0.308 |           0.001 |
|   2019 |        3 |      1.000 |         inf     |          0.579 |   829.179 |   1.738 |           0.009 |
|   2020 |        2 |      1.000 |         inf     |          1.014 |   977.005 |   2.027 |           0.010 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |       20 |      0.600 |           1.249 |          0.098 |   903.257 |   1.966 |
| ny        |       27 |      0.444 |           0.416 |         -0.285 | -3771.402 |  -7.699 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       15 |      0.400 |           0.261 |         -0.435 | -3178.357 |  -6.523 |
| trend          |       32 |      0.562 |           1.054 |          0.025 |   310.212 |   0.790 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       33 |      0.515 |           0.796 |         -0.089 | -1485.417 |  -2.950 |
| low_vol      |       14 |      0.500 |           0.510 |         -0.199 | -1382.728 |  -2.783 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |        9 |      0.222 |           0.192 |         -0.661 | -2887.439 |  -5.947 |
| range/low_vol  |        6 |      0.667 |           0.600 |         -0.096 |  -290.918 |  -0.576 |
| trend/high_vol |       24 |      0.625 |           1.379 |          0.125 |  1402.022 |   2.997 |
| trend/low_vol  |        8 |      0.375 |           0.479 |         -0.276 | -1091.810 |  -2.207 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       23 |      0.478 |           0.622 |         -0.148 | -1694.266 |  -3.401 |
| short       |       24 |      0.542 |           0.791 |         -0.097 | -1173.879 |  -2.332 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |        9 |      0.667 |           2.241 |          0.233 |   993.268 |   2.101 |
| Monday    |        7 |      0.571 |           0.737 |         -0.112 |  -411.005 |  -0.787 |
| Thursday  |       10 |      0.600 |           1.041 |          0.019 |    83.056 |   0.185 |
| Tuesday   |       11 |      0.364 |           0.320 |         -0.393 | -2109.554 |  -4.327 |
| Wednesday |       10 |      0.400 |           0.450 |         -0.291 | -1423.910 |  -2.905 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| friday_flat   |        2 |      0.000 |           0.000 |         -0.287 |  -280.351 |  -0.574 |
| sl            |       19 |      0.000 |           0.000 |         -1.048 | -9714.184 | -19.912 |
| time_exit     |        4 |      0.500 |           5.546 |          0.226 |   439.293 |   0.903 |
| tp            |       21 |      1.000 |         inf     |          0.638 |  6460.892 |  13.391 |
| trail_or_be   |        1 |      1.000 |         inf     |          0.459 |   226.205 |   0.459 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.043 |       -0.058 |       -0.066 |      -0.029 |       -0.029 |       1.000 |
| bootstrap |       -0.044 |       -0.080 |       -0.092 |      -0.073 |       -0.027 |       0.833 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_sweep         |     1244 |  799 |    2043 |
| sweep_wrong_side |      679 |  809 |    1488 |
| no_mss           |      254 |  311 |     565 |
| cost             |      170 |  200 |     370 |
| breakout         |      138 |  214 |     352 |
| exit_mid         |       48 |   95 |     143 |
| no_fvg           |       38 |   80 |     118 |
| target_behind    |        3 |   68 |      71 |
| no_bias          |       14 |   14 |      28 |
| no_ref_range     |        2 |    2 |       4 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |       21 |   62 |
| expired                |        7 |    6 |
| filled                 |       20 |   27 |
| placed                 |       48 |   95 |

![equity](USDJPY_loose_equity.png)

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