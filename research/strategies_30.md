# 30 Sweep-Compatible Strategies: Research Shortlist

**Date:** 18 November 2026 (Africa/Lagos).  
**Scope:** Inspiration for *confluences* to add on top of a liquidity-sweep core (session / prior-day high-low is run, price closes back inside, then a market-structure shift and fair value gap). Instruments: XAUUSD, GBPUSD, EURUSD, USDJPY, S&P 500, BTCUSD. Timeframes: M1–H1 intraday. Target frequency: 1–2 trades per pair per day, if the numbers support it.  
**Method:** Web search and fetches of original books/papers, author lectures, and independent backtests. Figures are only those actually found. Where a popular “70%+ win rate” could not be traced to a named test with markets, dates, and costs, it is marked **unverified**.  
**Hold-out reminder:** Tune only on 2012–2021 (BTC from 2014). Keep 2022–today locked until the end.

## How to read the claims

Most published 70%+ win-rate claims for these setups are marketing, small-sample blogs, or equity mean-reversion results that do not transfer to FX/intraday after spreads. A high win rate usually comes with a small average win versus average loss. A 2R target needs only 33.3% winners to break even *before* costs; a 1R target needs 50%. Report win rate together with expectancy (R/trade), profit factor, and drawdown.

Independent mechanical tests with costs, where they exist, almost never confirm a 70% win rate *and* a usable payoff. Several well-known sweep setups (Silver Bullet, CRT, Turtle Soup, Asian-range fade, SMT as a standalone system) came out near break-even or worse after costs.

This shortlist is still useful: the *rules* can be turned into filters and triggers on the existing sweep engine. Compatibility with sweeps, not a verified 70% win rate, is why a strategy is here.

## Data constraints on this project

- FX and gold M1 in `data/m1/` currently have **volume = 0** (HistData). Dukascopy `.bi5` raw files include a tick-volume field and could be re-ingested if a volume confluence is tested.
- BTCUSD has real Bitstamp trade volume.
- SPX500 M1 volume is also 0 in the current store; treat any “S&P volume” as missing unless a futures/CFD source with volume is added. The cash-index open is 14:30 UTC (09:30 New York, ignoring the short DST mismatch).
- Spread, commission, and slippage must be on for every test. Same-bar stop-and-target: count the stop (pessimistic), or use a tick path if available.
- BTC is 24/7; session boxes are weaker there. S&P cash only overlaps the New York window.

## Summary table

