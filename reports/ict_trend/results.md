# ICT trend continuation: results

Discovery and walk-forward use 2012-2021 only (4y train / 1y test, score = mean R − 1 SE, at least 40 train trades). Costs are realistic at x1 and x1.5. 384 configs per market are counted in the deflated Sharpe. The plain-English rules are in [rule_sheet.md](rule_sheet.md).

## Walk-forward out-of-sample, 2016-2021

| Market | Trades/week | Win rate | Avg R x1 | Avg R x1.5 | PF x1 | PF x1.5 | Max DD (R) | OOS years + | Cost % of risk (median) | Deflated SR | 2022+ (weaker) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| XAUUSD | 0.329 | 42.2% | -0.281 | -0.384 | 0.545 | 0.442 | -31.494 | 1/6 | 22.327% | 0.000 | not run (no survivor) |
| EURUSD | 0.283 | 47.7% | -0.205 | -0.278 | 0.648 | 0.551 | -18.776 | 0/6 | 17.696% | 0.000 | not run (no survivor) |
| GBPUSD | 0.280 | 33.3% | -0.459 | -0.494 | 0.368 | 0.350 | -40.673 | 0/6 | 16.931% | 0.000 | not run (no survivor) |
| USDJPY | 0.280 | 44.8% | -0.239 | -0.315 | 0.596 | 0.505 | -23.468 | 0/6 | 22.541% | 0.000 | not run (no survivor) |
| SPX500 | 0.236 | 43.8% | -0.188 | -0.253 | 0.653 | 0.569 | -19.383 | 2/6 | 13.455% | 0.000 | not run (no survivor) |

## Best config per market (picked on 2018-2021) over 2012-2021: in-sample, optimistic

- XAUUSD: bias d1, grab not required, entry IFVG, confluences ≥ 3, stop swing, target 2R: 0.335 trades/wk, WR 50.3%, avg R -0.093 / -0.169, PF 0.823, max DD -28.746R, years + 3/10
- EURUSD: bias h4, grab required, entry OB, confluences ≥ 0, stop zone, target 2R: 0.645 trades/wk, WR 50.9%, avg R -0.089 / -0.170, PF 0.827, max DD -45.647R, years + 4/10
- GBPUSD: bias d1+h4, grab not required, entry IFVG, confluences ≥ 1, stop swing, target liq: 0.224 trades/wk, WR 50.9%, avg R -0.049 / -0.108, PF 0.903, max DD -14.681R, years + 5/10
- USDJPY: bias d1, grab not required, entry FVG, confluences ≥ 1, stop swing, target liq: 0.456 trades/wk, WR 46.2%, avg R -0.128 / -0.192, PF 0.765, max DD -35.342R, years + 3/10
- SPX500: bias h4, grab not required, entry ANY, confluences ≥ 1, stop zone, target liq: 0.307 trades/wk, WR 48.1%, avg R -0.114 / -0.244, PF 0.793, max DD -24.668R, years + 2/10

## Entry types: fixed baseline (D1+H4 bias, no grab, N=0, swing stop, 2R), OOS years 2016-2021

| Market | FVG | IFVG | OB | ANY |
|---|---|---|---|---|
| XAUUSD | 52 tr, WR 44.2%, -0.275R | 84 tr, WR 41.7%, -0.254R | 104 tr, WR 41.3%, -0.340R | 149 tr, WR 39.6%, -0.303R |
| EURUSD | 56 tr, WR 58.9%, -0.030R | 83 tr, WR 50.6%, -0.141R | 104 tr, WR 45.2%, -0.245R | 154 tr, WR 51.9%, -0.123R |
| GBPUSD | 62 tr, WR 54.8%, 0.065R | 100 tr, WR 51.0%, -0.014R | 107 tr, WR 46.7%, -0.136R | 165 tr, WR 47.9%, -0.079R |
| USDJPY | 59 tr, WR 40.7%, -0.328R | 78 tr, WR 35.9%, -0.377R | 114 tr, WR 43.9%, -0.231R | 151 tr, WR 43.0%, -0.242R |
| SPX500 | 22 tr, WR 72.7%, 0.441R | 46 tr, WR 47.8%, -0.110R | 52 tr, WR 42.3%, -0.184R | 79 tr, WR 50.6%, -0.046R |

## Confluence attribution, OOS years 2016-2021 (baseline trades split by whether each confluence was present)

Avg R x1 with / without the confluence (trade counts in brackets), ANY-zone entry:

