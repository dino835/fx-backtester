# E2 zero-cost exploratory re-run

Written and committed **before the zero-cost engine was run**. This is not a new family and is not a pass test. Official E2 results in `reports/e2/results.md` (commit `751ee64`) stand. This run does **not** add cells to the Benjamini–Hochberg count (official E2's N remains 81).

**Question.** If spread, commission and slippage are removed, and the 10% cost cap is not applied, how does the already pre-registered E2 grid behave? Boss asked that costs be taken out so the setups the cap discarded (98.6% of otherwise-valid official-window setups) can be seen.

## What is unchanged

The four cells (E2-A limit tight, E2-B limit loose, E2-C rejection tight, E2-D rejection loose), the D1 EMA50/EMA200 filter, the working-range and sweep definition, the entry-distance cap, the hard fill-half filter, the Chandelier(22, 3) trail, the 16:00 America/New_York flatten, the 15:00 NY entry cutoff, max 4 legs per market per day, and the pooled six-market walk-forward (4y train / 1y test, ≥ 30 pooled train trades, mean 1× — here zero-cost — R minus 1 SE).

## What is changed (exploratory only)

- **Costs are identically zero:** no spread, no commission, no slippage, and no news 2× spread. R is a pure price move in initial-stop units.
- **10% cost cap: removed.** Every setup that passes the location, half and stop-floor filters may trade. We still compute, at 1× Exness raw, how many of those otherwise-valid setups *would* have failed the cap, and report that as the number the cap removal adds back.
- **Stop pad:** the official “one 1× cost unit” beyond the sweep existed “so the stop is not inside the spread” (E1 prereg). With zero costs that pad is 0. The stop is the sweep extreme plus 0.15 × ATR14(M5) only.

## The 0.3×ATR stop floor is kept

E1/E2 pre-registration lists two separate skip rules: “Skip if the resulting distance < 0.3 × ATR14(M5), **or** if the 10% cost cap fails.” The floor is a minimum stop-distance / noise filter, not a cost rule. It is not removed. (The Asia-bias 0.3×ATR “flat day” rule is not used by E2, which filters with D1.)

## Windows and reporting

Walk-forward OOS 2016–2021 on the six-market basket, plus each cell’s 2016–2021 book descriptively. Previously-seen 2022-01-01 through 13 Nov 2026, frozen from this run’s 2021 walk-forward pick, confirmation only. Per market and basket: trades, trades/day (mean, median, % of weekdays with fewer than 4), win rate, average winning and losing R, expectancy, profit factor, max drawdown in R, years positive.

Every table is labelled **EXPLORATORY**. There is no pass/fail against the official E2 gates. dry_run stays on. No price series in git.
