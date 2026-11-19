# Swing portfolio: pre-registration (written and committed BEFORE any swing backtest is run)

Date: 19 Nov 2026 (Lagos). Author: Fino, for boss. Engine: `scripts/swing_prereg.py`, written after this file is committed.

## Why this concept
Ignition (H1–H5) failed because the stops that survive costs leave almost no trades.
On H4/D1, stops are 1.5–3× H4/D1 ATR. That puts round-trip costs well under 5% of risk on every market, so costs stop being the binding constraint.

**Honest frequency expectation:** probably 0.1–0.5 winners per pair per week. That is **below** the 1–2 target.
This is a quality-first choice. Trade frequency will be reported against the target, not dressed up.

## Data and timing
- **Bars:** HistData M1 (bid), 2012-01-01 to 2021-12-31. The engine hard-caps at 2021-12-31; 2022+ files exist on disk and are never loaded.
- **Daily bars:** the trading day rolls at 17:00 New York time (the FX convention, from `day_keys`).
- **H4 bars:** six per trading day, starting 17:00, 21:00, 01:00, 05:00, 09:00 and 13:00 New York time.
- **Bar construction:** indicators use completed bars only. A signal decided at a bar's close is entered at the **first M1 open of the next bar**.
- **Path simulation:** stops, targets, trailing stops and time exits are simulated on the M1 path. If the stop and target fall in the same M1 bar, the stop is taken first.
- **Fills:**
  - Gaps through a stop fill at the M1 open.
  - Long trades buy at ask (bid + spread) and sell at bid.
  - Short trades sell at bid, and their stops trigger when ask reaches the stop.
- **Walk-forward:** 4-year train / 1-year test, OOS years 2016–2021 (train for 2016 = 2012–2015, and so on).

## Markets
- Core: XAUUSD, EURUSD, GBPUSD, USDJPY, SPX500.
- Extra: EURJPY, GBPJPY, AUDUSD, USDCAD, GER40, NAS100.
- Exness offers all eleven (US500, USTEC and DE30 are the index names).
- **Exness-API-tradeable subset (FX + gold):** XAUUSD, EURUSD, GBPUSD, USDJPY, EURJPY, GBPJPY, AUDUSD, USDCAD.
- SPX500, NAS100 and GER40 can be traded only through the MT5 fallback.

## Indicators
All indicators are computed on completed bars:
- EMA(n): pandas `ewm(span=n, adjust=False)` on closes.
- SMA(n): simple moving average of closes.
- ATR(n): Wilder ATR, `ewm(alpha=1/n)` of true range.
- RSI(n): Wilder RSI.
- ADX(14): Wilder ADX.
- Bollinger(20, 2σ): population standard deviation.
- Keltner(20): EMA20 ± 1.5 × ATR20.
- Donchian(n) high/low: highest high / lowest low of the previous n bars, excluding the current bar.
- IBS = (C − L) / (H − L).

## S1: Trend pullback (all 11 markets, long and short)
**Trend filter, D1:**
- Long requires D1 close > EMA200 and EMA50 > EMA200, both on the last completed D1 bar.
- Short is the mirror.

**Setup, H4:** on the just-completed H4 bar t:
- low(t) ≤ EMA20_H4(t) (the pullback touches EMA20) and close(t) > EMA20_H4(t);
- close(t) > open(t);
- 40 ≤ RSI14_H4(t) ≤ 60 (RSI reset into the middle band).
- Short is the mirror (high ≥ EMA20, close < EMA20, close < open, RSI in 40–60).

**Entry:** at the next H4 bar's first M1 open.

**Stop:**
- Initial stop = min(low of the last 5 H4 bars) − 0.5 × ATR14_H4.
- The distance from entry is floored at 1.5 × ATR14_H4.
- If the distance is > 3 × ATR14_H4, skip the trade.

**Grid, chosen on train (exactly 2 options):**
- (a) **fixed 2R target**;
- (b) **chandelier trail**: no target; at each H4 close the stop ratchets to max(stop, highest H4 close since entry − 3 × ATR14_H4). Short is the mirror.

**Time exit:** at the open of the 31st H4 bar after entry (30 H4 bars ≈ 5 trading days).

**Position limit:** one open S1 position per market at a time. New signals are ignored while one is open.

## S2: Volatility-contraction breakout (all 11 markets, long and short, D1)
**Signal:** on completed D1 bar t, close(t) > Donchian20 high (long) or close(t) < Donchian20 low (short), AND the contraction gate held on at least one of bars t−5 … t−1.

