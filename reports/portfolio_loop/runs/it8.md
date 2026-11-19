
## it8: only momentum has a gross edge; more markets is the cleanest way to add trades without loosening the rule. The walk-forward gate decides per market per year.

### Sleeves on their own (WF OOS 2016-2021)
| candidate | n | winners/wk | trades/wk | WR | R1 | R1.5 | PF1 | maxDD | yrs+ | yrs tot-R ≥ ref | keep? | distance to target |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mom pullback k x 0.75, WF market gate (in portfolio) | 290 | 0.46 | 0.93 | 50% | +0.046 | +0.022 | 1.11 | -21.7 | 4/6 | - | eligible | 0.5 of 10 winners/wk at +0.046R |
| mom15 pullback, WF market gate (in portfolio) | 400 | 0.63 | 1.28 | 50% | +0.043 | +0.019 | 1.10 | -14.7 | 3/6 | - | eligible | 0.6 of 10 winners/wk at +0.043R |
| mom pullback k x 0.75, WF market gate [10 mkts] | 1497 | 2.08 | 4.78 | 43% | +0.038 | +0.018 | 1.08 | -41.6 | 3/6 | - | eligible | 2.1 of 10 winners/wk at +0.038R |
| mom15 pullback, WF market gate [10 mkts] | 677 | 1.01 | 2.16 | 47% | -0.003 | -0.021 | 0.99 | -43.5 | 4/6 | - | not eligible (<0 at 1x) | 1.0 of 10 winners/wk at -0.003R |

### Portfolio candidates
| candidate | n | winners/wk | trades/wk | WR | R1 | R1.5 | PF1 | maxDD | yrs+ | yrs tot-R ≥ ref | keep? | distance to target |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reference (current best) | 690 | 1.09 | 2.20 | 50% | +0.044 | +0.020 | 1.10 | -30.1 | 3/6 | - | - | 1.1 of 10 winners/wk at +0.044R |
| momentum sleeves on 10 markets | 1497 | 2.08 | 4.78 | 43% | +0.038 | +0.018 | 1.08 | -41.6 | 3/6 | 3 | False | 2.1 of 10 winners/wk at +0.038R | dropped as ineligible: mom15 pullback, WF market gate [10 mkts]

Multiple testing: 47 candidates, 1130 config Sharpes in the cumulative count; BH-FDR(10%) significant: 0.
ITER it8 kept=None