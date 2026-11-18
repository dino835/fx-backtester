# EURUSD: ema_cross 2012-01-01..2022-01-01

**PLACEHOLDER STRATEGY (EMA 20/50 cross, EMA200 trend filter, 1.5xATR stop, 2R target, M15) - pipeline test only, NOT boss's strategy.** Tuning window only; hold-out 2022+ is locked.

## Headline

| metric | value |
|---|---|
| trades | 2047 |
| win_rate | 31.12% |
| profit_factor | 0.787 |
| expectancy_r | -0.171 |
| expectancy_usd | -40.802 |
| avg_win_r | 1.836 |
| avg_loss_r | -1.078 |
| net_pnl | -83,520.911 |
| total_costs | 38,523.249 |
| sum_r | -350.856 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 16,479.089 |
| total_return | -83.52% |
| cagr | -16.50% |
| max_drawdown | -83.74% |
| max_dd_duration_days | 3647 |
| sharpe | -1.748 |
| sortino | -2.732 |
| trades_per_day | 0.656 |
| calmar | -0.197 |

## By year

|     year |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |   equity_return |
|---------:|---------:|-----------:|----------------:|---------------:|-----------:|--------:|----------------:|
| 2012.000 |  188.000 |      0.340 |           0.927 |         -0.044 |  -4521.708 |  -8.313 |          -0.045 |
| 2013.000 |  214.000 |      0.294 |           0.714 |         -0.208 | -19411.365 | -44.479 |          -0.203 |
| 2014.000 |  223.000 |      0.305 |           0.745 |         -0.188 | -14713.709 | -41.842 |          -0.193 |
| 2015.000 |  192.000 |      0.339 |           0.867 |         -0.096 |  -5663.047 | -18.441 |          -0.092 |
| 2016.000 |  214.000 |      0.308 |           0.766 |         -0.169 |  -9421.024 | -36.070 |          -0.169 |
| 2017.000 |  185.000 |      0.314 |           0.731 |         -0.197 |  -7888.711 | -36.519 |          -0.170 |
| 2018.000 |  196.000 |      0.347 |           0.924 |         -0.049 |  -1964.118 |  -9.530 |          -0.051 |
| 2019.000 |  215.000 |      0.316 |           0.740 |         -0.192 |  -6927.924 | -41.193 |          -0.190 |
| 2020.000 |  206.000 |      0.330 |           0.838 |         -0.112 |  -3350.539 | -23.119 |          -0.114 |
| 2021.000 |  214.000 |      0.229 |           0.491 |         -0.427 |  -9658.765 | -91.351 |          -0.370 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| london    |      861 |      0.279 |           0.671 |         -0.267 | -59049.103 | -230.170 |
| ny        |     1186 |      0.335 |           0.885 |         -0.102 | -24471.808 | -120.686 |

## By trend regime (ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range          |     1530 |      0.309 |           0.787 |         -0.176 | -62766.323 | -269.355 |
| trend          |      517 |      0.317 |           0.788 |         -0.158 | -20754.588 |  -81.502 |

## By volatility regime (ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| high_vol     |     1407 |      0.318 |           0.817 |         -0.147 | -47426.501 | -207.335 |
| low_vol      |      640 |      0.297 |           0.729 |         -0.224 | -36094.410 | -143.521 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| range/high_vol |      992 |      0.311 |           0.795 |         -0.163 | -38134.593 | -161.968 |
| range/low_vol  |      538 |      0.305 |           0.772 |         -0.200 | -24631.730 | -107.386 |
| trend/high_vol |      415 |      0.333 |           0.872 |         -0.109 |  -9291.909 |  -45.367 |
| trend/low_vol  |      102 |      0.255 |           0.540 |         -0.354 | -11462.680 |  -36.134 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |    sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|-----------:|---------:|
| long        |      979 |      0.316 |           0.809 |         -0.158 | -35362.575 | -154.787 |
| short       |     1068 |      0.307 |           0.767 |         -0.184 | -48158.336 | -196.069 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |    net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|-----------:|--------:|
| Friday    |      357 |      0.347 |           0.781 |         -0.146 | -12843.408 | -52.253 |
| Monday    |      372 |      0.315 |           0.839 |         -0.149 | -11823.555 | -55.536 |
| Thursday  |      414 |      0.307 |           0.855 |         -0.160 | -11058.844 | -66.042 |
| Tuesday   |      450 |      0.300 |           0.762 |         -0.190 | -21947.725 | -85.645 |
| Wednesday |      454 |      0.295 |           0.717 |         -0.201 | -25847.379 | -91.381 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |     net_pnl |     sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|------------:|----------:|
| friday_flat   |       81 |      0.556 |           2.101 |          0.149 |    3362.661 |    12.085 |
| sl            |     1374 |      0.000 |           0.000 |         -1.097 | -388778.512 | -1507.334 |
| tp            |      592 |      1.000 |         inf     |          1.933 |  301894.939 |  1144.392 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.842 |       -0.855 |       -0.860 |      -0.835 |       -0.835 |       1.000 |
| bootstrap |       -0.847 |       -0.902 |       -0.917 |      -0.898 |       -0.841 |       1.000 |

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