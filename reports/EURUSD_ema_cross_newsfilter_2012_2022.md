# EURUSD: ema_cross +news filter 2012-01-01..2022-01-01 [PLACEHOLDER strategy - not boss's]

**PLACEHOLDER STRATEGY with news blackout (no entries 30 min either side of NFP/CPI/FOMC/ECB/BoE/BoJ for the pair's currencies).** Pipeline test only, NOT boss's strategy.

## Headline

| metric | value |
|---|---|
| trades | 1982 |
| win_rate | 31.79% |
| profit_factor | 0.801 |
| expectancy_r | -0.154 |
| expectancy_usd | -39.985 |
| avg_win_r | 1.826 |
| avg_loss_r | -1.077 |
| net_pnl | -79,249.961 |
| total_costs | 39,779.438 |
| sum_r | -305.087 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 20,750.039 |
| total_return | -79.25% |
| cagr | -14.56% |
| max_drawdown | -79.53% |
| max_dd_duration_days | 3647 |
| sharpe | -1.547 |
| sortino | -2.420 |
| trades_per_day | 0.635 |
| calmar | -0.183 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|-----------:|--------:|----------------:|
|   2012 |      184 |      0.342 |           0.912 |         -0.055 |  -5364.215 | -10.110 |          -0.054 |
|   2013 |      202 |      0.297 |           0.723 |         -0.199 | -17586.048 | -40.193 |          -0.186 |
|   2014 |      214 |      0.308 |           0.742 |         -0.190 | -14531.747 | -40.743 |          -0.189 |
|   2015 |      187 |      0.348 |           0.911 |         -0.061 |  -3722.883 | -11.378 |          -0.060 |
|   2016 |      204 |      0.319 |           0.804 |         -0.137 |  -7936.603 | -28.043 |          -0.135 |
|   2017 |      182 |      0.319 |           0.755 |         -0.177 |  -7740.208 | -32.164 |          -0.152 |
|   2018 |      188 |      0.351 |           0.924 |         -0.049 |  -2133.782 |  -9.219 |          -0.049 |
|   2019 |      207 |      0.329 |           0.784 |         -0.153 |  -6175.160 | -31.676 |          -0.151 |
|   2020 |      203 |      0.350 |           0.919 |         -0.052 |  -1955.626 | -10.550 |          -0.056 |
|   2021 |      211 |      0.227 |           0.486 |         -0.431 | -12103.688 | -91.011 |          -0.368 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| london    |      840 |      0.287 |           0.694 |         -0.246 | -56049.344 | -206.524 |
| ny        |     1142 |      0.341 |           0.892 |         -0.086 | -23200.616 |  -98.562 |

## By trend regime (ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range          |     1479 |      0.314 |           0.790 |         -0.165 | -63249.149 | -243.555 |
| trend          |      503 |      0.328 |           0.838 |         -0.122 | -16000.812 |  -61.531 |

## By volatility regime (ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| high_vol     |     1364 |      0.326 |           0.839 |         -0.122 | -42576.141 | -166.842 |
| low_vol      |      618 |      0.299 |           0.729 |         -0.224 | -36673.820 | -138.245 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range/high_vol |      959 |      0.319 |           0.807 |         -0.142 | -36529.826 | -135.781 |
| range/low_vol  |      520 |      0.306 |           0.760 |         -0.207 | -26719.323 | -107.775 |
| trend/high_vol |      405 |      0.343 |           0.919 |         -0.077 |  -6046.315 |  -31.061 |
| trend/low_vol  |       98 |      0.265 |           0.589 |         -0.311 |  -9954.497 |  -30.470 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| long        |      948 |      0.321 |           0.830 |         -0.141 | -31982.382 | -133.788 |
| short       |     1034 |      0.315 |           0.776 |         -0.166 | -47267.579 | -171.299 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| Friday    |      347 |      0.352 |           0.791 |         -0.143 | -12575.308 | -49.688 |
| Monday    |      372 |      0.320 |           0.855 |         -0.133 | -11195.769 | -49.479 |
| Thursday  |      386 |      0.313 |           0.844 |         -0.148 | -11742.100 | -57.148 |
| Tuesday   |      441 |      0.306 |           0.773 |         -0.171 | -21587.501 | -75.493 |
| Wednesday |      436 |      0.305 |           0.758 |         -0.168 | -22149.283 | -73.278 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |     net_pnl |     sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|------------:|----------:|
| friday_flat   |       83 |      0.566 |           2.226 |          0.163 |    3949.692 |    13.555 |
| sl            |     1316 |      0.000 |           0.000 |         -1.096 | -395899.275 | -1442.541 |
| tp            |      583 |      1.000 |         inf     |          1.928 |  312699.622 |  1123.899 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.801 |       -0.818 |       -0.828 |      -0.792 |       -0.792 |       1.000 |
| bootstrap |       -0.801 |       -0.877 |       -0.897 |      -0.870 |       -0.790 |       1.000 |

![equity](EURUSD_ema_cross_newsfilter_2012_2022_equity.png)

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