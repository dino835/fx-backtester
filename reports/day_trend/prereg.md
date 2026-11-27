# Day trend-riding systems — pre-registration

Written and committed **before any D1/D2/D3 run**. Do not tune after seeing results.
The commit of this file is the registration SHA (quoted in the results report).

**Why this exists.** Boss accepts that losses happen. The request is for systems that get in early in the day's direction and *hold the move* (winners allowed to run 3–10R), instead of taking small fixed targets, in the spirit of the selected-winner screenshots (a New York Nasdaq short, a gold M15 sell-off, and a 26–27 Nov 2026 gold long from ~3565 to ~3684). Those pictures are survivorship-biased. This test asks whether a *fixed, pre-declared* day-trend rule has a positive expectancy on 2012–2021 walk-forward data, after costs, with a low win rate and fat right tail.

**Frequency is now a pass gate.** The six-market basket (XAUUSD, NAS100, SPX500, EURUSD, GBPUSD, USDJPY combined — not per pair) must average **at least 4 trades per day** on the official OOS window. Average R at 1.5× must still be positive; frequency without that edge is a fail, and an edge without this frequency is also a fail.

## Official universe

Pass/fail is decided on all six markets: **XAUUSD, NAS100, SPX500, EURUSD, GBPUSD, USDJPY**. No BTC. GER40 is out of scope.

The official portfolio **P** is the combination of the three families on these six markets.

## Data (checked before this file was committed)

All figures are from the cached free HistData M1 bid series already on disk, plus Dukascopy hourly spread models where they exist. No new download is required for the 2012–2021 official test. NAS100 2022–2026 was filled earlier (free HistData) through 13 Nov 2026 and is available for the previously-seen check only.

| Market | Source | M1 span (cached) | Spreads | Notes |
|---|---|---|---|---|
| XAUUSD | HistData `XAUUSD` M1 bid, Dukascopy H1 spread model | 2012-01-02 23:03 UTC → **2026-11-13 21:58 UTC** | Hourly model | Ends 13 Nov 2026 |
| NAS100 | HistData `NSXUSD` M1 bid | 2012-01-03 11:00 UTC → **2026-11-13 21:13 UTC** | **Fixed 1.0 point** (no Dukascopy H1 model on disk). Exness raw listed spread is also 1.0 | Same 13 Nov cutoff |
| SPX500 | HistData `SPXUSD` M1 bid, Dukascopy H1 spread model | 2012-01-03 11:00 UTC → **2026-11-13 21:13 UTC** | Hourly model | Same cutoff |
| EURUSD / GBPUSD / USDJPY | HistData M1 + Dukascopy H1 spreads | 2012-01-02 07:00 UTC → **2026-11-13 21:58 UTC** | Hourly models | Official this time (not descriptive-only) |

Intrasession gaps are treated as missing bars, not interpolated. The tick/M1 resolver (cached Dukascopy ticks only; no new tick download) is used when a trail/stop and a time-stop could be ambiguous in the same bar; otherwise stop-first inside that M1 bar.

**26–27 Nov 2026 gold:** cache still ends **13 Nov 2026**. That day cannot be replayed. It is reported as data-missing, not as a skip of a taken or missed trade.

## Costs

