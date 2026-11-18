# SPX500: session_sweep round2 loose

**Round 2, loose track, carry-forward setting `anchor=cash|exit=r1.5|news=off|sess=ny|stop=r1`** (chosen on 2018-2021 by the walk-forward rule). Whole tuning window 2012-01-01 to 2021-12-31 - this is IN-SAMPLE for the chosen setting; the honest number is the walk-forward OOS in round2.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 110 |
| win_rate | 46.36% |
| profit_factor | 1.007 |
| expectancy_r | 0.006 |
| expectancy_usd | 1.601 |
| avg_win_r | 0.987 |
| avg_loss_r | -0.842 |
| net_pnl | 176.124 |
| total_costs | 0.000 |
| sum_r | 0.614 |
| start | 2012-01-03 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 100,176.124 |
| total_return | 0.18% |
| cagr | 0.02% |
| max_drawdown | -8.23% |
| max_dd_duration_days | 3377 |
| sharpe | 0.019 |
| sortino | 0.011 |
| trades_per_day | 0.035 |
| calmar | 0.002 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |        1 |      0.000 |           0.000 |         -0.289 |  -144.614 |  -0.289 |          -0.001 |
|   2014 |       14 |      0.286 |           0.417 |         -0.346 | -2402.431 |  -4.841 |          -0.024 |
|   2015 |        8 |      0.250 |           0.400 |         -0.459 | -1785.833 |  -3.675 |          -0.018 |
|   2016 |        8 |      0.250 |           0.215 |         -0.532 | -2021.196 |  -4.256 |          -0.021 |
|   2017 |        3 |      0.000 |           0.000 |         -0.786 | -1100.556 |  -2.359 |          -0.012 |
|   2018 |       11 |      0.636 |           1.610 |          0.231 |  1168.987 |   2.540 |           0.013 |
|   2019 |       15 |      0.467 |           1.265 |          0.089 |   611.866 |   1.329 |           0.007 |
|   2020 |       22 |      0.727 |           3.007 |          0.503 |  5340.690 |  11.076 |           0.057 |
|   2021 |       28 |      0.464 |           1.082 |          0.039 |   509.210 |   1.089 |           0.005 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| ny        |      110 |      0.464 |           1.007 |          0.006 |   176.124 |   0.614 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       66 |      0.424 |           0.867 |         -0.060 | -2005.860 |  -3.962 |
| trend          |       44 |      0.523 |           1.245 |          0.104 |  2181.984 |   4.576 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       65 |      0.492 |           1.051 |          0.027 |   706.340 |   1.735 |
| low_vol      |       45 |      0.422 |           0.948 |         -0.025 |  -530.215 |  -1.121 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       33 |      0.424 |           0.838 |         -0.074 | -1245.277 |  -2.448 |
| range/low_vol  |       33 |      0.424 |           0.897 |         -0.046 |  -760.583 |  -1.514 |
| trend/high_vol |       32 |      0.562 |           1.316 |          0.131 |  1951.617 |   4.183 |
| trend/low_vol  |       12 |      0.417 |           1.084 |          0.033 |   230.367 |   0.393 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       59 |      0.441 |           1.020 |          0.012 |   239.470 |   0.687 |
| short       |       51 |      0.490 |           0.995 |         -0.001 |   -63.346 |  -0.073 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       21 |      0.714 |           2.342 |          0.369 |  3722.543 |   7.747 |
| Monday    |       18 |      0.500 |           1.135 |          0.059 |   548.339 |   1.055 |
| Thursday  |       18 |      0.333 |           0.591 |         -0.217 | -1940.219 |  -3.901 |
| Tuesday   |       26 |      0.462 |           0.965 |         -0.012 |  -184.181 |  -0.308 |
| Wednesday |       27 |      0.333 |           0.723 |         -0.147 | -1970.358 |  -3.980 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| friday_flat   |        8 |      0.875 |           6.431 |          0.453 |   1712.999 |   3.626 |
| sl            |       45 |      0.000 |           0.000 |         -1.025 | -22299.361 | -46.115 |
| time_exit     |       26 |      0.500 |           3.245 |          0.255 |   3167.664 |   6.638 |
| tp            |       28 |      1.000 |         inf     |          1.250 |  16899.869 |  35.000 |
| trail_or_be   |        3 |      1.000 |         inf     |          0.489 |    694.953 |   1.466 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.050 |       -0.077 |       -0.086 |       0.002 |        0.002 |       0.000 |
| bootstrap |       -0.051 |       -0.101 |       -0.124 |      -0.079 |        0.002 |       0.483 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   ny |   total |
|:-----------------|-----:|--------:|
| sweep_wrong_side |  946 |     946 |
| no_sweep         |  427 |     427 |
| no_mss           |  384 |     384 |
| breakout         |  269 |     269 |
| cost             |  244 |     244 |
| exit_r1.5        |  172 |     172 |
| no_fvg           |  118 |     118 |
| no_bias          |   12 |      12 |
| no_ref_range     |    6 |       6 |

## Limit-order events

| event                  |   ny |
|:-----------------------|-----:|
| cancelled_target_first |   22 |
| expired                |   40 |
| filled                 |  110 |
| placed                 |  172 |

![equity](SPX500_loose_equity.png)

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