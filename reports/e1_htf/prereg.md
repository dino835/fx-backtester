# E1-HTF — E1 only in the higher-timeframe trend direction — pre-registration amendment

Written and committed **before any E1-HTF engine or run**. Do not tune after seeing results.
The commit of this file is the registration SHA (quoted in the results report).

**Why this exists.** Boss asked why the official E1 EURUSD shorts (5 Feb 2021 and 29 Oct 2018) were taken when EURUSD "was clearly an up trend." The original E1 bias is the Asia-session close versus open only (or the D1 prior-day / H4 EMA cells, none of which were the official pick on those days). There is no daily or H4 trend filter. This amendment tests whether adding one would have helped.

This is not a retune of E1's entry rules, grid, costs, or session clocks. Those stand. E1-HTF is E1 with one added, pre-declared higher-timeframe filter.

## Official universe, costs, sessions, entries

Unchanged from `reports/e1/prereg.md` (commit `ea600b5`): six markets, Exness raw at 1× and 1.5×, news 2× on the unit-safe mask, M5 premium/discount sweep entries, trail, flatten at 16:00 America/New_York, max 3 trades per market per day, walk-forward 4y/1y on 2012–2021 (OOS 2016–2021), hold-out 2022–13 Nov 2026 previously seen only.

The four E1 entry cells (E1-A/B/C/D) are unchanged. For each E1-HTF cell, the walk-forward still picks among those four entry cells (train mean R − 1 SE, ≥ 30 train trades) **after** the HTF filter has already dropped trades that go against the higher-timeframe trend.

## The HTF filter (two cells)

Computed from **last completed** bars before the session open (no lookahead). If the filter is undefined (not enough bars, or mixed structure), the market is flat that day.

| cell | filter | long allowed when | short allowed when |
|---|---|---|---|
| E1-HTF-A | D1 EMA50 versus EMA200, last completed daily bar before the session open | EMA50 > EMA200 | EMA50 < EMA200 |
| E1-HTF-B | H4 swing structure, last two *confirmed* 3-bar H4 swings (two H4 bars on each side) completed before the session open | higher high **and** higher low (HH+HL) | lower high **and** lower low (LH+LL) |

A mixed H4 structure (HH+LL or LH+HL) is flat. UTC-aligned H4 bars, same as E1's H4 EMA bias.

The filter applies to the trade's direction, not only to the day's first bias: a re-entry is also dropped if it would go against the HTF direction (which is fixed for the day).

## Official tests and pass rule

Two official tests, each run **once**:

1. E1-HTF-A (D1 EMA50/EMA200 filter), six-market walk-forward pool, Exness raw.
2. E1-HTF-B (H4 structure filter), same.

A cell **passes** only if all of the E1 gates still hold on 2016–2021 OOS, Exness raw, six-market basket: 1.5× average R > 0; PF at 1× ≥ 1.15; ≥ 4/6 years positive; BH q < 0.10; mean trades/day across the basket ≥ 4.

Prior count: after E1, **N_prior = 75**. This amendment adds 2 tests, so **N = 77**.

If a cell fails, no extra filter or parameter is added to rescue it.

## What will be reported

For each HTF cell versus original E1, at 1× and 1.5×: trades, win rate, expectancy, PF, max DD, years positive, mean and median trades/day, percentage of weekdays with fewer than 4 trades. Also: how many of E1's official 2016–2021 OOS trades each filter would have removed, and the average R of the removed trades (this overlay uses the already-frozen E1 trade list and is descriptive, not a third official test). Previously-seen 2022–13 Nov 2026 in a separate table. dry_run stays on. No price series in git.
