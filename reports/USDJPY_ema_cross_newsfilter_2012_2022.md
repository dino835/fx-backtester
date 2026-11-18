# USDJPY: ema_cross +news filter 2012-01-01..2022-01-01 [PLACEHOLDER strategy - not boss's]

**PLACEHOLDER STRATEGY with news blackout (no entries 30 min either side of NFP/CPI/FOMC/ECB/BoE/BoJ for the pair's currencies).** Pipeline test only, NOT boss's strategy.

## Headline

| metric | value |
|---|---|
| trades | 1703 |
| win_rate | 29.36% |
| profit_factor | 0.691 |
| expectancy_r | -0.237 |
| expectancy_usd | -51.192 |
| avg_win_r | 1.836 |
| avg_loss_r | -1.098 |
| net_pnl | -87,179.898 |
| total_costs | 27,396.979 |
| sum_r | -402.788 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 12,820.102 |
| total_return | -87.18% |
| cagr | -18.58% |
| max_drawdown | -87.38% |
| max_dd_duration_days | 3643 |
| sharpe | -2.135 |
| sortino | -3.107 |
| trades_per_day | 0.546 |
| calmar | -0.213 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|-----------:|--------:|----------------:|
|   2012 |      154 |      0.201 |           0.426 |         -0.499 | -32142.993 | -76.892 |          -0.321 |
|   2013 |      136 |      0.338 |           0.924 |         -0.046 |  -2327.152 |  -6.304 |          -0.036 |
|   2014 |      149 |      0.295 |           0.693 |         -0.232 | -10586.625 | -34.527 |          -0.160 |
|   2015 |      162 |      0.364 |           0.955 |         -0.026 |  -1378.419 |  -4.259 |          -0.025 |
|   2016 |      167 |      0.323 |           0.743 |         -0.183 |  -7753.936 | -30.531 |          -0.145 |
|   2017 |      195 |      0.297 |           0.734 |         -0.202 |  -8346.274 | -39.300 |          -0.182 |
|   2018 |      180 |      0.283 |           0.632 |         -0.296 |  -8872.644 | -53.223 |          -0.237 |
|   2019 |      196 |      0.301 |           0.685 |         -0.240 |  -6103.954 | -47.052 |          -0.213 |
|   2020 |      181 |      0.293 |           0.694 |         -0.232 |  -4344.767 | -42.067 |          -0.193 |
|   2021 |      183 |      0.246 |           0.537 |         -0.375 |  -5323.133 | -68.634 |          -0.293 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| london    |      588 |      0.298 |           0.755 |         -0.224 | -24134.635 | -131.509 |
| ny        |     1115 |      0.291 |           0.657 |         -0.243 | -63045.263 | -271.279 |

## By trend regime (ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range          |     1320 |      0.291 |           0.693 |         -0.247 | -67605.377 | -326.208 |
| trend          |      383 |      0.303 |           0.684 |         -0.200 | -19574.522 |  -76.580 |

## By volatility regime (ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| high_vol     |      966 |      0.319 |           0.796 |         -0.145 | -29976.395 | -140.549 |
| low_vol      |      737 |      0.261 |           0.576 |         -0.356 | -57203.504 | -262.239 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range/high_vol |      679 |      0.312 |           0.775 |         -0.166 | -23914.350 | -112.474 |
| range/low_vol  |      641 |      0.268 |           0.617 |         -0.333 | -43691.026 | -213.734 |
| trend/high_vol |      287 |      0.334 |           0.852 |         -0.098 |  -6062.044 |  -28.075 |
| trend/low_vol  |       96 |      0.208 |           0.355 |         -0.505 | -13512.477 |  -48.506 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| long        |      867 |      0.309 |           0.761 |         -0.195 | -33743.479 | -168.968 |
| short       |      836 |      0.278 |           0.622 |         -0.280 | -53436.420 | -233.820 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| Friday    |      319 |      0.317 |           0.727 |         -0.214 | -12980.340 |  -68.146 |
| Monday    |      337 |      0.279 |           0.669 |         -0.281 | -18273.630 |  -94.850 |
| Thursday  |      330 |      0.282 |           0.648 |         -0.254 | -19864.608 |  -83.748 |
| Tuesday   |      374 |      0.278 |           0.642 |         -0.271 | -23842.005 | -101.266 |
| Wednesday |      343 |      0.315 |           0.783 |         -0.160 | -12219.316 |  -54.778 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |     net_pnl |     sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|------------:|----------:|
| friday_flat   |       64 |      0.484 |           1.215 |          0.043 |     631.699 |     2.766 |
| sl            |     1170 |      0.000 |           0.000 |         -1.118 | -279263.321 | -1308.003 |
| tp            |      469 |      1.000 |         inf     |          1.924 |  191451.724 |   902.449 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.875 |       -0.883 |       -0.887 |      -0.872 |       -0.872 |       1.000 |
| bootstrap |       -0.876 |       -0.921 |       -0.934 |      -0.919 |       -0.872 |       1.000 |

![equity](USDJPY_ema_cross_newsfilter_2012_2022_equity.png)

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