# EURUSD: session_sweep round2 spec

**Round 2, spec track, carry-forward setting `exit=r1.5|news=off|sess=both|stop=r1|weekly=veto`** (chosen on 2018-2021 by the walk-forward rule). Whole tuning window 2012-01-01 to 2021-12-31 - this is IN-SAMPLE for the chosen setting; the honest number is the walk-forward OOS in round2.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 10 |
| win_rate | 50.00% |
| profit_factor | 0.725 |
| expectancy_r | -0.145 |
| expectancy_usd | -73.250 |
| avg_win_r | 0.773 |
| avg_loss_r | -1.063 |
| net_pnl | -732.500 |
| total_costs | 271.294 |
| sum_r | -1.447 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 99,267.500 |
| total_return | -0.73% |
| cagr | -0.07% |
| max_drawdown | -1.90% |
| max_dd_duration_days | 1439 |
| sharpe | -0.146 |
| sortino | -0.726 |
| trades_per_day | 0.003 |
| calmar | -0.039 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2013 |        2 |      0.500 |           0.427 |         -0.302 |  -303.108 |  -0.604 |          -0.003 |
|   2014 |        1 |      1.000 |         inf     |          1.368 |   681.971 |   1.368 |           0.007 |
|   2015 |        1 |      1.000 |         inf     |          0.431 |   216.507 |   0.431 |           0.002 |
|   2016 |        1 |      0.000 |           0.000 |         -1.077 |  -541.500 |  -1.077 |          -0.005 |
|   2017 |        1 |      1.000 |         inf     |          1.192 |   596.362 |   1.192 |           0.006 |
|   2018 |        1 |      1.000 |         inf     |          0.419 |   211.027 |   0.419 |           0.002 |
|   2019 |        1 |      0.000 |           0.000 |         -1.063 |  -535.909 |  -1.063 |          -0.005 |
|   2020 |        2 |      0.000 |           0.000 |         -1.057 | -1057.849 |  -2.114 |          -0.011 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |        5 |      0.600 |           0.978 |         -0.009 |   -23.462 |  -0.043 |
| ny        |        5 |      0.400 |           0.557 |         -0.281 |  -709.038 |  -1.404 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |        4 |      0.000 |           0.000 |         -1.067 | -2143.536 |  -4.268 |
| trend          |        6 |      0.833 |           3.708 |          0.470 |  1411.037 |   2.821 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |        6 |      0.667 |           1.582 |          0.211 |   627.675 |   1.264 |
| low_vol      |        4 |      0.250 |           0.143 |         -0.678 | -1360.175 |  -2.711 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |        2 |      0.000 |           0.000 |         -1.073 | -1078.191 |  -2.146 |
| range/low_vol  |        2 |      0.000 |           0.000 |         -1.061 | -1065.345 |  -2.122 |
| trend/high_vol |        4 |      1.000 |         inf     |          0.853 |  1705.867 |   3.411 |
| trend/low_vol  |        2 |      0.500 |           0.434 |         -0.295 |  -294.830 |  -0.589 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |        5 |      0.600 |           0.984 |         -0.007 |   -16.877 |  -0.037 |
| short       |        5 |      0.400 |           0.557 |         -0.282 |  -715.623 |  -1.410 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |        1 |      0.000 |           0.000 |         -1.070 |  -536.691 |  -1.070 |
| Monday    |        2 |      1.000 |         inf     |          0.894 |   892.998 |   1.787 |
| Thursday  |        2 |      1.000 |         inf     |          0.824 |   822.690 |   1.647 |
| Tuesday   |        2 |      0.000 |           0.000 |         -1.061 | -1062.659 |  -2.121 |
| Wednesday |        3 |      0.333 |           0.203 |         -0.563 |  -848.838 |  -1.690 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| sl            |        5 |      0.000 |           0.000 |         -1.063 | -2664.694 |  -5.313 |
| tp            |        2 |      1.000 |         inf     |          1.280 |  1278.333 |   2.560 |
| trail_or_be   |        3 |      1.000 |         inf     |          0.435 |   653.861 |   1.306 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.016 |       -0.024 |       -0.026 |      -0.007 |       -0.007 |       1.000 |
| bootstrap |       -0.017 |       -0.035 |       -0.042 |      -0.030 |       -0.007 |       0.684 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_bias          |     1636 | 1650 |    3286 |
| sweep_wrong_side |      352 |  313 |     665 |
| breakout         |      293 |  237 |     530 |
| no_sweep         |      210 |  303 |     513 |
| location         |       47 |   42 |      89 |
| no_fvg           |       19 |   22 |      41 |
| no_mss           |       17 |    7 |      24 |
| exit_r1.5        |        9 |   11 |      20 |
| cost             |        5 |    5 |      10 |
| no_ref_range     |        2 |    2 |       4 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |        4 |    5 |
| expired                |        0 |    1 |
| filled                 |        5 |    5 |
| placed                 |        9 |   11 |

![equity](EURUSD_spec_equity.png)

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