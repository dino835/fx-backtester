# Session-open O1–O3 — official 2012–2021 results

Pre-registration: `reports/session_open/prereg.md`, commit **`06eea5309a305689e8bd34bd499c384c121495d5`** (committed before any O1/O2/O3 run).
Walk-forward OOS 2016–2021, Exness raw costs, 2× spread on news, tick/M1 resolver, no swap. Hold-out locked.
Pass requires 1.5× avg R > 0, PF at 1× ≥ 1.15, ≥ 4/6 years positive, and BH q < 0.10 at N = 70 (66 prior + 4).

## O1 — FAIL (1.5x avgR <= 0; PF 0.8140286049268569 < 1.15; years+ 0/6; BH q=1.000 >= 0.10)

| Market | Trades | Trades/day | Win rate | Avg R 1× | Avg R 1.5× | Avg R Dukascopy 1× | PF | Max DD R | Years + | Winners/wk |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 673 | 0.430 | 33% | -0.079 | -0.117 | -0.146 | 0.88 | -70.2 | 2/6 | 0.71 |
| NAS100 | 383 | 0.245 | 42% | -0.124 | -0.153 | -0.113 | 0.74 | -50.7 | 1/6 | 0.52 |
| SPX500 | 138 | 0.088 | 38% | -0.212 | -0.238 | -0.200 | 0.55 | -33.7 | 1/6 | 0.17 |
| **Pooled** | 1194 | 0.762 | 37% | -0.109 | -0.143 | -0.142 | 0.81 | -146.8 | 0/6 | 1.39 |

Pooled trades/day across 3 markets: **0.762** vs ~4/day aim.

## O2 — FAIL (1.5x avgR <= 0; PF 0.8839158017466562 < 1.15; years+ 3/6; BH q=1.000 >= 0.10)

| Market | Trades | Trades/day | Win rate | Avg R 1× | Avg R 1.5× | Avg R Dukascopy 1× | PF | Max DD R | Years + | Winners/wk |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 91 | 0.058 | 35% | -0.075 | -0.091 | -0.074 | 0.88 | -12.1 | 3/6 | 0.10 |
| NAS100 | 0 | 0 | — | — | — | — | — | — | 0/6 | 0 |
| SPX500 | 0 | 0 | — | — | — | — | — | — | 0/6 | 0 |
| **Pooled** | 91 | 0.058 | 35% | -0.075 | -0.091 | -0.074 | 0.88 | -12.1 | 3/6 | 0.10 |

Pooled trades/day across 3 markets: **0.058** vs ~4/day aim.

## O3 — FAIL (1.5x avgR <= 0; PF 0.9602034432897277 < 1.15; years+ 1/6; BH q=1.000 >= 0.10)

| Market | Trades | Trades/day | Win rate | Avg R 1× | Avg R 1.5× | Avg R Dukascopy 1× | PF | Max DD R | Years + | Winners/wk |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 186 | 0.119 | 35% | -0.045 | -0.063 | -0.069 | 0.93 | -29.8 | 1/6 | 0.21 |
| NAS100 | 53 | 0.034 | 42% | +0.020 | -0.040 | +0.034 | 1.03 | -15.3 | 1/6 | 0.07 |
| SPX500 | 3 | 0.002 | 67% | +0.387 | +0.363 | +0.398 | 2.13 | -1.0 | 1/6 | 0.01 |
| **Pooled** | 242 | 0.155 | 37% | -0.025 | -0.053 | -0.041 | 0.96 | -29.8 | 1/6 | 0.28 |

Pooled trades/day across 3 markets: **0.155** vs ~4/day aim.

## P — FAIL (1.5x avgR <= 0; PF 0.8099253804318756 < 1.15; years+ 0/6; BH q=1.000 >= 0.10)

| Market | Trades | Trades/day | Win rate | Avg R 1× | Avg R 1.5× | Avg R Dukascopy 1× | PF | Max DD R | Years + | Winners/wk |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 728 | 0.465 | 33% | -0.091 | -0.125 | -0.152 | 0.86 | -88.1 | 0/6 | 0.77 |
| NAS100 | 392 | 0.250 | 41% | -0.119 | -0.154 | -0.107 | 0.76 | -49.8 | 1/6 | 0.52 |
| SPX500 | 138 | 0.088 | 38% | -0.212 | -0.238 | -0.200 | 0.55 | -33.7 | 1/6 | 0.17 |
| **Pooled** | 1258 | 0.803 | 36% | -0.113 | -0.146 | -0.143 | 0.81 | -162.1 | 0/6 | 1.46 |

