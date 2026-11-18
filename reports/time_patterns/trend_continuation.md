# Intraday trend continuation (main) + time patterns (supporting)

Discovery and walk-forward use 2012-2021 only. The 2022+ check is **weaker evidence** because that data was already seen in round 4. FX/gold are on London time and SPX on New York time; the trading day rolls at 17:00 New York. Costs are realistic (spread + slippage + commission) at x1 and x1.5. BTC is excluded.

## Trend-continuation strategy: walk-forward OOS 2016-2021

Rules: the bias is set at a fixed time T (day open to T direction, the D1 trend, or both agreeing). Entry is on an M15 pullback of at least k×ATR(H1) from the running extreme, followed by a bar closing back in the bias direction. The stop is s×ATR(H1). Exit at a 1.5R target or at a fixed time (17:00 London / 16:00 New York). Max 2 trades a day. There are 48 configs per market, selected by 4y-train/1y-test walk-forward scored by mean − 1 SE.

| Market | Trades/week | Win rate | Exp R x1 | Exp R x1.5 | PF x1 | PF x1.5 | Max DD (R) | OOS years + | Deflated SR | 2022+ (weaker): trades/wk, WR, exp x1 / x1.5 |
|---|---|---|---|---|---|---|---|---|---|---|
| XAUUSD | 5.349 | 36.4% | -0.131 | -0.195 | 0.777 | 0.687 | -238.045 | 0/6 | 0.000 | 6.170, 39.7%, -0.029 / -0.067 |
| EURUSD | 5.238 | 37.9% | -0.097 | -0.159 | 0.841 | 0.752 | -167.597 | 0/6 | 0.000 | 8.574, 41.0%, -0.104 / -0.156 |
| GBPUSD | 7.423 | 36.3% | -0.073 | -0.146 | 0.878 | 0.772 | -214.590 | 1/6 | 0.000 | 7.488, 36.7%, -0.090 / -0.176 |
| USDJPY | 6.567 | 37.0% | -0.152 | -0.230 | 0.724 | 0.614 | -313.075 | 0/6 | 0.000 | 7.072, 40.5%, 0.021 / -0.028 |
| SPX500 | 6.003 | 39.0% | -0.142 | -0.222 | 0.742 | 0.628 | -284.960 | 2/6 | 0.000 | 3.283, 39.1%, -0.054 / -0.090 |

The carry config (best on 2018-2021) over 2012-2021 is in-sample, so its years-positive count is optimistic:

- XAUUSD: T=11:00, bias=early, pullback 1.0×ATR(H1), stop 1.5×ATR(H1), time exit: 6.816 trades/wk, WR 34.1%, exp x1 -0.104 / x1.5 -0.179, PF 0.826, max DD -391.528R, years + 1/10
- EURUSD: T=11:00, bias=early, pullback 0.5×ATR(H1), stop 1.5×ATR(H1), 1.5R target: 8.547 trades/wk, WR 42.0%, exp x1 -0.076 / x1.5 -0.126, PF 0.861, max DD -335.070R, years + 0/10
- GBPUSD: T=11:00, bias=early, pullback 0.5×ATR(H1), stop 1.5×ATR(H1), time exit: 7.416 trades/wk, WR 36.2%, exp x1 -0.085 / x1.5 -0.163, PF 0.859, max DD -326.287R, years + 1/10
- USDJPY: T=09:00, bias=early, pullback 0.5×ATR(H1), stop 1.5×ATR(H1), time exit: 7.246 trades/wk, WR 36.7%, exp x1 -0.099 / x1.5 -0.176, PF 0.831, max DD -417.990R, years + 2/10
- SPX500: T=11:00, bias=early+d1, pullback 0.5×ATR(H1), stop 1.5×ATR(H1), time exit: 3.283 trades/wk, WR 38.5%, exp x1 -0.118 / x1.5 -0.216, PF 0.791, max DD -229.291R, years + 2/10

## Phase statistics (2012-2021)

### Opening: does the early direction hold?

