# XAUUSD: session_sweep baseline x1.0 costs

**Boss's Session Sweep Strategy - round 1, spec baseline (judgment calls at documented defaults).** Tuning window only (2012-01-01 to 2021-12-31); 2022+ hold-out locked. Costs x1.0.

## Headline

| metric | value |
|---|---|
| trades | 3 |
| win_rate | 100.00% |
| profit_factor | inf |
| expectancy_r | 1.800 |
| expectancy_usd | 907.989 |
| avg_win_r | 1.800 |
| avg_loss_r | 0.000 |
| net_pnl | 2,723.968 |
| total_costs | 36.553 |
| sum_r | 5.399 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 102,723.968 |
| total_return | 2.72% |
| cagr | 0.27% |
| max_drawdown | -0.48% |
| max_dd_duration_days | 1350 |
| sharpe | 0.540 |
| sortino | 0.000 |
| trades_per_day | 0.001 |
| calmar | 0.559 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2016 |        2 |      1.000 |             inf |          1.784 |  1792.124 |   3.568 |           0.018 |
|   2020 |        1 |      1.000 |             inf |          1.831 |   931.844 |   1.831 |           0.009 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| london    |        2 |      1.000 |             inf |          1.784 |  1792.124 |   3.568 |
| ny        |        1 |      1.000 |             inf |          1.831 |   931.844 |   1.831 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |        1 |      1.000 |             inf |          1.842 |   929.019 |   1.842 |
| trend          |        2 |      1.000 |             inf |          1.779 |  1794.949 |   3.557 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |        2 |      1.000 |             inf |          1.784 |  1792.124 |   3.568 |
| low_vol      |        1 |      1.000 |             inf |          1.831 |   931.844 |   1.831 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/high_vol |        1 |      1.000 |             inf |          1.842 |   929.019 |   1.842 |
| trend/high_vol |        1 |      1.000 |             inf |          1.726 |   863.105 |   1.726 |
| trend/low_vol  |        1 |      1.000 |             inf |          1.831 |   931.844 |   1.831 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |        2 |      1.000 |             inf |          1.779 |  1794.949 |   3.557 |
| short       |        1 |      1.000 |             inf |          1.842 |   929.019 |   1.842 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Monday    |        1 |      1.000 |             inf |          1.831 |   931.844 |   1.831 |
| Tuesday   |        2 |      1.000 |             inf |          1.784 |  1792.124 |   3.568 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| tp            |        1 |      1.000 |             inf |          1.831 |   931.844 |   1.831 |
| trail_or_be   |        2 |      1.000 |             inf |          1.784 |  1792.124 |   3.568 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |        0.000 |        0.000 |        0.000 |       0.027 |        0.027 |       0.000 |
| bootstrap |        0.000 |        0.000 |        0.000 |       0.027 |        0.027 |       0.000 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_bias          |     1688 | 1709 |    3397 |
| sweep_wrong_side |      266 |  324 |     590 |
| no_sweep         |      399 |  168 |     567 |
| breakout         |      153 |  268 |     421 |
| location         |       33 |   56 |      89 |
| no_mss           |       21 |   15 |      36 |
| no_fvg           |        9 |   23 |      32 |
| cost             |        5 |    7 |      12 |
| no_ref_range     |        3 |    3 |       6 |
| low_rr           |        0 |    5 |       5 |
| runner           |        2 |    1 |       3 |
| target_only      |        0 |    2 |       2 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |        0 |    2 |
| filled                 |        2 |    1 |
| placed                 |        2 |    3 |

![equity](XAUUSD_baseline_equity.png)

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