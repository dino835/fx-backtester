
## it4: it1-3 diagnosis: the limit versions of ORB/VWAP/Asia are negative even before costs (fills come from failing breakouts), so only momentum has a gross edge. M15 MOM has +0.031R gross but -0.026R net with USDJPY/EURUSD/gold dragging; the k x 0.75 trigger raised avg R (+0.054) but USDJPY (-0.149) cost it the years test. Losses cluster in market cells that were already negative in the training years, so gate cells walk-forward instead of picking markets by hand.

### Sleeves on their own (WF OOS 2016-2021)
| candidate | n | winners/wk | trades/wk | WR | R1 | R1.5 | PF1 | maxDD | yrs+ | yrs tot-R ≥ ref | keep? | distance to target |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mom pullback (frozen) (in portfolio) | 392 | 0.61 | 1.25 | 49% | +0.046 | +0.008 | 1.10 | -31.1 | 3/6 | - | eligible | 0.6 of 10 winners/wk at +0.046R |
| mom pullback (frozen), WF market gate | 214 | 0.35 | 0.68 | 51% | +0.035 | +0.010 | 1.08 | -16.4 | 4/6 | - | eligible | 0.4 of 10 winners/wk at +0.035R |
| mom pullback k x 0.75, WF market gate | 290 | 0.46 | 0.93 | 50% | +0.046 | +0.022 | 1.11 | -21.7 | 4/6 | - | eligible | 0.5 of 10 winners/wk at +0.046R |
| mom15 pullback, WF market gate | 400 | 0.63 | 1.28 | 50% | +0.043 | +0.019 | 1.10 | -14.7 | 3/6 | - | eligible | 0.6 of 10 winners/wk at +0.043R |

### Portfolio candidates
| candidate | n | winners/wk | trades/wk | WR | R1 | R1.5 | PF1 | maxDD | yrs+ | yrs tot-R ≥ ref | keep? | distance to target |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reference (current best) | 392 | 0.61 | 1.25 | 49% | +0.046 | +0.008 | 1.10 | -31.1 | 3/6 | - | - | 0.6 of 10 winners/wk at +0.046R |
| gated frozen M5 MOM + gated M15 MOM | 614 | 0.98 | 1.96 | 50% | +0.040 | +0.016 | 1.09 | -25.7 | 3/6 | 4 | True | 1.0 of 10 winners/wk at +0.040R |
| gated k x 0.75 M5 MOM + gated M15 MOM | 690 | 1.09 | 2.20 | 50% | +0.044 | +0.020 | 1.10 | -30.1 | 3/6 | 4 | True | 1.1 of 10 winners/wk at +0.044R |

Daily-R correlation (gated frozen M5 MOM + gated M15 MOM):

|                                       |   mom pullback (frozen), WF market gate |   mom15 pullback, WF market gate |
|:--------------------------------------|----------------------------------------:|---------------------------------:|
| mom pullback (frozen), WF market gate |                                    1    |                             0.06 |
| mom15 pullback, WF market gate        |                                    0.06 |                             1    |

Daily-R correlation (gated k x 0.75 M5 MOM + gated M15 MOM):

|                                       |   mom pullback k x 0.75, WF market gate |   mom15 pullback, WF market gate |
|:--------------------------------------|----------------------------------------:|---------------------------------:|
| mom pullback k x 0.75, WF market gate |                                    1    |                             0.04 |
| mom15 pullback, WF market gate        |                                    0.04 |                             1    |

Multiple testing: 38 candidates, 1124 config Sharpes in the cumulative count; BH-FDR(10%) significant: 0.
ITER it4 kept=gated k x 0.75 M5 MOM + gated M15 MOM