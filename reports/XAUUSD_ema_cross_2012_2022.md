# XAUUSD: ema_cross 2012-01-01..2022-01-01 [PLACEHOLDER strategy - not boss's]

**PLACEHOLDER STRATEGY (EMA 20/50 cross, EMA200 trend filter, 1.5xATR stop, 2R target, M15) - pipeline test only, NOT boss's strategy.** Tuning window only; hold-out 2022+ is locked.

## Headline

| metric | value |
|---|---|
| trades | 1942 |
| win_rate | 29.25% |
| profit_factor | 0.747 |
| expectancy_r | -0.195 |
| expectancy_usd | -44.090 |
| avg_win_r | 1.859 |
| avg_loss_r | -1.044 |
| net_pnl | -85,622.226 |
| total_costs | 18,787.797 |
| sum_r | -379.001 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 14,377.774 |
| total_return | -85.62% |
| cagr | -17.64% |
| max_drawdown | -86.75% |
| max_dd_duration_days | 3543 |
| sharpe | -1.978 |
| sortino | -3.085 |
| trades_per_day | 0.624 |
| calmar | -0.203 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|-----------:|--------:|----------------:|
|   2012 |      192 |      0.286 |           0.696 |         -0.234 | -20445.829 | -44.893 |          -0.204 |
|   2013 |      183 |      0.377 |           1.076 |          0.052 |   3501.141 |   9.525 |           0.044 |
|   2014 |      200 |      0.275 |           0.676 |         -0.248 | -18519.473 | -49.542 |          -0.223 |
|   2015 |      197 |      0.315 |           0.821 |         -0.119 |  -7434.728 | -23.540 |          -0.115 |
|   2016 |      185 |      0.292 |           0.736 |         -0.189 |  -9357.738 | -34.961 |          -0.164 |
|   2017 |      176 |      0.239 |           0.534 |         -0.382 | -13741.897 | -67.150 |          -0.288 |
|   2018 |      206 |      0.267 |           0.606 |         -0.287 |  -8812.400 | -59.094 |          -0.254 |
|   2019 |      198 |      0.237 |           0.535 |         -0.360 |  -7629.605 | -71.303 |          -0.308 |
|   2020 |      195 |      0.323 |           0.887 |         -0.073 |  -1278.555 | -14.166 |          -0.073 |
|   2021 |      210 |      0.314 |           0.829 |         -0.114 |  -1903.142 | -23.875 |          -0.117 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| london    |      655 |      0.298 |           0.765 |         -0.180 | -26750.974 | -117.755 |
| ny        |     1287 |      0.290 |           0.738 |         -0.203 | -58871.252 | -261.246 |

## By trend regime (ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range          |     1421 |      0.291 |           0.715 |         -0.203 | -72161.850 | -288.784 |
| trend          |      521 |      0.298 |           0.842 |         -0.173 | -13460.376 |  -90.217 |

## By volatility regime (ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| high_vol     |     1219 |      0.296 |           0.766 |         -0.181 | -47987.994 | -220.170 |
| low_vol      |      723 |      0.286 |           0.718 |         -0.220 | -37634.232 | -158.831 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range/high_vol |      821 |      0.295 |           0.709 |         -0.188 | -41061.063 | -154.728 |
| range/low_vol  |      600 |      0.285 |           0.722 |         -0.223 | -31100.787 | -134.055 |
| trend/high_vol |      398 |      0.299 |           0.891 |         -0.164 |  -6926.931 |  -65.442 |
| trend/low_vol  |      123 |      0.293 |           0.699 |         -0.201 |  -6533.445 |  -24.776 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| long        |      956 |      0.295 |           0.767 |         -0.203 | -37718.577 | -193.641 |
| short       |      986 |      0.290 |           0.728 |         -0.188 | -47903.648 | -185.360 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| Friday    |      366 |      0.339 |           0.867 |         -0.115 |  -7130.396 |  -41.979 |
| Monday    |      359 |      0.276 |           0.694 |         -0.236 | -20560.848 |  -84.665 |
| Thursday  |      377 |      0.289 |           0.794 |         -0.189 | -13796.914 |  -71.382 |
| Tuesday   |      417 |      0.295 |           0.758 |         -0.173 | -17748.364 |  -71.988 |
| Wednesday |      423 |      0.267 |           0.658 |         -0.258 | -26385.704 | -108.986 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |     net_pnl |     sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|------------:|----------:|
| friday_flat   |       78 |      0.513 |           1.847 |          0.125 |    2410.532 |     9.757 |
| sl            |     1336 |      0.000 |           0.000 |         -1.065 | -335472.568 | -1423.142 |
| tp            |      528 |      1.000 |         inf     |          1.959 |  247439.810 |  1034.384 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.861 |       -0.870 |       -0.874 |      -0.856 |       -0.856 |       1.000 |
| bootstrap |       -0.862 |       -0.913 |       -0.928 |      -0.911 |       -0.856 |       1.000 |

![equity](XAUUSD_ema_cross_2012_2022_equity.png)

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