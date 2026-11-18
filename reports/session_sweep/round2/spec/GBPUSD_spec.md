# GBPUSD: session_sweep round2 spec

**Round 2, spec track, carry-forward setting `exit=r1.5|news=off|sess=both|stop=r1|weekly=veto`** (chosen on 2018-2021 by the walk-forward rule). Whole tuning window 2012-01-01 to 2021-12-31 - this is IN-SAMPLE for the chosen setting; the honest number is the walk-forward OOS in round2.md. Hold-out locked. Costs x1.

## Headline

| metric | value |
|---|---|
| trades | 2 |
| win_rate | 50.00% |
| profit_factor | 1.147 |
| expectancy_r | 0.080 |
| expectancy_usd | 38.433 |
| avg_win_r | 1.203 |
| avg_loss_r | -1.043 |
| net_pnl | 76.865 |
| total_costs | 39.815 |
| sum_r | 0.160 |
| start | 2012-01-02 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 100,076.865 |
| total_return | 0.08% |
| cagr | 0.01% |
| max_drawdown | -0.66% |
| max_dd_duration_days | 1918 |
| sharpe | 0.031 |
| sortino | 0.000 |
| trades_per_day | 0.001 |
| calmar | 0.012 |

## By year

|   year |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |   equity_return |
|-------:|---------:|-----------:|----------------:|---------------:|----------:|--------:|----------------:|
|   2013 |        1 |      1.000 |         inf     |          1.203 |   601.290 |   1.203 |           0.006 |
|   2016 |        1 |      0.000 |           0.000 |         -1.043 |  -524.424 |  -1.043 |          -0.005 |

## By session (entry hour, UTC)

| session   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| ny        |        2 |      0.500 |           1.147 |          0.080 |    76.865 |   0.160 |

## By trend regime (D1 ADX14 >= 25 = trend)

| trend_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:---------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range          |        2 |      0.500 |           1.147 |          0.080 |    76.865 |   0.160 |

## By volatility regime (D1 ATR% percentile vs trailing ~60 days)

| vol_regime   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:-------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| low_vol      |        2 |      0.500 |           1.147 |          0.080 |    76.865 |   0.160 |

## Trend x volatility

| regime        |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| range/low_vol |        2 |      0.500 |           1.147 |          0.080 |    76.865 |   0.160 |

## By direction

| side_name   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| long        |        1 |      1.000 |         inf     |          1.203 |   601.290 |   1.203 |
| short       |        1 |      0.000 |           0.000 |         -1.043 |  -524.424 |  -1.043 |

## By weekday

| weekday   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:----------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| Friday    |        1 |      0.000 |           0.000 |         -1.043 |  -524.424 |  -1.043 |
| Wednesday |        1 |      1.000 |         inf     |          1.203 |   601.290 |   1.203 |

## By exit reason

| exit_reason   |   trades |   win_rate |   profit_factor |   expectancy_r |   net_pnl |   sum_r |
|:--------------|---------:|-----------:|----------------:|---------------:|----------:|--------:|
| sl            |        1 |      0.000 |           0.000 |         -1.043 |  -524.424 |  -1.043 |
| tp            |        1 |      1.000 |         inf     |          1.203 |   601.290 |   1.203 |

## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)

|           |   max_dd_p50 |   max_dd_p95 |   max_dd_p99 |   return_p5 |   return_p50 |   prob_loss |
|:----------|-------------:|-------------:|-------------:|------------:|-------------:|------------:|
| shuffle   |       -0.005 |       -0.005 |       -0.005 |       0.001 |        0.001 |       0.000 |
| bootstrap |       -0.005 |       -0.010 |       -0.010 |      -0.010 |        0.001 |       0.245 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_bias          |     1595 | 1611 |    3206 |
| sweep_wrong_side |      408 |  278 |     686 |
| no_sweep         |      202 |  418 |     620 |
| breakout         |      297 |  212 |     509 |
| location         |       47 |   35 |      82 |
| no_fvg           |       14 |   15 |      29 |
| cost             |       13 |    8 |      21 |
| no_mss           |       10 |   10 |      20 |
| exit_r1.5        |        2 |    3 |       5 |
| no_ref_range     |        2 |    2 |       4 |

## Limit-order events

| event                  |   london |   ny |
|:-----------------------|---------:|-----:|
| cancelled_target_first |        1 |    1 |
| expired                |        1 |    0 |
| filled                 |        0 |    2 |
| placed                 |        2 |    3 |

![equity](GBPUSD_spec_equity.png)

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