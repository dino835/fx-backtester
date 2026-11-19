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

## Same-bar resolver, first pass (M1 path, ticks only where cached)

| frozen portfolio_loop_best (WF, 2016–2021) | trades | trades/wk | winners/wk | avgR 0x | avgR 1x | avgR 1.5x | PF | maxDD | yrs+ | p |
|---|---|---|---|---|---|---|---|---|---|---|
| stop_first | 690 | 2.20 | 1.09 | +0.100 | +0.044 | +0.020 | 1.10 | -30.1 | 3/6 | 0.13 |
| resolver | 611 | 1.95 | 0.96 | +0.078 | +0.021 | -0.002 | 1.05 | -27.9 | 3/6 | 0.30 |

The resolver simulates fills and management on HistData M1 bars. It uses Dukascopy ticks inside a still-ambiguous M1 bar, otherwise stop-first.
**It made the frozen candidate worse, not better: +0.044 → +0.021R at 1x.** Likely cause, with a decomposition running to confirm: on M5 the old rule was not purely pessimistic. A limit filled inside a bar could also be credited with that bar's high/low *before* the fill, which is optimistic. M1 removes both biases. The WF gate also turns some cells off, so the trade count falls from 690 to 611.
Only 48 M1-level ambiguous events remained, in 3 distinct hours; their ticks are now cached. A fixed-config decomposition and the final tick-resolved re-runs are running in the background.
The H1–H4 trades had no same-bar ambiguity at all (wide stops), so the core resolver pass is identical to stop-first.
