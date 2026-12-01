# E2 zero-cost EXPLORATORY re-run — 2012–2021

**EXPLORATORY. Not a pass test. Not added to the BH count.** Official E2 results stand.
Protocol: `reports/e2_zero_cost/protocol.md`, commit `eeeaa9f9825f09bce3e6733dcbcf1497e23dd0c0`. Zero spread, commission and slippage. The 10% cost cap is off. The 0.3×ATR stop floor is kept (minimum stop-distance / noise filter, not a cost rule). Walk-forward OOS 2016–2021, six markets, pooled train pick scored on zero-cost R. Chandelier(22,3), flatten 16:00 America/New_York.

Basket: **843** trades, mean **0.538** /day, median **0.000**, **98.7%** of weekdays have fewer than 4 trades. Expectancy **+0.086**, PF **1.23**, years+ 5/6, max DD -23.6. Walk-forward picks: {2016: 'E2-C', 2017: 'E2-C', 2018: 'E2-C', 2019: 'E2-C', 2020: 'E2-C', 2021: 'E2-C'}.

Removing the 10% cost cap added back **3013** of **3196** otherwise-valid official-window setups (those that pass location, half and the 0.3×ATR floor, but would have failed the cap at 1× Exness raw).

## Walk-forward OOS 2016–2021 (zero-cost, exploratory)

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp (0×) | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 171 | 42.1% | +0.745 | -0.723 | -0.092 | 0.77 | -15.8 | -22.2 | 3/6 | 0.109 | 0.000 | 100.0% |
| NAS100 | 85 | 40.0% | +0.917 | -0.615 | -0.002 | 0.99 | -0.2 | -7.3 | 3/6 | 0.054 | 0.000 | 100.0% |
| SPX500 | 96 | 51.0% | +0.688 | -0.705 | +0.006 | 1.02 | +0.6 | -9.7 | 3/6 | 0.061 | 0.000 | 100.0% |
| EURUSD | 178 | 51.1% | +1.306 | -0.744 | +0.317 | 1.90 | +56.4 | -6.4 | 6/6 | 0.114 | 0.000 | 100.0% |
| GBPUSD | 146 | 54.1% | +1.070 | -0.780 | +0.221 | 1.62 | +32.3 | -8.6 | 3/6 | 0.093 | 0.000 | 100.0% |
| USDJPY | 167 | 41.3% | +0.967 | -0.700 | -0.007 | 0.98 | -1.2 | -16.0 | 2/6 | 0.107 | 0.000 | 100.0% |
| **Basket** | 843 | 46.7% | +0.987 | -0.716 | +0.086 | 1.23 | +72.1 | -23.6 | 5/6 | 0.538 | 0.000 | 98.7% |

## Per-cell 2016–2021 books (descriptive, zero-cost, not a pass gate)

| Cell | Trades | WR | Exp (0×) | PF | Years + | Mean t/d | Med t/d | % days <4 | Avg win R | Avg loss R | Max DD R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E2-A | 0 | — | — | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — |
| E2-B | 0 | — | — | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — |
| E2-C | 843 | 46.7% | +0.086 | 1.23 | 5/6 | 0.538 | 0.000 | 98.7% | +0.987 | -0.716 | -23.6 |
| E2-D | 1339 | 45.3% | +0.036 | 1.10 | 3/6 | 0.855 | 0.000 | 96.4% | +0.852 | -0.645 | -31.5 |

### E2-C by market (2016–2021, descriptive, zero-cost)

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp (0×) | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 171 | 42.1% | +0.745 | -0.723 | -0.092 | 0.77 | -15.8 | -22.2 | 3/6 | 0.109 | 0.000 | 100.0% |
| NAS100 | 85 | 40.0% | +0.917 | -0.615 | -0.002 | 0.99 | -0.2 | -7.3 | 3/6 | 0.054 | 0.000 | 100.0% |
| SPX500 | 96 | 51.0% | +0.688 | -0.705 | +0.006 | 1.02 | +0.6 | -9.7 | 3/6 | 0.061 | 0.000 | 100.0% |
| EURUSD | 178 | 51.1% | +1.306 | -0.744 | +0.317 | 1.90 | +56.4 | -6.4 | 6/6 | 0.114 | 0.000 | 100.0% |
| GBPUSD | 146 | 54.1% | +1.070 | -0.780 | +0.221 | 1.62 | +32.3 | -8.6 | 3/6 | 0.093 | 0.000 | 100.0% |
| USDJPY | 167 | 41.3% | +0.967 | -0.700 | -0.007 | 0.98 | -1.2 | -16.0 | 2/6 | 0.107 | 0.000 | 100.0% |
| **Basket** | 843 | 46.7% | +0.987 | -0.716 | +0.086 | 1.23 | +72.1 | -23.6 | 5/6 | 0.538 | 0.000 | 98.7% |

