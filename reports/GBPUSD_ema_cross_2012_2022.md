# GBPUSD: ema_cross 2012-01-01..2022-01-01 [PLACEHOLDER strategy - not boss's]

**PLACEHOLDER STRATEGY (EMA 20/50 cross, EMA200 trend filter, 1.5xATR stop, 2R target, M15) - pipeline test only, NOT boss's strategy.** Tuning window only; hold-out 2022+ is locked.

## Headline

| metric | value |
|---|---|
| trades | 2049 |
| win_rate | 29.97% |
| profit_factor | 0.722 |
| expectancy_r | -0.196 |
| expectancy_usd | -42.544 |
| avg_win_r | 1.865 |
| avg_loss_r | -1.078 |
| net_pnl | -87,172.313 |
| total_costs | 29,686.165 |
| sum_r | -401.019 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 12,827.687 |
| total_return | -87.17% |
| cagr | -18.57% |
| max_drawdown | -88.62% |
| max_dd_duration_days | 3531 |
| sharpe | -1.954 |
| sortino | -2.959 |
| trades_per_day | 0.657 |
| calmar | -0.210 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|-----------:|---------:|----------------:|
|   2012 |      194 |      0.320 |           0.811 |         -0.140 | -13075.677 |  -27.072 |          -0.131 |
|   2013 |      186 |      0.274 |           0.638 |         -0.285 | -20497.232 |  -52.942 |          -0.236 |
|   2014 |      221 |      0.208 |           0.444 |         -0.490 | -27949.427 | -108.242 |          -0.421 |
|   2015 |      220 |      0.318 |           0.830 |         -0.123 |  -5037.394 |  -26.963 |          -0.131 |
|   2016 |      202 |      0.347 |           0.917 |         -0.054 |  -1940.092 |  -10.970 |          -0.058 |
|   2017 |      213 |      0.352 |           0.910 |         -0.056 |  -1978.034 |  -11.924 |          -0.063 |
|   2018 |      213 |      0.282 |           0.697 |         -0.232 |  -6572.809 |  -49.379 |          -0.223 |
|   2019 |      194 |      0.314 |           0.796 |         -0.141 |  -3023.584 |  -27.328 |          -0.132 |
|   2020 |      205 |      0.322 |           0.815 |         -0.131 |  -2584.769 |  -26.826 |          -0.130 |
|   2021 |      201 |      0.264 |           0.621 |         -0.295 |  -4513.295 |  -59.372 |          -0.260 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| london    |      970 |      0.269 |           0.625 |         -0.297 | -60524.361 | -288.133 |
| ny        |     1079 |      0.327 |           0.825 |         -0.105 | -26647.952 | -112.886 |

## By trend regime (ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range          |     1476 |      0.297 |           0.710 |         -0.205 | -65441.021 | -302.789 |
| trend          |      573 |      0.305 |           0.751 |         -0.171 | -21731.292 |  -98.230 |

## By volatility regime (ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| high_vol     |     1413 |      0.314 |           0.788 |         -0.139 | -44121.666 | -196.816 |
| low_vol      |      636 |      0.269 |           0.591 |         -0.321 | -43050.647 | -204.203 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range/high_vol |      969 |      0.312 |           0.781 |         -0.145 | -30814.731 | -140.144 |
| range/low_vol  |      507 |      0.270 |           0.593 |         -0.321 | -34626.290 | -162.645 |
| trend/high_vol |      444 |      0.318 |           0.802 |         -0.128 | -13306.934 |  -56.673 |
| trend/low_vol  |      129 |      0.264 |           0.582 |         -0.322 |  -8424.358 |  -41.558 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| long        |     1018 |      0.301 |           0.754 |         -0.194 | -38176.968 | -197.278 |
| short       |     1031 |      0.299 |           0.690 |         -0.198 | -48995.345 | -203.741 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| Friday    |      354 |      0.302 |           0.606 |         -0.244 | -20204.401 |  -86.449 |
| Monday    |      396 |      0.275 |           0.662 |         -0.265 | -20945.716 | -105.083 |
| Thursday  |      414 |      0.312 |           0.870 |         -0.141 |  -7609.046 |  -58.576 |
| Tuesday   |      462 |      0.307 |           0.700 |         -0.163 | -23300.687 |  -75.222 |
| Wednesday |      423 |      0.300 |           0.763 |         -0.179 | -15112.463 |  -75.688 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |     net_pnl |     sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|------------:|----------:|
| friday_flat   |       70 |      0.486 |           1.286 |          0.083 |     936.783 |     5.812 |
| sl            |     1399 |      0.000 |           0.000 |         -1.094 | -309955.624 | -1530.195 |
| tp            |      580 |      1.000 |         inf     |          1.937 |  221846.528 |  1123.364 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.876 |       -0.885 |       -0.890 |      -0.872 |       -0.872 |       1.000 |
| bootstrap |       -0.877 |       -0.925 |       -0.943 |      -0.922 |       -0.872 |       1.000 |

![equity](GBPUSD_ema_cross_2012_2022_equity.png)

## Run config

```json
{
 "initial_equity": 100000,
 "risk_pct": 0.5,
 "max_leverage": 30,
 "max_trades_per_day": 3,
 "max_open": 1,
 "sessions": [
  "london",
  "overlap",
  "ny"
 ],
 "session_defs": {},
 "close_outside_session": false,
 "flat_on_friday_utc_hour": 20,
 "spread_mult": 1.0,
 "slippage_mult": 1.0,
 "commission_mult": 1.0,
 "strategy": {
  "name": "ema_cross",
  "timeframe": "M15",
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