# Session Sweep Strategy: round 1 (baseline, diagnosis, round-2 plan)

*Boss's strategy, spec `/workspace/shared/session-sweep-strategy.md`. Code: `fxbt/strategies/session_sweep.py`, `fxbt/structure.py`.
Every number here is from the **tuning window only**: 2012-01-01 to 2021-12-31 (BTC from 2014-01-01). The 2022-today hold-out is
**locked and untouched**: `reports/holdout_access_log.md` does not exist, which means nothing has opened the hold-out.
Re-run with `python scripts/session_sweep_round1.py`.*

## TL;DR

1. **Trade frequency is far below boss's 2-3 per pair per day.** The spec as written (judgment calls at sensible defaults)
   produced **0-7 trades per instrument in 10 years**, about 0.000-0.002 per day. Even with every judgment filter loosened
   ("relaxed" diagnostic) it is **0.01-0.10 trades/day**. The design has one setup per session and two traded sessions, so the
   hard ceiling is 2/day. In practice the bias + sweep + location chain leaves about 1-5% of sessions with a trade. I have not forced trades.
2. **The spec baseline has too few trades to judge** (n ≤ 7 per instrument). The XAUUSD result (3 of 3 winners) and the EURUSD result (−0.41R over 7 trades) are noise.
3. **The relaxed core (sweep → MSS → FVG entry → opposite-extreme target) has no edge on the FX majors and gold.** EURUSD −0.30R/trade
   (n=308), GBPUSD −0.14R, USDJPY −0.20R, XAUUSD −0.11R at 1× costs, and **still negative with zero costs** (EURUSD −0.21R, XAUUSD −0.03R).
   So costs make it worse, but they are not the main cause: the setup itself picks poor trades on FX.
4. **The S&P 500 (+0.19R, n=89) and BTC (+0.24R, n=27) are positive** in the relaxed variant and survive 1.5× costs. But both samples
   are small and most of the gain comes in 2020-2021 (see chart). That is a lead to test, not a result.
5. **Some spec filters help** when added one at a time to the relaxed core. D1/H4 agreement improves expectancy on 6 of 6 instruments
   and the ≤2-closes breakout rule on 5 of 6. The weekly veto is mixed (3 of 6), and strict HH/HL structure mostly hurts (2 of 6). Each one cuts trades
   by 40-70%, and the FX majors stay negative. **NY beats London** on EURUSD, GBPUSD and XAUUSD (not USDJPY). Most other parameters barely move results
   (shown below), so this is not a tuning problem.
6. Walk-forward (relaxed base, small grid): EURUSD stitched out-of-sample **−0.28R** over 95 trades. XAUUSD **−0.01R** over 71 trades, so roughly flat.

![cumulative R](round1_cumR.png)

## 1. How the spec was implemented (interpretation choices)

| spec item | implementation (default) | parameter(s) |
|---|---|---|
| "Times are UTC+1" | **Fixed UTC+1 clock**, as the spec says, and boss is in Lagos (UTC+1, no DST). Asian 23:00-08:00 UTC, London 08:00-13:00 UTC, NY from 13:00 UTC. In winter this equals London 08:00 GMT / NY 08:00 EST. In summer it is one hour after the local opens. The DST-aware alternative was tested and was slightly worse. | `clock: fixed / local` |
| Asian = reference only | Asian H/L (23:00-08:00 UTC) is the London reference. London H/L (08:00-13:00 UTC) is the NY reference. No Asian trades. | `trade_sessions` |
| Bias D1/4H, weekly overrides, flips on close through last swing | Per timeframe: fractal swings (2 bars each side); bias = direction of the last **close through the last confirmed swing** (the flip rule). **D1 and H4 must agree** (otherwise mixed = no trade). A clear weekly bias the other way **vetoes** the trade ("overrides" read as "takes precedence"). Strict HH+HL/LH+LL confirmation is available. HTF values are taken from the last **completed** HTF bar only. | `htf_swing_len 2`, `bias_strict false`, `require_h4 true`, `weekly_mode veto/override/ignore` |
| Levels | Prior-session H/L is the swept level. Previous-day H/L can be added as an extra sweepable level (tested: mixed, EURUSD better, XAUUSD worse). | `levels: session / session_pd` |
| Fib on current session range, premium/discount | Range = current session's high/low **so far** (at the MSS). The entry price must be >0.5 for shorts and <0.5 for longs. | `fib_range: session / ref / none` |
| Sweep, closes back inside, breakout = no trade, 90-min window | On M5: price trades through the level on the bias side, then **closes back inside**, all within 90 min of the open. **More than 2 M5 closes beyond the level** (>10 min outside) = breakout, and the level is dead. | `sweep_window_min 90`, `max_closes_outside 2`, `sweep_min_atr 0` |
| "No sweep by ~12:00 (London)" | Read as the **entry deadline**: the MSS must happen within 180 min of the open (12:00 UTC+1 for London, 17:00 for NY). | `entry_deadline_min 180` |
| MSS (M1-M5) | **M5** (M1 is 5× slower to sweep). MSS = a close through the last confirmed small swing (fractal, 2 bars each side) that formed **before the sweep extreme**. | `mss_swing_len 2` |
| FVG, no FVG no trade | The most recent 3-candle FVG in the leg from the sweep extreme to the MSS (the candle after the MSS is also allowed). Minimum size 0.1×ATR. It must not already be filled. **Limit entry at the near edge.** The order is cancelled after 60 min, or if price hits the target first. | `fvg_min_atr 0.1`, `entry_at edge/mid`, `fill_expiry_min 60` |
| Stop = wick + 0.5×ATR(14), skip if spread eats risk | Sweep extreme ± 0.5×ATR(14, M5). Skip if (spread + 2×slippage + round-trip commission) > 15% of the stop distance. | `atr_mult 0.5`, `atr_tf M5`, `max_cost_to_risk 0.15` |
| Target = opposite extreme, partial, run rest if breakout candle > 1.5×ATR | Target = other side of the swept range. "Breakout candle" = **the MSS (displacement) candle**. If its range is >1.5×ATR, take 50% at the target, move the stop to break-even and trail the rest by 3×ATR. Otherwise close 100% at the target. Everything is flat by 21:00 UTC (Friday 20:00). | `partial_frac 0.5`, `runner_atr 1.5`, `runner_trail_atr 3` |
| Risk 0.5-1%, max trades/day, daily loss limit | 0.5% of equity per trade, max 2 trades/day, max 1 open position, no new entries after −1% on the day. | `config/session_sweep.yaml` |
| Journal skipped setups | Each session gets one journal row with its outcome or skip reason, plus every limit-order event. | `*_journal.csv` |
| (added) min reward:risk | Target must be ≥1R away. Not in the spec; flagged, and tested both ways. | `min_rr 1.0` |