- Primary: `exness_raw` from `config/costs.yaml` (per-symbol spread + commission).
- **No swap on the official path:** every trade is flattened at the session time stop (see clocks). If a bug ever leaves a position open overnight, the engine must charge that market's per-symbol swap (and must *not* also charge `financing_pct_per_year`). A non-zero overnight count is a failed health check, reported, and those trades are still included.
- Also report the **Dukascopy hourly model** (or the fixed `spread_default` of 1.0 for NAS100) at 1×, because 2022–2025 Exness raw spreads are tighter than 2012–2021 Dukascopy spreads. Pass/fail is decided on **Exness raw at 1.5×**.
- Cost multipliers: 0×, 1×, 1.5× on spread, commission and slippage.
- News: if the entry bar is inside ±30 minutes of a high-impact ForexFactory event on a currency of the instrument (USD for gold and the US indices; both legs for FX), the official 1× and 1.5× fills use a **2×** 1× spread on that trade (same rule as earlier preregs). The unit bug in the session-open news tag (every bar tagged as news, because `DatetimeIndex.asi8` units were not normalised to nanoseconds) is **fixed before this run** and covered by a unit test. It is not used as a reason to re-run O1–O3.
- Tick / M1 resolver on. Cost cap: skip a setup if estimated 1× spread+slippage+commission > 10% of the *initial* stop distance (decided at 1×; the same trades are evaluated at every multiplier).

## Walk-forward and hold-out

- Official test: 2012-01-01 ≤ t < 2022-01-01, walk-forward 4-year train / 1-year test, step 1 year. OOS years: **2016–2021**.
- Per family, per market, per OOS year: pick the grid cell with the highest train mean R − 1 SE at Exness raw 1×, requiring at least 30 train trades. If no cell qualifies, that market is flat that year.
- The hold-out (2022-01-01 onward, data through 13 Nov 2026) stays locked until the official 2012–2021 results are written. Then a **single** previously-seen check is run with the already frozen walk-forward rule (the last train window, 2018–2021, picks the cell used for every hold-out year). Confirmation only — never for tuning or for a pass.

## Session clocks (the “day”)

One trading day per market, timezone-aware:

- **NAS100, SPX500:** cash session 09:30–16:00 America/New_York.
- **XAUUSD, EURUSD, GBPUSD, USDJPY:** London 08:00 Europe/London through 16:00 America/New_York, so a trend can run the full London+NY liquid window as one day.

Session time stop: flatten at the first bar at or after 16:00 America/New_York. No overnight holds.

## Common management (all families)

- Execution timeframe for signals: **M15**. M1 is used only for the path, the trail/stop, and the resolver. M5 is not used for entries in this prereg (a coarser bar keeps costs a smaller share of a day-sized stop).
- **No fixed take-profit.** Winners are held with a trailing stop until the trail is hit or the session time stop, whichever first. There is no 2R partial and no 4R cap — that is the change from the session-open families.
- Initial stop distance must be at least 0.3 × ATR14(M15); otherwise the setup is skipped.
- One *campaign* per market per day for D1 and D3 (at most one open position). D2 may pyramid up to the cell's cap, in one direction only, as specified below.
- dry_run stays on. No broker connection.

## Families (three). Each has a pre-declared grid of four cells.

### D1 — Daily / H4 bias, then M15 entry, trail, end-of-day exit

Bias is computed from information available *before* the first entry bar of the day (no lookahead).

- **prior_hl:** long only if, after the session opens, price makes an M15 close above the prior day's session high; short only after an M15 close below the prior day's session low. Prior day = the previous completed session as defined above. The close that breaks the level is the signal bar; entry is the next M15 open, provided the bias has been set.
- **h4_ema:** last *completed* H4 bar before the session open: long if EMA20 > EMA50 and EMA20 is rising vs the prior H4 EMA20; short on the opposite. Entry then waits for the first M15 pullback or break of structure in that direction (see grid).
- **asia:** Asia window is 19:00 previous America/New_York to 08:00 Europe/London. Bias is the direction of Asia close versus Asia open. If |Asia close − Asia open| < 0.3 × ATR14(M15) at the window's last bar, there is no trade that day. Entry waits for the first M15 pullback or break of structure in that direction after the London (or cash) open.

Entries (after the bias is known):

