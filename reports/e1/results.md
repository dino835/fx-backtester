# E1 premium/discount sweeps — official 2012–2021 results

Pre-registration: `reports/e1/prereg.md`, commit **`ea600b5887fbf253266975ff0d9dc861c3473100`** (committed before any E1 engine or run).
Walk-forward OOS 2016–2021, six markets, Exness raw, 2× spread on news (unit-safe mask), M5 signals, M1 path, trailing stop, flatten at 16:00 America/New_York.
Pass requires 1.5× avg R > 0, PF at 1× ≥ 1.15, ≥ 4/6 years positive, BH q < 0.10 at N = 75 (74 prior + 1), **and mean trades/day across the six-market basket ≥ 4**.

## E1 — FAIL (1.5x avgR <= 0; PF 0.4519962387991585 < 1.15; years+ 1/6; BH q=0.999999839724807 >= 0.10; mean trades/day 0.10791826309067688 < 4 (basket))

Basket frequency: mean **0.108** trades/day, median **0.000**, **100.0%** of weekdays have fewer than 4 trades. Overnight holds: 0. News-tag share: 0.083.

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 1× | Exp 1.5× | Dukascopy 1× | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 | Max win R | P95 win | ≥3R | ≥5R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 7 | 57.1% | +0.463 | -0.284 | +0.143 | +0.116 | +0.095 | 2.18 | +1.0 | -0.8 | 1/6 | 0.004 | 0.000 | 100.0% | 1.34 | 1.21 | 0.0% | 0.0% |
| NAS100 | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| SPX500 | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| EURUSD | 69 | 26.1% | +0.387 | -0.395 | -0.191 | -0.225 | -0.211 | 0.35 | -13.2 | -13.2 | 0/6 | 0.044 | 0.000 | 100.0% | 1.77 | 1.42 | 0.0% | 0.0% |
| GBPUSD | 93 | 22.6% | +0.547 | -0.332 | -0.134 | -0.162 | -0.152 | 0.48 | -12.4 | -13.0 | 1/6 | 0.059 | 0.000 | 100.0% | 2.05 | 1.93 | 0.0% | 0.0% |
| USDJPY | 0 | — | — | — | — | — | — | — | 0 | — | 0/6 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| **Basket** | 169 | 25.4% | +0.472 | -0.357 | -0.146 | -0.176 | -0.166 | 0.45 | -24.6 | -24.8 | 1/6 | 0.108 | 0.000 | 100.0% | 2.05 | 1.74 | 0.0% | 0.0% |

## Previously-seen 2022-01-01 to 2026-11-13 (confirmation only)

Cells frozen from the official 2018–2021 train pick (the cell used for OOS year 2021). Not used for tuning or for a pass. Data ends 13 Nov 2026.

Basket: mean **0.068** trades/day, median **0.000**, **100.0%** of weekdays have fewer than 4 trades. Exp 1× -0.056, 1.5× -0.096, PF 0.76, years+ 2/5.

| Market | Trades | Win rate | Avg win R | Avg loss R | Exp 1× | Exp 1.5× | Dukascopy 1× | PF | Total R | Max DD R | Years + | Mean t/d | Med t/d | % days <4 | Max win R | P95 win | ≥3R | ≥5R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| NAS100 | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| SPX500 | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| EURUSD | 46 | 32.6% | +0.675 | -0.346 | -0.013 | -0.045 | -0.056 | 0.95 | -0.6 | -6.8 | 2/5 | 0.036 | 0.000 | 100.0% | 2.13 | 1.78 | 0.0% | 0.0% |
| GBPUSD | 40 | 37.5% | +0.333 | -0.367 | -0.105 | -0.154 | -0.139 | 0.54 | -4.2 | -5.9 | 1/5 | 0.031 | 0.000 | 100.0% | 1.01 | 0.90 | 0.0% | 0.0% |
| USDJPY | 0 | — | — | — | — | — | — | — | 0 | — | 0/5 | 0.000 | 0.000 | 100.0% | — | — | — | — |
| **Basket** | 86 | 34.9% | +0.504 | -0.355 | -0.056 | -0.096 | -0.095 | 0.76 | -4.8 | -12.4 | 2/5 | 0.068 | 0.000 | 100.0% | 2.13 | 1.55 | 0.0% | 0.0% |

## 26–27 Nov 2026 gold

Cached HistData still ends on **13 Nov 2026**. There are no M1 bars for 26–27 Nov.

## Notes (not used to change a verdict)

- **E1 is very sparse.** The walk-forward 30-trade train gate never turned on NAS100, SPX500 or USDJPY in any OOS year, and XAUUSD only in 2016 (7 trades, all E1-D). The official book is almost entirely E1-D (Asia bias + M5 break of structure + Chandelier 22,3) on EURUSD and GBPUSD. The tighter rejection-wick cells (E1-A/B/C) rarely survived the 10% cost cap, because the stop sits just beyond a sweep wick.
- **Gross (0×) average R is still −0.084.** Costs are not what flips the verdict. There were no official winners of 3R or more (max +2.05R).
- **11 Jan 2016 XAUUSD and 18 Dec 2018 NAS100:** no E1 cell (A–D) produced a fill on either day, so those charts could not be redrawn under the new rule. The six sample charts are other official 2016–2021 OOS trades. All six also exited on the trailing stop (the official set had no large session-flatten winners).
- Branch: `e1-range`, based on `6a5a99e`. dry_run unchanged. No broker connection. Trade-level files live under `/workspace/e1_6a5a99e/` and are not in git.