Engine additions for this strategy: resting limit entries (fill at the limit, or at the open if price gaps through, with no slippage on limits;
**if the stop is inside the fill bar's range, it is assumed hit and the target is never credited on the fill bar**), expiry or cancel-if-target-first,
partials at a price, break-even and trailing after a partial, hard time exit, daily loss limit and an order log.
Unit tests (`tests/test_session_sweep.py`, `tests/test_engine.py`, 17 passing) cover swings, bias (trend, flip, no flip), D1/H4/W1 combination,
bullish and bearish FVG (including filled gaps and minimum size), a full synthetic sweep→MSS→FVG short, a breakout that is rejected, and limit-order fill, expiry and cancel.

**Visual check:** `reports/session_sweep/examples/` has 16 annotated M5 charts: EURUSD and XAUUSD wins, losses, and skips for location, no_fvg, breakout, cost and no_mss.
They show the logic doing what the spec says. For example, `EURUSD_2012-01-20_ny_skip_location.png` is a valid NY sweep of the London low with an MSS and an FVG,
but the entry is in the premium half of the NY range, so the long is correctly refused.

## 2. Results: spec baseline (`config/session_sweep.yaml`)

| instrument | costs | trades | trades/day | win rate | PF | exp. R | max DD | Sharpe | total return |
|---|---|---|---|---|---|---|---|---|---|
| EURUSD | 1.0× | 7 | 0.002 | 28.6% | 0.47 | -0.405 | -2.1% | -0.29 | -1.4% |
| EURUSD | 1.5× | 7 | 0.002 | 28.6% | 0.45 | -0.439 | -2.2% | -0.31 | -1.5% |
| EURUSD | 0.0× | 7 | 0.002 | 28.6% | 0.52 | -0.338 | -1.9% | -0.25 | -1.2% |
| GBPUSD | 1.0× | 2 | 0.001 | 50.0% | 1.33 | +0.174 | -0.7% | 0.06 | +0.2% |
| GBPUSD | 1.5× | 2 | 0.001 | 50.0% | 1.27 | +0.150 | -0.7% | 0.05 | +0.1% |
| GBPUSD | 0.0× | 2 | 0.001 | 50.0% | 1.43 | +0.223 | -0.7% | 0.08 | +0.2% |
| USDJPY | 1.0× | 1 | 0.000 | 0.0% | 0.00 | -1.038 | -1.6% | -0.31 | -0.5% |
| USDJPY | 1.5× | 1 | 0.000 | 0.0% | 0.00 | -1.058 | -0.9% | -0.31 | -0.5% |
| USDJPY | 0.0× | 1 | 0.000 | 0.0% | 0.00 | -0.998 | -1.6% | -0.31 | -0.5% |
| XAUUSD | 1.0× | 3 | 0.001 | 100.0% | ∞ | +1.800 | -0.5% | 0.54 | +2.7% |
| XAUUSD | 1.5× | 3 | 0.001 | 100.0% | ∞ | +1.778 | -0.5% | 0.54 | +2.7% |
| XAUUSD | 0.0× | 3 | 0.001 | 100.0% | ∞ | +1.843 | -0.5% | 0.54 | +2.8% |
| SPX500 | 1.0× | 0 | 0.000 | – | – | – | 0.0% | 0.00 | +0.0% |
| SPX500 | 1.5× | 0 | 0.000 | – | – | – | 0.0% | 0.00 | +0.0% |
| SPX500 | 0.0× | 0 | 0.000 | – | – | – | 0.0% | 0.00 | +0.0% |
| BTCUSD | 1.0× | 0 | 0.000 | – | – | – | 0.0% | 0.00 | +0.0% |
| BTCUSD | 1.5× | 0 | 0.000 | – | – | – | 0.0% | 0.00 | +0.0% |
| BTCUSD | 0.0× | 0 | 0.000 | – | – | – | 0.0% | 0.00 | +0.0% |

*0× = no spread, slippage or commission. 1.5× = stress test. Both keep the trade set from base costs (`cost_filter_base_costs`), so only the P&L changes.*

Breakdowns of the few baseline trades:

| instrument | session (n/expR) | direction | trend regime | exit reasons |
|---|---|---|---|---|
| EURUSD | london 4/+0.10; ny 3/-1.07 | long 4; short 3 | range 3; trend 4 | sl 5; tp 2 |
| GBPUSD | ny 2/+0.17 | long 1; short 1 | range 2 | sl 1; time_exit 1 |
| USDJPY | london 1/-1.04 | short 1 | trend 1 | sl 1 |
| XAUUSD | london 2/+1.78; ny 1/+1.83 | long 2; short 1 | range 1; trend 2 | tp 1; trail_or_be 2 |

### Where the baseline setups die: skip reasons per session (all London + NY sessions, 2012-2021)

|                               |   EURUSD |   GBPUSD |   USDJPY |   XAUUSD |   SPX500 |   BTCUSD |
|:------------------------------|---------:|---------:|---------:|---------:|---------:|---------:|
| no_bias                       |     3286 |     3206 |     3512 |     3397 |     3055 |     2568 |
| sweep_wrong_side              |      665 |      686 |      509 |      590 |      685 |      432 |
| breakout                      |      530 |      509 |      350 |      421 |      464 |      234 |
| no_sweep                      |      513 |      620 |      680 |      567 |      786 |      843 |
| location                      |       89 |       82 |       74 |       89 |       83 |       41 |
| no_fvg                        |       41 |       29 |       19 |       32 |       30 |       19 |
| no_mss                        |       24 |       20 |       20 |       36 |       13 |       21 |
| runner                        |        9 |        2 |        2 |        3 |        1 |        0 |
| low_rr                        |        9 |        4 |        0 |        5 |        2 |        0 |
| cost                          |        8 |       20 |       11 |       12 |       19 |        9 |
| no_ref_range                  |        4 |        4 |        4 |        6 |       10 |        0 |
| target_only                   |        4 |        0 |        1 |        2 |        0 |        0 |
| order: placed                 |       13 |        2 |        3 |        5 |        1 |        0 |
| order: filled                 |        7 |        2 |        1 |        3 |        0 |        0 |
| order: cancelled_target_first |        4 |        0 |        0 |        2 |        0 |        0 |
| order: expired                |        2 |        0 |        2 |        0 |        1 |        0 |

Of about 5,200 sessions per instrument (EURUSD shown):
- **63% have no clear bias**: D1/H4 disagree, or the weekly vetoes.
- Of the ~1,900 biased sessions, only **~10% sweep the bias-side level and close back inside within 90 minutes**. The rest show no sweep, a sweep only on the wrong side, or a breakout.
- Of those ~184 sweeps:
  - 13% get no MSS before the deadline.
  - 26% of the remainder have no qualifying FVG.
  - **75% of the setups that do have an FVG fail the premium/discount test**, because the FVG left by the MSS leg usually sits in the wrong half of the session range.
- RR and cost checks then remove more, and only about half of the limit orders placed actually fill.

## 3. Results: relaxed diagnostic (`config/session_sweep_relaxed.yaml`)

The relaxed variant uses D1 bias only, no weekly rule, no limit on closes outside, no fib filter and no min-RR. This is **not** boss's strategy. It is the core mechanic
with enough trades to measure.

| instrument | costs | trades | trades/day | win rate | PF | exp. R | max DD | Sharpe | total return |
|---|---|---|---|---|---|---|---|---|---|
| EURUSD | 1.0× | 308 | 0.099 | 35.7% | 0.52 | -0.299 | -37.6% | -1.54 | -37.1% |
| EURUSD | 1.5× | 306 | 0.098 | 34.3% | 0.48 | -0.332 | -40.5% | -1.71 | -40.1% |
| EURUSD | 0.0× | 320 | 0.103 | 38.1% | 0.63 | -0.205 | -29.4% | -1.08 | -28.3% |
| GBPUSD | 1.0× | 231 | 0.074 | 45.5% | 0.71 | -0.143 | -17.3% | -0.68 | -15.5% |
| GBPUSD | 1.5× | 226 | 0.072 | 45.1% | 0.65 | -0.178 | -20.4% | -0.84 | -18.5% |
| GBPUSD | 0.0× | 249 | 0.080 | 46.6% | 0.83 | -0.075 | -11.8% | -0.37 | -9.2% |
| USDJPY | 1.0× | 84 | 0.027 | 35.7% | 0.63 | -0.200 | -8.8% | -0.53 | -8.2% |
| USDJPY | 1.5× | 80 | 0.026 | 36.2% | 0.61 | -0.215 | -9.7% | -0.55 | -8.3% |
| USDJPY | 0.0× | 89 | 0.029 | 40.4% | 0.83 | -0.080 | -4.3% | -0.22 | -3.6% |
| XAUUSD | 1.0× | 180 | 0.058 | 46.1% | 0.76 | -0.111 | -10.2% | -0.49 | -9.7% |
| XAUUSD | 1.5× | 174 | 0.056 | 44.3% | 0.66 | -0.163 | -13.9% | -0.71 | -13.4% |
| XAUUSD | 0.0× | 194 | 0.062 | 50.0% | 0.92 | -0.034 | -7.5% | -0.16 | -3.4% |
| SPX500 | 1.0× | 89 | 0.029 | 49.4% | 1.36 | +0.188 | -3.9% | 0.40 | +8.5% |
| SPX500 | 1.5× | 86 | 0.028 | 47.7% | 1.29 | +0.159 | -4.3% | 0.33 | +6.9% |
| SPX500 | 0.0× | 96 | 0.031 | 53.1% | 1.53 | +0.251 | -3.8% | 0.56 | +12.5% |
| BTCUSD | 1.0× | 27 | 0.009 | 59.3% | 1.73 | +0.237 | -3.1% | 0.39 | +3.2% |
| BTCUSD | 1.5× | 26 | 0.009 | 57.7% | 1.52 | +0.186 | -3.3% | 0.30 | +2.4% |
| BTCUSD | 0.0× | 28 | 0.010 | 64.3% | 2.08 | +0.305 | -2.6% | 0.51 | +4.3% |

**By session** (trades / expectancy R)

| session   | EURUSD      | GBPUSD      | USDJPY     | XAUUSD      | SPX500     | BTCUSD     |
|:----------|:------------|:------------|:-----------|:------------|:-----------|:-----------|
| london    | 146 / -0.35 | 108 / -0.15 | 27 / -0.09 | 51 / -0.24  | 31 / +0.24 | 11 / +0.09 |
| ny        | 162 / -0.25 | 123 / -0.13 | 57 / -0.26 | 129 / -0.06 | 58 / +0.16 | 16 / +0.34 |

**By trend regime (D1 ADX≥25)** (trades / expectancy R)

| trend regime (D1 ADX≥25)   | EURUSD      | GBPUSD      | USDJPY     | XAUUSD     | SPX500     | BTCUSD     |
|:---------------------------|:------------|:------------|:-----------|:-----------|:-----------|:-----------|
| range                      | 169 / -0.31 | 152 / -0.12 | 37 / -0.36 | 93 / -0.19 | 50 / +0.31 | 4 / +1.21  |
| trend                      | 139 / -0.28 | 79 / -0.18  | 47 / -0.08 | 87 / -0.03 | 39 / +0.03 | 23 / +0.07 |

**By vol regime (D1 ATR% pct)** (trades / expectancy R)

| vol regime (D1 ATR% pct)   | EURUSD      | GBPUSD      | USDJPY     | XAUUSD     | SPX500     | BTCUSD     |
|:---------------------------|:------------|:------------|:-----------|:-----------|:-----------|:-----------|
| high_vol                   | 140 / -0.34 | 122 / -0.20 | 51 / -0.31 | 85 / -0.02 | 50 / +0.26 | 22 / +0.41 |
| low_vol                    | 168 / -0.26 | 109 / -0.08 | 33 / -0.03 | 95 / -0.20 | 39 / +0.09 | 5 / -0.51  |

**By direction** (trades / expectancy R)

| direction   | EURUSD      | GBPUSD      | USDJPY     | XAUUSD     | SPX500     | BTCUSD     |
|:------------|:------------|:------------|:-----------|:-----------|:-----------|:-----------|
| long        | 157 / -0.28 | 114 / -0.12 | 39 / -0.27 | 93 / -0.11 | 51 / +0.06 | 14 / +0.00 |
| short       | 151 / -0.32 | 117 / -0.17 | 45 / -0.14 | 87 / -0.11 | 38 / +0.36 | 13 / +0.49 |

**By exit reason** (trades / expectancy R)

| exit reason   | EURUSD      | GBPUSD      | USDJPY     | XAUUSD     | SPX500     | BTCUSD     |
|:--------------|:------------|:------------|:-----------|:-----------|:-----------|:-----------|
| friday_flat   | 13 / +0.05  | 12 / +0.31  | 4 / -0.09  | 5 / +0.36  | 1 / -0.49  | 5 / +1.02  |
| sl            | 174 / -1.06 | 104 / -1.05 | 40 / -1.04 | 79 / -1.03 | 42 / -1.05 | 7 / -1.08  |
| time_exit     | 55 / +0.39  | 54 / +0.33  | 18 / +0.04 | 37 / +0.25 | 8 / +0.94  | 11 / +0.43 |
| tp            | 38 / +1.07  | 32 / +1.06  | 14 / +1.35 | 31 / +1.00 | 15 / +1.49 | 4 / +1.04  |
| trail_or_be   | 28 / +1.05  | 29 / +0.70  | 8 / +0.72  | 28 / +0.70 | 23 / +1.37 | –          |


**By year** (trades / expectancy R):

|   year | EURUSD     | GBPUSD     | USDJPY     | XAUUSD     | SPX500     | BTCUSD    |
|-------:|:-----------|:-----------|:-----------|:-----------|:-----------|:----------|
|   2012 | 27 / -0.36 | 30 / -0.56 | 3 / +0.01  | 16 / -0.39 | 1 / -0.49  | –         |
|   2013 | 34 / -0.24 | 23 / +0.24 | 14 / -0.33 | 20 / -0.38 | –          | –         |
|   2014 | 29 / -0.26 | 17 / -0.43 | 8 / -0.13  | 17 / -0.28 | 2 / +0.04  | 6 / +0.04 |
|   2015 | 35 / -0.48 | 30 / +0.02 | 11 / -0.52 | 16 / +0.02 | 4 / +1.31  | 3 / +0.09 |
|   2016 | 31 / -0.53 | 29 / -0.04 | 14 / +0.21 | 16 / +0.12 | 6 / +0.42  | 1 / -1.04 |
|   2017 | 31 / -0.36 | 19 / -0.14 | 14 / -0.53 | 9 / -0.12  | –          | 7 / -0.41 |
|   2018 | 37 / -0.01 | 16 / +0.02 | 8 / +0.09  | 7 / +0.24  | 15 / +0.03 | 2 / -0.42 |
|   2019 | 27 / -0.31 | 19 / -0.02 | 6 / -0.04  | 12 / +0.27 | 5 / -0.20  | –         |
|   2020 | 30 / -0.30 | 28 / -0.47 | 5 / -0.23  | 37 / -0.19 | 22 / +0.19 | –         |
|   2021 | 27 / -0.15 | 20 / +0.09 | 1 / -0.38  | 30 / -0.01 | 34 / +0.17 | 8 / +1.33 |

Full per-instrument reports (headline, by year, session, regime, direction, weekday, exit reason, skip journal, order events, Monte Carlo, equity PNG):
`baseline/<INST>_baseline.md` and `relaxed/<INST>_relaxed.md`. Trades and journals are in the matching `_trades.csv` and `_journal.csv` files.

## 4. Which filters help or hurt (ablation, 1× costs; cells = trades / expectancy R)

Each spec filter **added alone** to the relaxed core:

| change             | EURUSD      | GBPUSD      | USDJPY     | XAUUSD      | SPX500     | BTCUSD     |
|:-------------------|:------------|:------------|:-----------|:------------|:-----------|:-----------|
| (base)             | 308 / -0.30 | 231 / -0.14 | 84 / -0.20 | 180 / -0.11 | 89 / +0.19 | 27 / +0.24 |
| +bias_strict       | 141 / -0.34 | 114 / -0.15 | 46 / -0.15 | 81 / -0.03  | 49 / -0.09 | 16 / +0.02 |
| +fib_session       | 75 / -0.30  | 40 / -0.21  | 11 / -0.35 | 28 / +0.38  | 9 / +0.40  | 1 / +0.81  |
| +min_rr1           | 232 / -0.31 | 150 / -0.13 | 53 / -0.32 | 100 / -0.14 | 61 / +0.35 | 20 / +0.32 |
| +require_h4        | 182 / -0.27 | 117 / -0.07 | 49 / -0.14 | 91 / -0.07  | 56 / +0.28 | 14 / +0.28 |
| +sweep_max2_closes | 122 / -0.30 | 102 / -0.02 | 35 / -0.08 | 93 / -0.09  | 42 / +0.16 | 14 / +0.39 |
| +weekly_veto       | 201 / -0.27 | 150 / -0.17 | 56 / -0.13 | 111 / -0.07 | 57 / +0.18 | 23 / +0.22 |

Each judgment filter **removed alone** from the spec baseline (samples are tiny, so treat these as directional only):

| change       | EURUSD     | GBPUSD     | USDJPY    | XAUUSD     | SPX500     | BTCUSD    |
|:-------------|:-----------|:-----------|:----------|:-----------|:-----------|:----------|
| -cost_filter | 10 / +0.50 | 13 / +0.28 | 6 / +1.19 | 9 / +0.65  | 8 / -0.93  | 4 / +0.69 |
| -fib         | 33 / -0.29 | 18 / +0.28 | 8 / -0.08 | 15 / +0.33 | 10 / -0.08 | 5 / +0.89 |
| -min_rr      | 10 / -0.41 | 2 / +0.17  | 1 / -1.04 | 4 / +1.09  | 0          | 0         |
| -require_h4  | 10 / -0.28 | 6 / -0.54  | 1 / -1.04 | 3 / +1.80  | 2 / +0.75  | 0         |
| -sweep_limit | 28 / -0.36 | 13 / +0.35 | 3 / +0.79 | 6 / +0.49  | 3 / +1.08  | 0         |
| -weekly_veto | 13 / -0.32 | 2 / +0.17  | 2 / -1.05 | 4 / +1.09  | 0          | 0         |

## 5. Fragility: sensitivity sweeps (EURUSD, XAUUSD; one parameter at a time; cells = value: trades / exp R)

**EURUSD, relaxed base**

| param              | value: trades / exp. R                                     |
|:-------------------|:-----------------------------------------------------------|
| atr_mult           | 0.25: 271/-0.28 · 0.5: 308/-0.30 · 1.0: 337/-0.23          |
| clock              | fixed: 308/-0.30 · local: 288/-0.34                        |
| entry_at           | edge: 308/-0.30 · mid: 247/-0.30                           |
| fill_expiry_min    | 30: 255/-0.28 · 60: 308/-0.30 · 120: 348/-0.26             |
| fvg_min_atr        | 0.0: 319/-0.27 · 0.1: 308/-0.30 · 0.25: 280/-0.28          |
| levels             | session: 308/-0.30 · session_pd: 394/-0.24                 |
| max_closes_outside | 1: 101/-0.33 · 2: 122/-0.30 · 4: 154/-0.32 · 99: 308/-0.30 |
| max_cost_to_risk   | 0.1: 169/-0.32 · 0.15: 308/-0.30 · 0.3: 391/-0.26          |
| mss_swing_len      | 1: 350/-0.31 · 2: 308/-0.30 · 3: 263/-0.30                 |
| partial_frac       | 0.3: 308/-0.30 · 0.5: 308/-0.30 · 1.0: 308/-0.29           |
| runner_atr         | 1.0: 308/-0.28 · 1.5: 308/-0.30 · 99: 308/-0.29            |
| sweep_window_min   | 60: 257/-0.29 · 90: 308/-0.30 · 120: 332/-0.29             |

**XAUUSD, relaxed base**

| param              | value: trades / exp. R                                   |
|:-------------------|:---------------------------------------------------------|
| atr_mult           | 0.25: 160/-0.11 · 0.5: 180/-0.11 · 1.0: 219/-0.13        |
| clock              | fixed: 180/-0.11 · local: 161/-0.17                      |
| entry_at           | edge: 180/-0.11 · mid: 135/-0.24                         |
| fill_expiry_min    | 30: 150/-0.10 · 60: 180/-0.11 · 120: 197/-0.11           |
| fvg_min_atr        | 0.0: 189/-0.12 · 0.1: 180/-0.11 · 0.25: 172/-0.07        |
| levels             | session: 180/-0.11 · session_pd: 224/-0.19               |
| max_closes_outside | 1: 74/-0.08 · 2: 93/-0.09 · 4: 117/-0.07 · 99: 180/-0.11 |
| max_cost_to_risk   | 0.1: 99/-0.13 · 0.15: 180/-0.11 · 0.3: 302/-0.17         |
| mss_swing_len      | 1: 200/-0.17 · 2: 180/-0.11 · 3: 153/-0.11               |
| partial_frac       | 0.3: 180/-0.12 · 0.5: 180/-0.11 · 1.0: 180/-0.09         |
| runner_atr         | 1.0: 180/-0.11 · 1.5: 180/-0.11 · 99: 180/-0.09          |
| sweep_window_min   | 60: 153/-0.06 · 90: 180/-0.11 · 120: 201/-0.12           |

**EURUSD, spec baseline** (n < 30 everywhere, so very fragile)

| param              | value: trades / exp. R                              |
|:-------------------|:----------------------------------------------------|
| atr_mult           | 0.25: 4/+0.15 · 0.5: 7/-0.41 · 1.0: 8/-0.10         |
| clock              | fixed: 7/-0.41 · local: 3/-1.08                     |
| entry_at           | edge: 7/-0.41 · mid: 9/-0.51                        |
| fill_expiry_min    | 30: 4/-0.56 · 60: 7/-0.41 · 120: 8/-0.49            |
| fvg_min_atr        | 0.0: 5/-0.14 · 0.1: 7/-0.41 · 0.25: 6/-0.29         |
| levels             | session: 7/-0.41 · session_pd: 7/-0.41              |
| max_closes_outside | 1: 4/-0.56 · 2: 7/-0.41 · 4: 7/-0.41 · 99: 28/-0.36 |
| max_cost_to_risk   | 0.1: 2/+0.24 · 0.15: 7/-0.41 · 0.3: 10/+0.50        |
| mss_swing_len      | 1: 13/-0.56 · 2: 7/-0.41 · 3: 6/-0.29               |
| partial_frac       | 0.3: 7/-0.41 · 0.5: 7/-0.41 · 1.0: 7/-0.41          |
| runner_atr         | 1.0: 7/-0.39 · 1.5: 7/-0.41 · 99: 7/-0.41           |
| sweep_window_min   | 60: 4/-1.08 · 90: 7/-0.41 · 120: 10/-0.10           |

**XAUUSD, spec baseline**

| param              | value: trades / exp. R                             |
|:-------------------|:---------------------------------------------------|
| atr_mult           | 0.25: 1/+2.09 · 0.5: 3/+1.80 · 1.0: 4/+1.64        |
| clock              | fixed: 3/+1.80 · local: 2/+1.78                    |
| entry_at           | edge: 3/+1.80 · mid: 2/+0.52                       |
| fill_expiry_min    | 30: 1/+1.83 · 60: 3/+1.80 · 120: 3/+1.80           |
| fvg_min_atr        | 0.0: 3/+1.80 · 0.1: 3/+1.80 · 0.25: 4/+1.68        |
| levels             | session: 3/+1.80 · session_pd: 4/+1.09             |
| max_closes_outside | 1: 3/+1.80 · 2: 3/+1.80 · 4: 4/+1.09 · 99: 6/+0.49 |
| max_cost_to_risk   | 0.1: 1/+1.83 · 0.15: 3/+1.80 · 0.3: 8/+0.88        |
| mss_swing_len      | 1: 4/+1.15 · 2: 3/+1.80 · 3: 2/+1.78               |
| partial_frac       | 0.3: 3/+1.71 · 0.5: 3/+1.80 · 1.0: 3/+2.02         |
| runner_atr         | 1.0: 3/+1.57 · 1.5: 3/+1.80 · 99: 3/+2.02          |
| sweep_window_min   | 60: 3/+1.80 · 90: 3/+1.80 · 120: 3/+1.80           |

2-D grid (relaxed base; stop buffer × entry point × breakout tolerance; trades / exp R):

|                | ('EURUSD', 2)   | ('EURUSD', 99)   | ('XAUUSD', 2)   | ('XAUUSD', 99)   |
|:---------------|:----------------|:-----------------|:----------------|:-----------------|
| (0.25, 'edge') | 108 / -0.26     | 271 / -0.28      | 85 / -0.15      | 160 / -0.11      |
| (0.25, 'mid')  | 78 / -0.32      | 204 / -0.27      | 63 / -0.17      | 118 / -0.19      |
| (0.5, 'edge')  | 122 / -0.30     | 308 / -0.30      | 93 / -0.09      | 180 / -0.11      |
| (0.5, 'mid')   | 92 / -0.33      | 247 / -0.30      | 71 / -0.23      | 135 / -0.24      |
| (1.0, 'edge')  | 138 / -0.25     | 337 / -0.23      | 114 / -0.05     | 219 / -0.13      |
| (1.0, 'mid')   | 114 / -0.35     | 290 / -0.26      | 87 / -0.04      | 166 / -0.14      |

Reading: on the relaxed base, results hardly move with any parameter. EURUSD stays between −0.23 and −0.34R and XAUUSD between −0.06 and −0.24R. That is a
*robust* negative, so parameter tuning cannot rescue it. The spec baseline swings from −1.08R to +0.50R because a single trade moves it.
A few things help a little:
- A **wider stop buffer (1.0×ATR)**: EURUSD −0.23R vs −0.30R. On XAUUSD it only helps together with the ≤2-close rule (−0.05R vs −0.09R).
- The **near-edge entry** rather than the 50% midpoint: XAUUSD −0.11R vs −0.24R, EURUSD unchanged.
- A **bigger FVG minimum** (0.25×ATR): XAUUSD −0.07R, EURUSD −0.28R.
- On XAUUSD, a **1-4 close breakout tolerance** rather than unlimited.

## 6. Walk-forward (relaxed base, grid on breakout tolerance × fib filter × entry point; 4-year train / 1-year test, rolling, inside 2012-2021)

### EURUSD
Grid {'max_closes_outside': [2, 99], 'fib_range': ['session', 'none'], 'entry_at': ['edge', 'mid']}; objective expectancy_r (min 10 train trades); 4y train / 1y test, rolling; tuning window only.

| train                  | test                   | best_params                                                           |   train_expectancy_r |   train_trades |   test_expectancy_r |   test_trades |   test_win_rate |   test_max_dd |
|:-----------------------|:-----------------------|:----------------------------------------------------------------------|---------------------:|---------------:|--------------------:|--------------:|----------------:|--------------:|
| 2012-01-01..2016-01-01 | 2016-01-01..2017-01-01 | {'max_closes_outside': 99, 'fib_range': 'session', 'entry_at': 'mid'} |               -0.175 |             32 |              -0.507 |            12 |           0.333 |        -0.036 |
| 2013-01-01..2017-01-01 | 2017-01-01..2018-01-01 | {'max_closes_outside': 2, 'fib_range': 'session', 'entry_at': 'mid'}  |                0.033 |             10 |              -1.080 |             1 |           0.000 |        -0.010 |
| 2014-01-01..2018-01-01 | 2018-01-01..2019-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}    |               -0.355 |             47 |              -0.089 |            14 |           0.429 |        -0.031 |
| 2015-01-01..2019-01-01 | 2019-01-01..2020-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}    |               -0.317 |             50 |              -0.425 |            11 |           0.364 |        -0.030 |
| 2016-01-01..2020-01-01 | 2020-01-01..2021-01-01 | {'max_closes_outside': 99, 'fib_range': 'none', 'entry_at': 'edge'}   |               -0.289 |            126 |              -0.301 |            30 |           0.333 |        -0.047 |
| 2017-01-01..2021-01-01 | 2021-01-01..2022-01-01 | {'max_closes_outside': 99, 'fib_range': 'none', 'entry_at': 'edge'}   |               -0.231 |            125 |              -0.155 |            27 |           0.444 |        -0.034 |

