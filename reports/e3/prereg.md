# E3 — Multi-session sweep at the extreme — pre-registration

Written and committed **before any E3 engine or run**. Do not tune after seeing results.
The commit of this file is the registration SHA (quoted in the results report).

E3 is a new family. Official E2 and the E2 zero-cost exploratory run stand. This family keeps E2's entry rule (buy only at the swept low, sell only at the swept high, with the fill in the correct half of the working range and a cap on distance from the sweep) and changes four things boss asked for: zero-cost as the main result, a five-market FX/gold basket with USDCAD and without the equity indices, three session hunts (Asia-range, London-open, NY-open), and a with/without D1-filter grid because the bias study showed the daily trend filter hurts on big days.

## Official universe

Five markets: **EURUSD, GBPUSD, USDJPY, XAUUSD, USDCAD**. No NAS100, no SPX500, no BTC.

USDCAD is ingested from the same free sources as the others (HistData M1 bid from 2012-01-01 through 13 Nov 2026, with a Dukascopy hourly spread model if it can be built for free). No paid data.

Walk-forward 2012–2021 (4-year train / 1-year test, OOS **2016–2021**). Hold-out 2022-01-01 through 13 Nov 2026 is previously seen only, after official results are written, using the cell picked for OOS year 2021.

## Costs: zero is the main result

**Main result: zero cost.** No spread, no commission, no slippage, no news 2× spread, and **no 10% cost cap**. The “one cost unit” pad on the stop is therefore 0. R is a pure price move in initial-stop units.

**Secondary, labelled “generic broker-neutral estimate” (not Exness, not a second pass gate).** One sensitivity row applies a constant one-way spread at both entry and exit (round-turn = 2 × the figure). No commission and no slippage are added, so this is a spread-only estimate. Figures are typical *retail ECN / raw* liquid-session averages, rounded to a conservative mid of published 2025 tables, not a live broker quote and not the Exness profiles used in E1/E2:

| Market | One-way spread | In price units | Sources (typical ECN/raw averages) |
|---|---:|---:|---|
| EURUSD | 0.20 pip | 0.000020 | FP Markets Raw avg 0.16; Moneta ECN avg 0.26; INFINOX 2025 avg 0.3; ARX ECN 0.1 |
| GBPUSD | 0.40 pip | 0.000040 | FP Markets Raw avg 0.46; Moneta ECN avg 0.56; INFINOX 0.4; ARX ECN 0.2 |
| USDJPY | 0.40 pip | 0.0040 | FP Markets Raw avg 0.52; Moneta ECN avg 0.30; INFINOX 0.4; ARX ECN 0.3 |
| USDCAD | 0.45 pip | 0.000045 | FP Markets Raw avg 0.48; Moneta ECN avg 0.37; INFINOX 0.5 |
| XAUUSD | 15 cents | 0.15 USD | FP Markets Raw avg ~0.10 (USD); BrokersView Apr 2025 IC Markets 11.6 points ≈ $0.12 if 1 point = $0.01; INFINOX 2025 avg 1.8 (if 1 “pip” = $0.10, $0.18). Mid ≈ $0.15 |

