# Ignition pre-registered tests H1–H5 — specification and pass criteria

Written and committed **before any of these tests was run** (19 Nov 2026, boss's plan relayed by Mino).
Each hypothesis is run **once**. Each verdict is mechanical, using the criteria below. Nothing in this file changes after the commit.
Any later deviation is reported as a deviation, not silently applied.

## 0. Guards (unchanged)
- Discovery data only: bars clipped to [2012-01-01, 2022-01-01). The hold-out guard stays locked and no 2022+ data is used. No price data goes in the repo.
- Data is free only: HistData M1 bid bars, Dukascopy hourly spread models already pinned in `data/spread_pinned_entry`, the ForexFactory-derived calendar cached in `data/calendar/economic_calendar.csv`, and Dukascopy tick files (cached outside the repo under `data/raw/dukascopy_ticks`).
- Walk-forward: 4-year train / 1-year test, with OOS test years 2016–2021 (6 years).
- No BTC. No paper test without boss's approval.
- The Confluence loop (discarded on boss's instruction, it0 only, never pushed) is counted in the multiple-testing total anyway, to be conservative.

## 1. Common rule set ("the fix")
| item | rule |
|---|---|
| timeframe | Signals on M15 bars (built from M5 by NY trading-day buckets, full bars only). Fills and management are simulated on M5. |
| trigger (momentum ignition) | M15 bar range ≥ **2.0 × M15 ATR14** (ATR of prior bars) and close in the outer 25% of the bar, in the bar's direction (close > open for a long). No sweep, MSS or killzone conditions. |
| signal hours | FX, gold and GER40: ignition bar closes 02:00–14:00 New York. SPX500 and NAS100: 09:45–15:00 New York. These are wide liquid hours, not killzones. The Asian session is excluded because its spreads are wide and the 16:00 NY flat rule leaves too little time. |
| entry | Limit at a **38.2% retrace** of the ignition bar, measured from its close-side extreme. Valid for 6 M15 bars (90 min), then cancelled. |
| stop | Beyond the ignition bar's far extreme ± 0.1 × M15 ATR, **but at least 0.8 × H1 ATR14** from the entry (pushed out if closer). H1 ATR14 is from completed H1 bars only. |
| cost filter | Trade only if (spread + 2 × slippage + 2 × commission) ÷ risk ≤ **5%** at 1x costs. News trades are checked with their re-costed spread (see news). |
| management | **50% off at 1R**, **stop to break-even at 1.5R**, remainder to the target. Flat at 16:00 NY (15:55 for US indices). One position at a time per market. |
| target (only free parameter) | Walk-forward choice between **2R and 3R** per market per test year: the best train mean R − 1 SE among configs with ≥30 train trades. This is the same grid as all earlier momentum work. Nothing else is fitted. |
| same-bar rule (primary run) | **Stop first** when the stop and a favourable level fall in the same M5 bar (the old pessimistic rule). See section 4 for the tick/M1 re-run. |
| costs | `config/costs.yaml`, profile `dukascopy_pinned`: pinned Dukascopy hourly spreads for EURUSD/GBPUSD/USDJPY, config spreads for the others, slippage per fill, commission $35/M per side (FX and gold) and 0 on indices. Reported at 1x and 1.5x (the 1.5x scales spread, slippage and commission). Swap in boss's broker numbers later via the `broker` profile. |
| news tag | An ignition is a **news ignition** if a **high-impact** calendar event for a currency of the instrument falls in [bar start − 15 min, bar end). Currencies: FX = both legs; XAUUSD, SPX500 and NAS100 = USD; GER40 = EUR. |
| news re-costing | News trades are simulated with **spread × 2.5** (primary) for the cost check, entry and exit. Also reported at ×2 and ×3. Non-news trades use the normal spread. This applies to every H-test. |

## 2. Hypotheses and pass/fail criteria
"avgR" is the pooled OOS (2016–2021) mean R per trade after costs. News trades are always at ×2.5 spread.

| test | rule | markets | FAIL if |
|---|---|---|---|
| **H1** | the common rule set | core 5: XAUUSD, EURUSD, GBPUSD, USDJPY, SPX500 | OOS avgR at **1.5x** costs ≤ 0 |
| **H2** | H1 trades split into news and non-news ignitions (a split of H1, not a new run) | core 5 | avgR at 1x(news) − avgR at 1x(non-news) **< +0.05R** |
| **H3** | H1 + vol gate: the H1 ATR14 percentile at the signal is **> 50%**. The percentile is the rank of the latest completed-H1-bar ATR14 within the trailing 1,000 completed H1 bars. | core 5 | H3 yearly avgR at 1x beats H1's yearly avgR at 1x in **fewer than 4 of 6** OOS years |
| **H4** | H1 + midnight-New-York-open bias: long only if the ignition close is above the 00:00 NY open of that trading day, short only if below | core 5 | H4 OOS avgR at 1.5x ≤ H1 OOS avgR at 1.5x |
| **H5** | the best of H1–H4, run on 11 markets: the core 5 + EURJPY, GBPJPY, AUDUSD, USDCAD, GER40, NAS100 | 11 | PF at 1x **< 1.1** or **fewer than 4 of 6** OOS years with positive total R at 1x |

**H5 selection, fixed now.** The candidates are H1, plus H3 if it passed, plus H4 if it passed, plus "H1 news-only" if H2 passed. If H3 and H4 both pass, "H1 + both filters" is not added because it was not registered. The pick is the candidate with the highest core-5 OOS avgR at 1.5x.

**Descriptive only.** These are not tests and are not filters:
- the Bollinger-inside-Keltner squeeze alternative from rule 4: BB(20, 2) inside KC(20, 1.5 × ATR) on H1 at any of the last 3 completed H1 bars. Its split is shown inside H1.
- the displacement-quality measure (section 4).
- per-market and per-year tables.

## 3. Reported for every H
- trades/week (pooled)
- winners/week/pair (winner = R > 0 at 1x)
- avgR at 1x and 1.5x
- PF at 1x
- max drawdown (R, 1x)
- years positive (of 6)
- p (one-sided t on mean R at 1x)
- **multiple-testing-adjusted p**, computed two ways:
  - Bonferroni p × N_total
  - BH-FDR q over all registered candidates

  N_total = 47 earlier candidates (entry loop + portfolio loop registry) + 1 discarded Confluence it0 + the 6 here (H1, H2, H3, the squeeze description, H4, H5) = **54**. The deflated Sharpe uses all config-level Sharpes in the registry.
- distance to boss's target of **1–2 winners per pair per week**

## 4. Tick data, same-bar resolver, displacement quality
- **Download.** Dukascopy tick files (`{SYM}/{YYYY}/{MM-1}/{DD}/{HH}h_ticks.bi5`) download in the background into `data/raw/dukascopy_ticks`. The core 5 markets for 2012–2021 come first, limited to the hours that matter: the hours of ignition bars and of ambiguous same-bar M5 exits. The feed throttles this box (HTTP 503), so coverage will be partial and is reported.
- **Resolver.** When an M5 bar holds both the stop and a favourable level (partial, BE or target), the order is resolved with:
  1. Dukascopy ticks for that bar, if cached;
  2. otherwise the HistData M1 bars inside it;
  3. otherwise, if still ambiguous inside one M1 bar, stop first.
- **Re-run once.**
  - The frozen `portfolio_loop_best` is re-run once with the resolver as a diagnostic, reporting the change versus its stop-first numbers.
  - H1–H5 are re-run once with the resolver.
  - **A hypothesis is declared PASS only if it passes under both the stop-first run and the resolver run.** Both results are always shown.
- **Displacement quality.** This is descriptive only and is never used as a filter.
  - Tick count and tick speed in the ignition bar where ticks are cached.
  - Otherwise an M1 proxy: the share of the bar's range covered by its fastest 5 M1 bars, and M1 directional consistency.
  - Reported as avgR by tercile.
