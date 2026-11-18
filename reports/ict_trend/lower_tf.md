# ICT trend continuation: lower timeframes

Discovery and walk-forward use 2012-2021 only (4y train / 1y test, score = mean R − 1 SE, at least 30 train trades). There are 16 configs per variant per market, 240 in total; the deflated Sharpe counts all 48 configs of each market. Costs are shown at 0x / 1x / 1.5x. Spreads use the Dukascopy year-month-hour model for EURUSD/GBPUSD/USDJPY and config defaults for XAUUSD/SPX500 (no model yet), with slippage on stop and time exits and commission.

Kept: D1/H4 BOS trend, session BOS/MSS, FVG/ANY zone entries, stop beyond the swing, OB+FVG overlap as an optional confluence. Liquidity grab and killzone are off (they hurt before, and no variant needed them).

## Walk-forward OOS 2016-2021 (selected configs)

| Variant | Market | Trades/week | Win rate | Avg R 0x | Avg R 1x | Avg R 1.5x | PF 1x | Max DD (R) | Test years + | Cost % of risk | Deflated SR | 2022+ (weaker, 1.5x) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | XAUUSD | 0.501 | 43.2% | -0.054 | -0.236 | -0.290 | 0.594 | -40.335 | 0/6 | 17.515% | 0.000 | no survivor |
| A | EURUSD | 0.248 | 57.1% | 0.125 | 0.026 | -0.020 | 1.060 | -11.936 | 3/6 | 13.512% | 0.002 | no survivor |
| A | GBPUSD | 0.302 | 47.9% | -0.033 | -0.124 | -0.156 | 0.758 | -13.770 | 2/6 | 13.638% | 0.000 | no survivor |
| A | USDJPY | 0.589 | 41.0% | -0.139 | -0.273 | -0.341 | 0.559 | -53.229 | 0/6 | 19.576% | 0.000 | no survivor |
| A | SPX500 | 0.265 | 50.0% | 0.024 | -0.048 | -0.105 | 0.898 | -13.102 | 3/6 | 16.266% | 0.000 | no survivor |
| B | XAUUSD | 0.724 | 45.1% | -0.034 | -0.114 | -0.150 | 0.784 | -27.575 | 1/6 | 12.810% | 0.000 | no survivor |
| B | EURUSD | 1.377 | 50.0% | 0.046 | -0.052 | -0.094 | 0.889 | -44.433 | 2/6 | 12.775% | 0.000 | no survivor |
| B | GBPUSD | 1.441 | 49.3% | 0.023 | -0.086 | -0.140 | 0.828 | -47.333 | 0/6 | 13.449% | 0.000 | no survivor |
| B | USDJPY | 1.319 | 44.6% | -0.015 | -0.149 | -0.211 | 0.721 | -67.790 | 1/6 | 15.077% | 0.000 | no survivor |
| B | SPX500 | 0.625 | 43.5% | -0.128 | -0.191 | -0.224 | 0.648 | -41.092 | 1/6 | 11.818% | 0.000 | no survivor |
| C | XAUUSD | 1.127 | 43.0% | -0.081 | -0.184 | -0.257 | 0.693 | -70.376 | 0/6 | 19.994% | 0.000 | no survivor |
| C | EURUSD | 1.686 | 44.5% | -0.060 | -0.232 | -0.316 | 0.627 | -126.347 | 0/6 | 20.303% | 0.000 | no survivor |
| C | GBPUSD | 2.918 | 44.7% | -0.007 | -0.208 | -0.287 | 0.664 | -191.201 | 0/6 | 20.147% | 0.000 | no survivor |
| C | USDJPY | 2.210 | 43.1% | -0.061 | -0.250 | -0.338 | 0.610 | -180.930 | 0/6 | 24.356% | 0.000 | no survivor |
| C | SPX500 | 0.981 | 40.9% | -0.141 | -0.261 | -0.319 | 0.587 | -83.970 | 1/6 | 20.699% | 0.000 | no survivor |

