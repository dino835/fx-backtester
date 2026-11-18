# FX Backtester: Final Breakdown (Round 4)

Final round 4 summary, 18 Nov 2026 (Africa/Lagos, UTC+1). Boss chose option B. The configs were frozen at commit `e13d759`, and the 2022-01-01 to 2026-11-18 hold-out was unlocked **once** (6 logged runs: 3 instruments × costs x1/x1.5) on 18 Nov 2026, 19:48-19:49 Lagos time. There was no tuning afterwards.

## 1. Final frozen strategy rules (Session Sweep)
- **Core (all instruments):**
  - M5 sweep of the prior session's high/low (London/NY), traded with a hard D1 bias.
  - Entry needs a market-structure shift, then a limit order into the FVG.
  - Stop at the sweep wick plus an ATR buffer.
  - 0.5% risk per trade, -1% daily loss stop, max 6 trades/day.
  - News block ±30 min around NFP/CPI/FOMC/ECB/BOE/BOJ.
  - Costs are spread + slippage + commission; the stress test uses 1.5x costs.
- **SPX500 (round-3 config):**
  - Spec exit and a wide stop (1.0×ATR).
  - ADR-exhaustion skip (no late entries once the ADR is used).
  - TWAP 2σ extension filter.
- **XAUUSD (round-2 base):** 2R target, tight stop (0.5×ATR).
- **BTCUSD (watch-only):** spec exit, 0.5×ATR stop.
- **Dropped:** GBPUSD, USDJPY and EURUSD.

## 2. Instrument by instrument
Walk-forward OOS is the stitched test years 2016-2021 (BTC 2018-2021). The hold-out is 2022 to today. "Exp" is the average R per trade. Each "/" pair is normal costs / 1.5x costs.

| Inst | Verdict | WF-OOS trades/day | WF-OOS WR | WF-OOS PF | WF-OOS exp x1 / x1.5 | WF-OOS max DD | Hold-out trades/day | Hold-out WR | Hold-out PF | Hold-out exp x1 / x1.5 | Hold-out max DD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SPX500 | Failed hold-out | 0.08 | 46.9% | 1.13 | +0.065 / +0.042 | -15.1R | 0.085 | 39.8% | 0.78 | -0.149 / -0.168 | -30.0R |
| XAUUSD | Failed hold-out | 0.06 (R2) | 54.8% | 1.15 | +0.059 / +0.020 | -6.9R | 0.131 | 44.0% | 0.80 | -0.105 / -0.121 | -24.3R |
| BTCUSD | Watch-only, no sample | 0.01 | 60.0% | 2.46 | +0.446 / +0.399 | -4.4R | 0.001 (1 trade) | 0% | 0.00 | -0.405 / -0.467 | -0.4R |
| EURUSD | Dropped (break-even) | 0.07 | 50.9% | 1.04 | +0.018 / -0.059 | -12.7R | not tested | - | - | - | - |
| GBPUSD | Dropped (unprofitable) | 0.04 | 43.6% | 0.77 | -0.109 / -0.154 | -10.4R | not tested | - | - | - | - |
| USDJPY | Dropped (unprofitable) | 0.04 | 43.1% | 0.71 | -0.149 / -0.173 | -11.6R | not tested | - | - | - | - |

- **SPX500:**
  - The hold-out lost in 2022-2024: 2022 was -0.83R on 25 trades with a 20% win rate.
  - It was positive in 2025 (+0.27R) and 2026 (+0.41R).
  - Over the whole hold-out it is -16R. The tuning-era edge (+0.07R OOS) did not survive.
- **XAUUSD:**
  - Negative in 4 of 5 hold-out years; only 2026 was about flat (+0.03R).
  - Total -17R. It was only ever a thin edge (+0.02R at 1.5x), and it is gone.
- **BTCUSD:**
  - Only 1 hold-out trade in almost 5 years, so there is no verdict.
  - The D1-bias and session filters almost never line up on the current BTC price structure.
- **EURUSD, GBPUSD and USDJPY:**
  - All three were negative or break-even across rounds 1-3.
  - None of the round-3 confluences rescued them.
  - They can't be made profitable with this core.

## 3. New strategy research (2012-2021 only; hold-out untouched)
- **What was tested:** 6 sweep-based intraday families, 162 configs per instrument, all 6 instruments. Walk-forward used costs x1 and x1.5.
  - Prior-hour, Asian-range and previous-day sweep fades.
  - Displacement continuation after a sweep.
  - Prior-hour breakouts.
  - Confluences: TWAP stretch, killzone and RSI(2).
- **Frequency is reachable but not profitable:**
  - With the frequency target applied, the families deliver 1.3-2.1 trades/day.
  - OOS expectancy is -0.09 to -0.18R at normal costs and -0.14 to -0.25R at 1.5x.
  - PF at 1.5x is 0.57-0.77, and deflated Sharpe is 0.00.
- **Best candidate:** SPX500 displacement/breakout. 1.28 trades/day, win rate 37.4%, -0.144R and PF 0.77 at 1.5x. Not tradeable.
- **Why:** M5 stops are only a few spreads wide, so costs eat 0.1-0.2R per trade. A raw 35-43% win rate at 1-2R targets has no edge to cover that.

## 4. Conclusions and recommendation
- **Don't trade any of these configs.** Both live candidates failed the single hold-out at normal costs and at 1.5x, and the tuning-era edge was small and not statistically significant (deflated Sharpe ≤ 0.54). The hold-out is now used up for these configs, and re-tuning on it would invalidate it.
- **The 1-2 profitable trades per pair per day target is not realistic** for liquidity-sweep intraday strategies under retail costs. Tested honestly, the realistic frequency for a positive-expectancy sweep setup was about 0.05-0.1 trades/day, and even that did not hold up in 2022 onward.
- **If boss wants to continue**, the options with a better chance are:
  - a) Higher-timeframe versions (H1/H4 sweeps of daily/weekly levels), where costs are a small fraction of risk. Expect fewer than 1 trade/week per pair.
  - b) Paper-forward-test only, with no capital.
  - c) A different edge type, such as trend/carry or session seasonality. Any of these needs a fresh hold-out, for example forward data from 2027.
- The backtester itself works and is reusable: no look-ahead, realistic costs, walk-forward, a hold-out lock and a confluence registry.

Files:
- reports/session_sweep/round4_holdout.md and round4_holdout_cumR.png
- reports/new_strategy/round4_research.md and round4_research_oos_cumR.png
- config/frozen/
- reports/holdout_access_log.md
