# Session-open expansion / breakout continuation — pre-registration

Written and committed **before any O1/O2/O3 run**. Do not tune after seeing results.
Commit of this file is the registration SHA (quoted in the results report).

**Why this exists.** Screenshots of selected winners (TJR NQ short on a 1–5m chart during a New York sell-off; a gold M15 sell-off; an Exness MT5 XAUUSDm M15 long on 26–27 Nov 2026, ~3565 to ~3684) show session-open expansion / breakout continuation. Those pictures are survivorship-biased. This test asks whether a *fixed, pre-declared* rule catches that *class* of move on 2012–2021 walk-forward data, after costs.

**Goal (not a pass gate):** about 4 trades per day *across* the official instruments, after costs, with a positive average R. Frequency without a positive 1.5× average R is a fail.

## Official universe

Primary (pass/fail is decided here): **XAUUSD, NAS100, SPX500**.

Majors (EURUSD, GBPUSD, USDJPY) are reported as a descriptive add-on only. They are **not** used to pick a grid cell, not used in the official portfolio, and not used to pass or fail a family. GER40 is out of scope (not in the brief; no 2022+ cache).

## Data (checked before this file was committed)

All figures below are from the cached free HistData M1 bid series already on disk, plus Dukascopy hourly spread models where they exist. No new download was required for the 2012–2021 official test.

| Market | Source | M1 span (cached) | Spreads | Notes |
|---|---|---|---|---|
| XAUUSD | HistData `XAUUSD` M1 bid, Dukascopy H1 spread model | 2012-01-02 23:03 UTC → **2026-11-13 21:58 UTC** | Hourly model (median ~0.35) | 2022–2026 present through 13 Nov 2026 only |
| SPX500 | HistData `SPXUSD` M1 bid, Dukascopy H1 spread model | 2012-01-03 11:00 UTC → **2026-11-13 21:13 UTC** | Hourly model (median ~0.51) | Same 13 Nov 2026 cutoff |
| NAS100 | HistData `NSXUSD` M1 bid | 2012-01-03 11:00 UTC → **2021-12-31 21:13 UTC** | **Fixed 1.0 point** (`spread_default`; no Dukascopy H1 model on disk) | **No 2022–2026 cache.** HistData can fill this for free; a fetch is allowed after this commit if it is quick. Until then the secondary 2022–2026 check is XAUUSD+SPX500 only. |
| EURUSD / GBPUSD / USDJPY | HistData M1 + Dukascopy H1 spreads | 2012-01-02 → **2026-11-13 21:58 UTC** | Hourly models | Descriptive add-on only |
| GER40 | HistData `GRXEUR` M1 | 2012-01-02 → **2021-12-31** | Fixed 1.0 | Not in this test |

Intrasession gaps (weekday gaps of 5–2,000 minutes) exist on the indices (NAS100 ~6k, SPX500 ~35k, gold ~3k). They are treated as missing bars, not interpolated. M1 path + tick resolver (cached Dukascopy ticks only; no new tick download) is used when a stop and a target sit in the same bar; otherwise stop-first inside that M1 bar.

**26–27 Nov 2026 gold (the screenshot day):** the cached HistData November zip and the M1 parquet both end on **13 Nov 2026**. That day **cannot** be replayed from cache. A free HistData refresh of `202611` will be attempted after this commit; if it still does not include 26–27 Nov, the day check is reported as data-missing.

## Costs

- Primary: `exness_raw` from `config/costs.yaml` (per-symbol spread + commission). **No swap**: every trade is closed the same session (time stop at session end, or 16:00 America/New_York, whichever comes first).
- Also run and report the **Dukascopy hourly model** (or the fixed `spread_default` where no model exists, i.e. NAS100) at 1×, because 2022–2025 Exness raw spreads are tighter than 2012–2021 Dukascopy spreads and would understate historical costs. Pass/fail is decided on **Exness raw at 1.5×**.
- Cost multipliers: 0×, 1×, 1.5× on spread, commission and slippage, as in earlier loops.
- News: if the entry bar is inside ±30 minutes of a high-impact ForexFactory event on a currency of the instrument (USD for gold and the US indices), the fill is also re-costed at 2× and 3× the 1× spread (same rule as the ignition prereg). The official R at 1× and 1.5× uses the 2× news spread on news trades.
- Tick / M1 resolver on. Cost cap: skip a setup if estimated 1× spread+slippage+commission > 10% of stop distance (decided at 1×, same trades at every multiplier).