## Fixed baseline, no selection (H4 bias, FVG entry, no overlap filter, 2R), test years 2016-2021

| Variant | Market | Trades/week | Win rate | Avg R 0x | Avg R 1x | Avg R 1.5x | PF 1x | Max DD | Years + | Cost % of risk |
|---|---|---|---|---|---|---|---|---|---|---|
| A | XAUUSD | 0.575 | 43.8% | -0.063 | -0.248 | -0.293 | 0.568 | -49.410 | 2/6 | 20.093% |
| A | EURUSD | 0.573 | 57.9% | 0.132 | 0.016 | -0.040 | 1.037 | -24.646 | 4/6 | 13.874% |
| A | GBPUSD | 0.611 | 52.1% | 0.049 | -0.037 | -0.100 | 0.925 | -21.676 | 2/6 | 14.416% |
| A | USDJPY | 0.608 | 45.0% | -0.043 | -0.188 | -0.266 | 0.660 | -39.476 | 1/6 | 18.551% |
| A | SPX500 | 0.172 | 52.8% | 0.093 | 0.010 | -0.037 | 1.022 | -6.356 | 4/6 | 13.963% |
| B | XAUUSD | 1.760 | 42.0% | -0.065 | -0.184 | -0.246 | 0.676 | -102.566 | 1/6 | 16.526% |
| B | EURUSD | 1.847 | 50.3% | 0.034 | -0.064 | -0.119 | 0.863 | -52.783 | 1/6 | 12.826% |
| B | GBPUSD | 1.914 | 48.6% | 0.004 | -0.107 | -0.162 | 0.790 | -72.727 | 0/6 | 12.957% |
| B | USDJPY | 1.712 | 44.2% | -0.010 | -0.150 | -0.206 | 0.720 | -86.336 | 2/6 | 15.411% |
| B | SPX500 | 0.706 | 45.4% | -0.052 | -0.122 | -0.146 | 0.760 | -34.103 | 1/6 | 11.549% |
| C | XAUUSD | 2.733 | 39.8% | -0.103 | -0.279 | -0.377 | 0.572 | -242.366 | 0/6 | 26.557% |
| C | EURUSD | 3.031 | 46.7% | -0.021 | -0.191 | -0.278 | 0.682 | -185.450 | 0/6 | 20.790% |
| C | GBPUSD | 2.921 | 44.8% | -0.001 | -0.199 | -0.279 | 0.677 | -183.531 | 0/6 | 20.249% |
| C | USDJPY | 2.841 | 43.4% | -0.038 | -0.246 | -0.348 | 0.618 | -228.888 | 0/6 | 26.562% |
| C | SPX500 | 1.110 | 44.3% | -0.080 | -0.186 | -0.236 | 0.683 | -72.365 | 0/6 | 16.847% |

![costs](lower_tf_costs.png)

## Verdict

- **No survivor.** Every one of the 15 variant × market cells has negative average R at 1.5x costs, and every deflated Sharpe is about 0. So the 2022+ check did not run for any cell, and nothing was added to the hold-out log.
- **Costs are what kill it.** Before costs, the strategy is roughly break-even: 0x average R runs from −0.14 to +0.13. Costs take 12-27% of risk on every trade. Going lower in timeframe makes this worse: C (M5/M1) loses 20-24% of risk, against 13-17% for A and B.
- **Frequency is still short of the 1-2 trades per pair per day target.** The best is C GBPUSD at about 2.9 trades/week, which is roughly 0.6 per day. Even at that frequency it is clearly negative after costs (−0.21R, DD −191R).
- **Closest to break-even:** A EURUSD (+0.026R at 1x, PF 1.06, 3/6 years positive, but −0.02R at 1.5x, and only 0.25 trades/week) and the A SPX500 baseline (+0.010R at 1x). Neither is strong enough to call a strategy.
- **Conclusion:** taking ICT trend continuation to lower timeframes does not create an edge. It adds trades whose cost grows faster than any gross edge.
