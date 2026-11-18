# Improvement loop: iteration ledger (discovery 2012-2021 only, walk-forward 4y train / 1y test, OOS 2016-2021)

Family: ICT trend continuation, variants A/B/C, 48 configs per market. Each test year, each market picks its best train config. Results are pooled over XAUUSD, EURUSD, GBPUSD, USDJPY and SPX500.
Keep rule: pooled OOS avg R at 1x must improve, AND the yearly avg R must be no more than 0.01R worse than the reference in at least 4 of 6 years.
Candidates were pre-registered before the run (reports/improve_loop/loop_part1.json), and the keep rule picked the winners automatically.
Multiple testing: 9 candidates in total (plus the baseline), which is 2,002 config Sharpes in the registry (trials.json). The deflated Sharpe is checked against all of them, with BH-FDR at q=0.10 across candidates.
No 2022+ data was loaded: bars are clipped to before 2022-01-01, and the hold-out guard stayed locked.

| # | why it failed | what changed | avg R 1x | avg R 1.5x | trades/wk/mkt | PF 1x | max DD (R) | years + | kept? |
|---|---|---|---|---|---|---|---|---|---|
| 0 | baseline | (none) | -0.145 | -0.198 | 0.63 | 0.73 | -152 | 0/6 | reference |
| 1 | costs are ~70% of the loss (-101R of -143R); trades whose entry cost is 20%+ of risk lose even before costs | **skip a trade if its entry cost is more than 15% of risk** (decided at 1x) | **-0.086** | -0.120 | 0.45 | 0.83 | -75 | 2/6 | **yes** (holds 6/6 yrs) |
| 1b | same | skip if cost > 10% of risk | -0.049 | -0.079 | 0.36 | 0.89 | -42 | 2/6 | no: better on average, but only 3/6 yrs held |
| 1c | same | stop floor/buffer on structure-TF ATR (wider stop) | -0.149 | -0.202 | 0.66 | 0.72 | -162 | 0/6 | no |
| 2 | IFVG/OB entries lose before costs (-0.26/-0.18R); FVG ~0 | FVG entries only | -0.087 | -0.122 | 0.47 | 0.82 | -80 | 2/6 | no (3/6 yrs) |
| 2b | edge entry = worst price | limit at zone midpoint (CE) | -0.092 | -0.129 | 0.49 | 0.82 | -82 | 1/6 | no |
| 3 | 46% of trades die before +1R (-490R); the partial plus break-even at 1R caps the winners | **move to break-even at +1.5R instead of +1R** (50% partial at 1R kept) | **-0.050** | -0.088 | 0.43 | 0.89 | -45 | 2/6 | **yes** (5/6 yrs) |
| 3b | same | no partial, break-even at 1R, targets 2R/3R/liq | -0.093 | -0.123 | 0.45 | 0.81 | -84 | 2/6 | no |
| 3c | same | trail 1R behind best price after +1R | -0.089 | -0.125 | 0.46 | 0.82 | -78 | 2/6 | no |

| 4 | no condition wins on its own, but market × session cells differ | **learned market × session filter** (each train window keeps the pairs with train avg R > 0 and n ≥ 100) | **+0.021** | -0.000 | 0.07 | 1.05 | -6 | 3/6 | **yes** (4/6 yrs), but only 112 trades |
| 4b | the lowest-volatility quintile is the worst | learned D1-ATR-percentile filter | -0.091 | -0.133 | 0.05 | 0.82 | -13 | 1/3 | no |
| 5 | 30% of trades never reach +0.5R (weak follow-through) | require a displacement BOS bar (body ≥ 1× structure ATR) | -0.133 | -0.162 | 0.07 | 0.75 | -21 | 2/3 | no |
| 5b | trades costing 10-15% of risk still get through | cost cap 12% | -0.064 | -0.104 | 0.12 | 0.87 | -25 | 3/6 | no |
| 6 | 0.07 trades/week per market, far below target | allow up to 2 BOS setups per side per session | -0.052 | -0.073 | 0.08 | 0.90 | -20 | 2/6 | no |

