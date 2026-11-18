# Round 4: hold-out test (single pass)

Frozen configs committed at `e13d759` before unlocking. One evaluation on **2022-01-01 to 2026-11-18** at costs x1 and x1.5 (same trades). No tuning afterwards. Every run is listed in `reports/holdout_access_log.md`. Dropped: GBPUSD, USDJPY (negative OOS), EURUSD (break-even, not in the freeze list).

| Instrument | Status | Trades | Trades/day | Win rate | PF | Exp R x1 | Exp R x1.5 | Max DD (R) | Sum R |
|---|---|---|---|---|---|---|---|---|---|
| SPX500 | live candidate | 108 | 0.085 | 39.8% | 0.775 | -0.149 | -0.168 | -29.984 | -16.073 |
| XAUUSD | live candidate | 166 | 0.131 | 44.0% | 0.800 | -0.105 | -0.121 | -24.291 | -17.428 |
| BTCUSD | WATCH-ONLY (low sample) | 1 | 0.001 | 0.0% | 0.000 | -0.405 | -0.467 | -0.405 | -0.405 |

## By year (costs x1; exp at x1.5 in brackets)

| Instrument | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| SPX500 | 25 tr, WR 20.0%, -0.834 (-0.612) | 34 tr, WR 41.2%, -0.135 (-0.275) | 17 tr, WR 47.1%, -0.073 (-0.081) | 19 tr, WR 52.6%, 0.274 (0.122) | 13 tr, WR 46.2%, 0.413 (0.407) |
| XAUUSD | 34 tr, WR 44.1%, -0.145 (-0.159) | 30 tr, WR 36.7%, -0.188 (-0.192) | 38 tr, WR 47.4%, -0.002 (-0.028) | 32 tr, WR 37.5%, -0.238 (-0.256) | 32 tr, WR 53.1%, 0.026 (0.015) |
| BTCUSD | 0 tr | 1 tr, WR 0.0%, -0.405 (-0.467) | 0 tr | 0 tr | 0 tr |

## Hold-out vs tuning-era OOS years (same frozen config)

| Instrument | Tuning OOS yrs n / WR / exp x1 / exp x1.5 / PF | Hold-out n / WR / exp x1 / exp x1.5 / PF |
|---|---|---|
| SPX500 | 61 / 62.3% / 0.436 / 0.418 / 2.272 | 108 / 39.8% / -0.149 / -0.168 / 0.775 |
| XAUUSD | 129 / 55.0% / 0.077 / 0.036 / 1.197 | 166 / 44.0% / -0.105 / -0.121 / 0.800 |
| BTCUSD | 10 / 80.0% / 0.979 / 0.982 / 8.611 | 1 / 0.0% / -0.405 / -0.467 / 0.000 |

SPX's tuning-era numbers are partly in-sample: its switches were picked on 2018-2021. The honest round-3 walk-forward OOS for SPX was +0.065R. BTC is watch-only (low sample).

![hold-out](round4_holdout_cumR.png)
