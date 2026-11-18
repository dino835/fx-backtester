# BTCUSD: session_sweep round2 loose

**Round 2, loose track, carry-forward setting `exit=r2|frame=fx|news=off|sess=both|stop=r1`** (chosen on 2018-2021 by the walk-forward rule). Whole tuning window 2014-01-01 to 2021-12-31 - this is IN-SAMPLE for the chosen setting; the honest number is the walk-forward OOS in round2.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 28 |
| win_rate | 60.71% |
| profit_factor | 1.504 |
| expectancy_r | 0.159 |
| expectancy_usd | 79.456 |
| avg_win_r | 0.783 |
| avg_loss_r | -0.805 |
| net_pnl | 2,224.760 |
| total_costs | 899.871 |
| sum_r | 4.457 |
| start | 2014-01-01 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 102,224.760 |
| total_return | 2.22% |
| cagr | 0.28% |
| max_drawdown | -3.05% |
| max_dd_duration_days | 2606 |
| sharpe | 0.331 |
| sortino | 0.070 |
| trades_per_day | 0.010 |
| calmar | 0.090 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2014 |        6 |      0.500 |           1.351 |          0.065 |   194.493 |   0.392 |           0.002 |
|   2015 |        4 |      0.750 |           1.264 |          0.074 |   146.200 |   0.297 |           0.001 |
|   2016 |        1 |      0.000 |           0.000 |         -1.044 |  -523.532 |  -1.044 |          -0.005 |
|   2017 |        7 |      0.429 |           0.504 |         -0.304 | -1064.904 |  -2.128 |          -0.011 |
|   2018 |        2 |      0.500 |           0.239 |         -0.417 |  -412.770 |  -0.835 |          -0.004 |
|   2021 |        8 |      0.875 |          42.628 |          0.972 |  3885.273 |   7.774 |           0.040 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |       11 |      0.455 |           0.989 |         -0.008 |   -23.858 |  -0.085 |
| ny        |       17 |      0.706 |           2.047 |          0.267 |  2248.618 |   4.542 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |        4 |      1.000 |         inf     |          0.921 |  1825.435 |   3.683 |
| trend          |       24 |      0.542 |           1.091 |          0.032 |   399.325 |   0.774 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       22 |      0.682 |           2.296 |          0.321 |  3512.168 |   7.064 |
| low_vol      |        6 |      0.333 |           0.244 |         -0.434 | -1287.408 |  -2.606 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |        3 |      1.000 |         inf     |          0.955 |  1419.680 |   2.865 |
| range/low_vol  |        1 |      1.000 |         inf     |          0.818 |   405.755 |   0.818 |
| trend/high_vol |       19 |      0.632 |           1.772 |          0.221 |  2092.488 |   4.198 |
| trend/low_vol  |        5 |      0.200 |           0.005 |         -0.685 | -1693.163 |  -3.424 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       15 |      0.533 |           0.921 |         -0.030 |  -235.000 |  -0.449 |
| short       |       13 |      0.692 |           2.698 |          0.377 |  2459.759 |   4.906 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |        6 |      0.833 |           6.599 |          0.655 |  1944.676 |   3.933 |
| Monday    |        3 |      0.667 |           1.297 |          0.109 |   160.069 |   0.326 |
| Thursday  |        3 |      1.000 |         inf     |          0.937 |  1409.499 |   2.812 |
| Tuesday   |        8 |      0.250 |           0.159 |         -0.400 | -1595.997 |  -3.202 |
| Wednesday |        8 |      0.625 |           1.188 |          0.074 |   306.512 |   0.590 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| friday_flat   |        4 |      0.750 |           2.536 |          0.270 |   533.386 |   1.081 |
| sl            |        7 |      0.000 |           0.000 |         -1.081 | -3764.757 |  -7.569 |
| time_exit     |       12 |      0.750 |           8.945 |          0.400 |  2385.896 |   4.798 |
| tp            |        4 |      1.000 |         inf     |          1.423 |  2841.718 |   5.692 |
| trail_or_be   |        1 |      1.000 |         inf     |          0.455 |   228.517 |   0.455 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.016 |       -0.025 |       -0.029 |       0.022 |        0.022 |       0.000 |
| bootstrap |       -0.016 |       -0.033 |       -0.046 |      -0.016 |        0.022 |       0.175 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_sweep         |     1204 |  959 |    2163 |
| sweep_wrong_side |      430 |  547 |     977 |
| no_mss           |      170 |  233 |     403 |
| cost             |      105 |  113 |     218 |
| breakout         |       87 |  115 |     202 |
| no_fvg           |       43 |   54 |      97 |
| no_bias          |       28 |   28 |      56 |
| exit_r2          |       17 |   34 |      51 |
| no_ref_range     |        0 |    1 |       1 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |        2 |    1 |
| expired                |        4 |   16 |
| filled                 |       11 |   17 |
| placed                 |       17 |   34 |

![equity](BTCUSD_loose_equity.png)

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