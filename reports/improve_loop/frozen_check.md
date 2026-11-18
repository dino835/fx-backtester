# Frozen improve-loop candidate (it8): one-time weaker check, 2022-01-01 to 2026-11-13

Spec: config/frozen/improve_loop_it8.yaml, run exactly as frozen with no tuning (scripts/improve_frozen_check.py). EURUSD London uses H1 structure (variant E); SPX500 NY uses M30 structure (variant D). Both use H4 bias, an M15 FVG limit entry, a 15% cost cap, a 50% partial at 1R, break-even at 1.5R, a liquidity target (1-4R, else 2R) and a session-end exit.
Spread models are pinned to the discovery snapshot. Before the check, the same code reproduced the frozen 2018-2021 selection scores exactly (EURUSD 73 trades, +0.041R; SPX500 61 trades, +0.086R).
This is the **second, weaker use** of the hold-out period (logged in reports/holdout_access_log.md). The run was re-executed once after a crash in the report step, with no change to the spec.

| | trades | trades/week | win rate | avg R 0x | avg R 1x | avg R 1.5x | PF 1x | PF 1.5x | max DD 1x (R) | sum R 1x | cost % of risk |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Pooled** | 149 | 0.59 | 45% | -0.059 | -0.092 | -0.116 | 0.79 | 0.74 | -16.6 | -13.8 | 5.0% |
| EURUSD London | 60 | 0.24 | 47% | -0.012 | -0.075 | -0.099 | 0.82 | 0.77 | -7.6 | -4.5 | 6.8% |
| SPX500 NY | 89 | 0.35 | 44% | -0.091 | -0.104 | -0.127 | 0.76 | 0.72 | -12.3 | -9.2 | 3.8% |

## Year by year (pooled)

| year | trades | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x |
|---|---|---|---|---|---|---|
| 2022 | 26 | 42% | -0.057 | -0.117 | -0.127 | -3.0 |
| 2023 | 26 | 54% | -0.056 | -0.092 | -0.110 | -2.4 |
| 2024 | 37 | 41% | -0.092 | -0.121 | -0.135 | -4.5 |
| 2025 | 33 | 33% | -0.140 | -0.163 | -0.221 | -5.4 |
| 2026 | 27 | 59% | +0.079 | +0.056 | +0.045 | +1.5 |

![cumulative R](frozen_check_cumR.png)

**Verdict:** FAILED. Pooled avg R is -0.116 at 1.5x costs (-0.092 at 1x, and -0.059 even before costs). By the rule we set (not positive at 1.5x = family finished), **the ICT/sweep intraday family is finished.**
Only 2026 was positive (+0.056R over 27 trades). Both pairs are negative. The 2016-2021 walk-forward edge (+0.098R) did not carry over, which fits the selection bias flagged at freeze time.