Stitched out-of-sample trades:

|                |      value |
|:---------------|-----------:|
| trades         |     95.000 |
| win_rate       |      0.379 |
| profit_factor  |      0.554 |
| expectancy_r   |     -0.277 |
| expectancy_usd |   -137.713 |
| avg_win_r      |      0.917 |
| avg_loss_r     |     -1.005 |
| net_pnl        | -13082.739 |
| total_costs    |   2324.825 |
| sum_r          |    -26.298 |

### XAUUSD
Grid {'max_closes_outside': [2, 99], 'fib_range': ['session', 'none'], 'entry_at': ['edge', 'mid']}; objective expectancy_r (min 10 train trades); 4y train / 1y test, rolling; tuning window only.

| train                  | test                   | best_params                                                         |   train_expectancy_r |   train_trades |   test_expectancy_r |   test_trades |   test_win_rate |   test_max_dd |
|:-----------------------|:-----------------------|:--------------------------------------------------------------------|---------------------:|---------------:|--------------------:|--------------:|----------------:|--------------:|
| 2012-01-01..2016-01-01 | 2016-01-01..2017-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}  |               -0.139 |             37 |               0.725 |             6 |           0.833 |        -0.008 |
| 2013-01-01..2017-01-01 | 2017-01-01..2018-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}  |                0.047 |             38 |               0.671 |             2 |           1.000 |        -0.003 |
| 2014-01-01..2018-01-01 | 2018-01-01..2019-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}  |                0.253 |             27 |              -0.379 |             4 |           0.500 |        -0.011 |
| 2015-01-01..2019-01-01 | 2019-01-01..2020-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}  |                0.277 |             22 |               0.260 |             7 |           0.714 |        -0.006 |
| 2016-01-01..2020-01-01 | 2020-01-01..2021-01-01 | {'max_closes_outside': 2, 'fib_range': 'none', 'entry_at': 'edge'}  |                0.333 |             20 |              -0.296 |            22 |           0.318 |        -0.042 |
| 2017-01-01..2021-01-01 | 2021-01-01..2022-01-01 | {'max_closes_outside': 99, 'fib_range': 'none', 'entry_at': 'edge'} |               -0.046 |             61 |              -0.010 |            30 |           0.533 |        -0.021 |

