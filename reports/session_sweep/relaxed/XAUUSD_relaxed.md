# XAUUSD: session_sweep relaxed x1.0 costs

**RELAXED DIAGNOSTIC variant (R0)** - judgment filters loosened to get a usable sample; not the spec baseline. Tuning window only (2012-01-01 to 2021-12-31); 2022+ hold-out locked. Costs x1.0.

## Headline

| metric | value |
|---|---|
| trades | 180 |
| win_rate | 46.11% |
| profit_factor | 0.757 |
| expectancy_r | -0.111 |
| expectancy_usd | -53.846 |
| avg_win_r | 0.787 |
| avg_loss_r | -0.879 |
| net_pnl | -9,692.224 |
| total_costs | 1,673.905 |
| sum_r | -19.978 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 90,307.776 |
| total_return | -9.69% |
| cagr | -1.01% |
| max_drawdown | -10.23% |
| max_dd_duration_days | 3628 |
| sharpe | -0.487 |
| sortino | -0.323 |
| trades_per_day | 0.058 |
| calmar | -0.099 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |       16 |      0.250 |           0.420 |         -0.391 | -3098.784 |  -6.254 |          -0.031 |
|   2013 |       20 |      0.350 |           0.348 |         -0.384 | -3667.854 |  -7.681 |          -0.038 |
|   2014 |       17 |      0.353 |           0.462 |         -0.277 | -2183.045 |  -4.707 |          -0.023 |
|   2015 |       16 |      0.562 |           1.046 |          0.019 |   122.084 |   0.306 |           0.001 |
|   2016 |       16 |      0.562 |           1.291 |          0.125 |   896.799 |   2.007 |           0.010 |
|   2017 |        9 |      0.556 |           0.745 |         -0.115 |  -483.607 |  -1.037 |          -0.005 |
|   2018 |        7 |      0.714 |           1.795 |          0.241 |   767.385 |   1.686 |           0.008 |
|   2019 |       12 |      0.667 |           2.005 |          0.265 |  1469.243 |   3.182 |           0.016 |
|   2020 |       37 |      0.378 |           0.631 |         -0.194 | -3354.672 |  -7.196 |          -0.036 |
|   2021 |       30 |      0.533 |           0.972 |         -0.010 |  -159.772 |  -0.286 |          -0.002 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |       51 |      0.353 |           0.584 |         -0.245 | -5998.352 | -12.478 |
| ny        |      129 |      0.504 |           0.855 |         -0.058 | -3693.872 |  -7.500 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       93 |      0.419 |           0.628 |         -0.186 | -8158.845 | -17.259 |
| trend          |       87 |      0.506 |           0.915 |         -0.031 | -1533.379 |  -2.720 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       85 |      0.506 |           0.947 |         -0.017 |  -906.715 |  -1.421 |
| low_vol      |       95 |      0.421 |           0.613 |         -0.195 | -8785.509 | -18.557 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       30 |      0.433 |           0.929 |         -0.026 |  -449.913 |  -0.795 |
| range/low_vol  |       63 |      0.413 |           0.505 |         -0.261 | -7708.932 | -16.464 |
| trend/high_vol |       55 |      0.545 |           0.958 |         -0.011 |  -456.801 |  -0.627 |
| trend/low_vol  |       32 |      0.438 |           0.849 |         -0.065 | -1076.577 |  -2.093 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       93 |      0.430 |           0.751 |         -0.111 | -5149.643 | -10.324 |
| short       |       87 |      0.494 |           0.764 |         -0.111 | -4542.581 |  -9.654 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       30 |      0.500 |           0.828 |         -0.078 | -1169.308 |  -2.328 |
| Monday    |       30 |      0.400 |           0.641 |         -0.182 | -2593.884 |  -5.457 |
| Thursday  |       48 |      0.438 |           0.652 |         -0.170 | -3874.132 |  -8.156 |
| Tuesday   |       32 |      0.562 |           1.204 |          0.083 |  1195.786 |   2.661 |
| Wednesday |       40 |      0.425 |           0.634 |         -0.167 | -3250.686 |  -6.698 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| friday_flat   |        5 |      0.800 |          28.389 |          0.359 |    852.496 |   1.797 |
| sl            |       79 |      0.000 |           0.000 |         -1.032 | -38161.003 | -81.522 |
| time_exit     |       37 |      0.541 |           3.443 |          0.248 |   4215.889 |   9.192 |
| tp            |       31 |      1.000 |         inf     |          0.998 |  14342.677 |  30.934 |
| trail_or_be   |       28 |      1.000 |         inf     |          0.701 |   9057.718 |  19.619 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.120 |       -0.150 |       -0.162 |      -0.097 |       -0.097 |       1.000 |
| bootstrap |       -0.124 |       -0.200 |       -0.233 |      -0.186 |       -0.098 |       0.936 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| sweep_wrong_side |      694 |  933 |    1627 |
| no_sweep         |     1089 |  496 |    1585 |
| no_mss           |      346 |  369 |     715 |
| breakout         |      136 |  224 |     360 |
| cost             |      161 |  147 |     308 |
| runner           |       42 |  159 |     201 |
| target_only      |       44 |  124 |     168 |
| no_fvg           |       48 |   92 |     140 |
| no_bias          |       14 |   14 |      28 |
| target_behind    |        2 |   20 |      22 |
| no_ref_range     |        3 |    3 |       6 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |       16 |  117 |
| expired                |       19 |   37 |
| filled                 |       51 |  129 |
| placed                 |       86 |  283 |

![equity](XAUUSD_relaxed_equity.png)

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