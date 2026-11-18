# Round 4: new strategy research (tuning window only, hold-out untouched)

Families (liquidity sweep at the core; M5 bars, signal on bar close, entry at next bar open, no look-ahead):  
  fade_hour  - first sweep of the PRIOR CLOCK HOUR high/low that closes back inside -> fade (mean reversion)  
  fade_asia  - same on the Asian range (NY 19:00-02:00), traded NY 02:00-17:00  
  fade_pd    - same on the previous trading day's high/low  
  disp_hour  - sweep of prior-hour level, then within 6 bars a displacement bar (body >= 0.8 ATR) closing back inside -> go with it  
  disp_asia  - same on the Asian range  
  brk_hour   - contrast (no sweep): first close beyond prior-hour level with body >= 0.8 ATR -> breakout continuation  
Targets 1R/1.5R/2R or session TWAP (fades); time stop 3h; stop beyond the sweep extreme +0.1 ATR (min 0.5 ATR);  
skip if round-trip cost > 25% of risk.  
Confluences from research/confluences.yaml: TWAP 1.5-sigma stretch, killzone (NY 02-05, 07-11:30), RSI(2) 10/90, TWAP+killzone.  
Costs: bar spread (bid/ask), slippage, commission from config/instruments.yaml; x1.5 stress = same signals, 1.5x costs.  
Conservative fills: stop and target in the same bar -> stop. One position at a time, max 6 trades/day.  
Walk-forward 4y train / 1y test; score = mean R - 1 SE (>=100 train trades). Selection A = best score; selection B = best score  
among configs with train trades/day >= 1.0 (the frequency target).

162 configs per instrument. OOS = stitched walk-forward test years 2016-2021 (BTC 2018-2021).


## Selection A: best score, any frequency

| Inst | Trades | Trades/day | Days with trade | Win rate | PF x1 | PF x1.5 | Exp R x1 | Exp R x1.5 | Max DD (R) | Deflated SR |
|---|---|---|---|---|---|---|---|---|---|---|
| EURUSD | 496 | 0.317 | 26.6% | 35.5% | 0.766 | 0.659 | -0.155 | -0.241 | -85.706 | 0.000 |
| GBPUSD | 2501 | 1.597 | 80.2% | 42.1% | 0.763 | 0.655 | -0.137 | -0.213 | -353.816 | 0.000 |
| USDJPY | 662 | 0.423 | 27.5% | 38.4% | 0.709 | 0.605 | -0.170 | -0.246 | -117.023 | 0.000 |
| XAUUSD | 519 | 0.331 | 23.2% | 34.9% | 0.644 | 0.530 | -0.228 | -0.317 | -119.359 | 0.000 |
| SPX500 | 1544 | 0.986 | 41.7% | 38.3% | 0.830 | 0.756 | -0.103 | -0.153 | -158.651 | 0.000 |
| BTCUSD | 327 | 0.313 | 26.1% | 42.8% | 0.694 | 0.546 | -0.142 | -0.232 | -56.976 | 0.000 |

## Selection B: frequency target (train >= 1 trade/day)

| Inst | Trades | Trades/day | Days with trade | Win rate | PF x1 | PF x1.5 | Exp R x1 | Exp R x1.5 | Max DD (R) | Deflated SR |
|---|---|---|---|---|---|---|---|---|---|---|
| EURUSD | 3340 | 2.133 | 89.9% | 38.1% | 0.706 | 0.613 | -0.180 | -0.251 | -615.792 | 0.000 |
| GBPUSD | 2501 | 1.597 | 80.2% | 42.1% | 0.763 | 0.655 | -0.137 | -0.213 | -353.816 | 0.000 |
| USDJPY | 2097 | 1.339 | 62.3% | 38.9% | 0.692 | 0.581 | -0.168 | -0.245 | -356.801 | 0.000 |
| XAUUSD | 2813 | 1.796 | 73.1% | 41.7% | 0.707 | 0.601 | -0.154 | -0.224 | -436.830 | 0.000 |
| SPX500 | 2002 | 1.278 | 42.7% | 37.4% | 0.854 | 0.774 | -0.090 | -0.144 | -184.298 | 0.000 |
| BTCUSD | 689 | 0.659 | 37.1% | 42.1% | 0.696 | 0.565 | -0.145 | -0.229 | -100.140 | 0.000 |