Portfolio trades/day across 3 markets (overlap reduced): **0.803** vs ~4/day aim.

## Previously-seen check: 2022-01-01 to 2026-11-13 (confirmation only, not a pass gate)

Cells frozen from the 2018–2021 train window (the 2021 OOS pick). NAS100 2022–2026 was fetched from free HistData after pre-registration. Data ends 13 Nov 2026 for all three markets.

### O1 (previously seen)
| Market | Trades | Trades/day | Win rate | Avg R 1× | Avg R 1.5× | PF | Max DD R | Years + |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 1068 | 0.819 | 36% | -0.005 | -0.032 | 0.99 | -93.0 | 3/5 |
| NAS100 | 1057 | 0.811 | 43% | -0.026 | -0.043 | 0.95 | -56.8 | 1/5 |
| SPX500 | 533 | 0.409 | 43% | -0.068 | -0.094 | 0.86 | -39.8 | 0/5 |
| **Pooled** | 2658 | 2.038 | 40% | -0.026 | -0.049 | 0.95 | -135.4 | 1/5 |

### O2 (previously seen)
| Market | Trades | Trades/day | Win rate | Avg R 1× | Avg R 1.5× | PF | Max DD R | Years + |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 141 | 0.108 | 30% | -0.176 | -0.191 | 0.75 | -28.4 | 1/5 |
| NAS100 | 0 | 0 | — | — | — | — | — | 0/5 |
| SPX500 | 0 | 0 | — | — | — | — | — | 0/5 |
| **Pooled** | 141 | 0.108 | 30% | -0.176 | -0.191 | 0.75 | -28.4 | 1/5 |

### O3 (previously seen)
| Market | Trades | Trades/day | Win rate | Avg R 1× | Avg R 1.5× | PF | Max DD R | Years + |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 574 | 0.440 | 33% | -0.030 | -0.067 | 0.96 | -64.2 | 3/5 |
| NAS100 | 567 | 0.435 | 36% | -0.057 | -0.074 | 0.91 | -41.5 | 1/5 |
| SPX500 | 166 | 0.127 | 33% | -0.167 | -0.199 | 0.73 | -29.0 | 0/5 |
| **Pooled** | 1307 | 1.002 | 34% | -0.059 | -0.087 | 0.91 | -106.0 | 2/5 |

### P (previously seen)
| Market | Trades | Trades/day | Win rate | Avg R 1× | Avg R 1.5× | PF | Max DD R | Years + |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD | 1110 | 0.851 | 35% | -0.011 | -0.043 | 0.98 | -86.2 | 3/5 |
| NAS100 | 1085 | 0.832 | 41% | -0.020 | -0.038 | 0.96 | -43.1 | 2/5 |
| SPX500 | 576 | 0.442 | 41% | -0.097 | -0.124 | 0.81 | -56.0 | 0/5 |
| **Pooled** | 2771 | 2.125 | 38% | -0.032 | -0.058 | 0.95 | -127.6 | 2/5 |

## 26–27 Nov 2026 gold (the screenshot day)

Cached HistData, including a free refresh of the November 2026 zip fetched on 27 Nov 2026 after pre-registration, **still ends on 13 Nov 2026**. There are no M1 bars for 26–27 Nov, so no family can be checked against the ~3565–3684 long. This is a data gap, not a skip.

## Notes (not used to change a verdict)

- **Screenshots are selected winners.** A single gold long of ~120 points, or a filmed NQ short, is not an expectancy. The pre-registered rules that try to catch that *class* of session-open expansion all fail walk-forward 2016–2021 after costs.
- **News tag bug:** a tagging error marked every bar as a high-impact news bar, so the official 1× and 1.5× columns used a 2× Exness spread on every trade (slightly harsh). This was not re-run. Gross (0×) average R on the same official OOS trades is still **−0.038 (O1), −0.041 (O2), and +0.052 (O3)**. O3’s gross edge dies at 1× costs. None of the four official tests would pass the 1.5× / PF / years gates on that basis.
- **O2 on NAS100 and SPX500:** the walk-forward gate never turned them on (< 30 train trades in every year). Only gold produced O2 OOS trades.
- **O3 SPX500** had only 3 official OOS trades; that cell is noise, not a lead.
- Branch: `session-open`, based on `55993579`. No push, no broker connection, dry_run unchanged. Trade-level files live under `/workspace/session_open_5599357/` and are not in git.
