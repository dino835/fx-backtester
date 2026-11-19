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

**Proposed next iterations (5-8)**, one change each, all pre-registered:
5. **M30 momentum sleeve with the same WF gate.** M15 only worked once gated; on M30, costs are a smaller share of risk, so the 10% cap rejects fewer signals.
6. **Re-entry.** Allow a second signal per market per day per sleeve, only after the first trade is closed. Today it's one position at a time, and later ignitions are skipped.
7. **A cost cap scaled to timeframe.** Keep the 10% cap on M5, but test 12.5% on M15/M30, because their limit fills pay the same spread on a bigger R. This tests whether the cap or the edge is what limits frequency.
8. **More liquid markets for momentum only, if data can be added at no cost:** AUDUSD, USDCAD, EURJPY, plus an index such as GER40 or NAS100. Same gate. Momentum is the only family with a gross edge, so more markets is the cleanest way to get more trades.

**Honest outlook:** each step so far added about 0.5-1 trade a week. 10 winners a week from momentum alone is unlikely without many more markets.
