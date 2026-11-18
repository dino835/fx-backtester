# USDJPY: ema_cross 2012-01-01..2022-01-01 [PLACEHOLDER strategy - not boss's]

**PLACEHOLDER STRATEGY (EMA 20/50 cross, EMA200 trend filter, 1.5xATR stop, 2R target, M15) - pipeline test only, NOT boss's strategy.** Tuning window only; hold-out 2022+ is locked.

## Headline

| metric | value |
|---|---|
| trades | 1730 |
| win_rate | 29.25% |
| profit_factor | 0.690 |
| expectancy_r | -0.240 |
| expectancy_usd | -50.815 |
| avg_win_r | 1.838 |
| avg_loss_r | -1.098 |
| net_pnl | -87,909.361 |
| total_costs | 27,401.173 |
| sum_r | -414.383 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 12,090.639 |
| total_return | -87.91% |
| cagr | -19.05% |
| max_drawdown | -88.09% |
| max_dd_duration_days | 3647 |
| sharpe | -2.181 |
| sortino | -3.142 |
| trades_per_day | 0.554 |
| calmar | -0.216 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|-----------:|--------:|----------------:|
|   2012 |      160 |      0.200 |           0.423 |         -0.504 | -33410.663 | -80.638 |          -0.334 |
|   2013 |      138 |      0.341 |           0.935 |         -0.039 |  -1998.165 |  -5.406 |          -0.032 |
|   2014 |      154 |      0.292 |           0.685 |         -0.240 | -11107.293 | -37.003 |          -0.170 |
|   2015 |      165 |      0.370 |           0.979 |         -0.009 |   -636.961 |  -1.551 |          -0.012 |
|   2016 |      168 |      0.327 |           0.758 |         -0.170 |  -7208.267 | -28.577 |          -0.136 |
|   2017 |      197 |      0.294 |           0.724 |         -0.211 |  -8725.630 | -41.507 |          -0.191 |
|   2018 |      182 |      0.280 |           0.622 |         -0.305 |  -9053.128 | -55.438 |          -0.245 |
|   2019 |      197 |      0.299 |           0.680 |         -0.244 |  -6065.403 | -48.126 |          -0.218 |
|   2020 |      183 |      0.290 |           0.683 |         -0.241 |  -4396.505 | -44.185 |          -0.202 |
|   2021 |      186 |      0.242 |           0.524 |         -0.387 |  -5307.346 | -71.952 |          -0.305 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| london    |      588 |      0.298 |           0.756 |         -0.224 | -23597.020 | -131.509 |
| ny        |     1142 |      0.290 |           0.656 |         -0.248 | -64312.341 | -282.874 |

## By trend regime (ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range          |     1343 |      0.290 |           0.691 |         -0.251 | -68412.246 | -336.523 |
| trend          |      387 |      0.302 |           0.684 |         -0.201 | -19497.115 |  -77.860 |

## By volatility regime (ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| high_vol     |      981 |      0.319 |           0.805 |         -0.144 | -28623.987 | -141.503 |
| low_vol      |      749 |      0.258 |           0.566 |         -0.364 | -59285.374 | -272.879 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range/high_vol |      690 |      0.313 |           0.787 |         -0.163 | -22472.727 | -112.149 |
| range/low_vol  |      653 |      0.265 |           0.603 |         -0.344 | -45939.519 | -224.374 |
| trend/high_vol |      291 |      0.333 |           0.850 |         -0.101 |  -6151.260 |  -29.354 |
| trend/low_vol  |       96 |      0.208 |           0.355 |         -0.505 | -13345.855 |  -48.506 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| long        |      884 |      0.309 |           0.759 |         -0.195 | -34511.795 | -172.686 |
| short       |      846 |      0.275 |           0.620 |         -0.286 | -53397.566 | -241.697 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| Friday    |      331 |      0.314 |           0.711 |         -0.218 | -14503.007 |  -72.303 |
| Monday    |      337 |      0.279 |           0.669 |         -0.281 | -17953.687 |  -94.850 |
| Thursday  |      333 |      0.282 |           0.649 |         -0.252 | -19674.075 |  -83.974 |
| Tuesday   |      375 |      0.277 |           0.639 |         -0.273 | -23812.927 | -102.406 |
| Wednesday |      354 |      0.311 |           0.790 |         -0.172 | -11965.665 |  -60.850 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |     net_pnl |     sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|------------:|----------:|
| friday_flat   |       64 |      0.484 |           1.218 |          0.043 |     627.732 |     2.766 |
| sl            |     1191 |      0.000 |           0.000 |         -1.118 | -280438.646 | -1331.308 |
| tp            |      475 |      1.000 |         inf     |          1.925 |  191901.553 |   914.159 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.882 |       -0.889 |       -0.892 |      -0.879 |       -0.879 |       1.000 |
| bootstrap |       -0.883 |       -0.928 |       -0.939 |      -0.925 |       -0.879 |       1.000 |

![equity](USDJPY_ema_cross_2012_2022_equity.png)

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