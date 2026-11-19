# Swing portfolio: results (pre-registered, run once)

- Prereg: `reports/swing_prereg/prereg.md`, committed in d4b1822 before the engine existed. The engine was committed in 61bfff6 before the run.
- Data: walk-forward OOS 2016–2021. Primary costs are `exness_raw` (spread + $3.50/side commission + slippage + Nov 2026 swaps).
- Paths: simulated on M1 bars, stop first inside an M1 bar.

## Main run (S1, S2, S3, P_full, P_api)
| test | tradeable via | trades | trades/wk | winners/wk/pair | avgR 0× | avgR 1× | avgR 1.5× | 1× no swap | 1× Dukascopy | PF 1× | maxDD R | yrs+ | p | BH q | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | API (FX+gold) + MT5 (indices) | 2489 | 7.95 | 0.26 | +0.013 | -0.093 | -0.107 | -0.015 | -0.101 | 0.84 | -241 | 1/6 | 1.00 | 1.00 | **FAIL** |
| S1_api | API | 1836 | 5.86 | 0.26 | +0.002 | -0.052 | -0.064 | -0.021 | -0.066 | 0.91 | -110 | 2/6 | 0.96 | – | **FAIL** |
| S2 | API + MT5 | 379 | 1.21 | 0.04 | +0.046 | -0.127 | -0.133 | +0.034 | -0.133 | 0.77 | -61 | 2/6 | 0.98 | 1.00 | **FAIL** |
| S2_api | API | 286 | 0.91 | 0.05 | +0.107 | +0.028 | +0.024 | +0.099 | +0.019 | 1.06 | -18 | 2/6 | 0.35 | – | **FAIL** |
| S3 | MT5 (indices) + API (gold) | 313 | 1.00 | 0.16 | +0.030 | -0.044 | -0.048 | +0.022 | -0.043 | 0.76 | -27 | 1/6 | 0.87 | 1.00 | **FAIL** |
| S3_api | API (XAUUSD only) | 73 | 0.23 | 0.13 | +0.008 | -0.054 | -0.056 | +0.004 | -0.060 | 0.73 | -6 | 1/6 | 0.84 | – | **FAIL** |
| **P_full** | needs MT5 for indices | 3181 | 10.16 | 0.36 | +0.019 | -0.092 | -0.105 | -0.006 | -0.099 | 0.83 | -317 | 2/6 | 1.00 | 1.00 | **FAIL** |
| **P_api** | Exness API only | 2195 | 7.01 | 0.33 | +0.016 | -0.042 | -0.052 | -0.004 | -0.054 | 0.92 | -106 | 2/6 | 0.94 | 1.00 | **FAIL** |

- Multiple testing: N = 59 after this run, 64 including the fix run. The deflated Sharpe of both portfolios is 0.00.
- **Verdict: every family and both portfolios FAIL every pre-registered criterion.**

## Pre-declared fixes (one per family, run because each family failed; logged as 5 new tests, N = 64)
| test | tradeable via | trades | trades/wk | winners/wk/pair | avgR 0× | avgR 1× | avgR 1.5× | 1× no swap | 1× Dukascopy | PF 1× | maxDD R | yrs+ | p | BH q | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | S1-fix: ADX>20 | 1767 | 5.64 | 0.18 | -0.015 | -0.113 | -0.126 | -0.042 | -0.121 | 0.81 | -203 | 1/6 | 1.00 | 1.00 | **FAIL** |
| S1_api | API | 1342 | 4.28 | 0.18 | -0.061 | -0.115 | -0.126 | -0.084 | -0.128 | 0.81 | -164 | 1/6 | 1.00 | – | **FAIL** |
| S2 | S2-fix: Donchian 55 | 190 | 0.61 | 0.02 | +0.092 | -0.172 | -0.178 | +0.079 | -0.176 | 0.73 | -39 | 2/6 | 0.96 | 1.00 | **FAIL** |
| S2_api | API | 135 | 0.43 | 0.02 | +0.085 | +0.009 | +0.004 | +0.075 | +0.001 | 1.02 | -12 | 2/6 | 0.47 | – | **FAIL** |
| S3 | S3-fix: exit > prev high | 268 | 0.86 | 0.14 | +0.030 | -0.064 | -0.068 | +0.021 | -0.064 | 0.73 | -30 | 1/6 | 0.91 | 1.00 | **FAIL** |
| S3_api | API | 69 | 0.22 | 0.13 | +0.017 | -0.058 | -0.060 | +0.013 | -0.063 | 0.74 | -7 | 1/6 | 0.84 | – | **FAIL** |
| **P_full (fixed)** | MT5+API | 2225 | 7.10 | 0.25 | -0.000 | -0.112 | -0.124 | -0.024 | -0.118 | 0.80 | -257 | 1/6 | 1.00 | 1.00 | **FAIL** |
| **P_api (fixed)** | API | 1546 | 4.94 | 0.22 | -0.045 | -0.102 | -0.112 | -0.066 | -0.114 | 0.82 | -165 | 1/6 | 1.00 | 1.00 | **FAIL** |