## Walk-forward and hold-out

- Official test: 2012-01-01 ≤ t < 2022-01-01, walk-forward 4-year train / 1-year test, step 1 year. OOS years: **2016–2021**.
- Per family, per market, per OOS year: pick the grid cell with the highest train mean R − 1 SE at Exness raw 1×, requiring at least 30 train trades. If no cell qualifies, that market is flat that year.
- The hold-out (2022-01-01 onward) stays locked until the official 2012–2021 results are written. Then a **single** 2022–2026 check is run with the *already frozen* walk-forward rule (the last train window, 2018–2021, picks the cell used for every hold-out year). This window has already been looked at in earlier rounds, so it is labelled **“previously seen”** and is confirmation only — never for tuning or for a pass.

## Families (at most three). Each has a pre-declared grid of at most four cells.

Common management, all families:

- One open position per market (a market may take at most one trade in each session).
- 50% off at +2R; stop to break-even; the runner exits at +4R or at the session time stop, whichever first.
- Execution on M5 bars (signals may use M1 only for the same-bar resolver).
- No overnight holds, no swap.

Session clocks are timezone-aware, because a fixed 13:30 UTC would miss the actual US cash open in winter:

- **London:** 08:00 Europe/London (07:00 UTC in summer, 08:00 UTC in winter). Range-building starts then.
- **NY cash (NAS100, SPX500):** 09:30 America/New_York.
- **NY gold:** 08:00 America/New_York (COMEX / NY metals; the brief’s “12:00–13:00” is treated as a UTC approximation of this window and is not used as a fixed UTC clock).
- Session time stop: 16:00 America/New_York for all three official markets (17:00 Europe/London is not used).

### O1 — Opening-range breakout continuation

After the opening range is complete, take the first close *beyond* the range in that direction (continuation, not a wick-only break). Fill at the next M5 open. One trade per session per market; if both London and NY set up on gold, each session may have one trade (two a day at most).

- Range length and stop are the grid (4 cells):

  | cell | range | stop |
  |---|---|---|
  | O1-A | 15 minutes | opposite side of the range |
  | O1-B | 15 minutes | 1× range from the breakout close, in the stop direction |
  | O1-C | 30 minutes | opposite side of the range |
  | O1-D | 30 minutes | 1× range from the breakout close, in the stop direction |

- Invalid if the stop distance is below 0.3 × ATR14(M5).
- Sessions: gold trades London and NY gold; NAS100 and SPX500 trade NY cash only (cash session is the expansion that was screenshot).

### O2 — Liquidity sweep + displacement (ICT-style)

This is the family that was the only positive frozen candidate (`improve_loop_it8`), recoded for these markets and for a session-open context. It is still one pre-registered family with a four-cell grid; a pass here is *not* a pass of the old frozen candidate (different markets, different sessions, new grid).

- Sweep: during the **prior window**, price takes the window’s high or low (or trades through it by any amount). Prior window is the grid.
- Then, during the **entry window**, an M5 displacement candle closes back through that swept level, in the opposite direction to the sweep, and leaves a fair-value gap (FVG) on M5 (a 3-candle gap: candle 1 high < candle 3 low for a short displacement, or the reverse for a long).
- Displacement must have range ≥ k × ATR14(M5) and close in the outer 25% of its range, in the trade direction. k is in the grid.
- Entry: limit at the near side of the FVG, cancelled if unfilled after 6 M5 bars or if the stop is hit first.
- Stop: beyond the displacement extreme (and the swept high/low if that is further), plus 0.1 × ATR14(M5).
- Target: first opposing liquidity (swept-window opposite extreme, or prior-day high/low) at least 1R away, else the 2R partial / runner rule above.

