# EURUSD: ema_cross 2012-01-01..2022-01-01 [PLACEHOLDER strategy - not boss's]

**PLACEHOLDER STRATEGY (EMA 20/50 cross, EMA200 trend filter, 1.5xATR stop, 2R target, M15) - pipeline test only, NOT boss's strategy.** Tuning window only; hold-out 2022+ is locked.

## Headline

| metric | value |
|---|---|
| trades | 2042 |
| win_rate | 31.83% |
| profit_factor | 0.807 |
| expectancy_r | -0.151 |
| expectancy_usd | -38.965 |
| avg_win_r | 1.835 |
| avg_loss_r | -1.078 |
| net_pnl | -79,566.237 |
| total_costs | 41,041.589 |
| sum_r | -307.785 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 20,433.763 |
| total_return | -79.57% |
| cagr | -14.69% |
| max_drawdown | -79.84% |
| max_dd_duration_days | 3647 |
| sharpe | -1.536 |
| sortino | -2.420 |
| trades_per_day | 0.654 |
| calmar | -0.184 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|-----------:|--------:|----------------:|
|   2012 |      188 |      0.346 |           0.927 |         -0.044 |  -4504.076 |  -8.276 |          -0.045 |
|   2013 |      213 |      0.296 |           0.721 |         -0.202 | -18886.146 | -43.096 |          -0.198 |
|   2014 |      222 |      0.315 |           0.788 |         -0.154 | -12378.534 | -34.083 |          -0.162 |
|   2015 |      192 |      0.344 |           0.888 |         -0.079 |  -4957.321 | -15.130 |          -0.077 |
|   2016 |      213 |      0.315 |           0.790 |         -0.149 |  -8924.983 | -31.640 |          -0.151 |
|   2017 |      185 |      0.319 |           0.757 |         -0.176 |  -7736.624 | -32.495 |          -0.154 |
|   2018 |      196 |      0.352 |           0.930 |         -0.045 |  -2024.494 |  -8.761 |          -0.048 |
|   2019 |      213 |      0.333 |           0.806 |         -0.137 |  -5690.691 | -29.190 |          -0.140 |
|   2020 |      206 |      0.345 |           0.898 |         -0.067 |  -2486.680 | -13.762 |          -0.071 |
|   2021 |      214 |      0.229 |           0.491 |         -0.427 | -11976.688 | -91.351 |          -0.370 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| london    |      856 |      0.289 |           0.704 |         -0.237 | -55404.243 | -202.900 |
| ny        |     1186 |      0.340 |           0.893 |         -0.088 | -24161.994 | -104.885 |

## By trend regime (ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range          |     1525 |      0.315 |           0.802 |         -0.159 | -61314.023 | -242.158 |
| trend          |      517 |      0.327 |           0.823 |         -0.127 | -18252.214 |  -65.627 |

## By volatility regime (ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| high_vol     |     1406 |      0.326 |           0.842 |         -0.123 | -43060.434 | -172.647 |
| low_vol      |      636 |      0.302 |           0.740 |         -0.212 | -36505.803 | -135.139 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range/high_vol |      991 |      0.318 |           0.813 |         -0.144 | -36722.160 | -143.081 |
| range/low_vol  |      534 |      0.311 |           0.784 |         -0.186 | -24591.863 |  -99.078 |
| trend/high_vol |      415 |      0.345 |           0.917 |         -0.071 |  -6338.274 |  -29.566 |
| trend/low_vol  |      102 |      0.255 |           0.545 |         -0.354 | -11913.940 |  -36.061 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| long        |      977 |      0.321 |           0.831 |         -0.138 | -33001.440 | -135.251 |
| short       |     1065 |      0.315 |           0.786 |         -0.162 | -46564.797 | -172.534 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| Friday    |      357 |      0.356 |           0.809 |         -0.128 | -11786.045 | -45.555 |
| Monday    |      372 |      0.320 |           0.854 |         -0.133 | -11288.675 | -49.479 |
| Thursday  |      413 |      0.317 |           0.879 |         -0.127 |  -9821.493 | -52.655 |
| Tuesday   |      447 |      0.306 |           0.778 |         -0.170 | -21366.604 | -76.085 |
| Wednesday |      453 |      0.300 |           0.738 |         -0.185 | -25303.419 | -84.011 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |     net_pnl |     sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|------------:|----------:|
| friday_flat   |       83 |      0.566 |           2.228 |          0.163 |    3975.104 |    13.555 |
| sl            |     1356 |      0.000 |           0.000 |         -1.097 | -409661.176 | -1487.216 |
| tp            |      603 |      1.000 |         inf     |          1.933 |  326119.835 |  1165.876 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.805 |       -0.822 |       -0.830 |      -0.796 |       -0.796 |       1.000 |
| bootstrap |       -0.810 |       -0.884 |       -0.910 |      -0.878 |       -0.799 |       1.000 |

![equity](EURUSD_ema_cross_2012_2022_equity.png)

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