- **All fixes FAIL too.** No family has a gross (0× cost) edge above +0.10R.

## Sensitivity (NOT pre-registered; cannot change the verdict)

Swap is the biggest cost item for these multi-day holds. Nov 2026 swaps reflect 4–5% USD rates, while 2012–2021 averaged roughly 0–2%, so this is the most pessimistic component. The same OOS trades without swap:

| test | trades | avgR 1× | avgR 1.5× | PF | yrs+ | t |
|---|---|---|---|---|---|---|
| S1 | 2489 | -0.015 | -0.029 | 0.97 | 2/6 | -0.59 |
| S1 (API subset) | 1836 | -0.021 | -0.032 | 0.96 | 3/6 | -0.68 |
| S2 | 379 | +0.034 | +0.029 | 1.07 | 3/6 | +0.53 |
| S2 (API subset) | 286 | +0.099 | +0.094 | 1.21 | 4/6 | +1.27 |
| S3 | 313 | +0.022 | +0.017 | 1.14 | 4/6 | +0.56 |
| S3 (API subset) | 73 | +0.004 | +0.002 | 1.02 | 4/6 | +0.07 |
| P_full | 3181 | -0.006 | -0.018 | 0.99 | 2/6 | -0.26 |
| P_api | 2195 | -0.004 | -0.014 | 0.99 | 3/6 | -0.15 |

- Even with zero swap, nothing is significant. The best cell is S2 on the API subset: +0.099R, PF 1.21, 4/6 years, t 1.27, unadjusted p ≈ 0.10.
  - It is a post-hoc subset of a failed test. With N = 64 it is nowhere near significant (Bonferroni would need p < 0.0016).
- Index swaps dominate SPX500/NAS100/GER40 losses. The Exness index swap units come from a third-party feed and the HeadWay index swaps look mis-scaled (unverified), so the HeadWay index columns are unreliable.

## Frequency vs the 1–2 profitable trades/pair/week target
- P_full: 10.2 trades/week across 11 markets = 0.36 winners/pair/week.
- P_api: 0.33 winners/pair/week.
- Both are **3–6× below the low end of the target**, and the trades lose money.

## Per-market avgR at 1× (main run, P_full)
| market | trades | avgR 1× | avgR 1.5× |
|---|---|---|---|
| AUDUSD | 270 | -0.002 | -0.014 |
| EURJPY | 266 | +0.026 | +0.015 |
| EURUSD | 285 | +0.002 | -0.007 |
| GBPJPY | 252 | +0.043 | +0.032 |
| GBPUSD | 282 | -0.072 | -0.080 |
| GER40 | 251 | -0.278 | -0.289 |
| NAS100 | 345 | -0.101 | -0.115 |
| SPX500 | 390 | -0.251 | -0.274 |
| USDCAD | 242 | -0.103 | -0.114 |
| USDJPY | 262 | -0.100 | -0.114 |
| XAUUSD | 336 | -0.113 | -0.119 |

WF option picks (market-years):  S1:chandelier 28, S1:target2R 38, S2:atr_pct 40, S2:bb_in_kc 26, S3:ibs 18, S3:rsi2 6
