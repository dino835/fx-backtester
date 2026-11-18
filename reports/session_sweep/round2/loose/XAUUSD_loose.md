# XAUUSD: session_sweep round2 loose

**Round 2, loose track, carry-forward setting `exit=r2|news=skipny|sess=ny|stop=r2`** (chosen on 2018-2021 by the walk-forward rule). Whole tuning window 2012-01-01 to 2021-12-31 - this is IN-SAMPLE for the chosen setting; the honest number is the walk-forward OOS in round2.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 177 |
| win_rate | 52.54% |
| profit_factor | 1.179 |
| expectancy_r | 0.061 |
| expectancy_usd | 30.313 |
| avg_win_r | 0.764 |
| avg_loss_r | -0.718 |
| net_pnl | 5,365.320 |
| total_costs | 1,523.668 |
| sum_r | 10.786 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 105,365.320 |
| total_return | 5.37% |
| cagr | 0.52% |
| max_drawdown | -5.09% |
| max_dd_duration_days | 2535 |
| sharpe | 0.291 |
| sortino | 0.168 |
| trades_per_day | 0.057 |
| calmar | 0.103 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |       19 |      0.316 |           0.434 |         -0.258 | -2439.753 |  -4.910 |          -0.024 |
|   2013 |       17 |      0.353 |           0.539 |         -0.202 | -1676.253 |  -3.440 |          -0.017 |
|   2014 |       15 |      0.467 |           0.866 |         -0.048 |  -357.837 |  -0.720 |          -0.004 |
|   2015 |       25 |      0.640 |           1.778 |          0.224 |  2682.570 |   5.594 |           0.028 |
|   2016 |       15 |      0.467 |           0.795 |         -0.085 |  -637.849 |  -1.277 |          -0.006 |
|   2017 |       17 |      0.588 |           1.540 |          0.156 |  1287.839 |   2.650 |           0.013 |
|   2018 |       11 |      0.636 |           1.445 |          0.110 |   591.073 |   1.205 |           0.006 |
|   2019 |       13 |      0.692 |           2.152 |          0.326 |  2113.523 |   4.237 |           0.021 |
|   2020 |       28 |      0.464 |           1.205 |          0.079 |  1096.693 |   2.212 |           0.011 |
|   2021 |       17 |      0.706 |           2.418 |          0.308 |  2705.315 |   5.234 |           0.026 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| ny        |      177 |      0.525 |           1.179 |          0.061 |  5365.320 |  10.786 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       83 |      0.530 |           1.252 |          0.080 |  3242.798 |   6.641 |
| trend          |       94 |      0.521 |           1.124 |          0.044 |  2122.522 |   4.145 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       77 |      0.584 |           1.498 |          0.153 |  5826.933 |  11.802 |
| low_vol      |      100 |      0.480 |           0.975 |         -0.010 |  -461.613 |  -1.015 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       23 |      0.565 |           1.466 |          0.131 |  1451.638 |   3.023 |
| range/low_vol  |       60 |      0.517 |           1.184 |          0.060 |  1791.160 |   3.619 |
| trend/high_vol |       54 |      0.593 |           1.509 |          0.163 |  4375.295 |   8.779 |
| trend/low_vol  |       40 |      0.425 |           0.735 |         -0.116 | -2252.773 |  -4.634 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       96 |      0.479 |           1.000 |         -0.002 |     8.020 |  -0.145 |
| short       |       81 |      0.580 |           1.416 |          0.135 |  5357.300 |  10.931 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       22 |      0.545 |           1.779 |          0.219 |  2272.910 |   4.828 |
| Monday    |       33 |      0.485 |           0.853 |         -0.062 |  -997.701 |  -2.046 |
| Thursday  |       55 |      0.545 |           1.427 |          0.134 |  3814.166 |   7.391 |
| Tuesday   |       28 |      0.571 |           1.092 |          0.032 |   457.952 |   0.902 |
| Wednesday |       39 |      0.487 |           0.971 |         -0.007 |  -182.006 |  -0.288 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| friday_flat   |       12 |      0.583 |           8.114 |          0.380 |   2256.608 |   4.564 |
| sl            |       50 |      0.000 |           0.000 |         -1.028 | -25552.502 | -51.419 |
| time_exit     |       83 |      0.651 |           3.821 |          0.280 |  11530.951 |  23.281 |
| tp            |       19 |      1.000 |         inf     |          1.482 |  14052.947 |  28.160 |
| trail_or_be   |       13 |      1.000 |         inf     |          0.477 |   3077.316 |   6.200 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.043 |       -0.068 |       -0.077 |       0.054 |        0.054 |       0.000 |
| bootstrap |       -0.044 |       -0.088 |       -0.104 |      -0.045 |        0.055 |       0.172 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   ny |   total |
|:-----------------|-----:|--------:|
| sweep_wrong_side |  845 |     845 |
| no_sweep         |  466 |     466 |
| no_mss           |  310 |     310 |
| news_day         |  307 |     307 |
| exit_r2          |  277 |     277 |
| breakout         |  184 |     184 |
| no_fvg           |  105 |     105 |
| cost             |   72 |      72 |
| no_bias          |   12 |      12 |
| no_ref_range     |    3 |       3 |

## Limit-order events

| event                  |   ny |
|:-----------------------|-----:|
| cancelled_target_first |    8 |
| expired                |   92 |
| filled                 |  177 |
| placed                 |  277 |

![equity](XAUUSD_loose_equity.png)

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