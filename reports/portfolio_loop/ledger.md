# Portfolio loop (target: >= 10 winning trades/week, positive avg R after costs)

Markets XAUUSD, EURUSD, GBPUSD, USDJPY, SPX500 (no BTC). Discovery only: walk-forward on 2012-2021 (4-year train, 1-year test, OOS 2016-2021). 2022+ not touched. Costs 1x and 1.5x with the pinned spreads. Script `scripts/portfolio_loop.py`; specs `loop_part1.json` (it1-3, pre-registered together) and `loop_part2.json` (it4, pre-registered after reading it1-3); full tables in `runs/`.

**Start:** frozen MOM pullback (`config/frozen/entry_loop_best.yaml`). That's 1.25 trades/week and 0.61 winners/week across the portfolio, +0.046R at 1x and +0.008R at 1.5x.

**Pre-registered rules**
- **Sleeves:** each sleeve (family + parameters) is walk-forward selected on its own, as in the entry loop. A sleeve may join the portfolio only if its own OOS avg R at 1x is at least 0. Sleeves trade independently at 1R each.
- **Keep rule for a portfolio candidate:**
  - pooled avg R at 1x is above 0, and
  - it's at least the reference's avg R minus 0.01R, and
  - either trades/week rise or avg R improves, and
  - yearly total R at 1x is at least the reference's in at least 4 of the 6 years.
- **Choosing among kept candidates:** the one with the most winners/week.
- **Winner:** a trade with R > 0 at 1x.
- **Multiple testing:** the count continues from the entry loop. Every sleeve config Sharpe, every gate and every portfolio candidate counts.

| It | Why | Change | Result (portfolio: winners/wk, trades/wk, R1 / R1.5, PF, maxDD, yrs+) | Distance to target | Kept? |
|---|---|---|---|---|---|
| 1 | Only MOM became positive, and only with limit entries | Limit/pullback entries (+10% cost cap) on ORB (38% retrace / OR-edge retest), Asia breakout (same) and VWAP fade (0.25/0.5 ATR better) | All 3 sleeves ineligible: ORB −0.129R (3.0 trades/wk), Asia −0.058R (5.2/wk), VWAP −0.102R (3.8/wk). **All negative even before costs.** Portfolio unchanged | 0.6 of 10 at +0.046R | no |
| 2 | MOM trades only 02:00-12:00 NY | MOM in the Asia session (JPY, gold) / NY afternoon (FX, gold) as sleeves | Asia: 13 trades, −0.305R. NY afternoon: 36 trades, −0.006R. The 10% cost cap rejects almost everything in those hours. Both ineligible | 0.6 of 10 at +0.046R | no |
| 3 | The ≥2-3 ATR trigger is rare | M15 MOM sleeve / M5 trigger k × 0.75 | M15: 3.7 trades/wk, +0.031R gross, **−0.026R net**, ineligible. k × 0.75 alone: 0.74 winners/wk, 1.53 trades/wk, +0.054 / +0.020, PF 1.12, DD −33.5, 3/6 years, but yearly total R ≥ ref in only 3/6 years | 0.7 of 10 at +0.054R | no (years test) |
| 4 | Losses sit in market cells that were already negative in training (USDJPY, EURUSD/gold on M15) | Walk-forward market gate: a market trades a sleeve in year y only if the picked config was positive at 1x on y-4..y-1. Applied to M5 MOM (frozen or k × 0.75) + M15 MOM | **Gated k × 0.75 M5 + gated M15: 1.09 winners/wk, 2.20 trades/wk, +0.044 / +0.020, PF 1.10, DD −30.1, 3/6 years (yearly total ≥ ref in 4/6).** Gated frozen M5 + M15: 0.98 / 1.96, +0.040 / +0.016 | **1.1 of 10 at +0.044R** | **yes** |

**Current best (after it4)**
- **Sleeves:**
  1. M5 momentum pullback with trigger k × 0.75 (range ≥ 1.5 or 2.25 × ATR14, close in the outer 25%), limit at a 38% retrace, waiting 6 bars.
  2. The same rule on M15 bars, waiting 6 M15 bars.
- **Common rules:** both use the walk-forward market gate, 10% cost cap, 50% off at 1R, break-even at 1.5R, target 2R or 3R, flat by 16:00 NY.
- **Results:** 690 trades, 2.20 trades/week, 1.09 winners/week, WR 50%. Avg R +0.100 (0x) / +0.044 (1x) / +0.020 (1.5x). PF 1.10, maxDD −30.1R.
- **Yearly avg R at 1x:** 2016 +0.115, 2017 −0.009, 2018 −0.088, 2019 −0.121, 2020 +0.183, 2021 +0.047.
- **Per market:** GBPUSD 482 trades +0.039, EURUSD 156 +0.069, SPX500 28 +0.058, XAUUSD 24 −0.028, USDJPY 0 (always gated out). **About 70% of trades are GBPUSD.**
- **Statistics:** p = 0.13, deflated Sharpe 0.00 over 1,124 config Sharpes (38 candidates), BH-FDR significant: 0.
- **Correlation:** daily R correlation between the two sleeves is 0.04. All sleeves: `daily_r_corr.md`.

