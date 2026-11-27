# E1 — Bias then premium/discount sweep entries — pre-registration

Written and committed **before any E1 engine or run**. Do not tune after seeing results.
The commit of this file is the registration SHA (quoted in the results report).

**Why this exists.** Boss reviewed official day-trend sample charts and said the systems sell at lows and buy at highs. On the 11 Jan 2016 XAUUSD D3-D short he would have sold the circled range top / rejection around 02:00–03:30 America/New_York, not after the Chandelier flip near 03:45. On the 18 Dec 2018 NAS100 D1-D long he would have bought the circled range low / discount (about 6485–6500, 10:00–11:30), not the top of the first push near 09:50. This family tests that way of entering: the day's bias first, then a trade only at a range extreme in premium (shorts) or discount (longs), after a sweep plus a rejection or a break of structure, with a trailing stop to ride the rest of the day.

This is one new family (**E1**) with four pre-declared cells. It is not a retune of D1–D3; those results stand.

## Official universe

Pass/fail is decided on all six markets: **XAUUSD, NAS100, SPX500, EURUSD, GBPUSD, USDJPY**. No BTC. GER40 is out of scope.

## Data

Same cached free HistData M1 bid series and Dukascopy hourly spread models as the day-trend prereg (through **13 Nov 2026**). NAS100 has no Dukascopy H1 model; the fixed 1.0-point default is also the Exness raw spread. Intrasession gaps are missing bars, not interpolated. Tick/M1 resolver uses cached Dukascopy ticks only (no new tick download). 26–27 Nov 2026 gold is still missing from cache.

## Costs

- Primary: `exness_raw` from `config/costs.yaml` (per-symbol spread + commission) at **1× and 1.5×**.
- Also report Dukascopy hourly 1× (or the 1.0 default for NAS100). Pass/fail is **Exness raw at 1.5×**.
- Multipliers 0×, 1×, 1.5× on spread, commission and slippage.
- **No swap** on the official path: flatten at 16:00 America/New_York. If a holiday early-close leaves a position open, report the count; do not also charge `financing_pct_per_year`.
- News: entry bar inside ±30 minutes of a high-impact ForexFactory event on a currency of the instrument uses a **2×** 1× spread on the official 1× and 1.5× fills. Use the unit-safe `news_mask_for_instrument` (the session-open bug is already fixed).
- Cost cap: skip a setup if estimated 1× spread+slippage+commission > 10% of the initial stop distance (decided at 1×; the same trades are evaluated at every multiplier).

## Walk-forward and hold-out

- Official test: 2012-01-01 ≤ t < 2022-01-01, walk-forward 4-year train / 1-year test, step 1 year. OOS years: **2016–2021**.
- Per market, per OOS year: pick the E1 cell with the highest train mean R − 1 SE at Exness raw 1×, requiring at least 30 train trades. If no cell qualifies, that market is flat that year.
- Hold-out 2022-01-01 through 13 Nov 2026 stays locked until official results are written. Then a **single** previously-seen check uses the cell picked for OOS year 2021 (train 2018–2021). Confirmation only — never for tuning or for a pass.

## Session clocks

Same as the day-trend prereg, timezone-aware:

- **NAS100, SPX500:** 09:30–16:00 America/New_York.
- **XAUUSD, EURUSD, GBPUSD, USDJPY:** 08:00 Europe/London through 16:00 America/New_York.

Flatten at the first bar at or after 16:00 America/New_York. No new entry after 15:00 America/New_York.

## E1 rules (common to every cell)

Execution is **M5** for bias, range, sweep and trigger (this is the change from D1–D3, which signalled on M15: entries are meant to form at the extreme, not after a delayed flip). The M1 path and the tick/M1 resolver manage the stop and the trail.

### Bias (from the D1 definitions; which one is in the grid)

Computed with no lookahead.

- **asia:** Asia window is 19:00 previous America/New_York to 08:00 Europe/London (for NAS100/SPX500: the previous cash session 09:30–16:00 NY is used instead, because they have no Asia book in this data). Bias is the direction of that window's close versus its open. If |close − open| < 0.3 × ATR14(M5) at the last bar of the window, there is no trade that day.
- **prior_hl:** long bias only after an M5 close above the prior completed session's high; short bias only after an M5 close below the prior session's low. Until that close, the market is flat. After the break, entries follow the premium/discount rule on the *working range* below.
- **h4_ema:** last *completed* UTC-aligned H4 bar before the session open: long if EMA20 > EMA50 and EMA20 is rising versus the prior H4 EMA20; short on the opposite. Flat if those conditions are not met.

### Working range, premium and discount

- At the session open, the **anchor range** is: for `asia` cells, the Asia (or previous cash) window used for the bias; for `prior_hl` and `h4_ema` cells, the prior completed day-session high/low (same session windows as above).
- The **working range** starts as the anchor range. After the session is at least 30 minutes old, the working high is max(anchor high, session high so far) and the working low is min(anchor low, session low so far). Mid = (working high + working low) / 2.
- **Premium** is price at or above the mid (upper 50%). **Discount** is price at or below the mid (lower 50%).
- If the working range width is < 0.5 × ATR14(M5), no new entry until it is not.

### Sweep