### E2-D by market (2016–2021, descriptive, zero-cost)

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp (0×) | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 262 | 42.4% | +0.728 | -0.644 | -0.055 | 0.85 | -14.4 | -18.9 | 1/6 | 0.167 | 0.000 | 100.0% |
| NAS100 | 125 | 46.4% | +0.901 | -0.619 | +0.086 | 1.26 | +10.8 | -6.5 | 4/6 | 0.080 | 0.000 | 100.0% |
| SPX500 | 133 | 47.4% | +0.696 | -0.623 | +0.002 | 1.00 | +0.2 | -11.9 | 3/6 | 0.085 | 0.000 | 100.0% |
| EURUSD | 315 | 47.0% | +0.958 | -0.663 | +0.105 | 1.30 | +33.0 | -8.2 | 5/6 | 0.201 | 0.000 | 100.0% |
| GBPUSD | 276 | 47.8% | +0.878 | -0.661 | +0.077 | 1.23 | +21.4 | -17.5 | 3/6 | 0.176 | 0.000 | 100.0% |
| USDJPY | 228 | 41.2% | +0.866 | -0.632 | -0.011 | 0.97 | -2.6 | -23.3 | 2/6 | 0.146 | 0.000 | 100.0% |
| **Basket** | 1339 | 45.3% | +0.852 | -0.645 | +0.036 | 1.10 | +48.4 | -31.5 | 3/6 | 0.855 | 0.000 | 96.4% |

### E2-A by market (2016–2021, descriptive, zero-cost)

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp (0×) | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |
| NAS100 | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |
| SPX500 | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |
| EURUSD | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |
| GBPUSD | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |
| USDJPY | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |
| **Basket** | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |

### E2-B by market (2016–2021, descriptive, zero-cost)

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp (0×) | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |
| NAS100 | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |
| SPX500 | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |
| EURUSD | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |
| GBPUSD | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |
| USDJPY | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |
| **Basket** | 0 | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% |

## Previously-seen 2022-01-01 to 2026-11-13 (EXPLORATORY, confirmation only)

Cell frozen from this zero-cost run's official 2021 walk-forward pick: **E2-C**. Not used for tuning or for a pass. Data ends 13 Nov 2026. Costs remain zero; the 10% cap stays off.

Basket: **856** trades, mean **0.674** /day, median **0.000**, **98.0%** of weekdays have fewer than 4 trades. Exp **+0.112**, PF 1.29, years+ 4/5, max DD -24.7. Cap removal added back **1683** of **2122** otherwise-valid setups in this window (would have failed the 10% cap at 1× Exness raw).

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp (0×) | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 130 | 43.1% | +1.017 | -0.758 | +0.007 | 1.02 | +0.9 | -12.0 | 2/5 | 0.102 | 0.000 | 100.0% |
| NAS100 | 123 | 43.9% | +0.853 | -0.698 | -0.017 | 0.96 | -2.1 | -20.9 | 2/5 | 0.097 | 0.000 | 100.0% |
| SPX500 | 108 | 41.7% | +0.718 | -0.675 | -0.094 | 0.76 | -10.2 | -14.3 | 1/5 | 0.085 | 0.000 | 100.0% |
| EURUSD | 181 | 46.4% | +1.592 | -0.753 | +0.348 | 1.89 | +63.0 | -9.1 | 3/5 | 0.143 | 0.000 | 100.0% |
| GBPUSD | 171 | 51.5% | +1.177 | -0.708 | +0.262 | 1.76 | +44.9 | -8.8 | 4/5 | 0.135 | 0.000 | 100.0% |
| USDJPY | 143 | 46.9% | +0.840 | -0.765 | -0.002 | 0.99 | -0.3 | -10.0 | 2/5 | 0.113 | 0.000 | 100.0% |
| **Basket** | 856 | 46.0% | +1.089 | -0.728 | +0.112 | 1.29 | +96.2 | -24.7 | 4/5 | 0.674 | 0.000 | 98.0% |


## Notes

The 0.3×ATR stop floor was **kept**. E1/E2 pre-registration lists it as a separate skip from the 10% cost cap (a minimum stop-distance / noise filter). The “one cost unit” pad on the stop existed only so the stop sits outside the spread; with costs at zero that pad is 0.

That is why the two limit cells (E2-A, E2-B) still have **0** trades: a fill 0.05×ATR inside the wick with a 0.15×ATR buffer is typically under 0.3×ATR once the cost-unit pad is gone. Official E2 had counted 18,273 cap skips out of 18,539 otherwise-valid setups, but many of those only cleared the floor because of that pad. In this zero-cost geometry, 3,196 official-window setups clear the floor, and removing the cap adds back **3,013** of them (94.3%). Frequency is still well under 4 trades/day (walk-forward mean 0.54; E2-D descriptive 0.86).
