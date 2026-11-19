
## it1: MOM only became positive when it switched to 38%-pullback limit entries; the other three families had a small gross edge (+0.005..+0.022R) that market entries + costs (~0.09R) wiped out.

### Sleeves on their own (WF OOS 2016-2021)
| candidate | n | winners/wk | trades/wk | WR | R1 | R1.5 | PF1 | maxDD | yrs+ | yrs tot-R ≥ ref | keep? | distance to target |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mom pullback (frozen) (in portfolio) | 392 | 0.61 | 1.25 | 49% | +0.046 | +0.008 | 1.10 | -31.1 | 3/6 | - | eligible | 0.6 of 10 winners/wk at +0.046R |
| orb limit (38% retrace / retest of OR edge) | 936 | 1.25 | 2.99 | 42% | -0.129 | -0.151 | 0.75 | -137.7 | 0/6 | - | not eligible (<0 at 1x) | 1.3 of 10 winners/wk at -0.129R |
| asia limit (38% retrace / retest of range edge) | 1637 | 2.34 | 5.23 | 45% | -0.058 | -0.080 | 0.87 | -108.4 | 0/6 | - | not eligible (<0 at 1x) | 2.3 of 10 winners/wk at -0.058R |
| vwap fade limit (0.25 / 0.5 ATR better) | 1192 | 1.59 | 3.81 | 42% | -0.102 | -0.120 | 0.80 | -132.6 | 1/6 | - | not eligible (<0 at 1x) | 1.6 of 10 winners/wk at -0.102R |

### Portfolio candidates
| candidate | n | winners/wk | trades/wk | WR | R1 | R1.5 | PF1 | maxDD | yrs+ | yrs tot-R ≥ ref | keep? | distance to target |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reference (current best) | 392 | 0.61 | 1.25 | 49% | +0.046 | +0.008 | 1.10 | -31.1 | 3/6 | - | - | 0.6 of 10 winners/wk at +0.046R |
| MOM + every eligible limit sleeve | 0 | | | | | | | | | | | dropped as ineligible: orb limit (38% retrace / retest of OR edge), asia limit (38% retrace / retest of range edge), vwap fade limit (0.25 / 0.5 ATR better); nothing changes vs reference

Multiple testing: 28 candidates, 1057 config Sharpes in the cumulative count; BH-FDR(10%) significant: 0.
ITER it1 kept=None