**Grid: gate (exactly 2 options):**
- (a) **BB inside Keltner:** upper BB < upper KC and lower BB > lower KC.
- (b) **ATR percentile:** ATR14_D1 is below the 35th percentile of its own trailing 252 D1 bars.

**Entry:** at the next D1 bar's first M1 open.

**Stop:** initial stop at 2 × ATR14_D1 from entry.

**Exit:**
- Chandelier trail at each D1 close: highest D1 close since entry − 3 × ATR14_D1 (short is the mirror).
- Time exit at the open of the 21st D1 bar after entry.

**Position limit:** one position per market.

## S3: Index/gold mean reversion (SPX500, NAS100, GER40, XAUUSD; long only, D1)
**Filter:** D1 close(t) > SMA200(t).

**Grid: trigger (exactly 2 options):**
- (a) **RSI(2) < 10**;
- (b) **IBS < 0.15 and close(t) < close(t−1)**.

**Entry:** at the next D1 bar's first M1 open.

**Exit:**
- At the next D1 open after the first D1 close > SMA5.
- Time stop at the open of the 11th D1 bar after entry.
- Disaster stop at 3 × ATR14_D1 below entry; its distance defines 1R.

**Position limit:** one position per market.

## Walk-forward selection (per family, per market, per OOS year)
- For each grid option, compute the train-window trades' mean R − 1 SE, at 1× costs of the primary profile.
- Pick the higher one, provided that option has ≥ 15 train trades.
- If neither option has ≥ 15 train trades, use option (a), the pre-declared default.
- No market is switched off by WF; every market trades in every OOS year.

## Costs
- **Primary profile:** `exness_raw` in config/costs.yaml. Each fill includes:
  - spread;
  - commission per lot per side, converted to price units per unit (commission / contract_size, then into quote currency at fixed rates JPY 110 / CAD 1.30 / EUR 1.15, an approximation);
  - instruments.yaml slippage.
- **Swap:**
  - Charged on every 17:00 New York rollover crossed, using the profile's long/short swap per lot.
  - Triple swap on the Wednesday→Thursday rollover for FX/gold, and on Friday→Monday for indices (approximation).
  - Swap is charged at 1× in both cost scenarios.
- **Cost scenarios:** 1× and 1.5×, where 1.5× scales spread, commission and slippage.
- **Also reported (not used for pass/fail, except the robustness rule below):**
  - `dukascopy_model`: historical hourly spreads + instruments.yaml commission, swap as primary;
  - `headway_raw`;
  - primary with no swap.
- **R:** realised P&L in price units per unit, net of all costs and swap, divided by the initial risk |entry fill − initial stop|.

## Pass criteria (frozen)
**Per family and for each portfolio**, all of the following on the 2016–2021 OOS trades:
1. avgR > 0 at 1.5× costs (exness_raw).
2. PF ≥ 1.15 at 1× costs.
3. ≥ 4 of 6 OOS years with positive total R at 1× costs.
4. Robustness: avgR > 0 at 1× under `dukascopy_model` (historical spreads).

**Portfolio only:**

5. BH-FDR q < 0.10 over all registered tests (the prior 54 p-values plus the tests here). One-sided t-test p of mean R at 1×.

**Also reported:** Bonferroni p, deflated Sharpe, trades/week, winners/week/pair vs the 1–2 target, max drawdown in R, and per-market/per-year tables.

**Portfolios:**
- **P_full:** all OOS trades of S1 + S2 + S3, each at 1R risk.
- **P_api:** the same, restricted to the FX + gold subset (S3 = XAUUSD only).

## Multiple-testing count
- Prior registry: N = 54 (47 + 1 discarded Confluence + 6 ignition).
- This prereg adds 5 tests: S1, S2, S3, P_full and P_api, so **N = 59**.
- Every pre-declared fix that is actually run adds +1 (and a re-tested portfolio adds +1).

## Pre-declared fixes (at most one per family; run ONLY if that family fails; each logged as a new hypothesis)
- **S1-fix:** replace the D1 "EMA50 > EMA200" condition with "ADX14_D1 > 20" (close vs EMA200 kept); everything else unchanged.
- **S2-fix:** Donchian 55 instead of 20 (the Turtle system-2 length); everything else unchanged.
- **S3-fix:** exit on the first close > the previous day's high (instead of > SMA5); everything else unchanged.
- If any fix is run, the portfolios are re-reported with the fixed families as a separate, additionally counted test.

## What will NOT be done
- No parameter search beyond the 2-option grids above.
- No 2022+ data.
- No paper/live test.
- No other variants. Anything new needs a new prereg.
