# USDJPY: session_sweep round3

**Round 3 carry-forward config for USDJPY** (base + lv_pd=True, stop=r1; selected by forward stepwise on 2018-2021). Whole tuning window - IN-SAMPLE for this config; the honest number is the walk-forward OOS in round3.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 129 |
| win_rate | 43.41% |
| profit_factor | 0.738 |
| expectancy_r | -0.114 |
| expectancy_usd | -55.980 |
| avg_win_r | 0.755 |
| avg_loss_r | -0.781 |
| net_pnl | -7,221.476 |
| total_costs | 1,886.525 |
| sum_r | -14.745 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 92,778.524 |
| total_return | -7.22% |
| cagr | -0.75% |
| max_drawdown | -9.98% |
| max_dd_duration_days | 3038 |
| sharpe | -0.464 |
| sortino | -0.215 |
| trades_per_day | 0.041 |
| calmar | -0.075 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |        3 |      0.667 |           1.933 |          0.329 |   490.178 |   0.986 |           0.005 |
|   2013 |       18 |      0.389 |           0.812 |         -0.081 |  -752.099 |  -1.465 |          -0.007 |
|   2014 |       13 |      0.462 |           0.723 |         -0.106 |  -695.905 |  -1.381 |          -0.007 |
|   2015 |       19 |      0.474 |           0.533 |         -0.231 | -2171.954 |  -4.398 |          -0.022 |
|   2016 |       20 |      0.450 |           1.014 |          0.008 |    56.392 |   0.158 |           0.001 |
|   2017 |       21 |      0.238 |           0.355 |         -0.462 | -4617.936 |  -9.709 |          -0.048 |
|   2018 |       11 |      0.545 |           0.805 |         -0.082 |  -424.004 |  -0.900 |          -0.005 |
|   2019 |       11 |      0.455 |           1.823 |          0.133 |   667.150 |   1.458 |           0.007 |
|   2020 |        8 |      0.500 |           0.990 |         -0.002 |   -16.069 |  -0.018 |          -0.000 |
|   2021 |        5 |      0.600 |           2.220 |          0.105 |   242.772 |   0.526 |           0.003 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |       36 |      0.417 |           0.880 |         -0.053 | -1034.154 |  -1.904 |
| ny        |       93 |      0.441 |           0.675 |         -0.138 | -6187.322 | -12.841 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       64 |      0.453 |           0.744 |         -0.113 | -3437.821 |  -7.215 |
| trend          |       65 |      0.415 |           0.733 |         -0.116 | -3783.655 |  -7.530 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       75 |      0.373 |           0.561 |         -0.225 | -8183.694 | -16.858 |
| low_vol      |       54 |      0.519 |           1.107 |          0.039 |   962.218 |   2.113 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       28 |      0.321 |           0.364 |         -0.394 | -5285.267 | -11.038 |
| range/low_vol  |       36 |      0.556 |           1.360 |          0.106 |  1847.446 |   3.823 |
| trend/high_vol |       47 |      0.404 |           0.720 |         -0.124 | -2898.427 |  -5.819 |
| trend/low_vol  |       18 |      0.444 |           0.769 |         -0.095 |  -885.228 |  -1.710 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       64 |      0.484 |           0.953 |         -0.014 |  -510.432 |  -0.917 |
| short       |       65 |      0.385 |           0.597 |         -0.213 | -6711.044 | -13.828 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       26 |      0.577 |           1.628 |          0.147 |  1810.732 |   3.833 |
| Monday    |       23 |      0.348 |           0.604 |         -0.206 | -2399.066 |  -4.741 |
| Thursday  |       27 |      0.444 |           0.807 |         -0.089 | -1084.819 |  -2.403 |
| Tuesday   |       25 |      0.360 |           0.595 |         -0.193 | -2370.777 |  -4.819 |
| Wednesday |       28 |      0.429 |           0.558 |         -0.236 | -3177.547 |  -6.614 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| friday_flat   |       13 |      0.462 |           0.599 |         -0.054 |   -345.440 |  -0.703 |
| sl            |       48 |      0.000 |           0.000 |         -1.044 | -24250.640 | -50.102 |
| time_exit     |       38 |      0.526 |           1.779 |          0.106 |   1941.785 |   4.011 |
| tp            |       24 |      1.000 |         inf     |          1.220 |  14086.016 |  29.269 |
| trail_or_be   |        6 |      1.000 |         inf     |          0.463 |   1346.803 |   2.779 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.091 |       -0.115 |       -0.125 |      -0.072 |       -0.072 |       1.000 |
| bootstrap |       -0.091 |       -0.154 |       -0.180 |      -0.141 |       -0.069 |       0.927 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_sweep         |      997 |  629 |    1626 |
| sweep_wrong_side |      651 |  711 |    1362 |
| no_mss           |      303 |  361 |     664 |
| cost             |      251 |  290 |     541 |
| breakout         |      243 |  292 |     535 |
| exit_r1.5        |       62 |  186 |     248 |
| no_fvg           |       67 |  107 |     174 |
| no_bias          |       14 |   14 |      28 |
| no_ref_range     |        2 |    2 |       4 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| blocked_filter         |        0 |   11 |
| blocked_max_open       |        0 |    2 |
| cancelled_target_first |       10 |   21 |
| expired                |       16 |   59 |
| filled                 |       36 |   93 |
| placed                 |       62 |  175 |

![equity](USDJPY_round3_equity.png)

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