# SPX500: session_sweep baseline x1.0 costs

**Boss's Session Sweep Strategy - round 1, spec baseline (judgment calls at documented defaults).** Tuning window only (2012-01-01 to 2021-12-31); 2022+ hold-out locked. Costs x1.0.

## Headline

| metric | value |
|---|---|
| trades | 0 |
| start | 2012-01-03 |
| end | 2021-12-31 |
| initial_equity | 100,000.000 |
| final_equity | 100,000.000 |
| total_return | 0.00% |
| cagr | 0.00% |
| max_drawdown | 0.00% |
| max_dd_duration_days | 0 |
| sharpe | 0.000 |
| sortino | 0.000 |
| trades_per_day | 0.000 |

## Setup journal: outcome of every session (skip reasons)

| reason           |   london |   ny |   total |
|:-----------------|---------:|-----:|--------:|
| no_bias          |     1522 | 1533 |    3055 |
| no_sweep         |      380 |  406 |     786 |
| sweep_wrong_side |      341 |  344 |     685 |
| breakout         |      249 |  215 |     464 |
| location         |       42 |   41 |      83 |
| no_fvg           |       11 |   19 |      30 |
| cost             |       10 |    9 |      19 |
| no_mss           |       10 |    3 |      13 |
| no_ref_range     |        6 |    4 |      10 |
| low_rr           |        1 |    1 |       2 |
| runner           |        0 |    1 |       1 |

## Limit-order events

| event   |   ny |
|:--------|-----:|
| expired |    1 |
| placed  |    1 |

![equity](SPX500_baseline_equity.png)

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