# GBPUSD: session_sweep round2 loose

**Round 2, loose track, carry-forward setting `exit=mid|news=skipny|sess=ny|stop=r2`** (chosen on 2018-2021 by the walk-forward rule). Whole tuning window 2012-01-01 to 2021-12-31 - this is IN-SAMPLE for the chosen setting; the honest number is the walk-forward OOS in round2.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 74 |
| win_rate | 58.11% |
| profit_factor | 1.017 |
| expectancy_r | 0.008 |
| expectancy_usd | 2.976 |
| avg_win_r | 0.630 |
| avg_loss_r | -0.856 |
| net_pnl | 220.246 |
| total_costs | 1,206.739 |
| sum_r | 0.559 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 100,220.246 |
| total_return | 0.22% |
| cagr | 0.02% |
| max_drawdown | -5.66% |
| max_dd_duration_days | 2706 |
| sharpe | 0.025 |
| sortino | 0.011 |
| trades_per_day | 0.024 |
| calmar | 0.004 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |       10 |      0.500 |           0.700 |         -0.136 |  -684.996 |  -1.357 |          -0.007 |
|   2013 |        6 |      0.500 |           0.910 |         -0.032 |  -100.923 |  -0.193 |          -0.001 |
|   2014 |        3 |      0.333 |           0.123 |         -0.617 |  -917.444 |  -1.852 |          -0.009 |
|   2015 |       10 |      0.400 |           0.220 |         -0.487 | -2371.842 |  -4.867 |          -0.024 |
|   2016 |        7 |      0.571 |           1.278 |          0.093 |   307.628 |   0.652 |           0.003 |
|   2017 |        6 |      1.000 |         inf     |          0.628 |  1825.789 |   3.766 |           0.019 |
|   2018 |        7 |      0.714 |           4.213 |          0.316 |  1086.892 |   2.211 |           0.011 |
|   2019 |        7 |      0.714 |           5.990 |          0.495 |  1727.624 |   3.464 |           0.017 |
|   2020 |       10 |      0.400 |           0.555 |         -0.260 | -1313.658 |  -2.599 |          -0.013 |
|   2021 |        8 |      0.750 |           1.742 |          0.167 |   661.175 |   1.333 |           0.007 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| ny        |       74 |      0.581 |           1.017 |          0.008 |   220.246 |   0.559 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       45 |      0.578 |           1.029 |          0.011 |   231.184 |   0.498 |
| trend          |       29 |      0.586 |           0.998 |          0.002 |   -10.939 |   0.061 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       38 |      0.553 |           0.711 |         -0.120 | -2315.248 |  -4.549 |
| low_vol      |       36 |      0.611 |           1.494 |          0.142 |  2535.493 |   5.108 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       23 |      0.522 |           0.740 |         -0.107 | -1266.247 |  -2.466 |
| range/low_vol  |       22 |      0.636 |           1.484 |          0.135 |  1497.431 |   2.963 |
| trend/high_vol |       15 |      0.600 |           0.664 |         -0.139 | -1049.001 |  -2.083 |
| trend/low_vol  |       14 |      0.571 |           1.511 |          0.153 |  1038.062 |   2.144 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       41 |      0.707 |           1.913 |          0.217 |  4410.370 |   8.908 |
| short       |       33 |      0.424 |           0.495 |         -0.253 | -4190.124 |  -8.350 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       12 |      0.833 |           4.278 |          0.403 |  2364.166 |   4.842 |
| Monday    |       18 |      0.667 |           1.305 |          0.093 |   857.079 |   1.673 |
| Thursday  |       14 |      0.429 |           0.517 |         -0.223 | -1576.327 |  -3.126 |
| Tuesday   |       16 |      0.438 |           0.622 |         -0.179 | -1432.984 |  -2.857 |
| Wednesday |       14 |      0.571 |           1.003 |          0.002 |     8.312 |   0.026 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| friday_flat   |        2 |      0.500 |           0.941 |         -0.005 |    -11.713 |  -0.010 |
| sl            |       22 |      0.000 |           0.000 |         -1.045 | -11360.649 | -22.986 |
| time_exit     |       12 |      0.333 |           0.860 |         -0.032 |   -219.151 |  -0.383 |
| tp            |       35 |      1.000 |         inf     |          0.644 |  11128.713 |  22.554 |
| trail_or_be   |        3 |      1.000 |         inf     |          0.462 |    683.045 |   1.385 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.033 |       -0.050 |       -0.058 |       0.002 |        0.002 |       0.000 |
| bootstrap |       -0.034 |       -0.069 |       -0.090 |      -0.054 |        0.003 |       0.478 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   ny |   total |
|:-----------------|-----:|--------:|
| no_sweep         |  946 |     946 |
| sweep_wrong_side |  598 |     598 |
| news_day         |  311 |     311 |
| no_mss           |  245 |     245 |
| exit_mid         |  158 |     158 |
| breakout         |  141 |     141 |
| no_fvg           |   99 |      99 |
| cost             |   68 |      68 |
| target_behind    |   17 |      17 |
| no_bias          |    7 |       7 |
| no_ref_range     |    2 |       2 |

## Limit-order events

| event                  |   ny |
|:-----------------------|-----:|
| cancelled_target_first |   71 |
| expired                |   13 |
| filled                 |   74 |
| placed                 |  158 |

![equity](GBPUSD_loose_equity.png)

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