| Market | ob_fvg | location | killzone | htf_fvg |
|---|---|---|---|---|
| XAUUSD | -0.088 (24) / -0.344 (125) | -0.337 (40) / -0.290 (109) | -0.312 (118) / -0.269 (31) | -0.380 (75) / -0.224 (74) |
| EURUSD | -0.040 (24) / -0.138 (130) | -0.212 (38) / -0.093 (116) | -0.160 (115) / -0.011 (39) | -0.138 (66) / -0.111 (88) |
| GBPUSD | 0.020 (40) / -0.111 (125) | -0.029 (42) / -0.097 (123) | -0.104 (131) / 0.015 (34) | 0.054 (74) / -0.187 (91) |
| USDJPY | -0.281 (36) / -0.229 (115) | -0.221 (37) / -0.248 (114) | -0.218 (112) / -0.311 (39) | -0.213 (67) / -0.264 (84) |
| SPX500 | -0.015 (9) / -0.050 (70) | 0.102 (25) / -0.115 (54) | -0.127 (59) / 0.190 (20) | 0.003 (38) / -0.093 (41) |

## Option attribution: mean OOS avg R (x1) across all configs using each option

| Option | XAUUSD | EURUSD | GBPUSD | USDJPY | SPX500 |
|---|---|---|---|---|---|
| bias=d1 | -0.251 | -0.153 | -0.188 | -0.338 | -0.224 |
| bias=h4 | -0.323 | -0.126 | -0.181 | -0.320 | -0.174 |
| bias=d1+h4 | -0.351 | -0.117 | -0.106 | -0.274 | -0.212 |
| grab=False | -0.296 | -0.128 | -0.139 | -0.297 | -0.163 |
| grab=True | -0.311 | -0.141 | -0.192 | -0.334 | -0.254 |
| entry=fvg | -0.306 | -0.049 | -0.132 | -0.348 | -0.089 |
| entry=ifvg | -0.271 | -0.192 | -0.158 | -0.388 | -0.130 |
| entry=ob | -0.333 | -0.153 | -0.209 | -0.244 | -0.276 |
| entry=any | -0.303 | -0.128 | -0.152 | -0.287 | -0.239 |
| N=0 | -0.287 | -0.110 | -0.184 | -0.312 | -0.175 |
| N=1 | -0.298 | -0.106 | -0.172 | -0.302 | -0.193 |
| N=2 | -0.309 | -0.160 | -0.153 | -0.326 | -0.251 |
| N=3 | -0.326 | -0.175 | -0.137 | -0.316 | -0.200 |
| stop=zone | -0.336 | -0.123 | -0.191 | -0.354 | -0.277 |
| stop=swing | -0.273 | -0.144 | -0.139 | -0.275 | -0.149 |
| target=2R | -0.283 | -0.133 | -0.143 | -0.317 | -0.227 |
| target=liq | -0.324 | -0.135 | -0.185 | -0.311 | -0.178 |

![OOS](ict_oos_cumR.png)

![attribution](ict_option_attribution.png)

## Verdict
- **No market is profitable out of sample.** Walk-forward OOS is -0.19 to -0.46R per trade at x1 and -0.25 to -0.49R at x1.5. Deflated Sharpe is 0.00 on all 5 markets, so no 2022+ check was run (no survivor). Even the best in-sample config per market is negative, positive in only 2-5 of 10 years.
- **Frequency is far below 1-2 a day.** Funnel for EURUSD, 2016-2021 (1,554 days):
  - 3,295 session/direction BOS setups with a zone;
  - 911 agree with the 4H trend (717 with daily; 250 with both);
  - 536 limit orders filled, about 1.7 trades a week.
  - The walk-forward picked tighter filters, so it took about 0.3 trades a week. The two-break trend rule gives a clear trend on only about half the days.
- **Costs** are 13-23% of risk (median), even with the 0.5×ATR(H1) stop floor.
- **What helped OOS (small and inconsistent):**
  - FVG entries beat OB entries on 4 of 5 markets. OB was the worst entry type on 3.
  - The stop beyond the swing beat the stop beyond the zone on 4 of 5.
  - OB+FVG overlap improved results on 4 of 5, but on small counts (9-40 trades).
- **What hurt:** requiring a liquidity grab (worse on all 5), and killzone timing (worse on 4 of 5). The higher confluence counts (N=2-3) didn't help on 4 of 5.
- **Small-sample curiosities, not significant:** SPX500 FVG entries, 22 trades at +0.44R. GBPUSD FVG, 62 trades at +0.07R.