Grid (4 cells):

| cell | prior / sweep window | k (displacement) |
|---|---|---|
| O2-A | Asia 19:00–00:00 America/New_York (gold and FX-style); for US indices, the prior regular session’s last 2 hours (14:00–16:00 NY) | 1.5 |
| O2-B | same prior window | 2.0 |
| O2-C | previous day’s high/low (00:00–17:00 Europe/London for gold; 09:30–16:00 NY for indices) | 1.5 |
| O2-D | previous day’s high/low | 2.0 |

Entry windows: gold London 08:00–12:00 Europe/London and NY 08:00–12:00 America/New_York; NAS100/SPX500 09:30–12:00 America/New_York.

### O3 — Open-drive then M5 pullback to VWAP or 20 EMA

- Measure the **drive** as the move from the session open (same clocks as O1) over the first D minutes. The drive is valid only if |close − open| ≥ 0.5 × ATR14(M5) at the end of the drive, and the close is in the drive direction.
- After the drive completes, until the session time stop, take the first M5 pullback that touches the anchor *from the drive side* (for a long drive: a low at or below the anchor while the M5 close is still above the session open; the reverse for a short) and then a close back on the drive side of the anchor.
- Enter at the next M5 open. Stop: 1.0 × ATR14(M5) beyond the pullback extreme. Same 2R / runner / time stop as above. One trade per session per market.

Grid (4 cells):

| cell | drive length D | anchor |
|---|---|---|
| O3-A | 30 minutes | session VWAP (typical price from session open, volume proxy = 1 per M5 bar; we have no reliable tick volume on HistData) |
| O3-B | 30 minutes | EMA20 of M5 closes, computed on the full day-session but only used after the drive |
| O3-C | 60 minutes | session VWAP |
| O3-D | 60 minutes | EMA20 of M5 closes |

## Official tests and pass rule

Four official tests, each run **once**:

1. O1 (walk-forward cell pick, pooled over the three official markets, Exness raw).
2. O2, same.
3. O3, same.
4. **P**, the combined portfolio: the OOS trades of O1, O2 and O3 on the three official markets, combined. Overlapping signals on the same market at the same time are both kept for the family tables; for **P** only, a market may have at most one open position (the earlier signal wins).

A family or P **passes** only if **all** of the following hold on 2016–2021 OOS, Exness raw:

1. Average R at **1.5× costs > 0**.
2. Profit factor at 1× ≥ **1.15**.
3. At least **4 of 6** OOS years have positive total R at 1×.
4. Multiple-testing-adjusted **Benjamini–Hochberg q < 0.10**, one-sided t-test of mean R at 1×, over **all prior registered tests plus these four**.

Prior count: swing prereg fix run logged **N = 64**. This repo then added official **T1 and T2** (+2). **N_prior = 66**. This prereg adds 4 tests, so **N = 70**. A deflated Sharpe is also reported, using the registry of prior config Sharpes (entry + portfolio + later loops) plus the Sharpes of these four tests; it is descriptive, not a fifth gate.

If a family fails, **no filter, no extra grid cell, and no parameter is added to rescue it**. A fail of P does not change a family verdict, and the reverse.

## What will be reported

Per family and for P, per official market and pooled: trades, trades/day, win rate, average R at 1× and 1.5× (and Dukascopy 1×), PF at 1×, max drawdown in R, years positive out of 6, winners/week, and a one-line verdict. Pooled trades/day across the three instruments vs the ~4/day aim. The 2022–2026 previously-seen check in a separate table. A specific note on 26–27 Nov 2026 gold: whether any family would have taken a long, and at what R — or that the bars are missing.

## Honesty constraints

- Screenshots are selected winners. A single 100+ dollar gold run does not imply a positive expectancy.
- NAS100 2022–2026 and gold/SPX after 13 Nov 2026 are missing from cache at registration time.
- Exness raw Nov 2026 spreads understate 2012–2021 costs; the Dukascopy column is there for that reason.
- dry_run stays on. No broker connection. No price series is committed to git. No GitHub push from this work (the parent agent pushes if at all).
