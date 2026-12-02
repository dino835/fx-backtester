# E3-B refinements — pre-registration

Written and committed **before** any refinement code or run (2 Dec 2026, Africa/Lagos).
Request: keep E3-B and its D1 EMA50/200 filter, find an honest out-of-sample improvement. **Zero cost only.**

## Baseline
Official E3-B (stop 0.15×ATR beyond the sweep extreme, Chandelier(22,3) + 3×ATR trail, session flatten,
max 4 legs/day, one position at a time, M1 fill path). Same HistData data and E3 engine
(`scripts/e3_prereg.py` prep / `sig_e3`). Must reproduce 2,508 OOS trades, +0.058 R, PF 1.15.

## Families (12) and fixed settings (≤3 each, no other values will be tried)
Filters are applied to the signal list **before** the one-position / max-legs sequencing, so a skipped
signal frees its slot exactly as if the rule had been in the engine. All inputs are known at signal time.

| # | Family | Settings |
|---|---|---|
| F1 | Trigger type | rejection-only; BOS-only |
| F2 | Entry timing | wait one M5 bar (enter next open); wait one bar and require it to close in trade direction. Skip if that bar touches the stop or the session ends |
| F3 | Limit entry at a retrace toward the sweep | limit at entry ∓ 0.25×risk; ∓ 0.50×risk (better price), valid 30 min; cancelled if the stop trades first; stop unchanged |
| F4 | Stop buffer beyond sweep extreme | 0.10×ATR; 0.25×ATR (baseline 0.15) |
| F5 | Fixed take-profit added to the trail | 1.5R; 2R; 3R |
| F6 | Partial + breakeven | 50% off at 1R then stop to entry; 50% at 1.5R then stop to entry |
| F7 | Trail multiplier (Chandelier and ATR trail) | 2×; 4× (baseline 3×) |
| F8 | Sessions | drop London; drop Asia; per-pair session set chosen on the train window (keep a market's session unless its train mean R < 0 with ≥30 train trades) |
| F9 | Late-entry cutoff | no fills in the last 30 min; last 60 min of the hunt window |
| F10 | Entry location (|fill − sweep extreme| / ATR) | ≤ 1.0; ≤ 1.5; ≥ 0.5 |
| F11 | News avoidance (repo calendar, high-impact events for the pair's currencies) | skip signal bars within ±30 min; ±60 min |
| F12 | Trade caps | max 1 trade/day; max 2 trades/day; max 1 trade per session |

## Protocol
* Walk-forward 2012–2021, 4-year train / 1-year test, OOS 2016–2021. In each test year a family uses
  its setting with the best pooled train score (mean R − 1 SE, ≥30 train trades; same rule as the E3 runner).
* 30-trade gate: every market needs ≥30 OOS trades.
* Test per family: paired day-block bootstrap (2,000 resamples of OOS days) of
  R/trade(family) − R/trade(baseline); one-sided p. **BH across the 12 families** (+ the combination = 13); q < 0.10 = significant.
* **Holds OOS** only if, vs baseline on 2016–21: R/trade higher **and** PF higher **and** positive years ≥ 5/6
  **and** max DD no more than 25% deeper.
* **Combination** (train only): in each test year take the top 2 families by train-score gain over baseline
  (gain > 0, at most one entry-timing family from F2/F3), apply both picked settings, evaluate the next year.
* **Final pick**: among families/combination that hold, prefer BH q < 0.10, then highest OOS R/trade.
  If none holds, keep the baseline and report every family.
* 2022-01-01 → 2026-11-13 is previously seen: reported separately with the 2021 picks frozen; logged in
  `reports/holdout_access_log.md`; never used for selection.
* Reported: trades/day, win rate, R/trade, PF, max DD (R), positive years.
