# Ignition pre-registered tests H1–H5: results (stop-first run)

Spec: [prereg.md](prereg.md), committed at e91997c before any run. Each test was run once. Data is 2012–2021 only, walk-forward 4y/1y, OOS 2016–2021.
Costs come from `config/costs.yaml` profile `dukascopy_pinned`. News ignitions are re-costed at 2.5× spread.
**Same-bar rule in this run: stop-first on M5 bars (the old rule).** Ticks weren't ready, so the resolver re-run is reported separately below.

| test | OOS trades | trades/wk | winners/wk/pair | avgR 1x | avgR 1.5x | PF 1x | maxDD R | yrs+ | p raw / Bonf(54) / BH-q | distance to 1 winner/pair/wk | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 ignition, core 5 | 18 | 0.06 | 0.004 | -0.269 | -0.281 | 0.50 | -7.6 | 2/6 | 0.92 / 1.00 / 1.00 | 1.00 short | **FAIL** |
| H2 news vs non-news (split of H1) | 3 news / 15 non-news | – | – | -0.355 vs -0.252 (diff -0.103; at 2×: -0.103, at 3×: -0.104) | – | – | – | – | 0.58 / 1.00 / 1.00 | – | **FAIL** |
| H3 + H1-ATR pct > 50 | 8 | 0.03 | 0.002 | -0.198 | -0.209 | 0.57 | -3.3 | 1/6 | 0.75 / 1.00 / 1.00 | 1.00 short | **FAIL (gain in 2/6 yrs)** |
| H4 + midnight-NY-open bias | 15 | 0.05 | 0.003 | -0.339 | -0.351 | 0.41 | -7.8 | 2/6 | 0.95 / 1.00 / 1.00 | 1.00 short | **FAIL** |
| H5 = H1 on 11 markets | 462 | 1.48 | 0.060 | +0.030 | +0.022 | 1.06 | -16.7 | 3/6 | 0.27 / 1.00 / 1.00 | 0.94 short | **FAIL** |

H5 pick under the pre-registered rule: **H1**, because H2, H3 and H4 all failed. H5 per market (OOS n, avgR 1x): EURJPY 8 / +0.224, EURUSD 18 / -0.269, GER40 206 / +0.079, NAS100 230 / +0.003. Walk-forward picks (target 2R/3R, ≥30 train trades) existed only for these market-years: EURUSD|2016, EURUSD|2017, EURUSD|2018, EURUSD|2019, EURJPY|2016, EURJPY|2017, GER40|2016, GER40|2017, GER40|2018, GER40|2019, GER40|2020, GER40|2021, NAS100|2020, NAS100|2021.

Multiple testing: N = 54 candidates (47 earlier, 1 discarded Confluence it0, 6 here). The deflated Sharpe is 0.00 for every H.

## Why almost nothing trades: the 5% cost rule (descriptive funnel, counts only, 2012–2021)

| market | ignition signals/yr | limit filled | cost ≤ 5% | cost ≤ 10% | median cost % of risk | median risk (pips/pts) | risk needed for 5% at median cost |
|---|---|---|---|---|---|---|---|
| XAUUSD | 540 | 3849 | 58 | 547 | 17.5% | 26.6 | 89 |
| EURUSD | 624 | 4609 | 100 | 1138 | 13.8% | 11.8 | 30 |
| GBPUSD | 640 | 4839 | 64 | 899 | 15.2% | 14.7 | 43 |
| USDJPY | 438 | 3079 | 61 | 579 | 15.4% | 11.0 | 33 |
| SPX500 | 343 | 2492 | 92 | 459 | 19.1% | 4.0 | 15 |
| EURJPY | 466 | 3371 | 86 | 952 | 12.9% | 15.5 | 40 |
| GBPJPY | 465 | 3346 | 38 | 639 | 14.4% | 20.6 | 59 |
| AUDUSD | 373 | 2588 | 40 | 567 | 13.5% | 11.2 | 29 |
| USDCAD | 610 | 4538 | 30 | 376 | 19.9% | 11.1 | 44 |
| GER40 | 367 | 2681 | 880 | 2216 | 6.2% | 24.4 | 30 |
| NAS100 | 382 | 2774 | 489 | 1073 | 12.8% | 12.0 | 30 |

The 0.8 × H1 ATR floor gives stops of about **12 pips on EURUSD**, not 22: in 2012–2021 the EURUSD H1 ATR was about 10–15 pips.
With the modelled all-in cost (about 1.6 pips round trip including commission), 5% needs about **30 pips** of risk. Only about 1–2% of filled FX/gold ignitions clear it. That leaves about 100 trades per market over 10 years before one-position-at-a-time, and most market-years then fail the ≥30-train-trades rule.
GER40 and NAS100 pass more often, but their costs are fixed approximations: 1-point spread, because the Dukascopy H1 feed is throttled.

## Same-bar resolver: final tick-resolved re-run (run once)

Resolver order: Dukascopy ticks (cached) → HistData M1 bars → stop-first. Fills and management are simulated on the M1 path.

| frozen portfolio_loop_best (WF, 2016–2021) | trades | trades/wk | winners/wk | avgR 0x | avgR 1x | avgR 1.5x | PF | maxDD | yrs+ | p |
|---|---|---|---|---|---|---|---|---|---|---|
| stop_first | 690 | 2.20 | 1.09 | +0.100 | +0.044 | +0.020 | 1.10 | -30.1 | 3/6 | 0.13 |
| resolver | 638 | 2.04 | 0.99 | +0.069 | +0.013 | -0.010 | 1.03 | -31.6 | 3/6 | 0.38 |

- 48 M1-level ambiguous events remained. All 48 were resolved with Dukascopy ticks; none fell back to stop-first.
- **The tick/M1 resolver lowers the frozen candidate from +0.044R to +0.013R at 1x, and from +0.020R to −0.010R at 1.5x (PF 1.03, p 0.38).** It is not a usable edge.
- Fixed-config decomposition (2016–2021, each signal simulated independently, avgR at 1x stop-first → resolver):
  - XAUUSD|mom|(3.0, 'lim', 2.0): +0.103 → +0.064; 2 of 91 trades changed.
  - EURUSD|mom|(2.0, 'lim', 2.0): +0.036 → -0.000; 9 of 190 trades changed.
  - GBPUSD|mom|(3.0, 'lim', 2.0): +0.031 → +0.004; 5 of 171 trades changed.
  - GBPUSD|mom15|(2.0, 2.0): +0.048 → +0.045; 4 of 431 trades changed.
  - USDJPY|mom15|(3.0, 3.0): +0.009 → -0.004; 1 of 97 trades changed.
  - SPX500|mom15|(3.0, 2.0): +0.095 → +0.095; 0 of 76 trades changed.
- Why the old M5 rule was **optimistic**, not pessimistic:
  - It checked the stop *before* moving it. So inside one M5 bar a trade could bank the 1R partial, move to break-even and be credited with the target, without checking whether price came back to the new break-even stop first.
  - Only 1–5% of trades are affected, but each flip is worth about 2–3R.
  - Limit fills inside an M5 bar (fill-bar exits) explain little of it, so the earlier interim note's suggested cause was wrong.
- **H-tests with the resolver:** H1–H4 are unchanged (no ambiguous bars).
- **H5 with the resolver:** 462 trades, +0.030 / +0.022R, PF 1.06, 3/6. The verdict is unchanged: **all five FAIL under both rules**.
