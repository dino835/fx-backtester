# EURUSD: session_sweep baseline x1.0 costs

**Boss's Session Sweep Strategy - round 1, spec baseline (judgment calls at documented defaults).** Tuning window only (2012-01-01 to 2021-12-31); 2022+ hold-out locked. Costs x1.0.

## Headline

| metric | value |
|---|---|
| trades | 7 |
| win_rate | 28.57% |
| profit_factor | 0.470 |
| expectancy_r | -0.405 |
| expectancy_usd | -202.710 |
| avg_win_r | 1.268 |
| avg_loss_r | -1.074 |
| net_pnl | -1,418.967 |
| total_costs | 197.391 |
| sum_r | -2.835 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 98,581.033 |
| total_return | -1.42% |
| cagr | -0.14% |
| max_drawdown | -2.09% |
| max_dd_duration_days | 2480 |
| sharpe | -0.292 |
| sortino | -1.567 |
| trades_per_day | 0.002 |
| calmar | -0.068 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2013 |        2 |      0.500 |           1.440 |          0.237 |   232.788 |   0.474 |           0.002 |
|   2015 |        1 |      0.000 |           0.000 |         -1.077 |  -539.663 |  -1.077 |          -0.005 |
|   2016 |        1 |      0.000 |           0.000 |         -1.077 |  -536.644 |  -1.077 |          -0.005 |
|   2017 |        1 |      1.000 |         inf     |          1.003 |   497.386 |   1.003 |           0.005 |
|   2018 |        1 |      0.000 |           0.000 |         -1.089 |  -542.639 |  -1.089 |          -0.005 |
|   2020 |        1 |      0.000 |           0.000 |         -1.070 |  -530.196 |  -1.070 |          -0.005 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |        4 |      0.500 |           1.170 |          0.096 |   183.304 |   0.382 |
| ny        |        3 |      0.000 |           0.000 |         -1.073 | -1602.271 |  -3.218 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |        3 |      0.000 |           0.000 |         -1.068 | -1596.275 |  -3.205 |
| trend          |        4 |      0.500 |           1.164 |          0.092 |   177.308 |   0.370 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |        5 |      0.200 |           0.231 |         -0.662 | -1651.755 |  -3.309 |
| low_vol      |        2 |      0.500 |           1.440 |          0.237 |   232.788 |   0.474 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |        2 |      0.000 |           0.000 |         -1.073 | -1066.840 |  -2.146 |
| range/low_vol  |        1 |      0.000 |           0.000 |         -1.059 |  -529.436 |  -1.059 |
| trend/high_vol |        3 |      0.333 |           0.460 |         -0.388 |  -584.915 |  -1.163 |
| trend/low_vol  |        1 |      1.000 |         inf     |          1.533 |   762.223 |   1.533 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |        4 |      0.500 |           1.175 |          0.097 |   187.535 |   0.388 |
| short       |        3 |      0.000 |           0.000 |         -1.074 | -1606.502 |  -3.223 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |        1 |      0.000 |           0.000 |         -1.070 |  -530.196 |  -1.070 |
| Monday    |        1 |      0.000 |           0.000 |         -1.089 |  -542.639 |  -1.089 |
| Thursday  |        2 |      1.000 |         inf     |          1.268 |  1259.610 |   2.536 |
| Tuesday   |        1 |      0.000 |           0.000 |         -1.077 |  -536.644 |  -1.077 |
| Wednesday |        2 |      0.000 |           0.000 |         -1.068 | -1069.098 |  -2.136 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| sl            |        5 |      0.000 |           0.000 |         -1.074 | -2678.577 |  -5.371 |
| tp            |        2 |      1.000 |         inf     |          1.268 |  1259.610 |   2.536 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.021 |       -0.027 |       -0.027 |      -0.014 |       -0.014 |       1.000 |
| bootstrap |       -0.021 |       -0.037 |       -0.037 |      -0.037 |       -0.014 |       0.857 |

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
| low_rr           |        5 |    4 |       9 |
| runner           |        3 |    6 |       9 |
| cost             |        3 |    5 |       8 |
| no_ref_range     |        2 |    2 |       4 |
| target_only      |        3 |    1 |       4 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |        1 |    3 |
| expired                |        1 |    1 |
| filled                 |        4 |    3 |
| placed                 |        6 |    7 |

![equity](EURUSD_baseline_equity.png)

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