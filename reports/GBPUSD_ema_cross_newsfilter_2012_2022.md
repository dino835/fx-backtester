# GBPUSD: ema_cross +news filter 2012-01-01..2022-01-01 [PLACEHOLDER strategy - not boss's]

**PLACEHOLDER STRATEGY with news blackout (no entries 30 min either side of NFP/CPI/FOMC/ECB/BoE/BoJ for the pair's currencies).** Pipeline test only, NOT boss's strategy.

## Headline

| metric | value |
|---|---|
| trades | 2001 |
| win_rate | 29.99% |
| profit_factor | 0.721 |
| expectancy_r | -0.196 |
| expectancy_usd | -43.290 |
| avg_win_r | 1.860 |
| avg_loss_r | -1.077 |
| net_pnl | -86,622.346 |
| total_costs | 29,387.836 |
| sum_r | -392.874 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 13,377.654 |
| total_return | -86.62% |
| cagr | -18.23% |
| max_drawdown | -87.97% |
| max_dd_duration_days | 3531 |
| sharpe | -1.935 |
| sortino | -2.975 |
| trades_per_day | 0.641 |
| calmar | -0.207 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|-----------:|---------:|----------------:|
|   2012 |      187 |      0.316 |           0.794 |         -0.153 | -13693.448 |  -28.538 |          -0.137 |
|   2013 |      182 |      0.280 |           0.658 |         -0.266 | -18863.949 |  -48.494 |          -0.219 |
|   2014 |      217 |      0.207 |           0.439 |         -0.492 | -28066.361 | -106.679 |          -0.416 |
|   2015 |      212 |      0.325 |           0.852 |         -0.104 |  -4288.699 |  -22.002 |          -0.109 |
|   2016 |      199 |      0.352 |           0.938 |         -0.039 |  -1494.574 |   -7.731 |          -0.043 |
|   2017 |      207 |      0.338 |           0.848 |         -0.099 |  -3432.555 |  -20.561 |          -0.102 |
|   2018 |      204 |      0.284 |           0.705 |         -0.224 |  -6280.215 |  -45.744 |          -0.208 |
|   2019 |      193 |      0.311 |           0.783 |         -0.152 |  -3345.589 |  -29.270 |          -0.140 |
|   2020 |      203 |      0.325 |           0.819 |         -0.127 |  -2569.726 |  -25.791 |          -0.125 |
|   2021 |      197 |      0.264 |           0.620 |         -0.295 |  -4587.230 |  -58.064 |          -0.255 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| london    |      943 |      0.268 |           0.623 |         -0.300 | -60062.283 | -283.278 |
| ny        |     1058 |      0.328 |           0.825 |         -0.104 | -26560.063 | -109.596 |

## By trend regime (ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range          |     1442 |      0.298 |           0.711 |         -0.204 | -64690.974 | -294.592 |
| trend          |      559 |      0.304 |           0.748 |         -0.176 | -21931.372 |  -98.282 |

## By volatility regime (ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| high_vol     |     1379 |      0.313 |           0.787 |         -0.141 | -43881.631 | -194.606 |
| low_vol      |      622 |      0.270 |           0.591 |         -0.319 | -42740.715 | -198.268 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range/high_vol |      946 |      0.312 |           0.776 |         -0.145 | -31154.343 | -137.580 |
| range/low_vol  |      496 |      0.272 |           0.602 |         -0.317 | -33536.631 | -157.012 |
| trend/high_vol |      433 |      0.316 |           0.809 |         -0.132 | -12727.288 |  -57.026 |
| trend/low_vol  |      126 |      0.262 |           0.545 |         -0.327 |  -9204.084 |  -41.256 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| long        |      992 |      0.299 |           0.745 |         -0.198 | -39068.013 | -196.896 |
| short       |     1009 |      0.300 |           0.698 |         -0.194 | -47554.333 | -195.978 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| Friday    |      347 |      0.308 |           0.628 |         -0.231 | -18657.768 |  -80.064 |
| Monday    |      396 |      0.275 |           0.663 |         -0.265 | -21261.201 | -105.083 |
| Thursday  |      401 |      0.307 |           0.857 |         -0.157 |  -8326.461 |  -62.777 |
| Tuesday   |      447 |      0.311 |           0.710 |         -0.151 | -21989.643 |  -67.483 |
| Wednesday |      410 |      0.298 |           0.742 |         -0.189 | -16387.273 |  -77.467 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |     net_pnl |     sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|------------:|----------:|
| friday_flat   |       71 |      0.493 |           1.311 |          0.093 |    1039.988 |     6.593 |
| sl            |     1365 |      0.000 |           0.000 |         -1.094 | -307280.528 | -1492.911 |
| tp            |      565 |      1.000 |         inf     |          1.935 |  219618.195 |  1093.443 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.871 |       -0.880 |       -0.885 |      -0.866 |       -0.866 |       1.000 |
| bootstrap |       -0.871 |       -0.922 |       -0.936 |      -0.919 |       -0.867 |       1.000 |

![equity](GBPUSD_ema_cross_newsfilter_2012_2022_equity.png)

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