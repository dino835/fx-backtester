# BTCUSD: ema_cross 2014-01-01..2022-01-01 [PLACEHOLDER strategy - not boss's]

**PLACEHOLDER STRATEGY (EMA 20/50 cross, EMA200 trend filter, 1.5xATR stop, 2R target, M15) - pipeline test only, NOT boss's strategy.** Tuning window only; hold-out 2022+ is locked. BTC starts 2014-01-01 (Bitstamp). Same session/Friday-flat config as FX for comparability.

## Headline

| metric | value |
|---|---|
| trades | 1901 |
| win_rate | 27.88% |
| profit_factor | 0.397 |
| expectancy_r | -0.552 |
| expectancy_usd | -52.342 |
| avg_win_r | 1.610 |
| avg_loss_r | -1.388 |
| net_pnl | -99,502.121 |
| total_costs | 53,934.141 |
| sum_r | -1,050.042 |
| start | 2014-01-01 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 497.879 |
| total_return | -99.50% |
| cagr | -48.47% |
| max_drawdown | -99.52% |
| max_dd_duration_days | 2896 |
| sharpe | -5.367 |
| sortino | -6.965 |
| trades_per_day | 0.651 |
| calmar | -0.487 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|-----------:|---------:|----------------:|
|   2014 |      239 |      0.272 |           0.488 |         -0.468 | -43195.091 | -111.925 |          -0.432 |
|   2015 |      235 |      0.217 |           0.296 |         -0.800 | -34764.533 | -188.068 |          -0.612 |
|   2016 |      267 |      0.184 |           0.207 |         -0.978 | -16116.295 | -261.206 |          -0.731 |
|   2017 |      236 |      0.267 |           0.460 |         -0.479 |  -2577.542 | -113.011 |          -0.435 |
|   2018 |      224 |      0.326 |           0.557 |         -0.447 |  -1331.949 | -100.160 |          -0.398 |
|   2019 |      234 |      0.278 |           0.412 |         -0.615 |  -1040.718 | -144.013 |          -0.517 |
|   2020 |      244 |      0.320 |           0.531 |         -0.433 |   -403.572 | -105.688 |          -0.420 |
|   2021 |      222 |      0.387 |           0.846 |         -0.117 |    -72.421 |  -25.971 |          -0.119 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| london    |      771 |      0.311 |           0.440 |         -0.475 | -39730.425 | -366.509 |
| ny        |     1130 |      0.257 |           0.364 |         -0.605 | -59771.697 | -683.534 |

## By trend regime (ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range          |     1313 |      0.290 |           0.398 |         -0.513 | -55579.913 | -673.614 |
| trend          |      588 |      0.253 |           0.394 |         -0.640 | -43922.208 | -376.428 |

## By volatility regime (ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| high_vol     |      819 |      0.302 |           0.537 |         -0.350 | -24539.048 | -286.886 |
| low_vol      |     1082 |      0.262 |           0.330 |         -0.705 | -74963.073 | -763.157 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range/high_vol |      548 |      0.307 |           0.468 |         -0.328 | -17495.863 | -179.582 |
| range/low_vol  |      765 |      0.278 |           0.360 |         -0.646 | -38084.050 | -494.032 |
| trend/high_vol |      271 |      0.292 |           0.649 |         -0.396 |  -7043.185 | -107.303 |
| trend/low_vol  |      317 |      0.221 |           0.296 |         -0.849 | -36879.024 | -269.125 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| long        |     1028 |      0.260 |           0.295 |         -0.627 | -61444.355 | -644.990 |
| short       |      873 |      0.301 |           0.511 |         -0.464 | -38057.767 | -405.052 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| Friday    |      257 |      0.276 |           0.376 |         -0.491 | -12610.101 | -126.299 |
| Monday    |      254 |      0.272 |           0.259 |         -0.576 | -17145.399 | -146.229 |
| Saturday  |      307 |      0.248 |           0.358 |         -0.687 | -16866.115 | -210.763 |
| Sunday    |      315 |      0.286 |           0.455 |         -0.582 | -15594.638 | -183.424 |
| Thursday  |      243 |      0.300 |           0.367 |         -0.497 | -12064.963 | -120.850 |
| Tuesday   |      244 |      0.316 |           0.599 |         -0.401 |  -7839.862 |  -97.773 |
| Wednesday |      281 |      0.263 |           0.380 |         -0.586 | -17381.043 | -164.705 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |     net_pnl |     sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|------------:|----------:|
| friday_flat   |       69 |      0.362 |           0.558 |         -0.143 |   -1366.229 |    -9.850 |
| sl            |     1327 |      0.000 |           0.000 |         -1.416 | -161796.418 | -1878.480 |
| tp            |      505 |      1.000 |         inf     |          1.660 |   63660.525 |   838.288 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.995 |       -0.995 |       -0.995 |      -0.995 |       -0.995 |       1.000 |
| bootstrap |       -0.995 |       -0.997 |       -0.998 |      -0.997 |       -0.995 |       1.000 |

![equity](BTCUSD_ema_cross_2014_2022_equity.png)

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