Stitched out-of-sample trades:

|                |    value |
|:---------------|---------:|
| trades         |   71.000 |
| win_rate       |    0.521 |
| profit_factor  |    0.974 |
| expectancy_r   |   -0.011 |
| expectancy_usd |   -5.664 |
| avg_win_r      |    0.808 |
| avg_loss_r     |   -0.903 |
| net_pnl        | -402.177 |
| total_costs    |  714.899 |
| sum_r          |   -0.809 |

The parameters chosen on EURUSD change from window to window, and every test year loses money. XAUUSD settles on the same parameters (≤2 closes, no fib, edge entry)
but is flat out of sample.

## 7. Diagnosis: why it wins and loses

* **Frequency.** The checklist is a chain of AND conditions on a once-per-session event. For EURUSD:
  bias clear 37% × bias-side sweep and reclaim 10% × MSS 87% × FVG 74% × location 25% × RR/cost 43% × fill 54%
  = about 0.1% of sessions, which is under one trade per year. Even with every judgment filter removed it is about 0.1 trades/day. Reaching 2-3 per day
  would take a different design, not a looser threshold.
* **The core reversal idea is weak on FX.** Even before costs, the relaxed EURUSD trades lose 0.21R each. 55% of trades hit the full stop, and the
  opposite-extreme target is reached only 12-17% of the time (45-56% of trades take the full stop). The trades that reach the end of the day without hitting either (`time_exit`) average
  +0.04R to +0.94R, around +0.3R on most instruments. So **the targets are too far for the time available**, and the stop (beyond the sweep extreme) is wide compared with the FVG entry,
  which sits mid-leg.
