# E2 — Buy the swept low, sell the swept high — pre-registration

Written and committed **before any E2 engine or run**. Do not tune after seeing results.
The commit of this file is the registration SHA (quoted in the results report).

**Why this exists.** Boss accepted E1's confluences (a sweep plus a rejection or a close break of structure, the D1 EMA50/EMA200 trend filter, a Chandelier trail, and a 16:00 America/New_York flatten) but insisted on one non-negotiable rule: only **buy at lows** and only **sell at highs**. A long must fill at or near the swept low, in the discount half of the working range, never after price has already run up. A short is the mirror at the swept high in premium. E1 often missed this because it could wait for a late M5 break of structure, and because the premium/discount check was applied to the signal close rather than the actual fill.

E2 is a new family, not a retune of E1 or E1-HTF. Those results stand. E1's confluences are kept; the entry *location* is tightened, and only the pieces that starved frequency (the Asia-only sweep level, the late-BoS wait, and the per-market 30-trade train gate) are loosened, and only as declared below.

## Official universe, costs, sessions

Unchanged from `reports/e1/prereg.md` (commit `ea600b5`) and the E1-HTF amendment (commit `ced8764`):

- Six markets: XAUUSD, NAS100, SPX500, EURUSD, GBPUSD, USDJPY. No BTC.
- Exness raw (spread + commission) at **1× and 1.5×**, plus Dukascopy 1× reported. Pass/fail is Exness raw at 1.5× for expectancy and 1× for PF and years-positive.
- News: 2× the 1× spread on a fill whose entry bar is inside ±30 minutes of a high-impact event, using the unit-safe mask.
- No swap: flatten at the first bar at or after **16:00 America/New_York**. No new entry after **15:00 America/New_York**.
- Session clocks: NAS100/SPX500 09:30–16:00 America/New_York; XAUUSD and the three FX majors 08:00 Europe/London to 16:00 America/New_York.
- Signals on **M5**; the M1 path and the tick/M1 resolver manage the fill, the stop and the trail.
- Cost cap: skip a setup if estimated 1× spread+slippage+commission > **10%** of the initial stop distance (decided at 1×; the same trades are evaluated at every multiplier). **Keep this cap** and report how many otherwise-valid setups it drops, because the tighter entry-to-sweep stops make costs a larger share of risk.
- Walk-forward 2012–2021 (4-year train / 1-year test, OOS **2016–2021**). Hold-out 2022-01-01 through 13 Nov 2026 is previously seen only, after official results are written, using the cell picked for OOS year 2021.

## Direction: D1 EMA50/EMA200 (always on)

Same no-lookahead rule as E1-HTF-A. Computed from the last completed daily bar before the session open:

- Longs allowed only if EMA50 > EMA200.
- Shorts allowed only if EMA50 < EMA200.
- If the two are equal or either is undefined, the market is flat that day.

The filter is fixed for the day and also applies to re-entries. This is not a cell: every E2 cell uses it.

## Working range and sweep (loosened vs E1's Asia-only level)

At the session open the **anchor** is:

- high = max(Asia or prior-cash session high, last *confirmed* 3-bar M15 swing high completed in the 24 hours before the open);
- low = the mirror minimum.

Asia / prior-cash windows are unchanged from E1 (19:00 previous America/New_York to 08:00 Europe/London; for NAS100/SPX500, the previous cash session 09:30–16:00 NY). After the session is at least 30 minutes old, the **working range** expands with the session high/low so far. Mid = (working high + working low) / 2. **Premium** is at or above mid; **discount** is at or below mid. If the working width is < 0.5 × ATR14(M5), no new entry until it is not.

A **sweep** in the short direction is an M5 bar whose high trades above the working high (or above a later-updated working high). The **sweep extreme** is the highest high of that run until an entry is filled or the attempt is abandoned. The long side is the mirror. A later re-entry the same day needs a *new* extreme beyond the previous one, or a sweep of a working level that has since been updated. Opposite-side sweeps are ignored (no reversal).

This is the declared frequency loosening: E1 only swept the Asia/prior-session range. E2 will also sweep a recent M15 swing and the developing session range.

## The entry-distance cap (two pre-registered values)

A fill is legal only if its price is **within the cap of the sweep extreme**:

- the distance |fill − sweep extreme| is ≤ **p × working-range width**, **or**
- the same distance is ≤ **y × ATR14(M5)** on the signal bar.

The "or" is intentional (the cap is the *wider* of the two), so a tight range still allows a small ATR buffer and a large range still allows a percentage buffer.

| cap name | p (fraction of range) | y (ATR multiple) |
|---|---:|---:|
| tight | 0.15 | 0.35 |
| loose | 0.25 | 0.60 |

These two values are frozen here. They are not to be changed after the first run.

## Entry modes

