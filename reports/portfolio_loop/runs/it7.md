
## it7: test whether the cap, rather than the edge, is what limits frequency on the higher-TF sleeves.

### Sleeves on their own (WF OOS 2016-2021)
| candidate | n | winners/wk | trades/wk | WR | R1 | R1.5 | PF1 | maxDD | yrs+ | yrs tot-R ≥ ref | keep? | distance to target |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mom pullback k x 0.75, WF market gate (in portfolio) | 290 | 0.46 | 0.93 | 50% | +0.046 | +0.022 | 1.11 | -21.7 | 4/6 | - | eligible | 0.5 of 10 winners/wk at +0.046R |
| mom15 pullback, WF market gate (in portfolio) | 400 | 0.63 | 1.28 | 50% | +0.043 | +0.019 | 1.10 | -14.7 | 3/6 | - | eligible | 0.6 of 10 winners/wk at +0.043R |
| mom15 pullback, WF market gate [cap 12.5%] | 171 | 0.26 | 0.55 | 47% | -0.003 | -0.035 | 0.99 | -13.3 | 2/6 | - | not eligible (<0 at 1x) | 0.3 of 10 winners/wk at -0.003R |

### Portfolio candidates
| candidate | n | winners/wk | trades/wk | WR | R1 | R1.5 | PF1 | maxDD | yrs+ | yrs tot-R ≥ ref | keep? | distance to target |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reference (current best) | 690 | 1.09 | 2.20 | 50% | +0.044 | +0.020 | 1.10 | -30.1 | 3/6 | - | - | 1.1 of 10 winners/wk at +0.044R |
| 12.5% cap on M15/M30 | 290 | 0.46 | 0.93 | 50% | +0.046 | +0.022 | 1.11 | -21.7 | 4/6 | 3 | False | 0.5 of 10 winners/wk at +0.046R | dropped as ineligible: mom15 pullback, WF market gate [cap 12.5%]

Multiple testing: 44 candidates, 1128 config Sharpes in the cumulative count; BH-FDR(10%) significant: 0.
ITER it7 kept=None