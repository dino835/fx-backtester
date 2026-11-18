# EURUSD: session_sweep round3

**Round 3 carry-forward config for EURUSD** (base + bias=none, f_kz=main, f_rsi=rsi2, lv_orb=True; selected by forward stepwise on 2018-2021). Whole tuning window - IN-SAMPLE for this config; the honest number is the walk-forward OOS in round3.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 77 |
| win_rate | 54.55% |
| profit_factor | 1.064 |
| expectancy_r | 0.028 |
| expectancy_usd | 12.909 |
| avg_win_r | 0.817 |
| avg_loss_r | -0.919 |
| net_pnl | 994.002 |
| total_costs | 1,468.426 |
| sum_r | 2.147 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 100,994.002 |
| total_return | 0.99% |
| cagr | 0.10% |
| max_drawdown | -9.54% |
| max_dd_duration_days | 3607 |
| sharpe | 0.081 |
| sortino | 0.046 |
| trades_per_day | 0.025 |
| calmar | 0.010 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |        9 |      0.556 |           0.625 |         -0.173 |  -782.886 |  -1.556 |          -0.008 |
|   2013 |       13 |      0.231 |           0.222 |         -0.570 | -3623.181 |  -7.411 |          -0.037 |
|   2014 |        6 |      0.167 |           0.055 |         -0.839 | -2381.777 |  -5.032 |          -0.025 |
|   2015 |        7 |      0.429 |           0.543 |         -0.212 |  -692.960 |  -1.481 |          -0.007 |
|   2016 |        5 |      0.600 |           0.942 |         -0.022 |   -55.910 |  -0.111 |          -0.001 |
|   2017 |        4 |      0.750 |           1.577 |          0.157 |   289.002 |   0.630 |           0.003 |
|   2018 |        7 |      1.000 |         inf     |          0.989 |  3257.942 |   6.924 |           0.035 |
|   2019 |        8 |      0.625 |           1.787 |          0.236 |   903.872 |   1.891 |           0.009 |
|   2020 |       10 |      0.700 |           3.668 |          0.483 |  2359.401 |   4.834 |           0.024 |
|   2021 |        8 |      0.625 |           2.349 |          0.433 |  1720.500 |   3.460 |           0.017 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |       35 |      0.571 |           1.502 |          0.202 |  3424.373 |   7.057 |
| ny        |       42 |      0.524 |           0.721 |         -0.117 | -2430.371 |  -4.910 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       46 |      0.609 |           1.188 |          0.075 |  1548.206 |   3.449 |
| trend          |       31 |      0.452 |           0.924 |         -0.042 |  -554.204 |  -1.302 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       36 |      0.583 |           1.297 |          0.122 |  2091.658 |   4.386 |
| low_vol      |       41 |      0.512 |           0.871 |         -0.055 | -1097.656 |  -2.239 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       18 |      0.611 |           1.101 |          0.052 |   365.298 |   0.934 |
| range/low_vol  |       28 |      0.607 |           1.256 |          0.090 |  1182.907 |   2.515 |
| trend/high_vol |       18 |      0.556 |           1.501 |          0.192 |  1726.360 |   3.453 |
| trend/low_vol  |       13 |      0.308 |           0.413 |         -0.366 | -2280.563 |  -4.755 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       38 |      0.553 |           0.901 |         -0.035 |  -788.431 |  -1.341 |
| short       |       39 |      0.538 |           1.236 |          0.089 |  1782.433 |   3.487 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       19 |      0.474 |           0.503 |         -0.266 | -2466.670 |  -5.052 |
| Monday    |       13 |      0.538 |           1.296 |          0.098 |   666.058 |   1.279 |
| Thursday  |       11 |      0.545 |           2.056 |          0.292 |  1536.544 |   3.209 |
| Tuesday   |       15 |      0.533 |           0.959 |         -0.018 |  -143.236 |  -0.270 |
| Wednesday |       19 |      0.632 |           1.415 |          0.157 |  1401.307 |   2.981 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| friday_flat   |        5 |      0.800 |           1.812 |          0.124 |    306.671 |   0.620 |
| sl            |       27 |      0.000 |           0.000 |         -1.055 | -13784.951 | -28.480 |
| time_exit     |       16 |      0.562 |           1.364 |          0.067 |    504.544 |   1.079 |
| tp            |       21 |      1.000 |         inf     |          1.205 |  12249.134 |  25.303 |
| trail_or_be   |        8 |      1.000 |         inf     |          0.453 |   1718.604 |   3.624 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.037 |       -0.057 |       -0.067 |       0.010 |        0.010 |       0.000 |
| bootstrap |       -0.038 |       -0.076 |       -0.094 |      -0.058 |        0.010 |       0.407 |

## Setup journal: outcome of every session (skip reasons)

| reason       |   london |   ny |   total |
|:-------------|---------:|-----:|--------:|
| no_mss       |      843 |  753 |    1596 |
| killzone     |      541 |  547 |    1088 |
| breakout     |      397 |  403 |     800 |
| no_fvg       |      247 |  329 |     576 |
| rsi          |      238 |  235 |     473 |
| no_sweep     |      232 |  239 |     471 |
| exit_r1.5    |       76 |   76 |     152 |
| cost         |       14 |    8 |      22 |
| no_ref_range |        2 |    2 |       4 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| blocked_filter         |        3 |    4 |
| cancelled_target_first |       14 |    8 |
| expired                |       24 |   22 |
| filled                 |       35 |   42 |
| placed                 |       73 |   72 |

![equity](EURUSD_round3_equity.png)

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