| 7 | costs still the main drag; 0.07 trades/wk leaves no power | higher execution TF: M30/H1 structure + M15 entry (variants D/E), no session filter | -0.053 | -0.080 | 0.47 | 0.87 | -57 | 1/6 | no (vs reference +0.021) |
| 7' | same | H1 structure only (E) | -0.097 | -0.122 | 0.41 | 0.75 | -69 | 1/6 | no |
| 7b | same | D/E + learned market x session filter | -0.058 | -0.085 | 0.10 | 0.86 | -11 | 2/6 | no |
| 7b' | same | E + learned market x session filter | -0.025 | -0.047 | 0.09 | 0.93 | -11 | 3/5 | no |
| 8 | EURUSD London and SPX500 NY are the only cells positive in BOTH families (A/B/C via the learned filter; D/E: +0.125R 5/6 yrs, +0.056R 4/6 yrs) | **fixed universe EURUSD London + SPX500 NY, higher TF D/E, no learned filter** | **+0.098** | **+0.077** | 0.23 per cell (0.46 total) | 1.28 | -7 | 4/6 | **yes** (4/6 yrs). Selection-biased: the cells were picked from 2016-2021 results |
| 8' | same | same cells, all variants A-E | -0.039 | -0.055 | 0.22 per cell | 0.91 | -12 | 2/6 | no |

**Current best (after iteration 3):** -0.050R at 1x, -0.088R at 1.5x, +0.009R before costs. Win rate 44%, PF 0.89, max DD -45R, 0.43 trades/week per market, cost 8.4% of risk.
Yearly avg R at 1x: 2016 +0.006, 2017 -0.181, 2018 +0.090, 2019 -0.282, 2020 -0.020, 2021 -0.058.
Deflated Sharpe 0.00; no candidate is significant under BH-FDR. **Still not profitable.** Overall, -0.145R improved to -0.050R, a gain of about 0.10R per trade, mostly from cutting costs.

**Current best (after iteration 6, iterations 5-6 rejected):** iteration 3 plus the learned market × session filter. It kept EURUSD London and SPX500 NY in 2016-2019, EURUSD London in 2020, and USDJPY London in 2021.
+0.021R at 1x, -0.000R at 1.5x, +0.078R before costs. Win rate 47%, PF 1.05, max DD -6R, 112 trades in 6 years (0.07/week per market, ~19 trades/year in total).
Yearly avg R at 1x: 2016 +0.067, 2017 -0.072, 2018 +0.064, 2019 -0.022, 2020 -0.083, 2021 +0.076.
One-sided p = 0.41, deflated Sharpe 0.00 against 2,574 config trials (14 candidates), BH-FDR: 0 significant.
**Verdict: improvement has stalled.** The only remaining gain comes from filtering down to about 1 trade every 3 weeks per kept market, and that gain is statistically indistinguishable from zero. It is not a tradeable edge, and it does not meet the frequency target.

## Final (after iteration 8)

**Best rule set:** H4-trend ICT continuation, traded only on EURUSD London (H1 structure) and SPX500 NY (M30 structure). Entry is an M15 FVG limit at the near edge, with the stop beyond the leg swing (at least 1 M15 ATR). Skip a trade if its cost is more than 15% of risk. Take 50% at 1R and move to break-even at 1.5R. Target the nearest liquidity (1-4R) or 2R, and exit at session end. The config is picked each year by walk-forward (frozen spec: config/frozen/improve_loop_it8.yaml).
Results: +0.098R at 1x, +0.077R at 1.5x, +0.134R before costs. Win rate 56%, PF 1.28, max DD -7R, 143 trades in 2016-2021 (about 0.23 trades/week per cell, 0.46 in total).
Yearly avg R at 1x: 2016 +0.268, 2017 +0.109, 2018 +0.170, 2019 -0.218, 2020 +0.243, 2021 -0.011.
One-sided p = 0.10, deflated Sharpe 0.00 against 3,116 config trials (20 candidates), BH-FDR: 0 significant.
**vs baseline:** -0.145R becomes +0.098R at 1x (+0.24R per trade); -0.198R becomes +0.077R at 1.5x; PF 0.73 becomes 1.28; DD -152R becomes -7R. But trades fall from 0.63/week per market across 5 markets to 0.46/week in total across 2 cells.
**Frozen candidate: yes, for ONE weaker 2022+ check only (not run).** The edge is not statistically established, and the cells were selected after the fact. Treat the check as a falsification test: if it is not positive at 1.5x, this family is finished. The loop has stalled on the discovery data; any further tuning on 2012-2021 would be curve-fitting.