| Market | Signal | n | P(= day dir) | P(= rest-of-day dir) | Years rest > 50% | Rest-of-day move (ADR) |
|---|---|---|---|---|---|---|
| XAUUSD | Asia (open->07:00) | 2540 | 62.0% | 48.6% | 4/10 | -0.002 |
| XAUUSD | London 1st hour | 2537 | 55.1% | 49.3% | 4/10 | +0.004 |
| XAUUSD | open->09:00 | 2538 | 66.6% | 49.2% | 3/10 | +0.011 |
| XAUUSD | open->11:00 | 2541 | 69.2% | 48.8% | 3/10 | +0.016 |
| XAUUSD | NY 1st hour (13:30-14:30) | 2535 | 58.9% | 48.4% | 2/10 | -0.008 |
| XAUUSD | prior-day direction | 2562 | 47.1% | 47.1% | 1/10 | -0.006 |
| XAUUSD | D1 trend (close vs SMA20) | 2558 | 49.1% | 49.1% | 5/10 | +0.009 |
| XAUUSD | open->09:00 & D1 agree | 1192 | 66.8% | 51.3% | 6/10 | +0.019 |
| XAUUSD | open->09:00 & prior-day agree | 1237 | 64.1% | 47.6% | 3/10 | +0.001 |
| XAUUSD | open->11:00 & D1 agree | 1222 | 69.1% | 50.2% | 7/10 | +0.016 |
| XAUUSD | open->11:00 & prior-day agree | 1224 | 67.0% | 47.8% | 2/10 | +0.012 |
| EURUSD | Asia (open->07:00) | 2543 | 60.7% | 50.3% | 4/10 | -0.005 |
| EURUSD | London 1st hour | 2539 | 54.1% | 49.9% | 5/10 | -0.006 |
| EURUSD | open->09:00 | 2546 | 64.9% | 49.8% | 4/10 | -0.008 |
| EURUSD | open->11:00 | 2548 | 71.5% | 52.1% | 7/10 | +0.006 |
| EURUSD | NY 1st hour (13:30-14:30) | 2547 | 59.0% | 50.1% | 4/10 | +0.002 |
| EURUSD | prior-day direction | 2568 | 47.7% | 47.7% | 3/10 | -0.017 |
| EURUSD | D1 trend (close vs SMA20) | 2565 | 48.3% | 48.3% | 1/10 | -0.012 |
| EURUSD | open->09:00 & D1 agree | 1290 | 63.1% | 48.2% | 3/10 | -0.022 |
| EURUSD | open->09:00 & prior-day agree | 1223 | 63.0% | 48.1% | 4/10 | -0.026 |
| EURUSD | open->11:00 & D1 agree | 1290 | 69.7% | 50.9% | 6/10 | -0.006 |
| EURUSD | open->11:00 & prior-day agree | 1231 | 69.8% | 51.0% | 5/10 | -0.007 |
| GBPUSD | Asia (open->07:00) | 2548 | 58.5% | 48.7% | 3/10 | -0.018 |
| GBPUSD | London 1st hour | 2544 | 54.8% | 50.2% | 6/10 | +0.008 |
| GBPUSD | open->09:00 | 2549 | 62.6% | 48.1% | 3/10 | -0.019 |
| GBPUSD | open->11:00 | 2551 | 70.4% | 50.1% | 7/10 | +0.009 |
| GBPUSD | NY 1st hour (13:30-14:30) | 2552 | 59.5% | 51.5% | 8/10 | +0.008 |
| GBPUSD | prior-day direction | 2570 | 51.2% | 51.2% | 5/10 | +0.003 |
| GBPUSD | D1 trend (close vs SMA20) | 2566 | 49.3% | 49.3% | 3/10 | -0.006 |
| GBPUSD | open->09:00 & D1 agree | 1275 | 62.0% | 47.5% | 4/10 | -0.025 |
| GBPUSD | open->09:00 & prior-day agree | 1275 | 63.8% | 48.0% | 4/10 | -0.022 |
| GBPUSD | open->11:00 & D1 agree | 1249 | 70.2% | 49.8% | 5/10 | -0.001 |
| GBPUSD | open->11:00 & prior-day agree | 1284 | 71.4% | 50.2% | 6/10 | +0.009 |
| USDJPY | Asia (open->07:00) | 2548 | 67.2% | 51.2% | 6/10 | +0.019 |
| USDJPY | London 1st hour | 2534 | 57.0% | 51.6% | 7/10 | +0.025 |
| USDJPY | open->09:00 | 2548 | 70.8% | 51.3% | 7/10 | +0.029 |
| USDJPY | open->11:00 | 2545 | 73.6% | 50.5% | 5/10 | +0.024 |
| USDJPY | NY 1st hour (13:30-14:30) | 2542 | 57.3% | 49.3% | 3/10 | +0.006 |
| USDJPY | prior-day direction | 2564 | 48.3% | 48.3% | 2/10 | -0.006 |
| USDJPY | D1 trend (close vs SMA20) | 2563 | 48.2% | 48.2% | 3/10 | -0.006 |
| USDJPY | open->09:00 & D1 agree | 1298 | 68.5% | 49.0% | 2/10 | +0.009 |
| USDJPY | open->09:00 & prior-day agree | 1269 | 69.0% | 49.5% | 5/10 | +0.010 |
| USDJPY | open->11:00 & D1 agree | 1285 | 71.5% | 48.2% | 3/10 | +0.003 |
| USDJPY | open->11:00 & prior-day agree | 1281 | 71.7% | 49.1% | 4/10 | +0.006 |
| SPX500 | overnight (open->9:30) | 2496 | 69.0% | 49.4% | 4/10 | +0.001 |
| SPX500 | cash 1st 30m | 2422 | 55.0% | 48.6% | 4/10 | -0.016 |
| SPX500 | open->10:00 | 2502 | 70.9% | 49.7% | 6/10 | -0.000 |
| SPX500 | open->11:00 | 2492 | 75.2% | 51.0% | 5/10 | +0.011 |
| SPX500 | prior-day direction | 2535 | 48.4% | 48.4% | 2/10 | -0.013 |
| SPX500 | D1 trend (close vs SMA20) | 2543 | 50.8% | 50.8% | 7/10 | -0.006 |
| SPX500 | open->10:00 & D1 agree | 1249 | 71.7% | 53.7% | 7/10 | +0.011 |
| SPX500 | open->10:00 & prior-day agree | 1195 | 69.9% | 50.1% | 4/10 | -0.002 |
| SPX500 | open->11:00 & D1 agree | 1214 | 76.6% | 55.1% | 9/10 | +0.028 |
| SPX500 | open->11:00 & prior-day agree | 1210 | 74.2% | 51.8% | 8/10 | +0.012 |

