# USDJPY: session_sweep relaxed x1.0 costs

**RELAXED DIAGNOSTIC variant (R0)** - judgment filters loosened to get a usable sample; not the spec baseline. Tuning window only (2012-01-01 to 2021-12-31); 2022+ hold-out locked. Costs x1.0.

## Headline

| metric | value |
|---|---|
| trades | 84 |
| win_rate | 35.71% |
| profit_factor | 0.630 |
| expectancy_r | -0.200 |
| expectancy_usd | -97.377 |
| avg_win_r | 0.975 |
| avg_loss_r | -0.854 |
| net_pnl | -8,179.646 |
| total_costs | 1,264.603 |
| sum_r | -16.831 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 91,820.354 |
| total_return | -8.18% |
| cagr | -0.85% |
| max_drawdown | -8.78% |
| max_dd_duration_days | 3119 |
| sharpe | -0.532 |
| sortino | -0.263 |
| trades_per_day | 0.027 |
| calmar | -0.097 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |        3 |      0.667 |           1.011 |          0.005 |     5.524 |   0.015 |           0.000 |
|   2013 |       14 |      0.214 |           0.416 |         -0.326 | -2269.836 |  -4.563 |          -0.023 |
|   2014 |        8 |      0.500 |           0.711 |         -0.126 |  -499.339 |  -1.011 |          -0.005 |
|   2015 |       11 |      0.273 |           0.228 |         -0.515 | -2728.344 |  -5.670 |          -0.028 |
|   2016 |       14 |      0.500 |           1.433 |          0.207 |  1347.978 |   2.899 |           0.014 |
|   2017 |       14 |      0.286 |           0.286 |         -0.532 | -3518.466 |  -7.445 |          -0.037 |
|   2018 |        8 |      0.375 |           1.144 |          0.091 |   316.214 |   0.732 |           0.003 |
|   2019 |        6 |      0.333 |           0.797 |         -0.043 |  -121.960 |  -0.259 |          -0.001 |
|   2020 |        5 |      0.400 |           0.626 |         -0.231 |  -539.007 |  -1.154 |          -0.006 |
|   2021 |        1 |      0.000 |           0.000 |         -0.375 |  -172.411 |  -0.375 |          -0.002 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |       27 |      0.333 |           0.845 |         -0.085 | -1216.877 |  -2.296 |
| ny        |       57 |      0.368 |           0.512 |         -0.255 | -6962.769 | -14.535 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       37 |      0.351 |           0.384 |         -0.358 | -6320.668 | -13.237 |
| trend          |       47 |      0.362 |           0.843 |         -0.076 | -1858.978 |  -3.594 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       51 |      0.294 |           0.505 |         -0.311 | -7691.881 | -15.874 |
| low_vol      |       33 |      0.455 |           0.926 |         -0.029 |  -487.765 |  -0.956 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       18 |      0.167 |           0.166 |         -0.674 | -5787.807 | -12.127 |
| range/low_vol  |       19 |      0.526 |           0.839 |         -0.058 |  -532.861 |  -1.110 |
| trend/high_vol |       33 |      0.364 |           0.778 |         -0.114 | -1904.074 |  -3.748 |
| trend/low_vol  |       14 |      0.357 |           1.014 |          0.011 |    45.096 |   0.154 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       39 |      0.333 |           0.434 |         -0.269 | -5046.488 | -10.489 |
| short       |       45 |      0.378 |           0.763 |         -0.141 | -3133.159 |  -6.341 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       13 |      0.538 |           2.606 |          0.493 |  2998.856 |   6.409 |
| Monday    |       15 |      0.333 |           0.660 |         -0.167 | -1296.727 |  -2.506 |
| Thursday  |       18 |      0.278 |           0.220 |         -0.505 | -4295.507 |  -9.094 |
| Tuesday   |       18 |      0.389 |           0.603 |         -0.219 | -1906.120 |  -3.941 |
| Wednesday |       20 |      0.300 |           0.399 |         -0.385 | -3680.148 |  -7.699 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| friday_flat   |        4 |      0.250 |           0.547 |         -0.085 |   -169.362 |  -0.342 |
| sl            |       40 |      0.000 |           0.000 |         -1.044 | -20045.283 | -41.771 |
| time_exit     |       18 |      0.389 |           1.162 |          0.035 |    274.884 |   0.633 |
| tp            |       14 |      1.000 |         inf     |          1.350 |   9013.161 |  18.893 |
| trail_or_be   |        8 |      1.000 |         inf     |          0.719 |   2746.954 |   5.756 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.096 |       -0.119 |       -0.130 |      -0.082 |       -0.082 |       1.000 |
| bootstrap |       -0.097 |       -0.154 |       -0.179 |      -0.145 |       -0.079 |       0.946 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_sweep         |     1244 |  799 |    2043 |
| sweep_wrong_side |      679 |  809 |    1488 |
| no_mss           |      254 |  311 |     565 |
| cost             |      171 |  208 |     379 |
| breakout         |      138 |  214 |     352 |
| no_fvg           |       38 |   80 |     118 |
| target_only      |       36 |   56 |      92 |
| runner           |       14 |   74 |      88 |
| no_bias          |       14 |   14 |      28 |
| target_behind    |        0 |   25 |      25 |
| no_ref_range     |        2 |    2 |       4 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |        4 |   50 |
| expired                |       19 |   23 |
| filled                 |       27 |   57 |
| placed                 |       50 |  130 |

![equity](USDJPY_relaxed_equity.png)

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