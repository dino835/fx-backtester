# GBPUSD: session_sweep baseline x1.0 costs

**Boss's Session Sweep Strategy - round 1, spec baseline (judgment calls at documented defaults).** Tuning window only (2012-01-01 to 2021-12-31); 2022+ hold-out locked. Costs x1.0.

## Headline

| metric | value |
|---|---|
| trades | 2 |
| win_rate | 50.00% |
| profit_factor | 1.325 |
| expectancy_r | 0.174 |
| expectancy_usd | 85.415 |
| avg_win_r | 1.391 |
| avg_loss_r | -1.043 |
| net_pnl | 170.830 |
| total_costs | 39.834 |
| sum_r | 0.349 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 100,170.830 |
| total_return | 0.17% |
| cagr | 0.02% |
| max_drawdown | -0.66% |
| max_dd_duration_days | 1918 |
| sharpe | 0.062 |
| sortino | 0.000 |
| trades_per_day | 0.001 |
| calmar | 0.026 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2013 |        1 |      1.000 |         inf     |          1.391 |   695.747 |   1.391 |           0.007 |
|   2016 |        1 |      0.000 |           0.000 |         -1.043 |  -524.917 |  -1.043 |          -0.005 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| ny        |        2 |      0.500 |           1.325 |          0.174 |   170.830 |   0.349 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |        2 |      0.500 |           1.325 |          0.174 |   170.830 |   0.349 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| low_vol      |        2 |      0.500 |           1.325 |          0.174 |   170.830 |   0.349 |

## Trend x volatility

| regime        |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/low_vol |        2 |      0.500 |           1.325 |          0.174 |   170.830 |   0.349 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |        1 |      1.000 |         inf     |          1.391 |   695.747 |   1.391 |
| short       |        1 |      0.000 |           0.000 |         -1.043 |  -524.917 |  -1.043 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |        1 |      0.000 |           0.000 |         -1.043 |  -524.917 |  -1.043 |
| Wednesday |        1 |      1.000 |         inf     |          1.391 |   695.747 |   1.391 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| sl            |        1 |      0.000 |           0.000 |         -1.043 |  -524.917 |  -1.043 |
| time_exit     |        1 |      1.000 |         inf     |          1.391 |   695.747 |   1.391 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.005 |       -0.005 |       -0.005 |       0.002 |        0.002 |       0.000 |
| bootstrap |       -0.005 |       -0.010 |       -0.010 |      -0.010 |        0.002 |       0.245 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_bias          |     1595 | 1611 |    3206 |
| sweep_wrong_side |      408 |  278 |     686 |
| no_sweep         |      202 |  418 |     620 |
| breakout         |      297 |  212 |     509 |
| location         |       47 |   35 |      82 |
| no_fvg           |       14 |   15 |      29 |
| cost             |       12 |    8 |      20 |
| no_mss           |       10 |   10 |      20 |
| low_rr           |        3 |    1 |       4 |
| no_ref_range     |        2 |    2 |       4 |
| runner           |        0 |    2 |       2 |

## Limit-order events

| event   |   ny |
|:--------|-----:|
| filled  |    2 |
| placed  |    2 |

![equity](GBPUSD_baseline_equity.png)

## Run config

```json
{
 "initial_equity": 100000,
 "risk_pct": 0.5,
 "max_leverage": 30,
 "max_trades_per_day": 2,
 "max_open": 1,
 "daily_loss_limit_pct": 1.0,
 "sessions": null,
 "session_defs": {},
 "close_outside_session": false,
 "flat_on_friday_utc_hour": 20,
 "spread_mult": 1.0,
 "slippage_mult": 1.0,
 "commission_mult": 1.0,
 "regime_tf": "D1",
 "strategy": {
  "name": "session_sweep",
  "timeframe": "M5",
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