P(= day dir) is inflated because the early move is part of the day. P(= rest-of-day dir) is the number that matters for trading after the signal.

### Continuation and closing

- **XAUUSD** (bias = day open -> 09:00): median pullback 0.33 ADR (75th pct 0.59); median continuation 0.32 ADR. Best pullback-entry hours (mean move to close, ADR): 16:00 +0.005, 12:00 +0.004, 14:00 +0.003. The day's extreme in the bias direction most often forms at 09:00 (17%), 14:00 (13%), 15:00 (11%); median 14:45.
- **EURUSD** (bias = day open -> 09:00): median pullback 0.35 ADR (75th pct 0.63); median continuation 0.36 ADR. Best pullback-entry hours (mean move to close, ADR): 15:00 +0.009, 10:00 -0.000, 16:00 -0.004. The day's extreme in the bias direction most often forms at 09:00 (21%), 15:00 (9%), 16:00 (9%); median 14:30.
- **GBPUSD** (bias = day open -> 09:00): median pullback 0.37 ADR (75th pct 0.65); median continuation 0.34 ADR. Best pullback-entry hours (mean move to close, ADR): 16:00 -0.002, 15:00 -0.017, 14:00 -0.018. The day's extreme in the bias direction most often forms at 09:00 (24%), 10:00 (10%), 16:00 (9%); median 13:45.
- **USDJPY** (bias = day open -> 09:00): median pullback 0.30 ADR (75th pct 0.54); median continuation 0.31 ADR. Best pullback-entry hours (mean move to close, ADR): 13:00 +0.027, 12:00 +0.027, 15:00 +0.025. The day's extreme in the bias direction most often forms at 09:00 (21%), 16:00 (9%), 14:00 (9%); median 14:45.
- **SPX500** (bias = day open -> 10:00): median pullback 0.30 ADR (75th pct 0.56); median continuation 0.29 ADR. Best pullback-entry hours (mean move to close, ADR): 11:00 -0.005, 12:00 -0.006, 13:00 -0.013. The day's extreme in the bias direction most often forms at 10:00 (31%), 16:00 (20%), 11:00 (15%); median 12:15.

## Supporting time patterns (743 hypotheses; Benjamini-Hochberg FDR 5% + at least 7/10 years with the same sign)

Bonferroni survivors: 3. FDR + consistency survivors: 4. Trades use a fixed time window, a 0.3×ADR stop and a time exit.

**Real and tradeable after costs:** none

**Statistically real but not tradeable after costs:**
- XAUUSD: hour 01-02 drift. Mean +0.0092 ADR vs cost about 0.0239 ADR, t=4.3, 9/10 yrs; trade exp x1 -0.070, WF-OOS -0.064
- XAUUSD: Mon hour 01-02 drift. Mean +0.0231 ADR vs cost about 0.0239 ADR, t=4.1, 9/10 yrs; trade exp x1 -0.030, WF-OOS -0.018
- XAUUSD: Mon hour 08-09 drift. Mean -0.0273 ADR vs cost about 0.0239 ADR, t=-4.5, 8/10 yrs; trade exp x1 -0.007, WF-OOS -0.023
- EURUSD: hour 12-13 drift. Mean -0.0106 ADR vs cost about 0.0352 ADR, t=-3.7, 9/10 yrs; trade exp x1 -0.043, WF-OOS -0.047

**Noise:** 739 of 743 failed FDR or year consistency. The strongest-looking ones that still failed:
- XAUUSD: CPI first 60m then next 60m [+ = continuation, - = reversal] (t=-3.5, 8/10 yrs, FDR fail)
- GBPUSD: hour 00-01 drift (t=3.5, 8/10 yrs, FDR fail)
- EURUSD: Thu hour 00-01 drift (t=3.4, 9/10 yrs, FDR fail)
- USDJPY: Tue hour 12-13 drift (t=3.3, 8/10 yrs, FDR fail)
- EURUSD: hour 06-07 drift (t=-3.2, 8/10 yrs, FDR fail)
- SPX500: Tue hour 01-02 drift (t=3.2, 8/10 yrs, FDR fail)
- GBPUSD: Mon hour 00-01 drift (t=3.2, 9/10 yrs, FDR fail)
- SPX500: CPI first 15m then next 180m [+ = continuation, - = reversal] (t=-3.2, 8/10 yrs, FDR fail)

![OOS](trend_continuation_oos_cumR.png)

![heatmap](hour_weekday_heatmap.png)
