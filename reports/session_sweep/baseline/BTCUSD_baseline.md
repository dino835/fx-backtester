# BTCUSD: session_sweep baseline x1.0 costs

**Boss's Session Sweep Strategy - round 1, spec baseline (judgment calls at documented defaults).** Tuning window only (2014-01-01 to 2021-12-31); 2022+ hold-out locked. Costs x1.0.

## Headline

| metric | value |
|---|---|
| trades | 0 |
| start | 2014-01-01 |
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
| no_bias          |     1278 | 1290 |    2568 |
| no_sweep         |      469 |  374 |     843 |
| sweep_wrong_side |      196 |  236 |     432 |
| breakout         |       99 |  135 |     234 |
| location         |       24 |   17 |      41 |
| no_mss           |        7 |   14 |      21 |
| no_fvg           |        8 |   11 |      19 |
| cost             |        3 |    6 |       9 |

![equity](BTCUSD_baseline_equity.png)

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