After a qualifying sweep in the D1-allowed direction:

- **limit:** a limit order at the sweep extreme, offset 0.05 × ATR14(M5) back toward the market (just inside the wick). It may fill on the M1 path any time before the 15:00 NY cutoff, while still inside the cap and the correct half. If price never retraces, there is no trade.
- **rejection:** a market entry on the close of the *first* M5 rejection candle after the sweep (same wick rule as E1: the extreme is at or beyond the sweep level, the close is back inside the working range, and the close is in the outer 40% of that candle in the trade direction). The trade is taken only if that close, and the **actual fill** (next M5 open via the M1 path), both sit inside the cap and the correct half. If they do not, the setup is skipped, not delayed.

A late M5 break of structure is **not** a primary trigger. A BoS close may be used only when the actual fill would still sit inside the cap and the correct half; otherwise it is ignored. This is the "no waiting for a late BoS" rule.

**Hard fill filter (the thing E1 got wrong):** the trade is kept only if the *actual fill price* is in **premium** for a short and in **discount** for a long. A fill that would land in the opposite half is dropped. The official entry-location report must show **100%** of kept fills in the correct half; if it does not, that is a bug, not a result.

## Stop, trail, re-entry

- **Initial stop:** just beyond the sweep extreme, plus 0.15 × ATR14(M5) and at least one 1× cost unit, same as E1. Skip if the resulting distance < 0.3 × ATR14(M5), or if the 10% cost cap fails.
- **Trail:** Chandelier(22, 3 × ATR14) on M5, ratchet only, on the M1 path. Flatten at 16:00 America/New_York. No fixed take-profit and no 2R partial.
- **Re-entry:** at most one open position per market. After a close, another qualifying sweep may be taken the same day, up to **4** trades per market per day (E1 was 3; this is a declared loosening). No new entry after 15:00 NY.

## Grid (four cells)

| cell | entry mode | cap |
|---|---|---|
| E2-A | limit retest | tight (15% or 0.35×ATR) |
| E2-B | limit retest | loose (25% or 0.60×ATR) |
| E2-C | first rejection close (BoS only if still inside the cap) | tight |
| E2-D | first rejection close (BoS only if still inside the cap) | loose |

D1 filter, working-range definition, stop, trail, flatten and the 10% cost cap are common to every cell.

## Official test, train gate, and pass rule

**One official test**, run **once**: walk-forward cell pick on the six-market basket, Exness raw.

**Train gate (the change vs E1).** E1 required at least 30 *per-market* train trades, which silently left NAS100, SPX500 and USDJPY flat in every OOS year. E2 does **not** drop a market for a thin individual book. For each OOS year, each of the four cells is scored on the **pooled six-market** train window (mean 1× R − 1 SE), requiring at least 30 **pooled** train trades. The winning cell is then applied to **all six** markets in that test year. If no cell has 30 pooled train trades, the basket is flat that year. This is declared here; it is not a post-hoc rescue.

E2 **passes** only if **all** of the following hold on 2016–2021 OOS, Exness raw, six-market basket:

1. Average R at **1.5× costs > 0**.
2. Profit factor at 1× ≥ **1.15**.
3. At least **4 of 6** OOS years have positive total R at 1×.
4. Benjamini–Hochberg **q < 0.10**, one-sided t-test of mean R at 1×, over all prior registered tests plus this family's four pre-registered cells.
5. Mean trades per weekday across the whole six-market basket ≥ **4**. Also report the median and the percentage of weekdays with fewer than 4 trades.

**N_prior = 77** (after E1-HTF's two tests). This prereg adds **4 cells**, so **N = 81**. The official walk-forward is the one reported pass/fail; the four cells are still counted in N because the train pick looks at all of them.

If E2 fails, no extra filter, no extra cell, and no parameter is added to rescue it.

## What will be reported

Per market and for the basket, at 1× and 1.5×: trades, win rate, average winning R, average losing R, expectancy, profit factor, total R, max drawdown in R, years positive out of 6, mean and median trades/day, percentage of weekdays with fewer than 4 trades, and the **gross (0×) expectancy**.

**Entry location** (the key new metric): median |fill − sweep extreme| in ATR units, and the percentage of fills that landed in the correct half of the range (must be 100%). Also: how many otherwise-valid setups the 10% cost cap dropped, and the walk-forward cell picks.

Previously-seen 2022–13 Nov 2026 in a separate table, frozen from the 2021 train pick, confirmation only. Six sample charts of real official 2016–2021 OOS trades (2 winners, 2 typical losers near the median loss, 2 trailing-stop exits), XAUUSD and NAS100 where they exist, each marking the working range, the 50% line, the sweep extreme, the fill at the low or high, and the trail, with a one-line caption.

dry_run stays on. No price series in git.