**Diagnosis headline:** only momentum ignition has a gross edge. Limit entries on breakout and fade families get filled mainly when the move fails, so they turn negative even before costs. The 10% cost cap removes almost every M5 signal outside the liquid hours. Frequency rose from 1.25 to 2.2 trades/week at an unchanged avg R. The target needs about 20 trades/week, roughly 9× more.

## Iterations 5-8 (pre-registered in loop_part3.json / loop_part4.json, keep rule unchanged)

| It | Why | Change | Result (winners/wk, trades/wk, R1 / R1.5, PF, maxDD, yrs+) | Distance to target | Kept? |
|---|---|---|---|---|---|
| 5 | M15 worked once gated | Add a gated M30 momentum sleeve | M30 alone: 0.42 / 0.92, **−0.091** / −0.116, PF 0.79, 1/6 years. Ineligible | 1.1 of 10 at +0.044R | no |
| 6 | Ignitions cluster and get skipped while a position is open | Up to 2 open positions per market per sleeve. A new trade after the first closed was already allowed | M5 version −0.036R (ineligible; its gate picks change). Portfolio = M15 version only: 0.72 / 1.47, +0.039 / +0.015, PF 1.09, DD −18.2, 4/6 years | 0.7 of 10 at +0.039R | no (fewer trades) |
| 7 | Is the cap or the edge the frequency limit? | 12.5% cost cap on M15 | M15 at 12.5%: 0.26 / 0.55, −0.003R. The extra trades are negative and the gate switches markets off. **The edge is the limit, not the cap.** | 0.5 of 10 at +0.046R | no |
| 8 | Only momentum has a gross edge, so add markets | Same sleeves on AUDUSD, USDCAD, EURJPY, GER40 and NAS100 too. Free HistData M1, 2012-2021 only. Constant spreads set from Dukascopy liquid-hour medians (AUD 0.7 pip, CAD 1.0, EURJPY 0.8, GER40/NAS100 1.0 pt), because the throttled Dukascopy H1 feed couldn't deliver full models | M5 on 10 markets: **2.08 winners/wk, 4.78 trades/wk, +0.038 / +0.018**, PF 1.08, DD −41.6, 3/6 years (GER40 506 trades +0.057, NAS100 609 +0.003, AUD 49 +0.273). M15 on 10 markets: −0.003R, so ineligible, which removed M15 from the candidate. Yearly total R ≥ ref in only 3/6 years | 2.1 of 10 at +0.038R | no (years test) |

**Stalled:** none of it5-8 was kept, so the optional it9-10 were not run.

## Final summary
- **What improved:** from the frozen MOM pullback (0.61 winners/wk, 1.25 trades/wk, +0.046 / +0.008R) to the it4 portfolio (**1.09 winners/wk, 2.20 trades/wk, +0.044 / +0.020R**). That's +79% winners/week, the same avg R at 1x and better at 1.5x. Max DD −30R.
- **Distance:** 1.1 of 10 winners/week at +0.044R. The best near-miss was 2.1 of 10 at +0.038R (it8, M5 on 10 markets), which failed the years test.
- **Best rule set:** M5 momentum pullback (trigger k × 0.75) + M15 momentum pullback, both behind the walk-forward market gate, 38% pullback limit, 10% cost cap, partial at 1R, break-even at 1.5R.
  - Yearly avg R at 1x: 2016 +0.115, 2017 −0.009, 2018 −0.088, 2019 −0.121, 2020 +0.183, 2021 +0.047.
  - Per market: GBPUSD 482 trades +0.039, EURUSD 156 +0.069, SPX500 28 +0.058, XAUUSD 24 −0.028, USDJPY 0 trades.
  - p = 0.13, deflated Sharpe 0.00 (47 candidates, 1,130 config Sharpes). Not significant.
- **Frozen candidate:** yes, weakly. `config/frozen/portfolio_loop_best.yaml` (6 fixed cells) and `paper_test_plan.md`. **Not started.**
- **Why 10 winners/week is out of reach with these markets:**
  - Every family except momentum is negative even before costs.
  - Momentum's gross edge (~+0.10R) only survives on the rare, large ignitions.
  - Looser triggers, extra sessions, a higher cost cap, concurrent positions and M30 all added trades with ≤ 0 expectancy.
  - Even 10 markets gave about 2 winners/week.
  - Reaching 10 at positive R would need roughly 5× more independent edge, not more of the same signal.
