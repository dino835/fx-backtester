# XAUUSD: session_sweep round2 spec

**Round 2, spec track, carry-forward setting `exit=r1.5|news=off|sess=both|stop=r1|weekly=veto`** (chosen on 2018-2021 by the walk-forward rule). Whole tuning window 2012-01-01 to 2021-12-31 - this is IN-SAMPLE for the chosen setting; the honest number is the walk-forward OOS in round2.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 2 |
| win_rate | 50.00% |
| profit_factor | 1.184 |
| expectancy_r | 0.098 |
| expectancy_usd | 47.628 |
| avg_win_r | 1.225 |
| avg_loss_r | -1.028 |
| net_pnl | 95.255 |
| total_costs | 22.484 |
| sum_r | 0.197 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 100,095.255 |
| total_return | 0.10% |
| cagr | 0.01% |
| max_drawdown | -0.51% |
| max_dd_duration_days | 301 |
| sharpe | 0.038 |
| sortino | 0.000 |
| trades_per_day | 0.001 |
| calmar | 0.019 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2020 |        1 |      1.000 |         inf     |          1.225 |   612.496 |   1.225 |           0.006 |
|   2021 |        1 |      0.000 |           0.000 |         -1.028 |  -517.241 |  -1.028 |          -0.005 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| ny        |        2 |      0.500 |           1.184 |          0.098 |    95.255 |   0.197 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| trend          |        2 |      0.500 |           1.184 |          0.098 |    95.255 |   0.197 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| high_vol     |        1 |      0.000 |           0.000 |         -1.028 |  -517.241 |  -1.028 |
| low_vol      |        1 |      1.000 |         inf     |          1.225 |   612.496 |   1.225 |

## Trend x volatility

| regime         |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| trend/high_vol |        1 |      0.000 |           0.000 |         -1.028 |  -517.241 |  -1.028 |
| trend/low_vol  |        1 |      1.000 |         inf     |          1.225 |   612.496 |   1.225 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |        1 |      1.000 |         inf     |          1.225 |   612.496 |   1.225 |
| short       |        1 |      0.000 |           0.000 |         -1.028 |  -517.241 |  -1.028 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |        1 |      0.000 |           0.000 |         -1.028 |  -517.241 |  -1.028 |
| Monday    |        1 |      1.000 |         inf     |          1.225 |   612.496 |   1.225 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| sl            |        1 |      0.000 |           0.000 |         -1.028 |  -517.241 |  -1.028 |
| tp            |        1 |      1.000 |         inf     |          1.225 |   612.496 |   1.225 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.005 |       -0.005 |       -0.005 |       0.001 |        0.001 |       0.000 |
| bootstrap |       -0.005 |       -0.010 |       -0.010 |      -0.010 |        0.001 |       0.245 |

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
| cost             |        5 |    9 |      14 |
| exit_r1.5        |        2 |    6 |       8 |
| no_ref_range     |        3 |    3 |       6 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |        2 |    4 |
| filled                 |        0 |    2 |
| placed                 |        2 |    6 |

![equity](XAUUSD_spec_equity.png)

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