## In-sample frontier per family (whole tuning window, optimistic): most frequent config still positive at x1.5

| Inst | fade_hour | fade_asia | fade_pd | disp_hour | disp_asia | brk_hour |
|---|---|---|---|---|---|---|
| EURUSD | none (max 0.93/d) | none (max 0.11/d) | none (max 0.11/d) | none (max 3.08/d) | none (max 0.41/d) | none (max 3.34/d) |
| GBPUSD | none (max 0.49/d) | none (max 0.06/d) | none (max 0.07/d) | none (max 2.24/d) | none (max 0.31/d) | none (max 2.10/d) |
| USDJPY | none (max 0.30/d) | none (max 0.04/d) | none (max 0.04/d) | none (max 1.51/d) | none (max 0.16/d) | none (max 1.56/d) |
| XAUUSD | 0.06/d @ +0.007R | none (max 0.09/d) | none (max 0.10/d) | none (max 2.10/d) | none (max 0.27/d) | none (max 2.22/d) |
| SPX500 | none (max 0.43/d) | none (max 0.04/d) | none (max 0.04/d) | none (max 1.46/d) | none (max 0.17/d) | none (max 1.50/d) |
| BTCUSD | none (max 0.23/d) | none (max 0.03/d) | none (max 0.04/d) | none (max 0.95/d) | none (max 0.11/d) | none (max 0.93/d) |

## Walk-forward picks (selection B)

- EURUSD: 2016: disp_hour|2R|none|active; 2017: disp_hour|2R|none|active; 2018: disp_hour|2R|none|active; 2019: disp_hour|1R|none|active; 2020: disp_hour|1R|kz|active; 2021: disp_hour|1.5R|kz|active
- GBPUSD: 2016: brk_hour|1R|none|active; 2017: disp_hour|1R|kz|active; 2018: disp_hour|1R|kz|active; 2019: disp_hour|2R|kz|active; 2020: disp_hour|2R|kz|active; 2021: disp_hour|2R|kz|active
- USDJPY: 2016: disp_hour|1.5R|none|all; 2017: disp_hour|1.5R|none|all; 2018: disp_hour|2R|none|all; 2019: disp_hour|1R|none|active; 2020: disp_hour|1R|none|active; 2021: disp_hour|1R|none|all
- XAUUSD: 2016: disp_hour|2R|kz|active; 2017: disp_hour|2R|kz|active; 2018: disp_hour|2R|none|all; 2019: disp_hour|1R|none|active; 2020: disp_hour|1R|none|all; 2021: disp_hour|1R|none|all
- SPX500: 2016: None; 2017: None; 2018: None; 2019: brk_hour|1R|none|all; 2020: brk_hour|2R|none|active; 2021: brk_hour|2R|none|active
- BTCUSD: 2018: None; 2019: brk_hour|1.5R|none|all; 2020: brk_hour|1R|none|all; 2021: disp_hour|1R|none|all

![OOS](round4_research_oos_cumR.png)

## Verdict
- **1-2 profitable trades per pair per day is not achievable** with these sweep-based intraday families once realistic costs are applied. Frequency is easy: displacement-after-sweep and prior-hour breakouts give 1.3-2.1 trades/day. But every walk-forward OOS result is negative, at -0.09 to -0.18R at x1 and -0.14 to -0.25R at x1.5. Deflated Sharpe is 0.00 everywhere.
- Even in-sample, with the whole tuning window, only one of 972 config/instrument cells stays positive at x1.5: XAUUSD fade_hour, at 0.06 trades/day and +0.007R.
- The cause is that M5-scale stops are only a few spreads wide. Costs take 0.1-0.2R per trade, and a raw win rate of 35-43% at 1-2R targets has no edge left to pay for them. Fades of prior-hour sweeps lose least before costs, but there are too few of them once the cost filter is applied.
- Best candidate, for the record only (not tradeable): SPX500 frequency-constrained (selection B). 1.28 trades/day, win rate 37.4%, PF 0.77 at x1.5, -0.144R at x1.5.
