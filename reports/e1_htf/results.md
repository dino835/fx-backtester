# E1-HTF — official 2012–2021 results

Pre-registration: `reports/e1_htf/prereg.md`, commit **`ced876421e8ff4bf2b81ad152679a395553bed8f`** (committed before any E1-HTF engine or run).
E1 entry rules are unchanged. Two official tests: E1-HTF-A (D1 EMA50 vs EMA200) and E1-HTF-B (H4 HH+HL / LH+LL structure). Walk-forward OOS 2016–2021, six markets, Exness raw, 2× spread on news, M5 signals, M1 path. BH N = 77 (75 prior + 2).
Pass requires 1.5× avg R > 0, PF at 1× ≥ 1.15, ≥ 4/6 years positive, BH q < 0.10, and mean trades/day across the six-market basket ≥ 4.

## Change versus official E1 (2016–2021 OOS basket)

| | Trades | WR | Exp 1× | Exp 1.5× | PF | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E1 (baseline) | 169 | 25.4% | -0.146 | -0.176 | 0.45 | -24.8 | 1/6 | 0.108 | 0.000 | 100.0% |
| E1-HTF-A | 48 | 22.9% | -0.069 | -0.098 | 0.71 | -6.4 | 1/6 | 0.031 | 0.000 | 100.0% |
| E1-HTF-B | 0 | — | — | — | — | — | 0/6 | 0.000 | 0.000 | 100.0% |

## Overlay: official E1 trades dropped by the HTF filter

Descriptive only (not a third official test). The already-frozen 2016–2021 E1 OOS book, re-tagged with each filter at the session open. Average R is at 1× Exness raw.

| Filter | E1 trades | Removed | Removed avg R (1×) | Removed avg R (1.5×) | Kept | Kept avg R (1×) |
|---|---:|---:|---:|---:|---:|---:|
| E1-HTF-A | 169 | 90 | -0.141 | -0.172 | 79 | -0.151 |
| E1-HTF-B | 169 | 105 | -0.119 | -0.149 | 64 | -0.190 |

## E1-HTF-A — FAIL (1.5x avgR <= 0; PF 0.7073107891367744 < 1.15; years+ 1/6; BH q=1.0 >= 0.10; mean trades/day 0.03065134099616858 < 4 (basket))

Basket frequency: mean **0.031** trades/day, median **0.000**, **100.0%** of weekdays have fewer than 4 trades. BH q = 1.000. Overnight holds: 0.

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 1× | Exp 1.5× | Dukascopy 1× | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 | Max win R | P95 win | ≥3R | ≥5R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| NAS100 | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| SPX500 | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| EURUSD | 19 | 21.1% | +0.676 | -0.372 | -0.151 | -0.184 | -0.175 | 0.49 | -2.9 | -3.8 | 0/6 | 0.012 | 0.000 | 100.0% | 1.77 | 1.58 | 0.0% | 0.0% |
| GBPUSD | 29 | 24.1% | +0.753 | -0.259 | -0.015 | -0.042 | -0.028 | 0.92 | -0.4 | -3.7 | 1/6 | 0.019 | 0.000 | 100.0% | 2.05 | 1.88 | 0.0% | 0.0% |
| USDJPY | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| **Basket** | 48 | 22.9% | +0.725 | -0.305 | -0.069 | -0.098 | -0.086 | 0.71 | -3.3 | -6.4 | 1/6 | 0.031 | 0.000 | 100.0% | 2.05 | 1.91 | 0.0% | 0.0% |

## E1-HTF-B — FAIL (no OOS trades; 1.5x avgR <= 0; PF None < 1.15; years+ 0/6; BH q=1.0 >= 0.10; mean trades/day 0.0 < 4 (basket))

Basket frequency: mean **0.000** trades/day, median **0.000**, **100.0%** of weekdays have fewer than 4 trades. BH q = 1.000. Overnight holds: 0.

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 1× | Exp 1.5× | Dukascopy 1× | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 | Max win R | P95 win | ≥3R | ≥5R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| NAS100 | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| SPX500 | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| EURUSD | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| GBPUSD | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| USDJPY | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| **Basket** | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |

## Previously-seen 2022-01-01 to 2026-11-13 (confirmation only)

Cells frozen from each HTF family's official 2018–2021 train pick (the cell used for OOS year 2021). Not used for tuning or for a pass. Data ends 13 Nov 2026.

### E1-HTF-A

Basket: mean **0.000** trades/day, median **0.000**, **100.0%** of weekdays have fewer than 4 trades. Exp 1× —, 1.5× —, PF —, years+ 0/5.

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 1× | Exp 1.5× | Dukascopy 1× | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 | Max win R | P95 win | ≥3R | ≥5R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| NAS100 | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| SPX500 | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| EURUSD | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| GBPUSD | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| USDJPY | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| **Basket** | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |

### E1-HTF-B

Basket: mean **0.000** trades/day, median **0.000**, **100.0%** of weekdays have fewer than 4 trades. Exp 1× —, 1.5× —, PF —, years+ 0/5.

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 1× | Exp 1.5× | Dukascopy 1× | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 | Max win R | P95 win | ≥3R | ≥5R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| NAS100 | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| SPX500 | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| EURUSD | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| GBPUSD | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| USDJPY | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| **Basket** | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |


## Notes (not used to change a verdict)

- Both cells fail every pass gate. On the frozen E1 book the filter does not add an edge: the trades it removes have a slightly *better* (less negative) average R than the trades it keeps.
- Official OOS counts are smaller than the overlay "kept" counts because walk-forward still requires at least 30 train trades in the prior four years. After the filter, E1-HTF-A only turned on for EURUSD 2017–2019 and GBPUSD 2017–2020 (48 official OOS trades, not the 79 overlay keeps). E1-HTF-B never reached 30 train trades in any window, so the official book is empty even though the filter would have kept 64 of E1's 169 trades.
- Previously-seen 2022–13 Nov 2026 is also empty: the freeze rule uses the cell picked for OOS year 2021, and no market had a 2021 pick.
- The two EURUSD shorts boss asked about: 5 Feb 2021 (−0.34R) is dropped by E1-HTF-A (D1 EMA50 still above EMA200) and kept by E1-HTF-B (H4 was LH+LL). 29 Oct 2018 (+1.77R) is kept by both (D1 EMA50 below EMA200, H4 LH+LL).
