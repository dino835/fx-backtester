# Time-pattern research (boss's direction, 18 Nov 2026; BTC excluded)

The main idea is intraday trend continuation (follow the small daily trend, don't catch reversals). The full tables are in [trend_continuation.md](trend_continuation.md); this page has the headline and the forward-test plan.
Discovery and walk-forward use 2012-2021 only, with costs at x1 and x1.5. The 2022+ check is weaker evidence because that data was already seen; it is logged in `reports/holdout_access_log.md`.

## Headline
- **Trend continuation is not profitable on any market.** Walk-forward OOS 2016-2021:
  - 5-7 trades/week per market and a 36-39% win rate.
  - Expectancy -0.07 to -0.15R at x1 and -0.15 to -0.23R at x1.5; PF at x1.5 is 0.61-0.77.
  - Deflated Sharpe is 0.00 everywhere. The 2022+ check is negative at x1.5 on all 5 markets.
- **The early direction mostly doesn't hold for the rest of the day:**
  - The open-to-09:00/11:00 direction matches the *whole* day 63-75% of the time. That is mechanical, because the early move is part of the day.
  - It matches the *rest* of the day only 48-52% of the time, which is a coin flip.
  - The one consistent lead is SPX500: when open-to-11:00 agrees with the D1 trend, it holds into the close 55.1% of the time (9/10 years). But the average extra move (+0.03 ADR) is about the size of the costs.
- **Pullbacks and stall times:**
  - The typical pullback after the bias is set is about 0.3-0.37 ADR (75th percentile about 0.6). The typical further move is about the same size (0.29-0.36 ADR), so there is no asymmetry to harvest.
  - The day's extreme in the bias direction forms most often right at the bias time (09:00 London / 10:00 NY, 17-31% of days). Otherwise it comes at 14:00-16:00 London or the NY close. Median 13:45-14:45 London; SPX 12:15 NY.
- **Supporting patterns (743 hypotheses, FDR 5% plus at least 7/10 years same sign):**
  - Only 4 are statistically real: gold 01-02 London drift (up), gold Monday 01-02 (up), gold Monday 08-09 (down) and EURUSD 12-13 (down).
  - All 4 are smaller than the trading cost (0.01-0.03 ADR against about 0.024-0.035 ADR cost), so they are not tradeable.
  - Everything else, including day-of-week, London-open and fix reversals, Friday afternoon and post-news drift, is noise after multiple-testing control.
- **Tradeable patterns found: none.**

## Paper forward-test plan (only if boss wants one)
- **What:** the only lead worth watching is the SPX500 rule: open-to-11:00 NY direction agrees with the D1 trend (close vs SMA20), then enter at 11:00 NY and exit at 16:00 NY with a 1.5×ATR(H1) stop. Gold's Monday 08-09 London down-drift can be logged as a curiosity, but it is below cost.
- **From:** 1 Dec 2026 (Africa/Lagos), paper only, no capital.
- **Log for each signal:** date, signal direction, 11:00 price, quoted spread at entry, exit price and time, R, and whether the stop was hit.
- **Pass criteria after 6 months (about 60-120 signals):** win rate at least 55%, expectancy after real spread at least +0.05R, PF at least 1.2, and no single month worse than -6R. Otherwise drop it.

Charts: `trend_continuation_oos_cumR.png`, `hour_weekday_heatmap.png`.
