# E3-B trend-filter replacement — pre-registration

Written and committed **before** any filter code or backtest run (2 Dec 2026, Africa/Lagos).
Request: boss wants a faster, well-known trend tool instead of the slow D1 EMA50/200 filter.

## What stays fixed
Everything in E3-B except the direction filter: sessions (AS/LN/NY), anchors, sweep/rejection/BOS
trigger, caps, stop 0.15×ATR, Chandelier(22,3) trail, session flatten, max legs, M1 fill path,
zero-cost main result. Same HistData M1/M5 data and the same E3 runner (`scripts/e3_prereg.py`
`prep`, `sig_e3`, `simulate_list`). Markets: EURUSD, GBPUSD, USDJPY, XAUUSD, USDCAD.

The filter is read **once per session hunt, at the session open** (exactly where the D1 filter is
read today). It returns +1 (only BUYs on a low sweep), −1 (only SELLs on a high sweep) or 0 (no trade
that session). Higher-timeframe bars are resampled from the M5 bars (UTC bins, left-labelled) and
**only bars whose end ≤ session open are used** (no forming bar, no lookahead).

## Variants (fixed standard parameters, no grid)
| Id | Filter | Settings |
|---|---|---|
| BASE | D1 EMA50 vs EMA200, last completed D1 bar (current frozen E3-B) | 1 |
| A | SuperTrend(10, 3) direction (Wilder ATR) | A1 = H4, A2 = H1 |
| B | EMA stack: H4 EMA21>EMA50 **and** H1 EMA21>EMA50 → +1; both < → −1; disagree → 0 | 1 |
| C | ADX(14)+DMI on H4 (Wilder): +DI>−DI → +1 else −1, only if ADX > threshold, else 0 | C1 = ADX>20, C2 = ADX>25 |

## Protocol
* Walk-forward 2012–2021: 4-year train, 1-year test, out-of-sample (OOS) 2016–2021.
  For A and C, each test year uses the setting with the higher pooled train score (mean R − 1 SE,
  same rule as the E3 runner; ≥30 train trades required). BASE and B have one setting.
* 30-trade gate: a variant is eligible only if every market has ≥30 OOS trades.
* Tests (zero-cost R): one-sided Welch test that the candidate's OOS mean R/trade > BASE's.
  BH correction across the 3 candidate-vs-BASE comparisons (q < 0.10 = significant).
  Also reported: one-sided mean R > 0 with BH over the global family (85 prior E3 tests + 3 = 88).
* **Selection** (on 2016–21 OOS only): among eligible candidates, highest OOS R/trade with PF ≥ BASE PF;
  tiebreak = more positive OOS years. A candidate **replaces BASE only if both its OOS R/trade and PF
  beat BASE**. If none does, BASE is kept (the best candidate is reported with caveats).
  If the improvement's BH q ≥ 0.10 it is labelled "not statistically significant".
* 2022-01-01 to 2026-11-13 = previously seen: reported separately (frozen picks from the 2021 window),
  never used for selection.
* Rows: zero-cost (main) plus the pre-registered generic broker-neutral spread row (E3 `GENERIC_SPREAD`).
* Reported per variant: trades/day, win rate, R/trade, PF, max DD (R), positive OOS years /6.