With a short bias, a sweep is an M5 bar whose high trades above the working high (by any amount). The **sweep extreme** is the highest high of that bar and of any immediately following M5 bars that also make a new high, until a trigger bar prints. With a long bias, the mirror (low through the working low; sweep extreme = lowest low of that run).

A second (or third) sweep the same day must make a *new* extreme beyond the previous sweep extreme in the same direction, or sweep the working level again after it has been updated by a later session extreme. Opposite-side sweeps are ignored (no reversal).

### Trigger (which one is in the grid)

Only after a sweep, and only in the bias direction.

- **rejection wick:** an M5 candle whose extreme is at or beyond the sweep level, that closes back *inside* the working range, and whose close is in the outer 40% of its own high–low in the trade direction (short: close in the lower 40% of the candle; long: close in the upper 40%).
- **m5_bos:** after the sweep, a confirmed 3-bar M5 swing (two bars on each side) forms at or beyond the swept level, and then an M5 close breaks the most recent confirmed 3-bar swing in the trade direction (short: close below the last confirmed swing low at or after the sweep, or in the six M5 bars before it if none has formed yet after the sweep).

**Fill:** next M5 open, via the M1 path (same fill rule as day-trend: first M1 of that bar, official spread and commission).

**Premium/discount filter (hard):** a short is taken only if the signal bar's close *and* the next open are in **premium**. A long is taken only if both are in **discount**. This is the rule that is meant to stop selling lows and buying highs.

### Stop, trail, re-entry

- **Initial stop:** just beyond the sweep extreme, plus 0.15 × ATR14(M5) on the far side, and at least one 1× cost unit (spread + slippage + commission) beyond the extreme so the stop is not inside the spread. Skip if the resulting distance < 0.3 × ATR14(M5) or if the 10% cost cap fails.
- **Trail (grid):** ratchet only, never loosens, on the M1 path. `atr`: 3.0 × ATR14(M5) Chandelier from the post-entry extreme (ATR updates on each closed M5). `ch22_3`: Chandelier(22, 3) on M5, ratchet only. Flatten at 16:00 America/New_York. No fixed take-profit and no 2R partial.
- **Re-entry:** at most one open position per market. After a trade closes, another E1 setup may be taken the same day on a later qualifying sweep, up to **3 trades per market per day**. No new entry after 15:00 America/New_York. Each leg is a separate official trade (same as D2).

## Grid (four cells)

| cell | bias | trigger | trail |
|---|---|---|---|
| E1-A | asia | rejection wick | atr (3× ATR) |
| E1-B | prior_hl | rejection wick | atr (3× ATR) |
| E1-C | h4_ema | rejection wick | atr (3× ATR) |
| E1-D | asia | m5_bos | ch22_3 |

## Official test and pass rule

**One official test**, run **once**: E1 walk-forward cell pick, pooled over the six official markets, Exness raw.

E1 **passes** only if **all** of the following hold on 2016–2021 OOS, Exness raw, six-market basket:

1. Average R (expectancy) at **1.5× costs > 0**.
2. Profit factor at 1× ≥ **1.15**.
3. At least **4 of 6** OOS years have positive total R at 1×.
4. Multiple-testing-adjusted **Benjamini–Hochberg q < 0.10**, one-sided t-test of mean R at 1×, over **all prior registered tests plus this one**.
5. **Basket frequency:** mean trades per weekday (`pd.bdate_range`, weekends excluded, holidays count as zero) across the **whole six-market basket** ≥ **4**. Also report the median trades/day and the percentage of weekdays with fewer than 4 trades (zeros included). Each re-entry counts as one trade.

Prior count: after the day-trend official tests, **N_prior = 74**. This prereg adds 1 test, so **N = 75**.

If E1 fails, **no filter, no extra grid cell, and no parameter is added to rescue it**.

## What will be reported

Per market and for the six-market basket, at 1× and 1.5×: trades, win rate, average winning R, average losing R, expectancy, profit factor, total R, max drawdown in R, years positive out of 6, mean and median trades/day, percentage of weekdays with fewer than 4 trades, the largest winners in R (max, 95th percentile, share of winners ≥ 3R and ≥ 5R), and a one-line verdict. Dukascopy 1× average R beside Exness. The 2022–13 Nov 2026 previously-seen check in a separate table.

Six sample charts of *real* official 2016–2021 OOS trades (2 big winners, 2 typical losers near the median loss, 2 trailing-stop exits), XAUUSD and NAS100 where possible. If E1 has a trade on **11 Jan 2016 XAUUSD** or **18 Dec 2018 NAS100**, those days are included so they can be compared with the charts boss marked. Each chart marks the working range, the 50% (mid) line, and the sweep extreme, and has a 1–2 sentence caption stating the bias, which range, the sweep and the trigger.

## Honesty constraints

- Boss's circled zones are selected examples of how he would have entered on two days, not a validated rule. This test asks whether a *fixed* version of that idea has a positive expectancy after costs.
- Exness raw Nov 2026 spreads understate 2012–2021 costs; the Dukascopy column is there for that reason.
- Cached data end on 13 Nov 2026.
- dry_run stays on. No broker connection. No price series is committed to git. This branch is published as a git bundle for a fast-forward push; there is no force-push.
