# GBPUSD: session_sweep round3

**Round 3 carry-forward config for GBPUSD** (base + exit=mid, f_twap=2, stop=r2; selected by forward stepwise on 2018-2021). Whole tuning window - IN-SAMPLE for this config; the honest number is the walk-forward OOS in round3.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 73 |
| win_rate | 57.53% |
| profit_factor | 1.046 |
| expectancy_r | 0.017 |
| expectancy_usd | 7.974 |
| avg_win_r | 0.639 |
| avg_loss_r | -0.825 |
| net_pnl | 582.132 |
| total_costs | 1,161.616 |
| sum_r | 1.276 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 100,582.132 |
| total_return | 0.58% |
| cagr | 0.06% |
| max_drawdown | -5.17% |
| max_dd_duration_days | 2706 |
| sharpe | 0.058 |
| sortino | 0.023 |
| trades_per_day | 0.023 |
| calmar | 0.011 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |       10 |      0.500 |           0.700 |         -0.136 |  -684.996 |  -1.357 |          -0.007 |
|   2013 |        7 |      0.429 |           0.618 |         -0.179 |  -626.029 |  -1.251 |          -0.006 |
|   2014 |        3 |      0.333 |           0.123 |         -0.617 |  -912.589 |  -1.852 |          -0.009 |
|   2015 |        8 |      0.500 |           0.333 |         -0.345 | -1347.257 |  -2.763 |          -0.014 |
|   2016 |        7 |      0.429 |           0.655 |         -0.162 |  -552.855 |  -1.137 |          -0.006 |
|   2017 |        7 |      1.000 |         inf     |          0.601 |  2033.332 |   4.205 |           0.021 |
|   2018 |        6 |      0.667 |           3.785 |          0.319 |   939.447 |   1.916 |           0.010 |
|   2019 |        8 |      0.750 |           6.488 |          0.477 |  1897.558 |   3.813 |           0.019 |
|   2020 |       10 |      0.500 |           0.780 |         -0.104 |  -534.593 |  -1.043 |          -0.005 |
|   2021 |        7 |      0.571 |           1.387 |          0.107 |   370.114 |   0.747 |           0.004 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| ny        |       73 |      0.575 |           1.046 |          0.017 |   582.132 |   1.276 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       46 |      0.565 |           1.042 |          0.015 |   332.652 |   0.677 |
| trend          |       27 |      0.593 |           1.054 |          0.022 |   249.480 |   0.599 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       39 |      0.564 |           0.772 |         -0.086 | -1726.205 |  -3.346 |
| low_vol      |       34 |      0.588 |           1.452 |          0.136 |  2308.337 |   4.622 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       25 |      0.520 |           0.781 |         -0.084 | -1080.847 |  -2.096 |
| range/low_vol  |       21 |      0.619 |           1.460 |          0.132 |  1413.499 |   2.773 |
| trend/high_vol |       14 |      0.643 |           0.753 |         -0.089 |  -645.359 |  -1.251 |
| trend/low_vol  |       13 |      0.538 |           1.440 |          0.142 |   894.838 |   1.849 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       39 |      0.692 |           1.862 |          0.216 |  4168.217 |   8.441 |
| short       |       34 |      0.441 |           0.541 |         -0.211 | -3586.085 |  -7.165 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       14 |      0.786 |           3.974 |          0.338 |  2323.671 |   4.738 |
| Monday    |       14 |      0.643 |           1.433 |          0.140 |   994.600 |   1.964 |
| Thursday  |       13 |      0.462 |           0.613 |         -0.159 | -1063.041 |  -2.073 |
| Tuesday   |       16 |      0.438 |           0.628 |         -0.177 | -1401.647 |  -2.825 |
| Wednesday |       16 |      0.562 |           0.912 |         -0.033 |  -271.451 |  -0.527 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| friday_flat   |        3 |      0.333 |           0.727 |         -0.043 |    -70.758 |  -0.130 |
| sl            |       21 |      0.000 |           0.000 |         -1.043 | -10825.735 | -21.903 |
| time_exit     |       12 |      0.333 |           0.857 |         -0.032 |   -225.307 |  -0.383 |
| tp            |       34 |      1.000 |         inf     |          0.656 |  11020.644 |  22.308 |
| trail_or_be   |        3 |      1.000 |         inf     |          0.462 |    683.287 |   1.385 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.031 |       -0.047 |       -0.055 |       0.006 |        0.006 |       0.000 |
| bootstrap |       -0.032 |       -0.066 |       -0.082 |      -0.050 |        0.007 |       0.417 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   ny |   total |
|:-----------------|-----:|--------:|
| no_sweep         | 1029 |    1029 |
| sweep_wrong_side |  684 |     684 |
| no_mss           |  293 |     293 |
| breakout         |  167 |     167 |
| exit_mid         |  159 |     159 |
| no_fvg           |  121 |     121 |
| cost             |   56 |      56 |
| twap             |   48 |      48 |
| target_behind    |   25 |      25 |
| no_bias          |    8 |       8 |
| no_ref_range     |    2 |       2 |

## Limit-order events

| event                  |   ny |
|:-----------------------|-----:|
| blocked_filter         |    2 |
| cancelled_target_first |   69 |
| expired                |   15 |
| filled                 |   73 |
| placed                 |  157 |

![equity](GBPUSD_round3_equity.png)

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