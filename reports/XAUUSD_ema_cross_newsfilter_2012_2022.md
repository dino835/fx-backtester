# XAUUSD: ema_cross +news filter 2012-01-01..2022-01-01 [PLACEHOLDER strategy - not boss's]

**PLACEHOLDER STRATEGY with news blackout (no entries 30 min either side of NFP/CPI/FOMC/ECB/BoE/BoJ for the pair's currencies).** Pipeline test only, NOT boss's strategy.

## Headline

| metric | value |
|---|---|
| trades | 1916 |
| win_rate | 29.44% |
| profit_factor | 0.755 |
| expectancy_r | -0.188 |
| expectancy_usd | -43.933 |
| avg_win_r | 1.861 |
| avg_loss_r | -1.043 |
| net_pnl | -84,175.015 |
| total_costs | 19,253.974 |
| sum_r | -359.917 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 15,824.985 |
| total_return | -84.18% |
| cagr | -16.85% |
| max_drawdown | -85.49% |
| max_dd_duration_days | 3543 |
| sharpe | -1.896 |
| sortino | -2.988 |
| trades_per_day | 0.616 |
| calmar | -0.197 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|-----------:|--------:|----------------:|
|   2012 |      190 |      0.284 |           0.688 |         -0.241 | -20815.441 | -45.836 |          -0.208 |
|   2013 |      181 |      0.381 |           1.106 |          0.069 |   4758.221 |  12.574 |           0.060 |
|   2014 |      197 |      0.279 |           0.691 |         -0.235 | -17676.671 | -46.384 |          -0.211 |
|   2015 |      196 |      0.311 |           0.818 |         -0.122 |  -7756.083 | -23.958 |          -0.117 |
|   2016 |      183 |      0.301 |           0.770 |         -0.163 |  -8303.550 | -29.774 |          -0.142 |
|   2017 |      173 |      0.249 |           0.562 |         -0.352 | -13303.271 | -60.834 |          -0.265 |
|   2018 |      202 |      0.272 |           0.623 |         -0.271 |  -8964.792 | -54.767 |          -0.238 |
|   2019 |      193 |      0.233 |           0.524 |         -0.373 |  -8529.399 | -72.020 |          -0.310 |
|   2020 |      195 |      0.323 |           0.894 |         -0.068 |  -1323.133 | -13.170 |          -0.068 |
|   2021 |      206 |      0.311 |           0.812 |         -0.125 |  -2260.895 | -25.746 |          -0.125 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| london    |      655 |      0.298 |           0.764 |         -0.180 | -27805.101 | -117.755 |
| ny        |     1261 |      0.293 |           0.751 |         -0.192 | -56369.914 | -242.162 |

## By trend regime (ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range          |     1401 |      0.293 |           0.725 |         -0.195 | -70696.248 | -273.020 |
| trend          |      515 |      0.299 |           0.846 |         -0.169 | -13478.768 |  -86.897 |

## By volatility regime (ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| high_vol     |     1200 |      0.297 |           0.775 |         -0.174 | -46736.432 | -208.705 |
| low_vol      |      716 |      0.289 |           0.726 |         -0.211 | -37438.583 | -151.212 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range/high_vol |      807 |      0.296 |           0.721 |         -0.180 | -39791.697 | -145.476 |
| range/low_vol  |      594 |      0.288 |           0.729 |         -0.215 | -30904.550 | -127.544 |
| trend/high_vol |      393 |      0.300 |           0.893 |         -0.161 |  -6944.735 |  -63.229 |
| trend/low_vol  |      122 |      0.295 |           0.707 |         -0.194 |  -6534.033 |  -23.668 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| long        |      940 |      0.297 |           0.772 |         -0.198 | -37571.185 | -185.767 |
| short       |      976 |      0.292 |           0.740 |         -0.178 | -46603.830 | -174.150 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| Friday    |      358 |      0.338 |           0.890 |         -0.109 |  -5830.686 | -39.054 |
| Monday    |      359 |      0.276 |           0.692 |         -0.236 | -21388.875 | -84.665 |
| Thursday  |      373 |      0.290 |           0.786 |         -0.188 | -14696.361 | -70.110 |
| Tuesday   |      417 |      0.295 |           0.758 |         -0.173 | -18374.199 | -71.988 |
| Wednesday |      409 |      0.276 |           0.689 |         -0.230 | -23884.896 | -94.098 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |     net_pnl |     sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|------------:|----------:|
| friday_flat   |       79 |      0.494 |           1.777 |          0.117 |    2309.447 |     9.241 |
| sl            |     1312 |      0.000 |           0.000 |         -1.065 | -341034.280 | -1397.672 |
| tp            |      525 |      1.000 |         inf     |          1.959 |  254549.818 |  1028.514 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.847 |       -0.858 |       -0.862 |      -0.842 |       -0.842 |       1.000 |
| bootstrap |       -0.849 |       -0.904 |       -0.919 |      -0.900 |       -0.844 |       1.000 |

![equity](XAUUSD_ema_cross_newsfilter_2012_2022_equity.png)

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