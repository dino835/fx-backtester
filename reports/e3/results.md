# E3 — multi-session sweep at the extreme — official 2012–2021 results

Pre-registration: `reports/e3/prereg.md`, commit **`0555b1e593523c9071643f51459a8ee3910cdb42`** (committed before any E3 engine or run).
**Main result is zero-cost** (no spread, commission, slippage, or cost cap). A secondary **generic broker-neutral estimate** row applies the pre-registered typical retail ECN one-way spreads as a round-turn (see the prereg for figures and sources). It is not a pass gate.
Five markets (EURUSD, GBPUSD, USDJPY, XAUUSD, USDCAD). Three sessions (AS, LN, NY). Walk-forward OOS 2016–2021, pooled train pick, BH N = 85 (81 prior + 4 cells). Pass requires zero-cost exp > 0, PF ≥ 1.15, ≥ 4/6 years positive, BH q < 0.10, and mean trades/day ≥ 4.

## E3 — FAIL (BH q=1.0 >= 0.10; mean trades/day 1.6015325670498084 < 4 (basket))

Basket: **2508** trades, mean **1.602** /day, median **1.000**, **87.9%** of weekdays have fewer than 4 trades. Zero-cost exp **+0.058**, generic-spread exp **-0.036**, PF **1.15**, years+ 6/6, max DD -33.6. Entry location: median |fill − sweep| = 0.992 ATR, 100.0% in the correct half. Walk-forward picks: {2016: 'E3-B', 2017: 'E3-B', 2018: 'E3-B', 2019: 'E3-B', 2020: 'E3-B', 2021: 'E3-B'}.

### By market (zero-cost official OOS)

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 0× | Exp generic | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EURUSD | 527 | 42.7% | +1.188 | -0.672 | +0.132 | +0.090 | 1.35 | +69.6 | -13.9 | 4/6 | 0.337 | 0.000 | 99.8% |
| GBPUSD | 472 | 43.6% | +0.928 | -0.654 | +0.039 | -0.013 | 1.11 | +18.5 | -33.6 | 4/6 | 0.301 | 0.000 | 99.9% |
| USDJPY | 507 | 40.4% | +0.897 | -0.689 | -0.041 | -0.145 | 0.90 | -20.7 | -41.3 | 2/6 | 0.324 | 0.000 | 99.7% |
| XAUUSD | 452 | 42.9% | +1.025 | -0.693 | +0.049 | -0.114 | 1.13 | +22.2 | -22.9 | 3/6 | 0.289 | 0.000 | 100.0% |
| USDCAD | 550 | 45.6% | +1.015 | -0.673 | +0.102 | -0.013 | 1.28 | +56.3 | -16.9 | 5/6 | 0.351 | 0.000 | 99.9% |
| **Basket** | 2508 | 43.1% | +1.014 | -0.676 | +0.058 | -0.036 | 1.15 | +145.9 | -33.6 | 6/6 | 1.602 | 1.000 | 87.9% |

### By session (zero-cost official OOS)

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 0× | Exp generic | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| AS | 868 | 47.1% | +1.038 | -0.733 | +0.110 | +0.002 | 1.29 | +95.4 | -14.2 | 6/6 | 0.554 | 0.000 | 98.7% |
| LN | 840 | 37.3% | +0.994 | -0.604 | -0.005 | -0.080 | 0.99 | -4.2 | -36.5 | 2/6 | 0.536 | 0.000 | 99.0% |
| NY | 800 | 44.9% | +1.004 | -0.704 | +0.068 | -0.031 | 1.18 | +54.7 | -25.6 | 5/6 | 0.511 | 0.000 | 98.8% |
| **Basket** | 2508 | 43.1% | +1.014 | -0.676 | +0.058 | -0.036 | 1.15 | +145.9 | -33.6 | 6/6 | 1.602 | 1.000 | 87.9% |

## Per-cell 2016–2021 books (descriptive, zero-cost, not a separate pass gate)

| Cell | Trades | WR | Exp 0× | Exp generic | PF | Years + | Mean t/d | Med t/d | % days <4 | Avg win | Avg loss | Max DD | % correct half |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E3-A | 5036 | 42.8% | +0.025 | -0.072 | 1.06 | 5/6 | 3.216 | 3.000 | 61.2% | +0.953 | -0.680 | -58.3 | 100.0% |
| E3-B | 2508 | 43.1% | +0.058 | -0.036 | 1.15 | 6/6 | 1.602 | 1.000 | 87.9% | +1.014 | -0.676 | -33.6 | 100.0% |
| E3-C | 5014 | 43.7% | +0.016 | -0.066 | 1.05 | 3/6 | 3.202 | 3.000 | 61.6% | +0.834 | -0.629 | -58.2 | 100.0% |
| E3-D | 2497 | 44.2% | +0.045 | -0.034 | 1.13 | 6/6 | 1.595 | 1.000 | 88.0% | +0.879 | -0.626 | -31.2 | 100.0% |

