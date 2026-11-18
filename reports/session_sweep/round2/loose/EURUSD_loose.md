# EURUSD: session_sweep round2 loose

**Round 2, loose track, carry-forward setting `exit=mid|news=block30|sess=ny|stop=r2`** (chosen on 2018-2021 by the walk-forward rule). Whole tuning window 2012-01-01 to 2021-12-31 - this is IN-SAMPLE for the chosen setting; the honest number is the walk-forward OOS in round2.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 94 |
| win_rate | 60.64% |
| profit_factor | 0.873 |
| expectancy_r | -0.045 |
| expectancy_usd | -23.143 |
| avg_win_r | 0.541 |
| avg_loss_r | -0.948 |
| net_pnl | -2,175.442 |
| total_costs | 1,822.001 |
| sum_r | -4.253 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 97,824.558 |
| total_return | -2.18% |
| cagr | -0.22% |
| max_drawdown | -5.33% |
| max_dd_duration_days | 3608 |
| sharpe | -0.173 |
| sortino | -0.097 |
| trades_per_day | 0.030 |
| calmar | -0.041 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |       13 |      0.462 |           0.554 |         -0.234 | -1522.327 |  -3.042 |          -0.015 |
|   2013 |       10 |      0.500 |           0.504 |         -0.259 | -1276.990 |  -2.593 |          -0.013 |
|   2014 |        6 |      0.167 |           0.115 |         -0.673 | -1947.932 |  -4.037 |          -0.020 |
|   2015 |        7 |      0.857 |           1.762 |          0.112 |   372.769 |   0.786 |           0.004 |
|   2016 |       10 |      1.000 |         inf     |          0.559 |  2706.835 |   5.593 |           0.028 |
|   2017 |       11 |      0.364 |           0.254 |         -0.430 | -2308.114 |  -4.733 |          -0.023 |
|   2018 |       14 |      0.714 |           2.460 |          0.255 |  1722.957 |   3.576 |           0.018 |
|   2019 |       11 |      0.364 |           0.418 |         -0.393 | -2101.686 |  -4.320 |          -0.022 |
|   2020 |        5 |      1.000 |         inf     |          0.550 |  1320.745 |   2.748 |           0.014 |
|   2021 |        7 |      0.857 |           2.638 |          0.253 |   858.302 |   1.769 |           0.009 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| ny        |       94 |      0.606 |           0.873 |         -0.045 | -2175.442 |  -4.253 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       56 |      0.554 |           0.622 |         -0.156 | -4323.693 |  -8.762 |
| trend          |       38 |      0.684 |           1.381 |          0.119 |  2148.251 |   4.509 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       40 |      0.550 |           0.724 |         -0.108 | -2153.480 |  -4.337 |
| low_vol      |       54 |      0.648 |           0.998 |          0.002 |   -21.962 |   0.084 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       20 |      0.500 |           0.495 |         -0.219 | -2133.747 |  -4.372 |
| range/low_vol  |       36 |      0.583 |           0.697 |         -0.122 | -2189.946 |  -4.390 |
| trend/high_vol |       20 |      0.600 |           0.994 |          0.002 |   -19.733 |   0.035 |
| trend/low_vol  |       18 |      0.778 |           2.054 |          0.249 |  2167.984 |   4.474 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       54 |      0.593 |           0.835 |         -0.058 | -1609.107 |  -3.115 |
| short       |       40 |      0.625 |           0.923 |         -0.028 |  -566.335 |  -1.138 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       16 |      0.438 |           0.397 |         -0.323 | -2498.474 |  -5.170 |
| Monday    |       17 |      0.647 |           0.828 |         -0.062 |  -533.305 |  -1.051 |
| Thursday  |       14 |      0.571 |           0.811 |         -0.073 |  -503.816 |  -1.015 |
| Tuesday   |       21 |      0.571 |           0.810 |         -0.070 |  -777.372 |  -1.471 |
| Wednesday |       26 |      0.731 |           1.693 |          0.171 |  2137.526 |   4.454 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| friday_flat   |        3 |      0.333 |           0.307 |         -0.272 |   -401.214 |  -0.816 |
| sl            |       31 |      0.000 |           0.000 |         -1.053 | -15904.501 | -32.640 |
| time_exit     |       11 |      0.636 |           2.134 |          0.132 |    691.083 |   1.449 |
| tp            |       45 |      1.000 |         inf     |          0.577 |  12571.335 |  25.977 |
| trail_or_be   |        4 |      1.000 |         inf     |          0.444 |    867.855 |   1.776 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.047 |       -0.067 |       -0.077 |      -0.022 |       -0.022 |       1.000 |
| bootstrap |       -0.048 |       -0.094 |       -0.114 |      -0.082 |       -0.020 |       0.715 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   ny |   total |
|:-----------------|-----:|--------:|
| no_sweep         |  841 |     841 |
| sweep_wrong_side |  778 |     778 |
| no_mss           |  326 |     326 |
| exit_mid         |  234 |     234 |
| breakout         |  195 |     195 |
| no_fvg           |  132 |     132 |
| target_behind    |   47 |      47 |
| cost             |   23 |      23 |
| no_bias          |   14 |      14 |
| no_ref_range     |    2 |       2 |

## Limit-order events

| event                  |   ny |
|:-----------------------|-----:|
| blocked_filter         |    6 |
| cancelled_target_first |  125 |
| expired                |    9 |
| filled                 |   94 |
| placed                 |  228 |

![equity](EURUSD_loose_equity.png)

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