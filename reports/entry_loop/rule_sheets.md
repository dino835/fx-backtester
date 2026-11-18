# Entry-signal loop: pre-registered families (plain English)

All four families share the same rules. Signals are judged on M5 bar closes, with no look-ahead, and fills are simulated on M5 bars. Costs come from the pinned Dukascopy spread model (EURUSD/GBPUSD/USDJPY; gold and SPX use the config default spread), plus slippage and commission. Results are shown at 1x and 1.5x costs.
Lessons kept from the improvement loop: **skip any trade whose entry cost is more than 15% of risk; take 50% off at +1R; move the stop to break-even at +1.5R.** If stop and target fall in the same bar, the stop counts. Every position is flat at the session time exit, and each config holds one position at a time.
Walk-forward: train 4 years, test 1 year; test years are 2016-2021. Each test year, each market picks the best of its 8 configs on the train years (score = mean R − 1 SE, at least 30 trades). Every config of every candidate is counted in the deflated-Sharpe / FDR registry.

## 1. ORB: opening-range breakout
- **Sessions:** FX and gold trade London (opens 07:00 London) and New York (opens 08:00 NY); SPX trades the NY cash open (09:30 NY).
- **Opening range (OR):** the high and low of the first 30 or 60 minutes.
- **Entry:** the first M5 close beyond the OR, within about 3 hours of the open (to 10:30 London, 11:30 NY, 13:00 for SPX). Enter at the next bar's open, in the breakout direction. One trade per session.
- **Stop:** the opposite side of the OR, or the OR midpoint. **Target:** 2R. **Time exit:** 16:00 local (15:55 for SPX).
- **Compression filter (optional):** trade only when today's OR is narrower than the median of the last 60 sessions.
- **Why it might work:** order flow piles in at the open, and a range break after a quiet start tends to keep going.
- **Grid (8 configs):** OR 30/60 min × compression on/off × stop at opposite side/midpoint.

## 2. VWAP: session-mean reversion
- **Session mean:** the running average (TWAP) of typical price, with its standard deviation, measured from the trading-day start (17:00 NY) for FX and gold, and from 09:30 for SPX.
- **Signal:** price stretches k standard deviations away from the mean, with k = 2.0 or 2.5. Two entry styles: "out" fades the first close beyond k; "back" fades the first close that returns inside k after a stretch.
- **Hours:** 02:00-12:00 NY for FX and gold, 09:45-15:30 NY for SPX.
- **Entry:** next bar's open, against the stretch.
- **Stop:** beyond the extreme of the last 6 bars, plus 0.25 ATR.
- **Target:** back to the mean (at least 1R, at most 3R) or 2R. **Time exit:** 16:00 NY (15:55 for SPX).
- **Why it might work:** intraday overreactions away from the session average tend to revert.
- **Grid (8 configs):** k 2.0/2.5 × out/back × target mean/2R.

## 3. MOM: momentum ignition
- **Signal:** a range-expansion M5 bar (range at least k × ATR14, with k = 2 or 3) that closes in its outer 25%, in the bar's direction. Same hours as VWAP.
- **Entry:** either at the next bar's open, or with a limit order at the bar's midpoint (a 50% pullback) that expires after 6 bars.
- **Stop:** beyond the bar's opposite extreme, plus 0.1 ATR. **Target:** 2R or 3R. **Time exit:** 16:00 NY (15:55 for SPX).
- **Why it might work:** sudden range expansion signals informed flow, and it tends to continue after a shallow pullback.
- **Grid (8 configs):** k 2/3 × market/limit entry × 2R/3R target.
- No volume data is available, so range expansion stands in for volume.

## 4. ASIA: Asian-range breakout at the London open (FX and gold only)
- **Asian range:** the high and low from 19:00 to 02:00 NY.
- **Entry:** the first M5 close beyond the range between 02:00 and 05:00 NY (07:00-10:00 London). Enter at the next bar's open, in the breakout direction. One trade per day.
- **Stop:** the opposite side of the range, or its midpoint. **Target:** 2R or 3R. **Time exit:** 12:00 NY.
- **Narrow-range filter (optional):** trade only when the Asian range is less than 0.6 × the D1 ATR.
- **Why it might work:** London liquidity breaks out of the quiet Asian consolidation, and a narrow range stores energy.
- **Grid (8 configs):** stop at opposite side/midpoint × filter on/off × 2R/3R target.