## Previously-seen 2022-01-01 to 2026-11-13 (confirmation only)

Cell frozen from the official walk-forward pick for OOS year 2021: **E3-B**. Not used for tuning or for a pass. Data ends 13 Nov 2026. Main result remains zero-cost.

Basket: **2055** trades, mean **1.618** /day, median **1.000**, **87.0%** of weekdays have fewer than 4 trades. Exp 0× +0.094, generic +0.010, PF 1.24, years+ 5/5, max DD -28.5. Entry location: median |fill − sweep| = 0.950 ATR, 100.0% in the correct half.

### By market

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 0× | Exp generic | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EURUSD | 425 | 44.9% | +1.260 | -0.716 | +0.179 | +0.122 | 1.46 | +75.9 | -28.5 | 3/5 | 0.335 | 0.000 | 99.8% |
| GBPUSD | 445 | 42.5% | +1.202 | -0.695 | +0.112 | +0.017 | 1.28 | +50.0 | -18.7 | 4/5 | 0.350 | 0.000 | 99.9% |
| USDJPY | 384 | 45.1% | +1.016 | -0.734 | +0.064 | +0.014 | 1.16 | +24.6 | -15.5 | 4/5 | 0.302 | 0.000 | 99.8% |
| XAUUSD | 340 | 44.1% | +1.064 | -0.672 | +0.094 | -0.006 | 1.25 | +31.9 | -15.5 | 4/5 | 0.268 | 0.000 | 99.8% |
| USDCAD | 461 | 39.7% | +1.116 | -0.708 | +0.023 | -0.093 | 1.06 | +10.8 | -36.3 | 3/5 | 0.363 | 0.000 | 99.6% |
| **Basket** | 2055 | 43.1% | +1.137 | -0.705 | +0.094 | +0.010 | 1.24 | +193.2 | -28.5 | 5/5 | 1.618 | 1.000 | 87.0% |

### By session

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 0× | Exp generic | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| AS | 784 | 46.9% | +1.180 | -0.752 | +0.163 | +0.070 | 1.42 | +128.1 | -19.3 | 5/5 | 0.617 | 0.000 | 98.9% |
| LN | 639 | 38.7% | +1.234 | -0.636 | +0.090 | +0.021 | 1.23 | +57.5 | -20.1 | 5/5 | 0.503 | 0.000 | 98.8% |
| NY | 632 | 42.9% | +0.990 | -0.728 | +0.012 | -0.076 | 1.03 | +7.6 | -31.6 | 3/5 | 0.498 | 0.000 | 98.5% |
| **Basket** | 2055 | 43.1% | +1.137 | -0.705 | +0.094 | +0.010 | 1.24 | +193.2 | -28.5 | 5/5 | 1.618 | 1.000 | 87.0% |


## Sample official OOS charts

Six official 2016–2021 OOS trades, zero-cost, in `/workspace/fino-trade-shots/e3/`. All are the walk-forward pick **E3-B**. They cover Asia, London and New York sessions.

1. `01_winner_EURUSD_E3-B_AS_long_2021-04-22_+4.40R.png` — EURUSD E3-B Asia-range sweep long on 22 Apr 2021: filled at the swept low (0.65 ATR from the extreme, correct half), +4.40R zero-cost, exit via trailing stop.
2. `02_winner_USDCAD_E3-B_LN_short_2020-02-05_+4.81R.png` — USDCAD E3-B London-open sweep short on 5 Feb 2020: filled at the swept high (1.63 ATR from the extreme, correct half), +4.81R zero-cost, exit via trailing stop.
3. `03_loser_XAUUSD_E3-B_LN_short_2021-12-16_-0.83R.png` — XAUUSD E3-B London-open sweep short on 16 Dec 2021: filled at the swept high (1.43 ATR from the extreme, correct half), -0.83R zero-cost, exit via trailing stop.
4. `04_loser_EURUSD_E3-B_NY_short_2016-07-29_-0.81R.png` — EURUSD E3-B New York-open sweep short on 29 Jul 2016: filled at the swept high (1.13 ATR from the extreme, correct half), -0.81R zero-cost, exit via trailing stop.
5. `05_trail_XAUUSD_E3-B_AS_short_2017-02-13_+2.12R.png` — XAUUSD E3-B Asia-range sweep short on 13 Feb 2017: filled at the swept high (0.82 ATR from the extreme, correct half), +2.12R zero-cost, exit via trailing stop.
6. `06_trail_USDJPY_E3-B_NY_long_2017-05-26_+2.35R.png` — USDJPY E3-B New York-open sweep long on 26 May 2017: filled at the swept low (1.39 ATR from the extreme, correct half), +2.35R zero-cost, exit via trailing stop.
