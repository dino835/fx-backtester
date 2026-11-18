# Session Sweep - Round 3 (tuning window only; 2022+ hold-out locked and untouched)

Sweep core + researched confluences (`research/confluences.yaml`) + extra setups. Per instrument, forward stepwise selection
(one switch per step, max 4 steps, score = mean R − 1 SE, ≥30 train trades) inside each rolling 4y-train / 1y-test
walk-forward window. Costs x1, with x1.5 stress (same trades). Numbers below are **out-of-sample test years only**.

## Headline (walk-forward OOS)

| Instrument   | Test yrs   |   Trades |   Trades/day | Days with ≥1 trade   | Win rate   |   PF |   Exp R x1 |   Exp R x1.5 |   Max DD (R) |   Sum R |   Winning trades/day |
|:-------------|:-----------|---------:|-------------:|:---------------------|:-----------|-----:|-----------:|-------------:|-------------:|--------:|---------------------:|
| EURUSD       | 2016-2021  |      116 |         0.07 | 7.4%                 | 50.9%      | 1.04 |      0.018 |       -0.059 |        -12.7 |     2.1 |                 0.04 |
| GBPUSD       | 2016-2021  |       55 |         0.04 | 3.5%                 | 43.6%      | 0.77 |     -0.109 |       -0.154 |        -10.4 |    -6   |                 0.02 |
| USDJPY       | 2016-2021  |       65 |         0.04 | 4.2%                 | 43.1%      | 0.71 |     -0.149 |       -0.173 |        -11.6 |    -9.7 |                 0.02 |
| XAUUSD       | 2016-2021  |       80 |         0.05 | 5.0%                 | 51.2%      | 0.98 |     -0.008 |       -0.034 |         -8.3 |    -0.6 |                 0.03 |
| SPX500       | 2016-2021  |      128 |         0.08 | 8.0%                 | 46.9%      | 1.13 |      0.065 |        0.042 |        -15.1 |     8.3 |                 0.04 |
| BTCUSD       | 2018-2021  |       15 |         0.01 | 1.3%                 | 60.0%      | 2.46 |      0.446 |        0.399 |         -4.4 |     6.7 |                 0.01 |

**Profitable OOS at x1 and x1.5:** SPX500, BTCUSD. **Not profitable:** EURUSD, GBPUSD, USDJPY, XAUUSD.
Target: 1-2 profitable trades/pair/day.

![OOS cumulative R](round3_oos_cumR.png)

## R1 vs R2 vs R3 (same OOS years, loose track)

| Instrument   | R1 n / tpd / WR / exp       | R2 n / tpd / WR / exp      | R3 n / tpd / WR / exp      | PF R1 / R2 / R3    | Max DD R1 / R2 / R3 (R)   |
|:-------------|:----------------------------|:---------------------------|:---------------------------|:-------------------|:--------------------------|
| EURUSD       | 183 / 0.12 / 37.2% / -0.271 | 61 / 0.04 / 54.1% / -0.149 | 116 / 0.07 / 50.9% / 0.018 | 0.56 / 0.66 / 1.04 | -49.6 / -12.2 / -12.7     |
| GBPUSD       | 131 / 0.08 / 45.8% / -0.115 | 84 / 0.05 / 51.2% / -0.047 | 55 / 0.04 / 43.6% / -0.109 | 0.78 / 0.89 / 0.77 | -19.5 / -7.5 / -10.4      |
| USDJPY       | 48 / 0.03 / 37.5% / -0.117  | 49 / 0.03 / 40.8% / -0.186 | 65 / 0.04 / 43.1% / -0.149 | 0.79 / 0.65 / 0.71 | -11.8 / -13.3 / -11.6     |
| XAUUSD       | 111 / 0.07 / 51.4% / -0.015 | 93 / 0.06 / 54.8% / 0.059  | 80 / 0.05 / 51.2% / -0.008 | 0.97 / 1.15 / 0.98 | -9.6 / -6.9 / -8.3        |
| SPX500       | 82 / 0.05 / 47.6% / 0.145   | 62 / 0.04 / 45.2% / 0.020  | 128 / 0.08 / 46.9% / 0.065 | 1.27 / 1.04 / 1.13 | -7.0 / -5.4 / -15.1       |
| BTCUSD       | 10 / 0.01 / 80.0% / 0.978   | 6 / 0.01 / 33.3% / -0.278  | 15 / 0.01 / 60.0% / 0.446  | 8.61 / 0.24 / 2.46 | -1.1 / -2.2 / -4.4        |

![R1 vs R2 vs R3](round3_vs_r1_r2.png)

## Base (round-2 carry candidates, no round-3 moves), OOS

