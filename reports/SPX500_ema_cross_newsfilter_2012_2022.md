# SPX500: ema_cross +news filter 2012-01-01..2022-01-01 [PLACEHOLDER strategy - not boss's]

**PLACEHOLDER STRATEGY with news blackout (no entries 30 min either side of NFP/CPI/FOMC/ECB/BoE/BoJ for the pair's currencies).** Pipeline test only, NOT boss's strategy.

## Headline

| metric | value |
|---|---|
| trades | 1943 |
| win_rate | 25.12% |
| profit_factor | 0.529 |
| expectancy_r | -0.334 |
| expectancy_usd | -49.543 |
| avg_win_r | 1.918 |
| avg_loss_r | -1.089 |
| net_pnl | -96,262.170 |
| total_costs | 0.000 |
| sum_r | -648.331 |
| start | 2012-01-03 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 3,737.830 |
| total_return | -96.26% |
| cagr | -28.03% |
| max_drawdown | -96.34% |
| max_dd_duration_days | 3626 |
| sharpe | -3.257 |
| sortino | -4.843 |
| trades_per_day | 0.626 |
| calmar | -0.291 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|-----------:|---------:|----------------:|
|   2012 |      209 |      0.239 |           0.522 |         -0.393 | -33984.989 |  -82.094 |          -0.340 |
|   2013 |      205 |      0.244 |           0.528 |         -0.396 | -22224.117 |  -81.105 |          -0.337 |
|   2014 |      192 |      0.266 |           0.622 |         -0.291 | -10842.026 |  -55.952 |          -0.248 |
|   2015 |      188 |      0.191 |           0.424 |         -0.502 | -12479.276 |  -94.425 |          -0.379 |
|   2016 |      213 |      0.197 |           0.419 |         -0.501 |  -8512.574 | -106.632 |          -0.416 |
|   2017 |      217 |      0.152 |           0.295 |         -0.672 |  -6217.060 | -145.863 |          -0.520 |
|   2018 |      188 |      0.340 |           0.937 |         -0.040 |   -237.363 |   -7.476 |          -0.041 |
|   2019 |      173 |      0.266 |           0.656 |         -0.274 |  -1179.698 |  -47.453 |          -0.214 |
|   2020 |      171 |      0.345 |           0.959 |         -0.023 |   -104.030 |   -3.998 |          -0.024 |
|   2021 |      187 |      0.305 |           0.818 |         -0.125 |   -481.038 |  -23.333 |          -0.114 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| london    |      564 |      0.230 |           0.504 |         -0.410 | -32506.100 | -231.480 |
| ny        |     1379 |      0.260 |           0.541 |         -0.302 | -63756.070 | -416.851 |

## By trend regime (ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range          |     1443 |      0.245 |           0.528 |         -0.357 | -73981.015 | -514.736 |
| trend          |      500 |      0.270 |           0.532 |         -0.267 | -22281.155 | -133.595 |

## By volatility regime (ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| high_vol     |     1089 |      0.277 |           0.647 |         -0.238 | -38776.178 | -259.680 |
| low_vol      |      854 |      0.218 |           0.391 |         -0.455 | -57485.992 | -388.651 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range/high_vol |      751 |      0.273 |           0.657 |         -0.252 | -26816.719 | -188.946 |
| range/low_vol  |      692 |      0.214 |           0.398 |         -0.471 | -47164.296 | -325.790 |
| trend/high_vol |      338 |      0.287 |           0.622 |         -0.209 | -11959.459 |  -70.734 |
| trend/low_vol  |      162 |      0.235 |           0.355 |         -0.388 | -10321.696 |  -62.861 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| long        |     1079 |      0.248 |           0.531 |         -0.352 | -53707.518 | -379.566 |
| short       |      864 |      0.255 |           0.526 |         -0.311 | -42554.652 | -268.765 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| Friday    |      340 |      0.288 |           0.525 |         -0.290 | -15046.985 |  -98.529 |
| Monday    |      336 |      0.253 |           0.545 |         -0.317 | -17453.849 | -106.456 |
| Thursday  |      409 |      0.252 |           0.562 |         -0.310 | -18482.822 | -126.864 |
| Tuesday   |      428 |      0.222 |           0.481 |         -0.410 | -24721.122 | -175.390 |
| Wednesday |      430 |      0.249 |           0.538 |         -0.328 | -20557.393 | -141.093 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |     net_pnl |     sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|------------:|----------:|
| friday_flat   |       48 |      0.625 |           4.456 |          0.251 |    1816.945 |    12.066 |
| sl            |     1437 |      0.000 |           0.000 |         -1.099 | -203757.503 | -1578.742 |
| tp            |      458 |      1.000 |         inf     |          2.005 |  105678.388 |   918.345 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.963 |       -0.965 |       -0.966 |      -0.963 |       -0.963 |       1.000 |
| bootstrap |       -0.963 |       -0.976 |       -0.981 |      -0.975 |       -0.962 |       1.000 |

![equity](SPX500_ema_cross_newsfilter_2012_2022_equity.png)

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