- **pullback:** first M15 that touches EMA20(M15) from the bias side and closes back on the bias side of EMA20 (long: low ≤ EMA20 and close > EMA20 and close > session open; the reverse for a short). Initial stop: 1.0 × ATR14(M15) beyond that bar's extreme.
- **bos:** first M15 close beyond the most recent confirmed 3-bar swing in the bias direction (a swing high is a bar whose high is strictly higher than the highs of the two bars on each side; formed on or after the five M15 bars before the session open). Initial stop: 0.2 × ATR14(M15) beyond that swing, on the far side.

Trail (ratchet only, never loosens), applied on the M1 path:

- **atr trail:** Chandelier from the post-entry extreme, 3.0 × ATR14(M15) (ATR updates on each closed M15). Long trail = running high since entry − 3.0 × ATR; the tighter of that and the initial stop is used.
- **structure trail** (only the `bos` cells): the trail is the most recent confirmed M15 swing low (long) or swing high (short) after entry, if tighter than the initial stop; if no new swing yet, the ATR trail above is used as a floor.

Grid (4 cells):

| cell | bias | entry | trail |
|---|---|---|---|
| D1-A | prior_hl | pullback | atr trail |
| D1-B | prior_hl | bos | structure trail (ATR floor) |
| D1-C | h4_ema | pullback | atr trail |
| D1-D | asia | pullback | atr trail |

### D2 — Momentum-day detection, then pyramid / re-entry on pullbacks

A day qualifies as a momentum day only after the **first hour** of the session has closed:

- Indices: 09:30–10:30 America/New_York.
- Gold and majors: 08:00–09:00 Europe/London.

Let R1 be the first-hour high−low, and M20 the median of R1 over the prior 20 sessions with a valid first hour. Direction is the first-hour close versus the first-hour open (no trade if they are equal).

Detection in the grid:

- **expand_1.5:** momentum day if R1 ≥ 1.5 × M20.
- **close_ext:** momentum day if R1 ≥ 1.0 × M20 *and* the first-hour close is in the outer 25% of the first-hour range (long: close ≥ high − 0.25 × R1; short: close ≤ low + 0.25 × R1).

Once qualified, in the detected direction only:

1. **First entry:** the first M15 close beyond the first-hour high (long) or low (short). Initial stop: the opposite side of the first-hour range (or 1.0 × ATR14(M15) beyond the signal extreme if that is tighter). Entry at the next M15 open.
2. **Adds:** each later M15 pullback to EMA20 (same definition as D1 pullback), up to the cell cap, only if *every already-open leg* is at least **+0.5R** at that M15 close (marked to the close, using each leg's own initial risk). Each add has its own 1.0 × ATR14(M15) stop beyond that pullback extreme and is risked as a separate 1R trade.
3. Each leg trails independently with the **3.0 × ATR Chandelier** from its own post-entry extreme (same as D1 atr trail). Flatten all remaining legs at the session time stop.
4. No new add after 15:00 America/New_York. Maximum open legs = the cell cap. Never reverse.

Grid (4 cells):

| cell | detection | max legs (initial + adds) |
|---|---|---|
| D2-A | expand_1.5 | 2 |
| D2-B | expand_1.5 | 3 |
| D2-C | close_ext | 2 |
| D2-D | close_ext | 3 |

Official metrics count each leg as a trade (so a 3-leg day is three trades). Campaign-level total R and the number of momentum days are also reported, because stacked legs can put up to 3R at risk on one day.

### D3 — Supertrend and Chandelier variants

Computed on M15, causal (a flip on a closed bar is traded at the next open). One trade per market per day. Same session clocks and EOD flatten. Initial stop is the indicator line at entry (must still pass the 0.3 × ATR and 10% cost-cap tests). The position is trailed by the indicator itself (ratchet for Chandelier; Supertrend uses the standard one-way update) and exits when the M1 path trades through the current trail, or at the time stop.

- **Supertrend(period, mult):** standard ATR-based Supertrend (hl2 ± mult × ATR with the usual final-band ratchets). At session open, if the last completed M15 Supertrend is already defined, that side is the bias: enter at the first M15 open of the session if that open is still on the trend side of the line; otherwise wait for the first *in-session* Supertrend flip and enter at the next M15 open. No second entry after an exit.
- **Chandelier(n, mult):** enter long on the first in-session M15 close above the highest high of the prior n M15 bars (the breakout bar is the signal); enter short on a close below the prior n-bar low. Trail: long = running n-bar high − mult × ATR14(M15); short = running n-bar low + mult × ATR14(M15); n-bar high/low includes post-entry bars; ratchet only.

Grid (4 cells):

| cell | rule |
|---|---|
| D3-A | Supertrend(10, 2) |
| D3-B | Supertrend(14, 3) |
| D3-C | Chandelier(22, 3) |
| D3-D | Chandelier(22, 4) |

## Official tests and pass rule

Four official tests, each run **once**:

1. D1 (walk-forward cell pick, pooled over the six official markets, Exness raw).
2. D2, same.
3. D3, same.
4. **P**, the combined portfolio: the OOS trades of D1, D2 and D3 on the six markets. For family tables, overlapping signals are all kept. For **P** only, a market may have at most one campaign at a time (the earlier signal wins; a D2 pyramid already open blocks D1/D3 on that market until it is flat).

A family or P **passes** only if **all** of the following hold on 2016–2021 OOS, Exness raw, six-market pool:

1. Average R (expectancy) at **1.5× costs > 0**.
2. Profit factor at 1× ≥ **1.15**.
3. At least **4 of 6** OOS years have positive total R at 1×.
4. Multiple-testing-adjusted **Benjamini–Hochberg q < 0.10**, one-sided t-test of mean R at 1×, over **all prior registered tests plus these four**.
5. **Basket frequency:** the mean number of trades per trading day across the **whole six-market basket** (all instruments combined, not per pair) is **≥ 4**. A trading day is a weekday in the OOS window (Monday–Friday, `pd.bdate_range`, so weekends are excluded and public holidays count as a zero if no trade occurred). Each D2 pyramid leg counts as one trade, consistent with the official trade list.

This frequency gate was added as an **amendment after the first prereg commit and before any D1/D2/D3 run**. It does not change families, grids, costs, or walk-forward rules. The amendment SHA is quoted in the results report alongside the original prereg SHA.

Prior count: after the session-open official tests, **N_prior = 70**. This prereg adds 4 tests, so **N = 74**. A deflated Sharpe is also reported as descriptive, not a fifth gate.

If a family fails, **no filter, no extra grid cell, and no parameter is added to rescue it**. A fail of P does not change a family verdict, and the reverse.

## What will be reported

Per family and for P, per official market and pooled, at 1× and 1.5×: trades, win rate, average winning R, average losing R, expectancy (average R), profit factor, total R, max drawdown in R, trades/day, years positive out of 6, the largest winners in R (fat-tail check: max winner, 95th percentile winner, share of winners ≥ 3R and ≥ 5R), plus a one-line verdict. Dukascopy 1× average R is shown beside Exness.

For each family and for P, the six-market basket frequency is reported as: **mean trades/day**, **median trades/day**, and the **percentage of trading days with fewer than 4 trades** (zeros included). Mean ≥ 4 is a pass/fail gate on the official 2016–2021 window; the same three numbers are shown on the 2022–2026 previously-seen check as confirmation only. A note that 26–27 Nov 2026 gold still cannot be replayed.

## Honesty constraints

- Screenshots are selected winners. A single 100-point gold run does not imply a positive expectancy, even if a trailing-stop rule *would* have held it.
- Exness raw Nov 2026 spreads understate 2012–2021 costs; the Dukascopy column is there for that reason. NAS100 has no historical spread model; 1.0 is both the Exness raw figure and the fixed default.
- Cached data end on 13 Nov 2026.
- dry_run stays on. No broker connection. No price series is committed to git. This branch is published as a git bundle for a fast-forward push; there is no force-push.