| Instrument   | Base config                   |   Trades |   Trades/day | WR    |   PF |   Exp x1 |   Exp x1.5 |   Max DD (R) |
|:-------------|:------------------------------|---------:|-------------:|:------|-----:|---------:|-----------:|-------------:|
| EURUSD       | sess=both, exit=r1.5, stop=r2 |      199 |         0.13 | 48.7% | 0.77 |   -0.113 |     -0.14  |        -25.2 |
| GBPUSD       | sess=ny, exit=r1.5, stop=r1   |       74 |         0.05 | 51.4% | 0.94 |   -0.024 |     -0.051 |        -11.2 |
| USDJPY       | sess=both, exit=r1.5, stop=r2 |       84 |         0.05 | 39.3% | 0.68 |   -0.151 |     -0.177 |        -16   |
| XAUUSD       | sess=both, exit=r2, stop=r1   |      129 |         0.08 | 55.0% | 1.2  |    0.077 |      0.036 |         -6.9 |
| SPX500       | sess=both, exit=spec, stop=r1 |       82 |         0.05 | 47.6% | 1.27 |    0.145 |      0.12  |         -7   |
| BTCUSD       | sess=both, exit=spec, stop=r1 |       10 |         0.01 | 80.0% | 8.61 |    0.978 |      0.982 |         -1.1 |

## Which moves helped (single move vs base, walk-forward per move, all instruments)

| Move            | Group             |   Instruments |   Helped OOS (>+0.01R) |   Hurt OOS (<-0.01R) |   Mean Δ OOS exp |   Trade count vs base (IS, median x) |
|:----------------|:------------------|--------------:|-----------------------:|---------------------:|-----------------:|-------------------------------------:|
| f_twap=2        | confluence filter |             6 |                      3 |                    0 |            0.019 |                                 0.79 |
| exit=mid        | exit/stop         |             6 |                      2 |                    0 |            0.011 |                                 0.52 |
| f_adr=late      | confluence filter |             6 |                      2 |                    1 |            0.01  |                                 0.79 |
| trigger=orb     | setup generation  |             6 |                      2 |                    1 |            0.01  |                                 0.49 |
| h4=True         | confluence filter |             6 |                      1 |                    0 |            0.004 |                                 0.55 |
| f_kz=sb         | confluence filter |             6 |                      1 |                    0 |            0.004 |                                 0.3  |
| f_kz=main       | confluence filter |             6 |                      1 |                    0 |            0.002 |                                 0.44 |
| closes=1        | confluence filter |             6 |                      0 |                    0 |            0.001 |                                 0.36 |
| sess=ny         | setup generation  |             5 |                      0 |                    0 |            0.001 |                                 0.65 |
| lv_pd=True      | setup generation  |             6 |                      2 |                    1 |            0.001 |                                 1.24 |
| closes=2        | confluence filter |             6 |                      2 |                    1 |            0.001 |                                 0.46 |
| bias=soft       | setup generation  |             6 |                      0 |                    0 |           -0     |                                 1.01 |
| stop=r2         | exit/stop         |             4 |                      1 |                    1 |           -0     |                                 1.16 |
| f_ote=half      | confluence filter |             6 |                      0 |                    0 |            0     |                                 0.04 |
| f_ote=band      | confluence filter |             6 |                      0 |                    0 |            0     |                                 0    |
| news=off        | confluence filter |             6 |                      0 |                    0 |            0     |                                 1.02 |
| exit=spec       | exit/stop         |             4 |                      0 |                    0 |            0     |                                 0.84 |
| stop=r1         | exit/stop         |             2 |                      0 |                    0 |            0     |                                 0.89 |
| f_rsi=rsi2      | confluence filter |             6 |                      0 |                    0 |           -0     |                                 0.26 |
| f_rsi=rsi4      | confluence filter |             6 |                      0 |                    0 |           -0.001 |                                 0.32 |
| lv_nbar=True    | setup generation  |             6 |                      0 |                    1 |           -0.002 |                                 1.03 |
| f_adr=exh       | confluence filter |             6 |                      0 |                    1 |           -0.002 |                                 0.36 |
| f_twap=1.5      | confluence filter |             6 |                      0 |                    1 |           -0.003 |                                 0.89 |
| lv_round=True   | setup generation  |             6 |                      2 |                    2 |           -0.008 |                                 1.44 |
| exit=r2         | exit/stop         |             5 |                      1 |                    1 |           -0.01  |                                 1.02 |
| lv_orb=True     | setup generation  |             6 |                      1 |                    4 |           -0.015 |                                 1.46 |
| trigger=pin     | setup generation  |             6 |                      1 |                    2 |           -0.015 |                                 0.33 |
| exit=r1.5       | exit/stop         |             3 |                      0 |                    1 |           -0.016 |                                 1.04 |
| trigger=reclaim | setup generation  |             6 |                      0 |                    3 |           -0.02  |                                 1.26 |
| f_smt=True      | confluence filter |             2 |                      0 |                    1 |           -0.022 |                                 0.46 |
| sess=both       | setup generation  |             1 |                      0 |                    1 |           -0.029 |                                 2.04 |
| setups=3        | setup generation  |             6 |                      0 |                    3 |           -0.047 |                                 1.73 |
| trigger=3bar    | setup generation  |             6 |                      0 |                    4 |           -0.06  |                                 1.89 |
| bias=none       | setup generation  |             6 |                      2 |                    4 |           -0.1   |                                 1.9  |

