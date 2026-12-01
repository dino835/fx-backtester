# E2 — buy the swept low, sell the swept high — official 2012–2021 results

Pre-registration: `reports/e2/prereg.md`, commit **`c96d54de254077c48237bf1d0d32f54c7c569716`** (committed before any E2 engine or run).
Walk-forward OOS 2016–2021, six markets, Exness raw, 2× spread on news, M5 signals, M1 path, Chandelier(22,3) trail, flatten at 16:00 America/New_York. D1 EMA50/EMA200 filter always on. Train pick is pooled across markets. BH N = 81 (77 prior + 4 cells).
Pass requires 1.5× avg R > 0, PF at 1× ≥ 1.15, ≥ 4/6 years positive, BH q < 0.10, and mean trades/day across the six-market basket ≥ 4.

## E2 — FAIL (1.5x avgR <= 0; PF 0.859185427551076 < 1.15; years+ 3/6; BH q=1.0 >= 0.10; mean trades/day 0.09450830140485313 < 4 (basket))

Basket frequency: mean **0.095** trades/day, median **0.000**, **99.9%** of weekdays have fewer than 4 trades. Gross (0×) expectancy **+0.040**. Entry location: median |fill − sweep| = **1.979** ATR, **100.0%** of fills in the correct half. 10% cost cap skipped **18273** otherwise-valid setups (out of 18539). Walk-forward picks: {2016: 'E2-D', 2017: 'E2-D', 2018: 'E2-D', 2019: 'E2-D', 2020: 'E2-D', 2021: 'E2-D'}. Overnight holds: 0.

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 1× | Exp 1.5× | Dukascopy 1× | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 | Max win R | P95 win | ≥3R | ≥5R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 35 | 31.4% | +0.636 | -0.533 | -0.165 | -0.202 | -0.249 | 0.55 | -5.8 | -6.8 | 1/6 | 0.022 | 0.000 | 100.0% | 2.85 | 1.81 | 0.0% | 0.0% |
| NAS100 | 31 | 38.7% | +0.793 | -0.460 | +0.025 | -0.007 | +0.027 | 1.09 | +0.8 | -5.8 | 1/6 | 0.020 | 0.000 | 100.0% | 1.47 | 1.40 | 0.0% | 0.0% |
| SPX500 | 10 | 30.0% | +1.741 | -0.480 | +0.186 | +0.151 | +0.184 | 1.55 | +1.9 | -2.6 | 2/6 | 0.006 | 0.000 | 100.0% | 2.78 | 2.70 | 0.0% | 0.0% |
| EURUSD | 21 | 19.0% | +0.627 | -0.386 | -0.193 | -0.231 | -0.216 | 0.38 | -4.1 | -4.4 | 1/6 | 0.013 | 0.000 | 100.0% | 1.37 | 1.25 | 0.0% | 0.0% |
| GBPUSD | 39 | 53.8% | +0.362 | -0.373 | +0.023 | -0.016 | -0.018 | 1.13 | +0.9 | -1.7 | 2/6 | 0.025 | 0.000 | 100.0% | 0.90 | 0.79 | 0.0% | 0.0% |
| USDJPY | 12 | 58.3% | +0.417 | -0.464 | +0.050 | +0.015 | +0.032 | 1.26 | +0.6 | -2.3 | 2/6 | 0.008 | 0.000 | 100.0% | 0.95 | 0.88 | 0.0% | 0.0% |
| **Basket** | 148 | 39.2% | +0.599 | -0.450 | -0.039 | -0.075 | -0.074 | 0.86 | -5.7 | -12.5 | 3/6 | 0.095 | 0.000 | 99.9% | 2.85 | 1.56 | 0.0% | 0.0% |

## Per-cell 2016–2021 books (descriptive, not a separate pass gate)

