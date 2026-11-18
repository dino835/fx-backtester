# XAUUSD: session_sweep round3

**Round 3 carry-forward config for XAUUSD** (base + lv_orb=True, lv_pd=True, trigger=orb; selected by forward stepwise on 2018-2021). Whole tuning window - IN-SAMPLE for this config; the honest number is the walk-forward OOS in round3.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 60 |
| win_rate | 63.33% |
| profit_factor | 1.607 |
| expectancy_r | 0.230 |
| expectancy_usd | 117.501 |
| avg_win_r | 0.960 |
| avg_loss_r | -1.031 |
| net_pnl | 7,050.084 |
| total_costs | 690.805 |
| sum_r | 13.793 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 107,050.084 |
| total_return | 7.05% |
| cagr | 0.68% |
| max_drawdown | -2.34% |
| max_dd_duration_days | 1288 |
| sharpe | 0.553 |
| sortino | 0.776 |
| trades_per_day | 0.019 |
| calmar | 0.293 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2012 |        4 |      0.500 |           0.938 |         -0.029 |   -63.714 |  -0.116 |          -0.001 |
|   2013 |        5 |      0.200 |           0.070 |         -0.767 | -1904.486 |  -3.837 |          -0.019 |
|   2014 |        2 |      1.000 |         inf     |          1.234 |  1213.738 |   2.469 |           0.012 |
|   2015 |        2 |      1.000 |         inf     |          1.188 |  1182.185 |   2.376 |           0.012 |
|   2016 |        4 |      0.500 |           0.465 |         -0.275 |  -554.048 |  -1.100 |          -0.006 |
|   2018 |        1 |      1.000 |         inf     |          0.539 |   269.406 |   0.539 |           0.003 |
|   2019 |        2 |      1.000 |         inf     |          0.465 |   465.866 |   0.929 |           0.005 |
|   2020 |       33 |      0.636 |           1.761 |          0.290 |  4878.787 |   9.573 |           0.048 |
|   2021 |        7 |      0.714 |           2.435 |          0.423 |  1562.350 |   2.961 |           0.015 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |       22 |      0.591 |           1.513 |          0.222 |  2459.610 |   4.874 |
| ny        |       38 |      0.658 |           1.673 |          0.235 |  4590.474 |   8.919 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |       19 |      0.632 |           1.716 |          0.280 |  2710.703 |   5.320 |
| trend          |       41 |      0.634 |           1.555 |          0.207 |  4339.381 |   8.473 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |       46 |      0.609 |           1.412 |          0.162 |  3880.366 |   7.440 |
| low_vol      |       14 |      0.714 |           2.445 |          0.454 |  3169.718 |   6.353 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |       10 |      0.700 |           2.069 |          0.329 |  1702.163 |   3.290 |
| range/low_vol  |        9 |      0.556 |           1.460 |          0.225 |  1008.540 |   2.029 |
| trend/high_vol |       36 |      0.583 |           1.278 |          0.115 |  2178.202 |   4.150 |
| trend/low_vol  |        5 |      1.000 |         inf     |          0.865 |  2161.178 |   4.324 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |       35 |      0.743 |           2.507 |          0.414 |  7295.284 |  14.498 |
| short       |       25 |      0.480 |           0.964 |         -0.028 |  -245.200 |  -0.705 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |       12 |      0.583 |           1.427 |          0.181 |  1138.407 |   2.176 |
| Monday    |       17 |      0.647 |           1.844 |          0.305 |  2650.991 |   5.188 |
| Thursday  |       11 |      0.727 |           2.642 |          0.472 |  2616.655 |   5.193 |
| Tuesday   |        9 |      0.333 |           0.392 |         -0.424 | -1923.015 |  -3.814 |
| Wednesday |       11 |      0.818 |           3.462 |          0.459 |  2567.046 |   5.051 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| sl            |       22 |      0.000 |           0.000 |         -1.031 | -11610.054 | -22.671 |
| time_exit     |        6 |      1.000 |         inf     |          0.715 |   2168.182 |   4.289 |
| tp            |       17 |      1.000 |         inf     |          1.474 |  12853.618 |  25.063 |
| trail_or_be   |       15 |      1.000 |         inf     |          0.474 |   3638.338 |   7.112 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.023 |       -0.038 |       -0.045 |       0.071 |        0.071 |       0.000 |
| bootstrap |       -0.025 |       -0.045 |       -0.062 |       0.004 |        0.070 |       0.039 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| not_orb          |      697 |  996 |    1693 |
| sweep_wrong_side |      522 |  715 |    1237 |
| cost             |      597 |  288 |     885 |
| no_sweep         |      513 |  261 |     774 |
| breakout         |      211 |  266 |     477 |
| exit_r2          |       22 |   38 |      60 |
| no_bias          |       14 |   14 |      28 |
| no_ref_range     |        3 |    3 |       6 |

![equity](XAUUSD_round3_equity.png)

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