Sources, all read 1 Dec 2026: [FP Markets Raw ECN averages](https://www.fpmarkets.eu/forex/spreads/), [Moneta Markets ECN averages](https://www.monetamarkets.com/spreads-and-commissions/), [INFINOX 2025 average spreads](https://infinox.com/global/en/product-information), [ARX ECN typical spreads](https://www.arxfx.com/en/trading/spreads), [BrokersView April 2025 spread review](https://www.fastbull.com/brokersview/news/brokersview-april-2025-spread-review-who-offers-the-most-competitive-rates-260936). Spreads vary with session and news; this is a single typical-ECN yardstick, not a forecast of any one broker.

## Sessions (DST-aware)

All clocks use `zoneinfo` so they follow America/New_York and Europe/London daylight-saving changes. There is **one open position per market**. A later session may enter only after the earlier position has flattened. At most **4** fills per market per calendar day (NY date), across all sessions.

**Asia range** (the AS anchor): 19:00 previous America/New_York to 08:00 Europe/London.

**Prior NY session** (the LN anchor): the previous weekday 08:00–16:00 America/New_York.

**London session range** (the NY anchor): 08:00 Europe/London to 08:00 America/New_York on the same trading day (the London morning book).

### AS — Asia-range sweep, hunted in London morning

- Hunt starts at the first M5 bar at or after **08:00 Europe/London**.
- Sweep of the **Asia range** high/low, unioned with the last *confirmed* 3-bar M15 swing high/low completed in the 24 hours before London open (same loosening as E2).
- After the hunt is at least 30 minutes old, the working range may expand with the hunt-so-far high/low.
- No new entry at or after **07:00 America/New_York**.
- Flatten at the first bar at or after **08:00 America/New_York**.

### LN — London-open sweep of the prior NY session

- Same hunt window, entry cutoff and flatten as AS (08:00 Europe/London to flatten 08:00 America/New_York; no entry after 07:00 NY).
- Sweep of the **prior NY session** high/low (not the Asia range), so LN and AS are distinct levels. The same 30-minute expansion and last confirmed M15 swing (24h before London open) apply, unioned with that NY anchor.

### NY — NY-open sweep of the London morning range

- Hunt starts at the first M5 bar at or after **08:00 America/New_York** (FX/gold New York open, not the 09:30 cash equity open).
- Sweep of the **London session range** (08:00 London–08:00 NY) high/low, unioned with the last confirmed 3-bar M15 swing completed in the 24 hours before NY open.
- After the hunt is at least 30 minutes old, the working range may expand with the NY-so-far high/low.
- No new entry at or after **15:00 America/New_York**.
- Flatten at the first bar at or after **16:00 America/New_York**.

If a working range is narrower than 0.5 × ATR14(M5), no new entry until it is not. Mid = (working high + working low) / 2. Premium is at or above mid; discount is at or below mid.

## Direction and entries

The **sweep sets the direction**: a sweep of the working high is a short; a sweep of the working low is a long. Opposite-side sweeps are ignored while a hunt is open. A later re-entry the same session needs a new extreme beyond the previous one, or a sweep of a working level that has since been updated.

**D1 EMA50/EMA200 filter** is a cell, not a default. When it is on, the no-lookahead rule is the same as E1-HTF-A / E2: last *completed* daily bar before the session's hunt open. Longs only if EMA50 > EMA200; shorts only if EMA50 < EMA200; equal or undefined is flat for that hunt. The bias study found that this filter is near a coin-flip and is worse than a coin on the biggest days; E3 therefore tests **with and without** it.

**Entry (unchanged in spirit from E2-C, the only official E2 cell that had a zero-cost book worth looking at):**

- Tight cap: a fill is legal only if |fill − sweep extreme| ≤ **0.15 × working-range width** *or* ≤ **0.35 × ATR14(M5)** on the signal bar (the cap is the wider of the two).
- Trigger: market entry on the close of the *first* M5 rejection candle after the sweep (same wick rule as E1/E2). A late M5 break of structure may be used only if the close and the actual fill still sit inside the cap and the correct half; otherwise it is ignored.
- **Hard fill filter:** keep the trade only if the *actual fill* is in premium for a short and in discount for a long. 100% of kept fills must be in the correct half.
- Limit-retest mode is not a cell (in E2 it took 0 trades under the 0.3×ATR floor).

**Stop, floor, trail**

- Standard stop: just beyond the sweep extreme plus **0.15 × ATR14(M5)**.
- Wider-stop variant (one pre-registered alternative): plus **0.30 × ATR14(M5)**.
- **The 0.3×ATR stop floor is kept** (minimum stop-distance / noise filter, as in E1/E2; not a cost rule). Skip if the resulting fill-to-stop distance < 0.3 × ATR14(M5).
- Trail: Chandelier(22, 3 × ATR14) on M5, ratchet only, on the M1 path. Flatten as above. No fixed take-profit and no 2R partial.

## Grid (four cells)

| cell | D1 EMA50/200 | stop buffer |
|---|---|---|
| E3-A | off | 0.15 × ATR (E2 standard) |
| E3-B | on  | 0.15 × ATR |
| E3-C | off | 0.30 × ATR (wider) |
| E3-D | on  | 0.30 × ATR |

All three sessions, the tight entry cap, the rejection/BoS-in-cap trigger, the hard fill-half filter, the 0.3×ATR floor, the Chandelier trail and the flatten rules are common to every cell.

## Official test, train gate, BH, and pass rule

**One official test**, run **once**: walk-forward cell pick on the five-market basket, **zero-cost**.

For each OOS year, each of the four cells is scored on the **pooled five-market** train window (mean zero-cost R − 1 SE), requiring at least 30 **pooled** train trades. The winning cell is then applied to **all five** markets and **all three** sessions in that test year. If no cell has 30 pooled train trades, the basket is flat that year. A thin individual market is not dropped.

**N_prior = 81** (official E2's N, after E1-HTF). The E2 zero-cost re-run was exploratory and is not added. The E1 bias study was an analysis, not a trading test, and is not added. This prereg adds **4 cells**, so **N = 85**. The official walk-forward is the one reported pass/fail; the four cells are still counted in N because the train pick looks at all of them.

E3 **passes** only if **all** of the following hold on 2016–2021 OOS, **zero-cost**, five-market basket:

1. Expectancy > 0.
2. Profit factor ≥ **1.15**.
3. At least **4 of 6** OOS years have positive total R.
4. Benjamini–Hochberg **q < 0.10**, one-sided t-test of mean R, over all prior registered tests plus this family's four cells.
5. Mean trades per weekday across the five-market basket ≥ **4**. Also report the median and the percentage of weekdays with fewer than 4 trades.

The generic-spread row is **sensitivity only**. It is reported at basket and per market; it is not a sixth pass gate and does not change N.

If E3 fails, no extra filter, no extra cell, and no parameter is added to rescue it.

## What will be reported

Per market, **per session**, and for the basket, on 2016–2021 OOS and on 2022–13 Nov 2026 (previously seen): trades, win rate, average winning R, average losing R, zero-cost expectancy, generic-spread expectancy, profit factor, total R, max drawdown in R, years positive, mean and median trades/day, and the percentage of weekdays with fewer than 4 trades.

Also: walk-forward cell picks, and median |fill − sweep| in ATR with the percentage of fills in the correct half (must be 100%).

Six sample official 2016–2021 OOS charts in `/workspace/fino-trade-shots/e3/` (2 winners, 2 typical losers, 2 trailing-stop exits), covering more than one session if they exist, each marking the working range, the 50% line, the sweep, the fill at the low or high, and the trail, with a one-line caption.

dry_run stays on. No price series in git.