| Cell | Trades | WR | Exp 0× | Exp 1× | Exp 1.5× | PF | Years + | Mean t/d | Median |fill−sweep| ATR | % correct half |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E2-A | 0 | — | — | — | — | — | 0/6 | 0.000 | — | — |
| E2-B | 0 | — | — | — | — | — | 0/6 | 0.000 | — | — |
| E2-C | 41 | 48.8% | +0.184 | +0.101 | +0.061 | 1.37 | 3/6 | 0.026 | 1.316 | 100.0% |
| E2-D | 148 | 39.2% | +0.040 | -0.039 | -0.075 | 0.86 | 3/6 | 0.095 | 1.979 | 100.0% |

## Previously-seen 2022-01-01 to 2026-11-13 (confirmation only)

Cell frozen from the official walk-forward pick for OOS year 2021: **E2-D**. Not used for tuning or for a pass. Data ends 13 Nov 2026.

Basket: mean **0.270** trades/day, median **0.000**, **99.8%** of weekdays have fewer than 4 trades. Exp 0× +0.070, 1× +0.005, 1.5× -0.025, PF 1.01, years+ 3/5. Entry location: median |fill − sweep| = 1.589 ATR, 100.0% in the correct half.

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 1× | Exp 1.5× | Dukascopy 1× | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 | Max win R | P95 win | ≥3R | ≥5R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 111 | 37.8% | +0.776 | -0.571 | -0.062 | -0.089 | -0.148 | 0.83 | -6.8 | -12.9 | 2/5 | 0.087 | 0.000 | 100.0% | 8.29 | 2.33 | 2.4% | 2.4% |
| NAS100 | 116 | 45.7% | +0.990 | -0.543 | +0.158 | +0.131 | +0.159 | 1.53 | +18.3 | -6.2 | 5/5 | 0.091 | 0.000 | 100.0% | 6.64 | 3.52 | 11.3% | 1.9% |
| SPX500 | 52 | 28.8% | +0.830 | -0.487 | -0.107 | -0.138 | -0.105 | 0.69 | -5.6 | -6.5 | 2/5 | 0.041 | 0.000 | 100.0% | 2.23 | 1.87 | 0.0% | 0.0% |
| EURUSD | 24 | 41.7% | +0.531 | -0.439 | -0.035 | -0.075 | -0.054 | 0.86 | -0.8 | -3.5 | 1/5 | 0.019 | 0.000 | 100.0% | 2.22 | 1.57 | 0.0% | 0.0% |
| GBPUSD | 16 | 56.2% | +0.347 | -0.426 | +0.009 | -0.030 | -0.028 | 1.05 | +0.1 | -1.2 | 2/5 | 0.013 | 0.000 | 100.0% | 1.04 | 0.96 | 0.0% | 0.0% |
| USDJPY | 24 | 41.7% | +0.354 | -0.509 | -0.150 | -0.185 | -0.167 | 0.50 | -3.6 | -3.6 | 2/5 | 0.019 | 0.000 | 100.0% | 1.27 | 1.26 | 0.0% | 0.0% |
| **Basket** | 343 | 40.5% | +0.788 | -0.529 | +0.005 | -0.025 | -0.027 | 1.01 | +1.6 | -17.3 | 3/5 | 0.270 | 0.000 | 99.8% | 8.29 | 2.65 | 5.0% | 1.4% |


## Notes

Official walk-forward always picked **E2-D**. The two limit cells (E2-A, E2-B) took **0** trades in 2016–2021: a fill 0.05×ATR inside the wick with the stop 0.15×ATR plus one cost unit beyond the sweep is typically under the pre-registered 0.3×ATR stop floor, so those setups are dropped before the cost cap. That floor is as declared; it is not relaxed after seeing the book.

The 10% cost cap skipped **18,273 of 18,539** otherwise-valid official-window setups (98.6%). In the previously-seen window it skipped 10,128 of 10,662 (95.0%). Tight stops make costs a large share of risk, as expected. All 148 official OOS fills (and all 343 previously-seen fills) landed in the correct half of the range. The median |fill − sweep| of 1.98 ATR on E2-D is the 25%-of-range side of the cap (working ranges are often many ATR wide), not the 0.60×ATR side.

No extra cell or parameter was added after the run. dry_run stays on.