| # | Name | Claimed WR | Verified? | Confluence (bolt-on) | Prior |
|---|------|------------|-----------|----------------------|-------|
| 1 | ICT Silver Bullet | Retail often implies 70%+; no official ICT number found. Independent: **34.1% at 2R / 49.5% at 1R** on NQ (EdgeLab, 3,483 trades, 2010–2026); **50–63% at 1R** on ES/NQ but **negative after costs** (Trading Edge Journal) | Independent tests exist; **not profitable after costs** as a standalone mechanical system | Time-of-day window (03:00–04:00, 10:00–11:00, 14:00–15:00 NY) as a filter; first FVG in the window as an optional trigger | Med (as a *time filter* only). Low as a stand-alone entry |
| 2 | ICT Judas Swing | No original numerical claim found. Retail recaps are qualitative | **Unverified.** No careful independent WR with costs found | London (and NY) open raid of the Asian high/low, then close back through the level + MSS | Med (this *is* the core idea). Standalone fade of Asian range was a coin flip (see #14) |
| 3 | ICT Power of 3 / AMD | No original numerical claim found | **Unverified** | Require a tight accumulation range, a sweep that reclaims, then trade only the opposite-side distribution | Med (range-tightness + reclaim filter) |
| 4 | ICT Optimal Trade Entry (OTE) | No official WR. One small OTE-proxy test was under-powered (62 trades) | **Unverified** as an edge | Enter only if the pullback is in the 62–79% retracement of the displacement leg (70.5% midpoint) | Med (cheap location filter; already close to premium/discount) |
| 5 | ICT Order Block | Frequent retail 70%+ marketing; no official ICT WR found | **Unverified** | Last opposite candle before displacement becomes a limit-entry zone after the sweep | Low–med (definition is slippery; overlap with FVG is more testable — see #8) |
| 6 | ICT Breaker Block | Same as #5 | **Unverified** | A failed order block that flips polarity after a sweep; use the broken block as the entry zone | Low–med |
| 7 | ICT Balanced Price Range | No official WR found | **Unverified** | Overlap of a bullish and a bearish FVG is a stronger reaction zone | Med (fully codeable from OHLC; may be rare) |
| 8 | ICT Unicorn (breaker + FVG overlap) | Vendor/blog WRs 49–57%. Independent 991-trade test: **30.5% WR, PF 0.80, −0.17R after costs** (VannaCharm) | Independent test **failed after costs** as a system | Enter only in the price overlap of a breaker and an FVG, after a structural sweep | Med as a *stricter entry*; low as a standalone system |
| 9 | ICT SMT Divergence | No official WR. One ES/NQ mechanical system: **35.2% / 36.1% WR, PF 0.91 / 0.90, losses after costs**, 2020–2026 (Futures Insider) | Independent standalone test **failed after costs**. Not tested as a *filter* on a sweep | Take a sweep only when a correlated market fails to confirm the new extreme (EURUSD/GBPUSD; ES/NQ if data exists) | Med as a filter; low as an entry. No NQ series in the current store |
| 10 | ICT Killzones / time-of-day | No official WR for “trade only in killzones” | Time windows are well specified; profitability is **unverified** | Restrict entries to London open, NY AM, and Silver Bullet hours; instrument-specific opens (SPX 14:30 UTC) | **High** as a first test (cheap, frequency control, already hinted in Round 1) |
| 11 | VWAP 2-SD fade | CE Market Solutions (gross, last ~2 years): NQ 15m **65.1%**, ES 15m **61.4%**, exit at VWAP. 5m was unprofitable even gross | Partial: short sample, **no costs**, not a 70% claim, not walk-forward | Only fade a sweep if price is ≥ *k* session-VWAP (or TWAP) standard deviations away; optional target = VWAP | Med–high on gold and cash-hours SPX; med on FX if TWAP/tick volume is used |
| 12 | Anchored VWAP (Shannon) | Shannon has not published a backtested WR. Other AVWAP systems (not his) quote mid-50s | **Unverified.** Anchor choice is discretionary | Anchor VWAP at the session open, prior-day high/low, or the sweep extreme; require reclaim/reject of that AVWAP | Med (session-open AVWAP is codeable; event anchors are less so) |
| 13 | Opening-range fade / failed ORB | Crabel’s original ORB is a *breakout*, not a fade, and he did not publish a fade WR. Failed-ORB fades in modern tests are mixed to negative after costs | **Unverified / generally negative** as a raw fade. Failed-break *reclaim* is the sweep analogue | Fade only a *failed* opening-range break (trade through the range, close back inside); skip trend days | Med (failed-break version only). Low for fading every ORB |
| 14 | Asian range fade | Popular SMC claim: London sweeps Asia then reverses. Independent: **49.4%** reversal on 9,598 FX breaks — a coin flip (FxBacktest, 13 pairs). BTC/ETH *continued* more often than they faded | Independent test: **no FX edge** as a standalone rule | Keep as the *setup* (Asia box), not as a standalone entry. Require reclaim, bias, and other filters. On BTC, consider *not* fading the first break | Low as a standalone fade. Med as the existing session box |
| 15 | Turtle Soup (Connors/Raschke) | *Street Smarts* (1995) gives **no win rate**. Independent: book version **14.1% WR on NQ OOS** (large winners, BE stop) and **negative after costs**; ICT daily-sweep reading also failed OOS (EdgeLab) | Independent tests exist; **no edge after costs** on NQ/gold 2019–2026 | Failed 20-day (or failed N-bar) extreme, prior extreme ≥ 4 bars old, entry back through the old level | Med as a *higher-quality sweep level* (20-day / prior swing), not as the 1995 exit rules |
| 16 | Connors RSI(2) | Author tests on stocks/ETFs are widely cited at **~70–80%** (or ~65% in some write-ups). Third-party: SPY-style tests often 63–76% WR, but **after realistic costs many versions are flat to negative** vs buy-and-hold | WR is real on *daily equity pullbacks*. **Not verified** on FX/intraday after costs, and WR ≠ expectancy (losers are larger) | Require RSI(2) or RSI(4) on M5/M15 to be extreme at the sweep (e.g. <10 for longs, >90 for shorts), optionally with an HTF trend filter | Med as a *filter* on sweeps. Low as a ported daily stock system on FX |
| 17 | Connors RSI(25) / High-Probability ETF methods | *High Probability ETF Trading* (Connors & Alvarez, 2009): RSI(25) long **77%** WR, +1.06% average trade, ~6-day hold, on 20 liquid ETFs (as reported by secondary sources citing the book) | Author-backtested on ETFs, **in-sample / no FX costs**. Later independent work shows decay and cost sensitivity | Same idea as #16 with RSI(4)<25 / >75. Use only as an oversold/overbought filter, not the ETF exit | Med as a looser RSI filter to test against RSI(2) |
| 18 | RSI / MACD divergence at highs/lows | Occasional blog 75% figures on tiny samples (e.g. 12 trades). Broader Tickfloor tests of RSI divergence **underperformed** a benchmark after costs (2016–2025) | **Unverified** at 70%+. Broad tests are not supportive as a system | Regular bullish/bearish divergence at the sweep extreme (price new extreme, RSI/MACD does not) | Low–med (noisy on M1; better as an M15/H1 filter) |
| 19 | Bollinger / Keltner band re-entry | No classic 70% claim. CE Markets (gross, ~2y): NQ 15m **58.4%**, ES 15m **57.8%**, **negative in points even before costs**. 5m WR was higher (~63–66%) and still mixed | Independent short-sample tests: high-50s WR, **often unprofitable** | After the sweep, require a close back inside a Bollinger (20,2) or Keltner (EMA20 ± *k*·ATR) band | Med (confirms “close back inside” with a volatility envelope) |
| 20 | Volume climax / selling climax | No reliable published WR. Wyckoff/VSA are qualitative | **Unverified.** **Not testable on current FX/gold/SPX M1** (volume = 0) | On BTC (and later on tick-volume FX if ingested): unusually high volume + wide bar + close off the extreme at the sweep | Low until volume exists; med on BTC only |
| 21 | Candle Range Theory (CRT) | Interview/teaching claims **60–65%** first setup of the day, **70–80%** with re-break + HTF bias (as reported by Trading Edge Journal). Independent ES/NQ: mechanical first-setup **24.2%** at 1.5R as registered; on NQ ticks, 42–66% depending on stop, **about breakeven after costs**; ES lost | Claims **not confirmed**. Tick check removed an apparent 1-minute-bar artifact | C1 sets a range; C2 sweeps one end and closes back inside; C3 breaks the other way. Prefer C2 that also sweeps PDH/PDL or a session level | Med (almost the same as the sweep core, plus a measured target at the other end of C1) |
| 22 | 3-bar reversal | Pattern-site / textbook figures around **42–44%** with a 2×-height target, not 70%. Independent FX/crypto tests found little or no edge vs random after costs | No 70% claim found. Available tests are **not supportive** as a system | Alternative *trigger*: bar 2 makes the sweep extreme; bar 3 closes through bar 2’s opposite side | Med as a trigger when no FVG prints (helps frequency). Low as a standalone pattern |
| 23 | Wyckoff spring / upthrust | No original WR. One large 2019–2025 test reported **19.8%** WR on 15m/1h/4h and losses after costs; a 71.4% figure was on **synthetic** data | **Unverified** in real markets at 70%. Available real tests are weak | Spring = sweep of a range low that reclaims; upthrust = sweep of a range high that fails. Same as AMD, with an optional second test of the low/high | Med (range + failed test). Identifying the range is the hard part — use a session or N-bar box |
| 24 | Pinocchio / pin bars at levels (Pring) | Pring published no WR. A 15,978-candle test of new-extreme pins was **~51.5%**, no better than all new extremes (ForexIA). Other filtered tests hover near 50% | **Unverified** as an edge. Pattern-alone tests look like a coin flip | Long wick through a marked level, open and close back inside the level; stop beyond the wick | Med as a *trigger* at a sweep level (this is Pring’s actual definition — a failed break, not any long-wicked candle) |
| 25 | Round-number / psychological levels | Osler (FRBNY, 2000): published S/R bounced **60.8%** vs **56.2%** for arbitrary levels (15-minute bounce, 1996–98, DEM/JPY/GBP). That is a **+4.6 pp hit-rate**, not a trade WR, and profitability was left open. Later order-flow work shows stops and take-profits cluster at round numbers. Modern systematic fades of 00/50 levels have often lost money | Academic bounce effect is **real but small** and is **not** a verified trading system after costs | Treat 00/50 (and instrument-specific big figures) as extra *levels* a sweep can take; do not fade every touch | Med as confluence on a level. Low as a standalone fade |
| 26 | ADR exhaustion | Retail EAs advertise mixed WRs (~45–56% in vendor tests). No canonical author or verified 70% figure | **Unverified** | Skip or fade only when the session has already travelled ≥ *p*% of ADR(14). Use as a *filter*, and skip news days | Med (caps chasing after the daily range is spent; may cut winners on trend days) |
| 27 | 2B pattern (Sperandeo) | Sperandeo published no WR. One large stock study of peak “2B-like” events beat a normal-decline benchmark only **34%** of the time | **Unverified** at 70% | New high that fails, then a break back below the prior high (mirror for lows). Classic failed-breakout, very close to Turtle Soup / Judas | Med (clean, codeable failed-break rule) |
| 28 | Street Smarts 80-20s | Connors & Raschke give rules, **no WR** in the book | **Unverified** | Prior day opened in one extreme 20% of its range and closed in the other; today runs that low/high and is faded back through it | Med (a specific *prior-day shape* filter on a PDH/PDL sweep) |
| 29 | Larry Williams “Oops” | Williams / later recaps describe a gap-reversal scalp; no reliable official WR found. Later tests are mixed | **Unverified** | Gap beyond the prior day’s high/low, then trade the reclaim of that prior extreme (same-day). Rare in 24h FX; more relevant to SPX (and gold weekend gaps) | Low–med (sparse in FX; worth a SPX-only cell) |
| 30 | Previous-day high/low sweep fade | No serious 70% claim. Independent PDH/PDL reclaim studies are near **coin-flip** to slightly positive *before* costs, and often fail after costs / in walk-forward | Independent tests: **no reliable standalone edge** | Already the sweep core’s main level. Keep it; do not expect it to carry the system alone | Med as the core level set. Low as a lone rule |

**Prior** is a subjective, pre-test rank of whether the idea is likely to add *expectancy after costs* when bolted onto the existing sweep core — not a forecast of a 70% win rate.


## Top 10 confluences to test first

These are ranked for *walk-forward testing on 2012–2021*, one change at a time, with costs on, and 2022–today still locked. They are the ones I would code first because they are precise, cheap to test, and either already helped in Round 1 or have the cleanest independent evidence as *filters*.

1. **Killzone / time-of-day window** — The only part of Silver Bullet that is unambiguously specified is *when*. Restricting entries is a frequency control, not a new entry model, and Round 1 already suggested session choice matters (including a 14:30 UTC S&P open). Test London open, NY AM, and the three Silver Bullet hours separately.
2. **Meaningful-level sweep** — Require the wick to take a level traders already mark: prior session high/low, PDH/PDL, and optionally a 20-day or 20-bar extreme (Turtle Soup) or a round number. CRT/TEJ work found that “sweep a level you already mark” helped about 0.1–0.25R, even when the strategy still failed to pay after costs. A raw Asian-range break with no other quality filter was a coin flip in FX.
3. **Close-back-inside + breakout exclusion** — This is Judas / AMD / pin / CRT / 2B. Round 1 already found that treating more than two closes outside the level as a breakout helped on almost every instrument. Parameterize the reclaim window (e.g. 90 minutes) and the number of closes allowed outside (1 vs 2).
4. **Higher-timeframe bias agreement** — Round 1 also found that requiring daily and 4-hour bias to agree helped almost everywhere. Connors’ SMA(200) is a simpler, fully mechanical cousin. Do not fade a sweep that agrees with aligned higher-timeframe direction? No: *only take sweeps in the direction of that bias* (Judas with a daily bias).
5. **OTE / premium-discount location** — Already in the written strategy. Make it a hard filter (shorts only above equilibrium, optionally only in 62–79% of the impulse). Cheap, cuts mid-range trades.
6. **Closer first target and a 1R partial** — Round 1’s looser version lost on FX and gold mainly because only 12–17% reached the opposite extreme and about half hit the stop. Mean-reversion exits (back to VWAP or to 1R) are the honest counterpart of a high-probability fade. This is an *exit*, not a filter, and should be tested before adding more entries.
7. **News blackout** — NFP, CPI, and rate decisions already produce sweep-shaped spikes that often do not mean-revert on the same rules. The calendar is in the engine. Test a blackout window around high-impact prints per currency.
8. **Short-period RSI extreme at the sweep** — This is the rare case of a *quantified*, author-published high win rate (Connors RSI(2) / RSI(25) on daily ETFs). It will not automatically work on M5 FX after spreads, and the equity versions often have losers larger than winners. As a *filter* (RSI(2) < 10 at a swept low, or the looser RSI(4) < 25) it is easy to code and walk-forward.
9. **Session VWAP or TWAP extension** — One of the few mechanical fade tests with a mid-60s win rate (VWAP 2-SD, 15-minute NQ/ES, gross, short sample). Use it as “only fade the sweep if price is stretched from the session mean,” and use TWAP or Dukascopy tick volume on FX, where M1 volume is currently zero. Higher interest on gold and cash-hours S&P.
10. **SMT divergence as a filter, not an entry** — Unique information that is not on a single chart. Standalone ES/NQ systems lost money after costs, so do not expect a system. Test: take the EURUSD sweep only if GBPUSD failed to confirm the new extreme (and the mirror). There is no Nasdaq series in the current store, so SPX SMT will have to wait or use a proxy.

**Honorable mentions (test in round 2–3):** 3-bar or pin-bar triggers when no FVG prints (this is the approved way to raise frequency toward 1–2 trades/day); ADR cap; round-number confluence; Bollinger/Keltner re-entry as a second confirmation of the reclaim; Unicorn (breaker ∩ FVG) as a stricter entry.

**What I would not bet on:** any combination delivering a *verified* 70% win rate at a 2R target after costs; fading every Asian-range or PDH/PDL break with no reclaim; volume climax on the current FX/gold/SPX files; and forcing 1–2 trades per day on BTC with London/NY boxes.

The exact, codeable versions of these ideas live in `confluences.yaml`.

---

## Per-strategy notes

Times below that are labeled NY are America/New_York. Convert to Africa/Lagos (currently UTC+1) or to the engine’s UTC session clock before coding. ICT has used slightly different killzone boundaries across mentorships; the windows below are the commonly taught public ones, not a single notarized spec.

### 1. ICT Silver Bullet

**Sources**

- Original teaching: Michael J. Huddleston (The Inner Circle Trader), *2023 ICT Mentorship – ICT Silver Bullet Time Based Trading Model*, YouTube, 14 May 2023: https://www.youtube.com/watch?v=tRq1hyGGtl4
- Related 2022 mentorship context: https://www.youtube.com/watch?v=kt6V4ai60fI
- Independent tests with costs or pre-registered rules:
  - EdgeLab, 16 years of NQ, published 23 Oct 2026: https://edgelabtrading.com/blog/ict-silver-bullet-backtest/
  - Trading Edge Journal, 16 years of ES and NQ, all three windows: https://tradingedgejournal.com/blog/ict-silver-bullet-backtest/
  - CE Market Solutions, NQ 2016–2026: https://cemarketsolutions.com/research/ict-silver-bullet-nq
  - SCUTA, QQQ, 23 years: https://scuta.io/en/research/ict-silver-bullet
  - Does It Repeat, on the non-mechanical “draw on liquidity” issue: https://doesitrepeat.com/blog/ict-silver-bullet-backtest

**Claimed win rate.** No official ICT percentage was found. Retail blogs often imply very high accuracy. Independent mechanical tests: EdgeLab 34.1% at 2R and 49.5% at 1R (3,483 NQ trades, 2010–2026; OOS 33.8% / 48.5%), which is almost exactly break-even before costs and **−0.096R per trade after 0.01% round-trip** on the first-gap variant. Trading Edge Journal: 50–63% at 1R across 12 ES/NQ window cells, and **every 2010–2024 cell lost after costs** (−0.08 to −0.28R). CE Markets “true to spec” (with a sweep): 35.2% WR, −0.010R *before* costs. SCUTA on QQQ: 30.3% WR, −0.124R after costs.

**Verified?** The tests are real and they **do not** support a mechanical edge after costs. Discretionary choice of which gap and which “draw” is not in those tests.

**Core rules (as commonly coded).** In a one-hour window (NY 03:00–04:00, 10:00–11:00, or 14:00–15:00), take a 1-minute (or 1–5 minute) FVG: bullish if candle 3 low > candle 1 high (optional minimum gap size), bearish the mirror. Enter on a retrace to the near edge of the gap before the window ends. Stop beyond the first candle of the gap (tight) or beyond a linked sweep extreme. Target a fixed R-multiple or the next opposing liquidity, with a time stop (often 12:00 NY for the AM window). One setup per window.

**Confluence.** Use the *windows* as a time filter on the existing sweep. Optionally require that the post-sweep FVG is the first one in the window.

**Data.** M1 OHLC plus a timezone-aware clock. No volume required.

**Codeability.** High for the first-FVG version; low for “draw on liquidity” (ICT lists several possible draws and no mechanical tie-breaker).

**Prior.** Medium as a time filter. Low as a stand-alone system.

### 2. ICT Judas Swing

**Sources**

- Public ICT teaching (London open raid / Judas Swing) is spread across mentorship videos rather than one dated paper. Careful recaps (not original, but consistent with each other): https://www.theinnercircletraders.com/ict-judas-swing/ , https://icttraders.net/the-ict-judas-swing/ , https://innercircletrader.net/tutorials/ict-judas-swing-complete-guide/

**Claimed win rate.** None found from Huddleston.

**Verified?** Unverified.

**Core rules (mechanical reading).** Mark the Asian high/low (engine default: 00:00–07:00 UTC; many ICT recaps use 19:00–00:00 NY or 00:00–05:00 NY for the hunt window — these must be fixed before a test). Mark the 00:00 NY open. During the London window, with a *bearish* higher-timeframe bias, wait for a trade above the Asian high (often also above the midnight open). A *close back below* the swept level confirms; a close that holds outside is a potential breakout, not a Judas. Then a lower-timeframe MSS / change of character, and entry in the FVG (or at the close through the level). Stop beyond the sweep wick. Target the opposite Asian extreme or the next sell-side pool. Mirror for a bullish bias (sweep of the Asian low). Common invalidation: a second close back outside the level.

**Confluence.** This is already the Session Sweep core. Steal two specifics: (1) the midnight-open reference, (2) “close back through the level, not just a wick.”

**Data.** M1 OHLC, session clock, a coded daily/H4 bias.

**Codeability.** Medium. Ambiguity sits in the Asian-box hours, what counts as MSS, and daily bias.

**Prior.** Medium — it is the core idea. Do not expect the London-vs-Asia fade alone to pay (see #14).

### 3. ICT Power of 3 / AMD (accumulation, manipulation, distribution)

**Sources**

- Taught by Huddleston as “Power of 3” / AMD, often on the daily candle (wick = manipulation, body = distribution). Recaps: https://www.ictkillzone.com/ict-amd , https://backtrex.com/en/blog/ict-power-of-three-amd-strategy , a codeable reading at https://proea.app/en/blog/amd-power-of-3

**Claimed win rate.** None found from the author.

**Verified?** Unverified.

**Core rules (mechanical reading).** After a reference open (often 00:00 NY), build an accumulation box (e.g. first 2 hours, or the Asian range). Optional tightness filter: box height < *k* × ATR(14). After the box is fixed, the first break that *closes back inside* within *N* bars is manipulation; a later close through the *other* side is distribution. Do not enter on the manipulation bar. Enter on the reclaim close, or on the first FVG/order block of the distribution leg. Stop beyond the manipulation extreme. Target 1.0–1.5× the accumulation height past the opposite edge, or the next liquidity. A second close beyond the swept side cancels the idea.

**Confluence.** Range-tightness filter + “first side out, then opposite expansion.” Useful on London after a quiet Asia; weaker on BTC.

**Data.** M1/M5/M15 OHLC, ATR, session clock.

**Codeability.** Medium–high once the box hours and cancel rule are frozen.

**Prior.** Medium.

### 4. ICT Optimal Trade Entry (OTE)

**Sources**

- Huddleston, public OTE lectures (Fibonacci retracement of a displacement leg; 62–79% zone, 70.5% “sweet spot”). Recaps: https://www.ictkillzone.com/ict-ote , https://therighttrader.com/learn/smart-money-concepts/optimal-trade-entry

**Claimed win rate.** No official figure. Does It Repeat noted a 15-minute OTE *proxy* with only 62 trades (13 held-out) and did not call it a winner.

**Verified?** Unverified.

**Core rules.** After a clear displacement (the sweep-reversal leg), draw a Fibonacci from the leg start to the leg end (for a long: 0% at the swing high / end of the up move, 100% at the swing low — conventions vary; the *zone* is a 62–79% retracement of that leg, with 70.5% the midpoint). Enter only if price pulls into that zone and a lower-timeframe MSS/FVG agrees. Stop beyond the 100% anchor (the swing extreme). A body close through the anchor invalidates. First target is often the start of the leg (0%), then the next liquidity.

**Confluence.** Location filter: ignore a post-sweep FVG that is not in discount (longs) or premium (shorts), or not in 62–79% of the impulse.

**Data.** OHLC plus a swing/leg definition (the engine already has fractal swings).

**Codeability.** High, once the leg is defined (e.g. from sweep extreme to MSS close).

**Prior.** Medium.

### 5. ICT Order Blocks

**Sources**

- ICT mentorship teaching; recaps such as https://www.thetradeskill.com/learn/library/fair-value-gaps-and-order-blocks and glossary pages. There is no single canonical paragraph with a WR.

**Claimed win rate.** Retail marketing often uses 70%+ language. No author test found.

**Verified?** Unverified.

**Core rules (common mechanical reading).** A bullish order block is the last down-close candle before a bullish displacement that breaks a swing high; a bearish order block is the last up-close candle before a bearish displacement that breaks a swing low. The zone is the candle’s body (sometimes the wick range). It is valid until price trades through it (body close, or wick — this must be frozen). Entry is a limit at the edge or midpoint on a later revisit, in the direction of the displacement, preferably after a sweep of liquidity.

**Confluence.** After the sweep and MSS, use the last opposite candle as an alternate or additional entry to the FVG.

**Data.** OHLC and a swing definition.

**Codeability.** Medium. “Last opposite candle” and “displacement” need strict rules (minimum body, ATR multiple, must break a swing).

**Prior.** Low to medium. Overlap with an FVG (#8) is a tighter, more testable variant.

### 6. ICT Breaker Blocks

**Sources.** Same ICT family as #5. Recaps in ICT glossaries and Unicorn write-ups (see #8).

**Claimed win rate.** None verified.

**Verified?** Unverified.

**Core rules.** A bullish order block is broken (price trades through it after a liquidity sweep of the low), then that same zone is later retested from the other side and acts as resistance — a bearish breaker (mirror for a bullish breaker). Enter on the retest of the broken block, stop beyond the new extreme, target opposing liquidity.

**Confluence.** After a sweep that *invalidates* a prior order block, use the flipped zone as the entry instead of (or with) the FVG.

**Data.** OHLC, stored order-block zones, swing extremes.

**Codeability.** Medium. Depends on a stable order-block definition.

**Prior.** Low to medium.

### 7. ICT Balanced Price Range (BPR)

**Sources.** ICT PD-array teaching; recaps e.g. https://www.thetradeskill.com/learn/library/fair-value-gaps-and-order-blocks

**Claimed win rate.** None found.

**Verified?** Unverified.

**Core rules.** A bullish FVG (candle 3 low > candle 1 high) and a later (or immediately opposing) bearish FVG overlap in price. The *overlap only* is the BPR. Trade a reaction at that overlap in the direction of the post-sweep bias. Invalidate if a body closes through the overlap.

**Confluence.** Prefer entries where the post-sweep FVG overlaps an opposing FVG (a tighter zone than a single FVG).

**Data.** OHLC, existing FVG detector.

**Codeability.** High.

**Prior.** Medium. May be too rare to hit 1–2 trades/day on its own; use as a quality upgrade, not a frequency tool.

### 8. ICT Unicorn Model (breaker ∩ FVG)

**Sources**

- Community / ICT-derived model: https://innercircletrader.net/tutorials/ict-unicorn-model/
- Independent test: VannaCharm VC-001, 991 trades, five markets, after costs: https://vannacharm.org/methodology (30.5% WR, profit factor 0.80, −0.17R average)

**Claimed win rate.** Vendor/script backtests sometimes show 49–57% (different rules). The only careful multi-market costed test found was negative.

**Verified?** The standalone system, as tested by VannaCharm, **failed after costs**.

**Core rules.** After a structural sweep, identify a breaker block and an FVG in the same direction whose price ranges *overlap*. Enter at the overlap edge or midpoint. Stop beyond the swept extreme. Target opposing liquidity. No overlap, no trade.

**Confluence.** A stricter entry than “any FVG.” Will lower frequency and should be judged on expectancy, not trade count.

**Data.** OHLC, FVG + breaker logic.

**Codeability.** Medium (composition of #6 and FVG).

**Prior.** Medium as a stricter trigger; low as a system.

### 9. ICT SMT Divergence

**Sources**

- ICT teaching on SMT (Smart Money Tool / divergence) between correlated markets (ES vs NQ, EUR vs GBP, etc.). Recaps: https://www.theinnercircletraders.com/ict-smt-divergence/ , https://ictflow.com/blog/ict-smt-divergence-complete-guide
- Independent standalone system test, ES and NQ, Jan 2020–Oct 2026, after costs: https://www.futuresinsider.co/strategies/ict-index-smt (ES: 1,007 trades, 35.2% WR, PF 0.91, −$27,370 per contract; NQ: 1,009 trades, 36.1% WR, PF 0.90, −$59,830)

**Claimed win rate.** No official ICT number found. The Futures Insider implementation lost money; it is one reading of the idea (pre-open divergence, then trade both indices in that direction until 11:30 NY), not a proof that *every* SMT filter fails.

**Verified?** Standalone ES/NQ systems tested with costs **did not hold up**. Not verified as a *filter* on a sweep.

**Core rules (filter form).** On a pair of correlated series, at a candidate swing: market A makes a new window high (or low) and market B does not, by at least 1 tick, on aligned timestamps. That is bearish (bullish) SMT. Only then allow a short (long) sweep trade on either market, in the direction implied by the divergence, after an MSS/FVG. For this project: EURUSD vs GBPUSD is available. There is no NQ/ES pair in the store; SPX SMT needs another index series.

**Confluence.** A yes/no filter on an already-armed sweep.

**Data.** Two synchronized M1 (or M5/M15) series.

**Codeability.** Medium (alignment, missing bars, “window low so far” definition).

**Prior.** Medium as a filter; low as an entry. Especially relevant to EURUSD/GBPUSD, which often travel together.

### 10. ICT Killzones / time-of-day

**Sources**

- ICT public killzone teaching, commonly: London 02:00–05:00 NY, New York AM 07:00–10:00 NY (sometimes 07:00–09:00), London close 10:00–12:00 NY, plus Silver Bullet hours 03:00–04:00, 10:00–11:00, 14:00–15:00 NY. Recap of times: https://www.ictkillzone.com/ict-kill-zones
- Engine session defaults (UTC): Asia 00:00–07:00, London 07:00–12:00, NY 12:00–21:00 (`fxbt/sessions.py`)

**Claimed win rate.** None.

**Verified?** The clock is specified; an edge from “only trade these hours” is unverified and must be measured per instrument.

**Core rules.** Permit new entries only if the signal bar’s start falls in a tested window. Use New York time with DST for ICT hours, or fixed UTC for reproducibility (state which). Special case: S&P cash open 14:30 UTC. Optional: flatten before a session close.

**Confluence.** Pure time filter.

**Data.** Timestamps only.

**Codeability.** High.

**Prior.** High as a first test.


### 11. VWAP 2-standard-deviation fade

**Sources**

- Session VWAP itself is a long-standing institutional benchmark, not a single author’s “system.” Day-trading “VWAP bands” are a later convention (price vs VWAP ± *k* standard deviations of the session’s typical distance).
- CE Market Solutions, NQ 2024-10-08 to 2026-10-07 and ES 2024-08-28 to 2026-08-27, *gross* (no commission or slippage), next-bar open, flat 15:59 ET: https://cemarketsolutions.com/research/strategies/vwap-2-standard-deviation-fade
  - Rule: long on a close below VWAP − 2 SD; short above VWAP + 2 SD; exit on a touch of VWAP.
  - NQ 15m: 358 trades, **65.1%** WR, PF 1.148, +2,325.50 points. ES 15m: 402 trades, **61.4%** WR, PF 1.103, +358.00 points. NQ/ES 5m were **unprofitable even before costs** despite ~63–64% WR. 1-hour was also gross-positive in that window.

**Claimed win rate.** 61–65% in that short, gross test — not 70%, and not a walk-forward with costs.

**Verified?** Partial evidence only. Do not treat the 15-minute NQ/ES figures as a transferable FX result.

**Core rules.** Reset VWAP at the session open (or 00:00 NY / 09:30 NY for the cash index). VWAP_t = Σ(P_i V_i) / Σ V_i with P_i usually typical price (H+L+C)/3. Bands = VWAP ± *k* × session standard deviation (definition of SD must be frozen: population SD of typical price, or of close-to-VWAP). Signal: close outside the band, enter next open or on the close, target VWAP, stop a fixed ATR or a further band, flatten at session end.

**Confluence.** Only take a sweep fade if price is already ≥ *k* SDs from session VWAP/TWAP. Optionally change the first target to the session VWAP instead of the opposite range extreme.

**Data.** OHLC. **Volume:** current FX/gold/SPX M1 `volume` is all zeros, so use **TWAP** (equal weight per minute) or re-ingest Dukascopy tick volume. BTC can use Bitstamp volume. Cash S&P should reset at 14:30 UTC.

**Codeability.** High (TWAP or VWAP).

**Prior.** Medium-high on gold and cash-hours S&P; medium on FX with TWAP.

### 12. Anchored VWAP (Brian Shannon)

**Sources**

- Brian Shannon, *Technical Analysis Using Multiple Timeframes* and *Maximum Trading Gains With Anchored VWAP*. He has said in interviews that his results come from live trading and that discretionary anchors make a clean backtest hard.
- A non-Shannon ES/NQ AVWAP system (Larry Kann / Hunt Gather Trade “Strategy 21”) reported a 57.29% WR — that is **not** Shannon’s playbook: https://newsletter.huntgathertrade.com/p/strategy-21_esnq-anchored-vwap

**Claimed win rate.** None from Shannon.

**Verified?** Unverified.

**Core rules (mechanical subset).** Anchor a VWAP at a known timestamp: session open, weekly open, the bar that made the PDH/PDL, or the sweep extreme itself. A bullish reclaim: price was below the AVWAP, a sweep of a low occurs, then a close back above the AVWAP. Bearish is the mirror. Stop beyond the sweep; target a higher AVWAP or a range extreme.

**Confluence.** Session-open or sweep-extreme AVWAP as a reclaim/reject line, stacked on the level sweep.

**Data.** Same volume caveat as #11. Session-open *TWAP* is the FX fallback.

**Codeability.** High for fixed anchors (session/week/sweep). Low for discretionary event anchors.

**Prior.** Medium.

### 13. Opening-range fade / failed opening-range breakout

**Sources**

- Toby Crabel, *Day Trading with Short Term Price Patterns and Opening Range Breakout*, and Stocks & Commodities articles on ORB. Crabel’s classic is a **breakout**: after the opening range, place stops a “stretch” beyond the range and hold. It is not a fade textbook. Later note: https://tobycrabel.substack.com/p/opening-range-breakout-a-century
- Independent ORB *breakout* studies with costs are generally weak (e.g. pre-registered futures work such as https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7428398 and https://thinridge.io/orb). Fading every opening range is also not supported in the NQ tests reviewed (e.g. tick-stream’s fade-to-midpoint versions).

**Claimed win rate.** No reliable 70% fade claim from Crabel.

**Verified?** Raw ORB fade / raw ORB breakout: available costed tests are mostly negative. The *failed-break reclaim* (price leaves the range then closes back in) is the sweep-compatible version and needs its own test.

**Core rules (failed-break version).** Define the opening range as the first *N* minutes after a reference open (05, 15, 30, 60). A break is the first trade beyond the range ± a tick buffer. A *failure* is a subsequent close back inside the range within *M* minutes, without a second close outside. Enter on that close, against the break. Stop beyond the failed-break extreme. Target the opposite side of the range or 1R. Skip if the range is wider than *k* × ATR (trend-day filter), or if the day is already a news day. For S&P, the open is 14:30 UTC. For FX, use London 07:00 UTC or 00:00 NY as the “open” — state it in advance.

**Confluence.** Failed opening-range break = a session-level sweep. Use it as an extra level or as the NY/London trigger.

**Data.** M1 OHLC and a defined open.

**Codeability.** High.

**Prior.** Medium for the failed-break only; low for fading every ORB.

### 14. Asian range fade

**Sources**

- The idea is standard in ICT/SMC (Judas at the Asian high/low). The cleanest independent measurement found: Vasil K., FxBacktest, “Does the Asian Range Break Fade or Follow?”, published Sep 2026, Dukascopy M15, 22 instruments: https://fxbacktest.app/research/asian-range-break/
  - Asia box 00:00–06:59 UTC; first break 07:00–20:45 UTC; symmetric race of one box-height continuation vs reversal (designed to resolve at 50% if there is no pattern).
  - **9,598 resolved FX breaks: 49.4% reversed** (z = −1.25, p = 0.213). BTC continued 55.0%; ETH 58.2% (ETH survived Bonferroni). Equity indices whipsawed both sides on ~63–68% of days.
- Related: CRTLAB London-sweep-of-Asia study, 32.3% WR at a 2R target, about −0.01R before costs: https://crtlab.pro/answers/does-london-sweep-the-asian-range-and-reverse

**Claimed win rate.** Popular commentary implies a high-probability London reversal. The measured FX fade rate is a **coin flip**.

**Verified?** Yes, as a standalone first-break fade: **no FX edge** in that large test. Crypto leaned toward *continuation*.

**Core rules (as tested / as used).** Box = high/low of the Asian window. First trade through a side in London (or later) is the break. A fade enters against that break, with a target at the other side of the box (or 1R/2R). The *sweep* version requires a close back inside before entry (not in the FxBacktest race, which used a symmetric distance from the break).

**Confluence.** Keep the Asian box as a level source. Do not take the first break automatically. On BTC, consider skipping the fade or testing continuation. Indices will print “Asia was swept” on most days — so the event is not rare or special there.

**Data.** M1/M15 OHLC, UTC clock.

**Codeability.** High.

**Prior.** Low as a standalone fade; medium as the existing setup box.

### 15. Turtle Soup (Connors and Raschke)

**Sources**

- Laurence A. Connors and Linda Bradford Raschke, *Street Smarts: High Probability Short-Term Trading Strategies* (M. Gordon Publishing, 1995), Chapter 4, “Turtle Soup.” The book gives rules and examples, **not a win-rate table**. (Do not paste the book. The rules below are a paraphrase sufficient to code.)
- The name is a fade of the Turtle/Donchian 20-day breakout.
- Independent test: EdgeLab, NQ and gold futures, 2010–2026, costs 0.01% round trip, rules fixed on 2026-10-15: https://edgelabtrading.com/blog/turtle-soup-strategy/
  - Book version (buy stop 0.25% back through the old 20-day low, stop under the day’s low, +1R to break-even, exit at the close of the second session): NQ OOS WR **14.1%**, average trade **−0.8 bp**; gold OOS WR **20.0%**, **−1.9 bp**. In-sample gold looked good (Sharpe 0.55) and died out of sample.
  - ICT-style same-day PDH/PDL sweep, 5-minute close back inside, 2R, flat 15:55 NY: also negative OOS after costs; traded very often on NQ and bled.

**Claimed win rate.** None in the book. The low OOS win rate on the book version is expected: many trades are scratched at break-even after costs.

**Verified?** Independent futures tests **failed after costs** out of sample.

**Core rules (book paraphrase, longs; shorts reversed).** (1) Today makes a new 20-day low. (2) The previous 20-day low is at least four sessions old. (3) After price trades below that prior low, place a buy stop a small buffer above the *prior* low, good for today only. (4) If filled, a sell stop one tick under today’s low. (5) Trail winners; some trades last hours, some days. (6) Optional re-entry at the original price if stopped on day one or two.

**Confluence.** Require the swept level to be an *N*-bar extreme whose prior print is at least *G* bars old (defaults: N=20 days or 20 H1 bars, G=4). That is a quality filter on “which liquidity.”

**Data.** Daily or H1 OHLC (intraday fills on M1/M5).

**Codeability.** High.

**Prior.** Medium as a level-quality filter; low as the 1995 system copied onto FX M1.

### 16. Connors RSI(2)

**Sources**

- Larry Connors (with Cesar Alvarez and others), especially *Short Term Trading Strategies That Work* (TradingMarkets, 2008). StockCharts ChartSchool summary of the rules Connors tested: https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/rsi-2
- Secondary report of a close-below-10 / exit-above-5-SMA variant on SPY with a **76%** WR: https://www.quantifiedstrategies.com/rsi-2-strategy/ (this is a third-party backtest, not the book PDF).
- TradingTips, citing Connors-style RSI(2) tests at **about 65%** WR: https://www.tradingtips.com/blog/some-short-term-trading-strategies-that-really-work
- Cost-aware later tests: Quant for Free, S&P 1500, 2015–2026, 10 bps/side, **63.1% WR, PF 0.99, CAGR −0.7%**, 8,261 trades: https://quant4free.com/analysis/rsi2-mean-reversion/ ; Tickfloor, 2016–2025, underperformed its benchmark after costs: https://tickfloor.com/research/claims/rsi2-mean-reversion

**Claimed win rate.** Author and early equity tests are commonly cited in the 65–80% band. That win rate, when it appears, is usually paired with small wins and occasional large losers, and it is on *daily stocks/ETFs*, often without a tight stop.

**Verified?** The high win rate on daily equity pullbacks is repeatedly reproduced. **Profitability after realistic costs is not robust**, and **nothing found verifies the same edge on FX/intraday M5**.

**Core rules (Connors, daily).** Trade long only if close > SMA(200). Buy when RSI(2) closes below 5 (he also tested below 10; lower thresholds had higher subsequent returns in his tests). Exit when close > SMA(5). Shorts: close < SMA(200), RSI(2) > 95, exit when close < SMA(5). Connors argued that stops *hurt* his equity tests — that is not a rule to copy blindly into leveraged FX.

**Confluence (intraday port).** On M5 or M15, at a swept low, require RSI(2) (or RSI(4)) below a threshold; at a swept high, above the mirror threshold. Optionally require price above/below a higher-timeframe SMA as the bias filter. Use the strategy’s stop (beyond the wick + ATR), not Connors’ “no stop.”

**Data.** OHLC only (Wilder RSI).

**Codeability.** High.

**Prior.** Medium as a sweep filter; low as a copied daily ETF system.

### 17. Connors RSI(25) and related High-Probability ETF methods

**Sources**

- Larry Connors and Cesar Alvarez, *High Probability ETF Trading: 7 Professional Strategies to Improve Your ETF Trading* (TradingMarkets, 2009).
- Secondary citation of the book’s RSI(25) table: 20 liquid ETFs, up to ~15 years at publication, **77%** win rate, **+1.06%** average trade, holding a little more than six days; entry = RSI(4) < 25 and close > SMA(200); exit = RSI(4) > 55: https://www.tradingtips.com/blog/some-short-term-trading-strategies-that-really-work
- I did not re-open the book PDF here; treat 77% as a **secondary citation of the author’s backtest**, not a number I recomputed, and not a test with FX spreads.

**Claimed win rate.** 77% for RSI(25) longs in the book, as reported. Other strategies in the same book (R3, 3-day high/low, RSI 75 shorts) are also commonly cited in the 70%+ band in secondary write-ups; I only treat RSI(25) as sourced above.

**Verified?** Author-backtested on a small ETF basket, historical, not independently confirmed here on a hold-out FX sample.

**Core rules (RSI(25) long).** Close > SMA(200) and RSI(4) < 25; exit when RSI(4) > 55. Shorts: close < SMA(200), RSI(4) > 75, exit when RSI(4) < 45 (the exact short exit should be taken from the book if used as a system; as a *filter* we only need the entry extreme).

**Confluence.** A looser RSI gate than RSI(2)<5, to be walked-forward against #16. Likely produces more trades.

**Data.** OHLC.

**Codeability.** High.

**Prior.** Medium as an alternate RSI threshold.

### 18. RSI or MACD divergence at highs/lows

**Sources**

- The pattern is textbook (Wilder RSI, Appel MACD): regular bullish divergence = price lower low, oscillator higher low; regular bearish = price higher high, oscillator lower high.
- A blog “75% WR, 12 trades in three years” example (too small to use): https://stratbase.ai/en/blog/rsi-macd-combo-strategy
- Broader claim test: https://tickfloor.com/research/claims/rsi-divergence — RSI divergence on 40 US stocks and crypto, 2016–2025, **underperformed the benchmark after costs**.

**Claimed win rate.** Occasional 70%+ blog figures sit on tiny samples. No serious official 70% study was found.

**Verified?** Not at 70%. Broad tests are not supportive as a stand-alone system.

**Core rules (filter).** On M15 or H1, define swings with *L* bars left/right (e.g. L=3). At the moment of a price sweep (new session or PDH/PDL extreme), compare the oscillator at this swing vs the prior swing in the same direction. RSI(14) or MACD histogram/line may be used; freeze one. Divergence is true if price made a new extreme and the oscillator did not (strict: oscillator extreme is lower in magnitude by at least *d*). Hidden divergence is a trend-continuation idea and should be a separate test, not mixed in.

**Confluence.** Allow the sweep trade only when regular divergence is present at the swept extreme.

**Data.** OHLC. No volume.

**Codeability.** Medium (swing pairing is the usual source of bugs and lookahead).

**Prior.** Low to medium. Prefer M15/H1 so M1 noise does not invent divergences.

### 19. Bollinger / Keltner band re-entry

**Sources**

- John Bollinger, *Bollinger on Bollinger Bands* (McGraw-Hill, 2001). Classic bands: SMA(20) ± 2 standard deviations. “W” bottoms / “M” tops include a close outside the band and a close back inside.
- Keltner Channels: originally Chester Keltner; the common modern form (Linda Raschke and others) is EMA(20) ± *k* × ATR.
- The TTM Squeeze (John Carter) — Bollinger inside Keltner, then a *breakout* — is a different, trend-style idea and is **not** the first confluence to add to a fade. A 10-year MNQ squeeze test reported about a 44% WR (QuantReplay page exists; not relied on here as a fade result).
- Re-entry test (the actual close-back-inside rule), CE Market Solutions, gross, last ~2 years, exit at the middle band: https://cemarketsolutions.com/research/strategies/bollinger-re-entry-20-2
  - NQ 15m: 701 trades, **58.4%** WR, **−246.75 points**. ES 15m: 721 trades, **57.8%** WR, **−607.50 points**. So a mid-50s win rate and a **loss even before costs** on that 15-minute specification.

**Claimed win rate.** No classic 70% claim. Recent gross tests sit in the high 50s to mid 60s depending on timeframe, often with negative expectancy.

**Verified?** Short-sample independent tests exist and **do not** show a 15-minute NQ/ES edge after (or even before) costs.

**Core rules (re-entry).** Compute BB(20,2) or Keltner(EMA20, 2×ATR(10) or 1.5×ATR(14)) on M5/M15. A long setup: a bar closes below the lower band (or its low pierces it), then a later bar *closes back above* the lower band. Short is the mirror. Enter on that reclaim close or the next open. Stop beyond the outside extreme. Target the middle band (mean reversion) or a fixed R.

**Confluence.** Use the reclaim close as a confirmation that the sweep “came back inside” a volatility envelope, not just inside yesterday’s high/low.

**Data.** OHLC, ATR.

**Codeability.** High.

**Prior.** Medium as confirmation; low as a standalone 15-minute system.

### 20. Volume climax / selling climax (Wyckoff / VSA)

**Sources**

- Richard D. Wyckoff (early 20th century) selling climax / buying climax; later Volume Spread Analysis (Tom Williams). These are qualitative. Example modern rule write-ups: https://therighttrader.com/learn/volume-and-order-flow/climax-volume
- No independent, costed, 70% WR study was found that I would trust.

**Claimed win rate.** None reliable.

**Verified?** Unverified. **Not testable on the current FX, gold, or S&P M1 files** (`volume` is identically 0). BTCUSD has Bitstamp volume and can be tested. Dukascopy raw `.bi5` includes tick volume if re-ingested.

**Core rules (if volume exists).** After an extended move into a sweep level, a climax bar has: (1) volume ≥ *q* times the median volume of the last *N* bars (e.g. q=2, N=50), (2) range ≥ *k* × ATR, (3) close in the *opposite* half of the bar from the sweep (for a sell climax at a new low: close in the top 40–50% of the bar). Optional: a later low-volume “test” that does not break the climax extreme. Enter after the test or on the close of the climax bar; stop beyond that extreme.

**Confluence.** BTC-only filter at first: only take the sweep if the sweep bar (or the 5-minute bar that contains it) is a volume climax.

**Data.** True or tick volume. Not available today for FX/gold/SPX in `data/m1/`.

**Codeability.** High on BTC; blocked elsewhere until volume is ingested.

**Prior.** Low now; medium on BTC if coded carefully (climax vs continuation volume must be distinguished).


### 21. Candle Range Theory (CRT)

**Sources**

- Community teaching of CRT (a three-candle sweep-and-reclaim on 15m/30m/1h). A typical explainer: https://www.crttrading.com/
- Independent, pre-registered tests on 16 years of ES/NQ plus a tick-print check: Hank Fortuna, Trading Edge Journal, 8 Nov 2026: https://tradingedgejournal.com/blog/does-candle-range-theory-work/
  - Claims the author worked from: **60–65%** taking the first setup of the day, **70–80%** at 1.5R with a re-break entry and higher-timeframe bias.
  - As registered (direct entry, 1.5R stop): NQ first setup **24.2%** WR, **−0.633R**; ES **−0.639R**. Much of that was a 1-minute same-bar artifact.
  - On real NQ tick prints (Mar–Aug 2026): direct 1.5R **45%** WR, **+0.025R**; stop-beyond-C2 **63%** WR, **−0.077R**; re-break / stop-beyond-C2 **66%** WR, **+0.023R**. About **breakeven after costs** on NQ; ES lost, partly because typical stops were small relative to costs.
  - Requiring C2 to also sweep PDH/PDL or a session level, plus a minimum stop vs costs, helped about 0.1–0.25R and still did not produce a robust profit.
  - A large-sample CRT statistics site (CRTLAB) has also reported ~42–43% WR at about 1.4:1 R:R, near zero expectancy: https://crtlab.pro/tools/crt-statistics

**Claimed win rate.** 60–80% in the teaching/interview TEJ worked from. **Not confirmed** by the independent futures work.

**Verified?** Careful tests exist. Mechanical CRT was **not a reliable edge after costs**. The tick check is a warning for any tight-stop M1 strategy on this project, including the Session Sweep FVG entry.

**Core rules.** On a chosen HTF (15m, 30m, or 1h): Candle 1 sets a range (its high and low). Candle 2 trades beyond one end of that range and **closes back inside**. Candle 3 breaks Candle 2’s opposite extreme — that is the entry (buy/sell stop one tick beyond). Stop beyond Candle 2’s sweep wick, or a 1.5R stop as taught (test both). Target the other end of Candle 1. Optional: Candle 2 must also have swept PDH/PDL or a session level; skip if the recent tape is two-sided-wick chop.

**Confluence.** CRT is almost a higher-timeframe expression of the existing core, with a *measured* first target (other end of C1) that is closer than “the opposite session extreme.”

**Data.** M1 built into 15m/30m/1h. Tick path is preferred for stop-entry fills.

**Codeability.** High, if same-bar fills are handled pessimistically.

**Prior.** Medium.

### 22. 3-bar reversal

**Sources**

- A widely restated bar pattern (not a single modern author). A typical definition and a ~42–44% WR with a 2×-height target appear in Thomas Bulkowski’s pattern work / The Pattern Site: https://www.thepatternsite.com/3Bar.html
- Independent-style tests (FX and crypto) reviewed in search did not show a durable after-cost edge (e.g. Hedonist’s 15-minute crypto test lost after costs). I did not find a credible 70% claim.

**Claimed win rate.** Textbook figures around the low-to-mid 40s with a 2× target — which is roughly what a 2R payoff needs, before costs. Not 70%.

**Verified?** No 70% claim to verify. Available tests are not supportive as a system.

**Core rules (bullish; bearish reversed).** Bar 1 closes down (or is simply the first bar). Bar 2 makes a lower low (this is the sweep bar). Bar 3 closes above Bar 2’s high. Enter at Bar 3’s close or the next open. Stop one tick below Bar 2’s low. Target 1R or the pattern height. Optional: Bar 2’s low must also break a marked level; Bar 3’s close must be in the top third of its range.

**Confluence.** Alternate *trigger* when the MSS leaves no FVG (a known Round 1 bottleneck). This is the approved path to raise frequency, if it holds out of sample.

**Data.** OHLC on M5 (or M1/M15 — walk-forward the timeframe).

**Codeability.** High.

**Prior.** Medium as a trigger; low as a standalone pattern.

### 23. Wyckoff spring / upthrust

**Sources**

- Richard D. Wyckoff’s method (1910s–1930s) and later Stock Market Institute schematics: a spring is a brief break of a trading-range low that fails (often on a “test”); an upthrust is the mirror at a range high.
- Real-market tests found in search were weak (one large 2019–2025 report of 19.8% WR on 15m/1h/4h and losses after costs). A 71.4% figure associated with a TaCuda experiment was on **synthetic** data and is not evidence.

**Claimed win rate.** No original number. The 71.4% synthetic result should be ignored.

**Verified?** Not at 70% in real markets. Available real tests are weak.

**Core rules (mechanical range-box reading).** Build a range from a session box or from the last *N* bars whose height is < *k* × ATR (same as AMD). A spring: price trades below the range low and closes back inside within *M* bars. Optional second test: a later low that does not exceed the spring low, preferably on weaker range/volume. Enter on the reclaim close or the test. Stop beyond the spring extreme. Target the range high (or mid first). Upthrust is the mirror. A close that holds outside the range is not a spring; it is a breakout.

**Confluence.** Same reclaim logic as Judas/AMD, with an optional *second test* filter (may reduce frequency).

**Data.** OHLC; volume only if available (not on current FX M1).

**Codeability.** Medium (range identification). High if the range is a pre-fixed session box.

**Prior.** Medium.

### 24. Pinocchio / pin bars at levels (Martin Pring)

**Sources**

- Martin J. Pring, “Pinocchio bars,” *Active Trader*, March 2010 (Fidelity reprint): https://www.fidelity.com/bin-public/060_www_fidelity_com/documents/PinocchioBars_03_2010_V2.pdf
  - A bearish Pinocchio: price trades *decisively above a resistance zone* during the bar, but the open and close are *not* above it. The “nose” (wick beyond the level) is the lie. Stops go just beyond the extreme. Influence is typically described as the next 5–10 bars, not a measured 2R system. Volume, when present, adds significance. Counter-trend Pinocchios fail more often.
- Modern “any long-wicked candle” pin-bar tests (not Pring’s level-based definition) often sit near 50%. One 15,978 new-extreme candle study found pin bars at **51.5%**, no better than all new extremes (https://forexiapro.com/price-action/pin-bar-vs-engulfing/).

**Claimed win rate.** None from Pring.

**Verified?** Pattern-alone tests look like a coin flip. Pring’s *level-specific failed break* has not been cleanly isolated in a costed, modern FX study I could find.

**Core rules.** A candidate level is PDH/PDL, a session high/low, or a round number. A bullish Pinocchio: the bar’s low is beyond the support level, and both open and close are back above the level. Optional: the wick beyond the level is at least *w* × the body, and the close is in the top third of the bar. Enter at the close or a break of the bar’s high. Stop beyond the wick. Target 1R or the next level. Do not treat a long-wicked bar in the middle of a range as a Pinocchio.

**Confluence.** Trigger at the sweep level, in place of or alongside an FVG.

**Data.** OHLC plus the level.

**Codeability.** High.

**Prior.** Medium, but only in Pring’s failed-break form.

### 25. Round-number / psychological levels

**Sources**

- Carol Osler, “Support for Resistance: Technical Analysis and Intraday Exchange Rates,” *FRBNY Economic Policy Review*, July 2000: https://www.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.pdf
  - Support/resistance published daily by six firms, Jan 1996–Mar 1998, USD vs DEM, JPY, GBP, 1-minute quotes, 9 a.m.–4 p.m. New York. A “bounce” is the rate remaining on the supporting side 15 minutes after a hit.
  - Arbitrary levels bounced **56.2%** of the time; published levels bounced **60.8%**. The gap was **+4.2 pp** (mark), **+5.6 pp** (yen), **+4.0 pp** (pound). Predictive power was still visible five business days after publication. Osler explicitly leaves *trading profitability* to future work.
- Carol Osler, “Currency Orders and Exchange-Rate Dynamics,” FRBNY Staff Report 125, March 2001 (later journal versions exist): https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr125.pdf — stop-loss and take-profit orders at a large FX bank cluster at round numbers, which helps explain why published S/R can predict short-run pauses.
- Modern systematic fades of 00/50 levels are often unprofitable (e.g. a 2026 USDJPY test reported losses across holding periods, and a multi-rule study found round numbers broke *more* often than placebo levels). Those later results do not erase Osler’s 15-minute bounce finding; they do warn against treating “fade every 00” as a system.

**Claimed win rate.** 60.8% is a **15-minute bounce frequency**, not a win rate after spreads and stops.

**Verified?** The academic bounce effect is real in that 1996–98 sample. A tradable after-cost edge from *round numbers alone* is **not verified**, and some modern tests are negative.

**Core rules (confluence).** Mark instrument-specific big figures: EURUSD/GBPUSD at x.xx00 and x.xx50; USDJPY at xxx.00 and xxx.50 (and maybe xxx.00 only); gold at $10 or $25 increments; SPX at 50- and 100-point figures; BTC at $500/$1,000 depending on the era. A sweep that *also* takes a round number is flagged. Do not enter on a touch of a round number with no sweep, no reclaim, and no other setup.

**Data.** OHLC and a rounding grid per instrument.

**Codeability.** High.

**Prior.** Medium as a level tag; low as a standalone fade.

### 26. ADR exhaustion

**Sources**

- There is no single canonical author. Average daily range is a common volatility measure (related to Wilder’s ATR). Retail FX practice is to treat 80–100%+ of ADR(10) or ADR(14) as “the day’s move is late.” Vendor EA tests found in search were mixed (one conservative test advertised ~56% WR; an aggressive one lost money). I could not find a serious, independent, costed 70% study.

**Claimed win rate.** Vendor figures only; unverified.

**Verified?** No.

**Core rules.** ADR(*N*) = average of (high−low) over the last *N* completed daily sessions (do not include the current day). From the current day’s 00:00 NY (or 22:00 UTC daily roll already used in the engine), measure the session’s travelled range, or the distance from the day’s open. If travelled range ≥ *p*% of ADR (e.g. 80, 100, 120), either (a) *skip* new continuation trades, or (b) *allow* fade setups only when this threshold is met. Skip high-impact news days, where ranges routinely exceed ADR.

**Confluence.** A late-day filter: do not chase a third trade after the pair has already printed a full ADR; optionally require ADR expansion before fading a sweep (exhaustion).

**Data.** Daily high/low plus today’s M1.

**Codeability.** High.

**Prior.** Medium. It will cut some trend-day winners; walk-forward *p* and whether it is a skip or a require.

### 27. 2B pattern (Victor Sperandeo)

**Sources**

- Victor Sperandeo, *Trader Vic — Methods of a Wall Street Master* (Wiley, 1991), the “2B rule.” Recaps (not a substitute for the book): https://www.thepatternsite.com/2B.html , https://www.mastertradertrading.com/tradebook-notes/trader-vic-methods-of-a-wall-street-master/03-2b-rule
- Sperandeo did not publish a win rate. A later stock study of many “2B-like” peaks (The Pattern Site) found they beat each stock’s normal-decline benchmark only about 34% of the time — not a 70% claim, and not FX.

**Claimed win rate.** None from the author.

**Verified?** Unverified at 70%.

**Core rules (uptrend / short; longs reversed).** Price is making higher highs. It then makes a new high that fails to follow through, and subsequently *breaks back below the prior high*. That break is the 2B short trigger. Stop above the failed new high. If price reclaims that extreme, the pattern is wrong and the trade is out. Intraday, replace “prior day / prior swing high” with the prior session high or the prior swing on M5/M15.

**Confluence.** A precise failed-breakout trigger, very close to Turtle Soup and Judas, with a clear invalidation (reclaim of the failed extreme).

**Data.** OHLC and a swing or “prior high” definition.

**Codeability.** High.

**Prior.** Medium.

### 28. Street Smarts 80-20s

**Sources**

- Connors and Raschke, *Street Smarts* (1995), the “80-20s” pattern. This is **not** the Market Profile “80% rule,” and it is **not** a Williams %R hook (a different *Street Smarts* idea). Secondary paraphrases of the rules are widely circulated; I am paraphrasing, not quoting the book.
- No win-rate table was found in the sources reviewed.

**Claimed win rate.** None found.

**Verified?** Unverified.

**Core rules (long paraphrase; shorts reversed).** Use the *day session* range if one exists (for S&P, 14:30–21:00 UTC); for 24h FX, use the prior complete daily bar as the engine already rolls it. Yesterday opened in the top 20% of its range and closed in the bottom 20%. Today, wait until price trades a small buffer *below* yesterday’s low, then enter with a buy stop *at* yesterday’s low (the failed breakdown is bought). Stop under today’s low. Manage as a day trade; the original is not an overnight hold. Shorts: yesterday opened in the bottom 20% and closed in the top 20%; fade a run of yesterday’s high.

**Confluence.** A *prior-day shape* filter on a PDH/PDL sweep: only fade the breakdown when yesterday was an 80-20 reversal day. This will be rare (good for quality, bad for a 1–2 trades/day target unless combined with other setups).

**Data.** Daily OHLC plus today’s M1.

**Codeability.** High.

**Prior.** Medium.

### 29. Larry Williams “Oops”

**Sources**

- Larry Williams, *How I Made One Million Dollars Last Year Trading Commodities* (1979) and later day-trading discussions of the “Oops” pattern: a gap beyond the prior day’s extreme that is then reclaimed. Connors and Raschke also discuss related gap-reversal ideas. Recap: http://street-smarts-tradestation.blogspot.com/2008/03/what-is-oops-trade.html
- Later tests (e.g. Unger Academy’s write-up of a Williams Oops test) are mixed; I did not rely on a single vendor WR.

**Claimed win rate.** No reliable official figure found.

**Verified?** Unverified.

**Core rules.** If the market *gaps down* (opens below the prior session’s low), buy when price trades back up through that prior low. If it *gaps up* above the prior high, sell when price comes back through that prior high. Stop beyond the session extreme (or a dollar/ATR stop). Typically a same-day scalp; flatten into the close.

**Confluence.** On S&P 500 (and gold around weekends), a gap through PDH/PDL plus a reclaim is a special-case sweep. In weekday 24h FX the true gap is rare (Sunday open is the main case). Test as an SPX (and weekend-gold) cell, not as a EURUSD daily engine.

**Data.** Session opens and prior session high/low.

**Codeability.** High, but signals will be sparse on FX.

**Prior.** Low to medium, SPX-first.

### 30. Previous-day high/low sweep fade

**Sources**

- ICT/SMC and many discretionary playbooks treat PDH/PDL as primary liquidity. This is already the Session Sweep’s main extra level (alongside the prior session).
- Independent measurements are not kind to the *standalone* fade:
  - CRTLAB PDH/PDL statistics: https://crtlab.pro/tools/previous-day-high-low-statistics (reported reclaim results near break-even before costs in the summaries reviewed).
  - “Daily range regime (PDH/PDL),” The Edge That Wasn’t, experiment 43: an M5 forex walk-forward of 128 fade/breakout configurations across four pairs **failed**: https://theedgethatwasnt.com/experiments/43-daily-range-regime-pdh-pdl.html
  - EdgeLab’s ICT-style Turtle Soup reading (#15) is essentially a PDH/PDL close-back-inside fade and was negative after costs on NQ/gold out of sample.

**Claimed win rate.** No serious 70% claim found.

**Verified?** As a lone rule, **no reliable after-cost edge** in the tests above. That does not mean PDH/PDL should be dropped as *levels*.

**Core rules.** Mark the prior completed day high and low (use the engine’s 22:00 UTC daily roll, or 00:00 NY — freeze one). A long: price trades below PDL, then a bar closes back above PDL within *T* minutes, with at most *K* closes still below. Enter on that close or on the subsequent FVG/MSS. Stop beyond the wick. Target PDH, 1R, or VWAP. Shorts mirror at PDH. One attempt per level per day.

**Confluence.** Keep PDH/PDL in the level set. Add quality filters from #2–#10 rather than trading every touch.

**Data.** M1 OHLC and a daily roll.

**Codeability.** High.

**Prior.** Medium as a core level; low as a lone system.

---

## Practical notes for the improvement rounds

- **Frequency vs quality.** The written Session Sweep already struggled to print trades. Filters 2, 5, 8, 9 and 10 will cut frequency further. To move toward 1–2 trades per pair per day *without* forcing losers, add *triggers* (3-bar, pin/Pinocchio, failed-ORB reclaim) in parallel with the FVG, and add *levels* (PDH/PDL, session, 20-bar, round number), not more stacked must-pass filters.
- **Win rate is not the objective.** If a confluence lifts win rate to 70% by taking profit at 0.4R and leaving a 1R stop, it can still have negative expectancy. Every cell should print WR, average R, profit factor, max drawdown, trades/day, and a walk-forward / hold-out split.
- **Instrument differences already visible in public tests.** Asian-range fades were a coin flip in FX and a *continuation* lean in crypto. S&P will print session-sweep looking bars on most days. Gold and cash-hours index VWAP are more natural than FX VWAP without tick volume. Do not require one parameter set to win on all six markets.
- **Same-bar risk.** CRT’s tick check showed a 1-minute backtest can invent ~0.17R of edge when the stop is about the size of the bar. Use pessimistic same-bar rules, or tick paths, especially on FVG limit fills with tight wick stops.

## File paths

- This shortlist: `/workspace/fx-backtester/research/strategies_30.md`
- Codeable confluence list: `/workspace/fx-backtester/research/confluences.yaml`
