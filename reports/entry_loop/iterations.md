# Entry-signal loop: ledger (discovery 2012-2021 only, walk-forward 4y/1y, OOS 2016-2021)

Keep rule: pooled OOS avg R at 1x must improve AND the yearly avg R must be no more than 0.01R worse than the reference in at least 4 of 6 years. Candidates were pre-registered in loop_part1.json, and the keep rule picked the winners automatically.
Multiple testing (after iteration 8): 25 candidate evaluations (including 4 from a discarded buggy run, kept in the count to be conservative), 846 config Sharpes in trials.json. Deflated Sharpe is computed against all of them, with BH-FDR at q=0.10: 0 significant.
Lessons kept in every run: 15% cost cap, 50% partial at 1R, break-even at 1.5R.

## Baselines (8 configs per market each)

| family | trades | trades/wk/pair | win rate | avg R 0x | avg R 1x | avg R 1.5x | PF 1x | max DD (R) | years + |
|---|---|---|---|---|---|---|---|---|---|
| orb (opening-range breakout) | 2326 | 1.49 | 43% | +0.022 | -0.073 | -0.112 | 0.85 | -179 | 0/6 |
| vwap (session-mean reversion) | 4061 | 2.59 | 42% | +0.009 | -0.083 | -0.131 | 0.84 | -350 | 0/6 |
| mom (momentum ignition) | 1794 | 1.15 | 42% | +0.017 | -0.076 | -0.118 | 0.85 | -163 | 1/6 |
| asia (Asian-range breakout, FX+gold) | 4364 | 3.48 | 44% | +0.005 | -0.067 | -0.099 | 0.85 | -311 | 1/6 |

## Iterations

| # | why it failed | what changed | avg R 1x | avg R 1.5x | trades/wk/pair | PF 1x | max DD | years + | kept? |
|---|---|---|---|---|---|---|---|---|---|
| 1 | entries costing 10-15% of risk lose even before costs, in every family | **cost cap 10%** (tested on all 4 families; reference = best baseline, asia -0.067R) | mom **-0.025** / orb -0.038 / asia -0.049 / vwap -0.063 | mom -0.061 | mom 0.77 | mom 0.95 | mom -57 | mom 1/6 | **yes: mom + cap 10%** (all 4 passed; mom best, 5/6 years held) |
| 2 | market x session cells and ATR regimes differ | learned market x session filter / learned ATR-regime filter (both re-learned on each train window) | -0.041 / +0.058 (only 27 trades) | -0.090 / +0.005 | 0.14 / 0.02 | 0.91 / 1.15 | -29 / -5 | 1/5 / 1/2 | no (2 and 1 years held) |
| 3 | losses are early stops; time exits and targets carry the profit | stop 1.5x wider / target 3R | -0.069 / -0.054 | -0.101 / -0.090 | 1.80 / 0.86 | 0.85 / 0.89 | -216 / -101 | 0/6 / 1/6 | no |

| 4 | costs (~0.09R) still exceed the thin gross edge | trade only the cheapest hours (spread <= trailing 250-day median for that clock hour) / cost cap 7.5% | -0.041 / -0.062 | -0.079 / -0.089 | 0.84 / 0.58 | 0.91 / 0.86 | -70 / -70 | 1/6 / 0/6 | no |
| 5 | 33-41% of trades are stopped before +0.5R (no follow-through) | one confirming close before entry / **50%-pullback limit entries only** | -0.010 / **+0.039** | -0.041 / +0.019 | 0.85 / 0.07 | 0.98 / 1.08 | -45 / -8 | 3/6 / 3/6 | **yes: limit-only** (both passed; the keep rule takes the higher avg R, but only 103 trades) |
| 6 | more frequency from two families with gross edge | portfolio MOM + ORB (each selected on its own) | -0.032 | -0.062 | 0.79 | 0.93 | -62 | 3/6 | no |
| 7 | limit-only is too rare (0.07/wk/pair); fill rate is the constraint | lower ignition threshold (k x 0.75) / **shallower 38% pullback limit** | +0.003 / **+0.046** | -0.040 / +0.008 | 0.09 / 0.25 | 1.01 / 1.10 | -16 / -31 | 4/6 / 3/6 | **yes: 38% pullback** |
| 8 | 38% almost 4x'd the fills and raised avg R | 25% pullback / 38% pullback with the limit waiting 12 bars | -0.054 / +0.035 | -0.083 / -0.003 | 0.68 / 0.30 | 0.89 / 1.08 | -83 / -29 | 1/6 / 4/6 | no; **stalled** |

Bug note: the first it2/it3 run had a de-duplication bug in the learned-filter training pool. It dropped identical losing trades across configs but kept the target-dependent winners, which biased the train means upward. I fixed it and re-ran it2/it3; the invalid outputs are kept in runs/invalid_dedupe_bug/, and those trials stay in the multiple-testing count.

**Current best:** momentum ignition (range-expansion M5 bar >= 2-3x ATR closing in its outer 25%, market or 50%-pullback entry, stop beyond the bar, 2R/3R target, picked per market each year), with a **10% cost cap**, 50% at 1R and break-even at 1.5R.
Results: 1,208 trades, 0.77 trades/week per pair, win rate 45%. Avg R +0.038 before costs, -0.025 at 1x, -0.061 at 1.5x. PF 0.95, max DD -57R.
Yearly avg R at 1x: 2016 -0.069, 2017 -0.061, 2018 -0.066, 2019 +0.134, 2020 -0.018, 2021 -0.009 (1/6 positive). Per market at 1x: XAUUSD +0.029, GBPUSD +0.036, EURUSD -0.050, SPX500 -0.062, USDJPY -0.108.
Deflated Sharpe 0.00; **not profitable.**

## Final (after iteration 8, improvement stalled)

**Best rule set: MOM pullback.** In the active hours (02:00-12:00 NY for FX/gold, 09:45-15:30 NY for SPX), an M5 bar whose range is at least k × ATR14 (k = 2 or 3, picked per market) and that closes in its outer 25% in the bar's direction is the trigger.
- Entry: a limit order at a 38% retrace of that bar, waiting up to 6 bars (cancelled if the stop is hit first).
- Stop: beyond the bar's far extreme + 0.1 ATR.
- Cost filter: skip if the entry cost is over 10% of risk.
- Exits: 50% off at +1R, break-even at +1.5R, target 2R or 3R (picked per market), flat at 16:00 NY (15:55 for SPX).
Walk-forward 2016-2021: **392 trades, 0.25 trades/week per pair, win rate 49%, avg R +0.089 at 0x / +0.046 at 1x / +0.008 at 1.5x, PF 1.10, max DD -31R, 3/6 years positive.**
Yearly avg R at 1x: 2016 +0.026, 2017 -0.087, 2018 -0.180, 2019 -0.032, 2020 +0.212, 2021 +0.255. Per market at 1x: SPX500 +0.343 (35 trades), GBPUSD +0.059 (116), EURUSD +0.048 (139), XAUUSD +0.017 (37), USDJPY -0.129 (65).
One-sided p = 0.19; deflated Sharpe 0.00 against 846 config trials (25 candidates); BH-FDR: 0 significant.
**vs the best baseline (asia, -0.067R):** +0.11R per trade at 1x and +0.11R at 1.5x, but frequency falls from 3.48 to 0.25 trades/week per pair.
**Frozen candidate for the paper test: yes, weakly.** It is the only setup positive at 1.5x costs, but the edge is not statistically established. Spec: config/frozen/entry_loop_best.yaml; plan: reports/entry_loop/paper_test_plan.md. Not started.