## Overfitting

| Instrument   |   Variants evaluated | Carry-forward changes vs base                 | Carry IS n / WR / exp   |   Carry IS exp x1.5 |   WF-OOS exp |   Deflated SR prob. |
|:-------------|---------------------:|:----------------------------------------------|:------------------------|--------------------:|-------------:|--------------------:|
| EURUSD       |                  415 | bias=none, f_kz=main, f_rsi=rsi2, lv_orb=True | 77 / 54.5% / 0.028      |              -0.002 |        0.018 |                0.01 |
| GBPUSD       |                  460 | exit=mid, f_twap=2, stop=r2                   | 73 / 57.5% / 0.017      |              -0.039 |       -0.109 |                0.01 |
| USDJPY       |                  403 | lv_pd=True, stop=r1                           | 129 / 43.4% / -0.114    |              -0.186 |       -0.149 |                0    |
| XAUUSD       |                  418 | lv_orb=True, lv_pd=True, trigger=orb          | 60 / 63.3% / 0.230      |               0.141 |       -0.008 |                0.2  |
| SPX500       |                  418 | f_adr=late, f_twap=2, stop=r2                 | 68 / 63.2% / 0.464      |               0.445 |        0.065 |                0.54 |
| BTCUSD       |                  112 | (none)                                        | 27 / 59.3% / 0.237      |               0.186 |        0.446 |                0.43 |

Deflated SR = probability that the carry-forward config's per-trade Sharpe is > 0 after the number of variants evaluated (≥0.95 would be credible).

## M1 entries (ablation: base and carry-forward re-run on M1 bars)

| Instrument   | base_M5 (OOS yrs) n / WR / exp   | base_M1 (OOS yrs) n / WR / exp   | carry_M5 (OOS yrs) n / WR / exp   | carry_M1 (OOS yrs) n / WR / exp   |
|:-------------|:---------------------------------|:---------------------------------|:----------------------------------|:----------------------------------|
| EURUSD       | 199 / 48.7% / -0.113             | 229 / 40.6% / -0.254             | 42 / 71.4% / 0.420                | 81 / 49.4% / -0.061               |
| GBPUSD       | 74 / 51.4% / -0.024              | 64 / 37.5% / -0.302              | 45 / 64.4% / 0.189                | 62 / 43.5% / -0.186               |
| USDJPY       | 84 / 39.3% / -0.151              | 77 / 44.2% / -0.104              | 76 / 42.1% / -0.112               | 87 / 44.8% / -0.105               |
| XAUUSD       | 129 / 55.0% / 0.077              | 137 / 49.6% / -0.031             | 47 / 66.0% / 0.275                | 38 / 55.3% / 0.038                |
| SPX500       | 82 / 47.6% / 0.145               | 95 / 27.4% / -0.229              | 61 / 62.3% / 0.436                | 64 / 31.2% / -0.116               |
| BTCUSD       | 10 / 80.0% / 0.978               | 10 / 60.0% / 0.325               | 10 / 80.0% / 0.978                | 10 / 60.0% / 0.325                |

Per-instrument details (selection path per window, single-move tables, carry-forward reports with equity PNGs and breakdowns by
year/session/regime/direction/exit): `round3_results.json`, `round3/`.

## Key findings
- Frequency target missed by a wide margin. The best result is 0.08 trades/day (SPX); the target is 1-2 per pair per day. Moves that add frequency (bias=none, 3-bar trigger, re-arming with setups=3, reclaim trigger, ORB levels) multiply trade count by about 1.3-1.9x but **hurt OOS expectancy** on most instruments.
- The filters that helped (small effects): TWAP extension at 2 sigma (3 of 6 instruments helped, none hurt), the mid exit, the late-session ADR cap, and the failed-ORB trigger. OTE, RSI and SMT did nothing useful or hurt.
- M1 entries are worse than M5 on every instrument except USDJPY.
- Deflated Sharpe is 0.01-0.54 with 112-460 variants per instrument, so no result is significant after multiple-testing correction.
- Not profitable OOS: GBPUSD, USDJPY and XAUUSD (R3 stepwise). EURUSD is only break-even (+0.018R at 1x, -0.059R at 1.5x). SPX is marginal (+0.065R at 1x, +0.042R at 1.5x). BTC is positive but has only 15 trades.

## Round-4 recommendation (final)
Stop chasing frequency with this core. Freeze simple configs for XAUUSD (R2 base) and SPX500 (R3 base or carry), plus BTC as a watch-only. Drop USDJPY and GBPUSD. Unlock the 2022+ hold-out **once**, only with boss's approval, to test those frozen configs. A 1-2 trades/day target would need a different strategy family.
