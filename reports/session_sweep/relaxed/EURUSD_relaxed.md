# EURUSD: session_sweep relaxed x1.0 costs

**RELAXED DIAGNOSTIC variant (R0)** - judgment filters loosened to get a usable sample; not the spec baseline. Tuning window only (2012-01-01 to 2021-12-31); 2022+ hold-out locked. Costs x1.0.

## Headline

| metric | value |
|---|---|
| trades | 308 |
| win_rate | 35.71% |
| profit_factor | 0.515 |
| expectancy_r | -0.299 |
| expectancy_usd | -120.582 |
| avg_win_r | 0.922 |
| avg_loss_r | -0.977 |
| net_pnl | -37,139.239 |
| total_costs | 5,503.286 |
| sum_r | -92.009 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 62,860.761 |
| total_return | -37.14% |
| cagr | -4.54% |
| max_drawdown | -37.58% |
| max_dd_duration_days | 3612 |
| sharpe | -1.535 |
| sortino | -1.728 |
| trades_per_day | 0.099 |
| calmar | -0.121 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |       27 |      0.333 |           0.457 |         -0.365 | -4841.472 |  -9.847 |          -0.048 |
|   2013 |       34 |      0.412 |           0.597 |         -0.241 | -3867.301 |  -8.209 |          -0.041 |
|   2014 |       29 |      0.379 |           0.578 |         -0.255 | -3348.871 |  -7.393 |          -0.037 |
|   2015 |       35 |      0.229 |           0.338 |         -0.483 | -7173.459 | -16.920 |          -0.082 |
|   2016 |       31 |      0.258 |           0.286 |         -0.533 | -6434.523 | -16.523 |          -0.080 |
|   2017 |       31 |      0.355 |           0.398 |         -0.360 | -4056.497 | -11.160 |          -0.055 |
|   2018 |       37 |      0.459 |           0.973 |         -0.011 |  -184.846 |  -0.398 |          -0.003 |
|   2019 |       27 |      0.370 |           0.495 |         -0.309 | -2888.110 |  -8.349 |          -0.041 |
|   2020 |       30 |      0.333 |           0.543 |         -0.301 | -2992.146 |  -9.015 |          -0.045 |
|   2021 |       27 |      0.444 |           0.693 |         -0.155 | -1352.014 |  -4.194 |          -0.021 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| london    |      146 |      0.336 |           0.490 |         -0.355 | -20648.395 | -51.841 |
| ny        |      162 |      0.377 |           0.543 |         -0.248 | -16490.844 | -40.168 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| range          |      169 |      0.355 |           0.497 |         -0.313 | -20677.805 | -52.815 |
| trend          |      139 |      0.360 |           0.536 |         -0.282 | -16461.435 | -39.194 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| high_vol     |      140 |      0.336 |           0.436 |         -0.344 | -20251.510 | -48.211 |
| low_vol      |      168 |      0.375 |           0.585 |         -0.261 | -16887.729 | -43.798 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| range/high_vol |       63 |      0.286 |           0.290 |         -0.480 | -11925.515 | -30.245 |
| range/low_vol  |      106 |      0.396 |           0.639 |         -0.213 |  -8752.289 | -22.571 |
| trend/high_vol |       77 |      0.377 |           0.564 |         -0.233 |  -8325.995 | -17.967 |
| trend/low_vol  |       62 |      0.339 |           0.504 |         -0.342 |  -8135.439 | -21.227 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| long        |      157 |      0.369 |           0.540 |         -0.276 | -17509.915 | -43.280 |
| short       |      151 |      0.344 |           0.491 |         -0.323 | -19629.324 | -48.729 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| Friday    |       59 |      0.254 |           0.275 |         -0.530 | -12420.218 | -31.293 |
| Monday    |       49 |      0.327 |           0.368 |         -0.428 |  -8408.250 | -20.966 |
| Thursday  |       54 |      0.407 |           0.778 |         -0.103 |  -2657.221 |  -5.545 |
| Tuesday   |       68 |      0.426 |           0.660 |         -0.182 |  -5199.264 | -12.371 |
| Wednesday |       78 |      0.359 |           0.552 |         -0.280 |  -8454.286 | -21.835 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| friday_flat   |       13 |      0.538 |           1.252 |          0.046 |    287.288 |    0.604 |
| sl            |      174 |      0.000 |           0.000 |         -1.058 | -72859.849 | -184.172 |
| time_exit     |       55 |      0.673 |           4.271 |          0.393 |   8452.538 |   21.620 |
| tp            |       38 |      1.000 |         inf     |          1.067 |  15288.191 |   40.552 |
| trail_or_be   |       28 |      1.000 |         inf     |          1.050 |  11692.594 |   29.387 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.377 |       -0.393 |       -0.401 |      -0.371 |       -0.371 |       1.000 |
| bootstrap |       -0.381 |       -0.461 |       -0.490 |      -0.456 |       -0.373 |       1.000 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| sweep_wrong_side |      917 |  778 |    1695 |
| no_sweep         |      569 |  841 |    1410 |
| no_mss           |      391 |  326 |     717 |
| breakout         |      223 |  195 |     418 |
| target_only      |      150 |  159 |     309 |
| runner           |      135 |  128 |     263 |
| cost             |      120 |   49 |     169 |
| no_fvg           |       66 |   90 |     156 |
| no_bias          |       14 |   14 |      28 |
| target_behind    |        3 |   10 |      13 |
| no_ref_range     |        2 |    2 |       4 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |       87 |   67 |
| expired                |       52 |   58 |
| filled                 |      146 |  162 |
| placed                 |      285 |  287 |

![equity](EURUSD_relaxed_equity.png)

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