* **Costs** take about 0.06-0.12R per trade at 1× (EURUSD −0.21R gross → −0.30R net) and 0.015-0.05R more at 1.5×. That is meaningful but secondary.
* **Session.** NY is better than London on EURUSD, GBPUSD and XAUUSD (XAUUSD NY −0.06R vs London −0.24R). USDJPY is the exception (London −0.09R vs NY −0.26R). Sweeping the full London range
  is a more meaningful liquidity event than sweeping the thin Asian range.
* **Regime.** Gold does better in trending, high-volatility conditions (−0.02 to −0.03R) than in quiet ranges (−0.19/−0.20R).
  The S&P does better in ranges. FX shows no clear regime edge.
* **S&P 500 caveat.** On the spec's clock, "NY 14:00 UTC+1" is 13:00 UTC, before the US cash open (14:30 UTC in winter, 13:30 in summer). So the NY
  "session" here is pre-market, and the London session is overnight futures trading. The positive S&P result is concentrated in 2020-21.
* **BTC caveat.** BTC trades 24/7, so Asian, London and NY have no structural meaning there. Only weekdays were traded. There are 27 trades and the
  positive result is almost all 2021. This is not evidence of an edge.

## 8. Round-2 proposals (ranked by expected impact)

| # | change | evidence | overfitting risk |
|---|---|---|---|
| 1 | **Redesign the exit:** target the 50% level of the swept range or a fixed 1.5-2R, take a partial at 1R, then move to break-even, instead of the far opposite extreme | 45-56% full stops, TP reached only 12-17%, time exits positive on every instrument (mostly about +0.3R) | **Medium**: a new exit parameter. Choose it by walk-forward only, from 2-3 pre-set values |
| 2 | **Trade NY only** (or weight NY) | NY ≥ London on EURUSD, GBPUSD and XAUUSD (not USDJPY). Plausible reason (bigger liquidity pool) | **Low-medium**: one binary choice, consistent across instruments |
| 3 | **Keep D1+H4 agreement and the ≤2-closes breakout rule. Keep structure non-strict. Re-test the weekly rule (veto vs ignore)** | D1+H4 improves 6 of 6, ≤2 closes 5 of 6, weekly veto 3 of 6, strict structure 2 of 6 | **Low**: these come from the spec, not invented. The cost is fewer trades |
| 4 | **Wider stop buffer (1.0×ATR), keep the edge entry, FVG min 0.25×ATR** | Small gains in the OAT sweep and the 2-D grid (not uniform across instruments) | **Medium**: small effects, confirm by walk-forward |
| 5 | **News filter:** no entries ±30 min around NFP, CPI, FOMC, ECB, BoE and BoJ. NY 13:00 UTC sits right on top of 12:30/13:30 UTC US data | No test yet (calendar ready, one switch) | **Low**: one switch, decided before looking |
| 6 | **Instrument-specific session clocks:** S&P NY session anchored to the cash open (14:30 UTC winter / 13:30 summer). Treat BTC separately or drop it | Structural mismatch described above | **Low** for the S&P clock (structural). **High** if instruments are picked on in-sample results |
| 7 | **Focus the instrument list** (XAUUSD, S&P 500; maybe GBPUSD) and drop EURUSD/USDJPY | FX majors negative gross, gold flat to slightly negative, S&P positive | **High**: classic selection bias. Only acceptable if the hold-out confirms it, and boss should decide |
| 8 | **More setups to approach the frequency target:** re-arm after a failed setup, allow a second sweep in the same session, M1 MSS/FVG entries | Needed for any chance at 2-3/day | **High**: more degrees of freedom, and it may dilute any edge |

Process for round 2: implement #1-#5 as fixed candidates, choose among 2-3 values each **by walk-forward inside 2012-2021 only**, and report the
stitched out-of-sample result. The hold-out stays locked until the final round.

## Files

* Strategy: `fxbt/strategies/session_sweep.py` · helpers: `fxbt/structure.py` · charts: `fxbt/plotting.py`, `scripts/plot_examples.py`
* Configs: `config/session_sweep.yaml` (spec baseline), `config/session_sweep_relaxed.yaml` (diagnostic)
* Round driver: `scripts/session_sweep_round1.py` → `reports/session_sweep/round1_results.json`, `ablation.csv`, `sensitivity_oat.csv`,
  `sensitivity_grid.csv`, `walkforward_EURUSD.md`, `walkforward_XAUUSD.md`, `baseline/`, `relaxed/`, `examples/`, `round1_cumR.png`
* Data caveats: spreads use the config defaults (the Dukascopy spread model is still downloading; only EURUSD has one so far). HistData's 2023 hourly holes do not matter here (2023 is in the hold-out).
