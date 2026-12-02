# E3-B refinements — results (zero cost)

Pre-registration: `reports/e3_refine/PREREG.md` (commit 527d382, before any code or run). Engine: `scripts/e3_refine.py`, `fxbt/signals/e3_refine.py`. Direction filter unchanged (D1 EMA50/200).

## OOS 2016–2021 (walk-forward, 4y train → 1y test)

| Book | Setting | Trades | /day | WR | R/trade | PF | Max DD (R) | Yrs+ | p | BH q | Holds | Yearly picks |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| BASE | frozen E3-B | 2508 | 1.60 | 43.1% | +0.058 | 1.15 | -33.6 | 6/6 | – | – | – | – |
| F1 | rej_only/bos_only | 2376 | 1.52 | 43.6% | +0.066 | 1.17 | -32.2 | 6/6 | 0.022 | 0.106 | yes | rej_only |
| F2 | wait1/wait1_conf | 2029 | 1.30 | 39.2% | +0.295 | 1.78 | -55.8 | 3/6 | 0.274 | 0.439 | no | wait1, wait1_conf |
| F3 | lim25/lim50 | 1623 | 1.04 | 38.0% | +0.126 | 1.23 | -33.6 | 5/6 | 0.061 | 0.159 | yes | lim50 |
| F4 | stop10/stop25 | 2516 | 1.61 | 42.6% | +0.064 | 1.16 | -33.9 | 6/6 | 0.033 | 0.106 | yes | stop10 |
| F5 | tp1.5/tp2/tp3 | 2510 | 1.60 | 43.4% | +0.063 | 1.17 | -23.4 | 6/6 | 0.371 | 0.439 | yes | tp3 |
| F6 | part1/part1.5 | 2508 | 1.60 | 46.5% | +0.051 | 1.14 | -27.4 | 6/6 | 0.752 | 0.752 | no | part1, part1.5 |
| F7 | trail2/trail4 | 2500 | 1.60 | 40.6% | +0.068 | 1.16 | -58.9 | 5/6 | 0.370 | 0.439 | no | trail2, trail4 |
| F8 | noLN/noAS/perpair | 1827 | 1.17 | 44.9% | +0.090 | 1.24 | -24.8 | 6/6 | 0.025 | 0.106 | yes | perpair |
| F9 | cut30/cut60 | 2496 | 1.59 | 43.1% | +0.059 | 1.16 | -33.8 | 6/6 | 0.190 | 0.412 | yes | cut30 |
| F10 | ea_le1.0/ea_le1.5/ea_ge0.5 | 1412 | 0.90 | 44.2% | +0.103 | 1.24 | -28.7 | 6/6 | 0.024 | 0.106 | yes | ea_le1.0, ea_le1.5 |
| F11 | news30/news60 | 2192 | 1.40 | 43.0% | +0.055 | 1.14 | -32.4 | 5/6 | 0.623 | 0.675 | no | news30, news60 |
| F12 | cap1/cap2/sess1 | 2110 | 1.35 | 42.5% | +0.061 | 1.16 | -37.1 | 6/6 | 0.365 | 0.439 | yes | cap1, sess1 |
| COMBO | top-2 by train | 1197 | 0.76 | 39.7% | +0.092 | 1.19 | -27.2 | 4/6 | 0.222 | 0.412 | no | lim50+perpair, perpair+ea_le1.0, perpair+lim50, perpair+wait1 |

Held (all four rules): F3, F10, F8, F1, F4, F5, F12, F9. **None is significant after BH (best q = 0.106; pick F3 p = 0.061, q = 0.159).**
Per pre-registered rule (no q<0.10 → highest OOS R/trade among held): **pick = F3 `lim50`** (chosen in all 6 train windows).

### Every fixed setting, OOS 2016–2021 (for transparency; `perpair` is train-dependent, see F8)

| Book | Setting | Trades | /day | WR | R/trade | PF | Max DD (R) | Yrs+ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| rej_only | fixed | 2376 | 1.52 | 43.6% | +0.066 | 1.17 | -32.2 | 6/6 |
| bos_only | fixed | 146 | 0.09 | 34.2% | -0.066 | 0.78 | -12.5 | 2/6 |
| wait1 | fixed | 2152 | 1.37 | 39.3% | +0.294 | 1.76 | -72.2 | 4/6 |
| wait1_conf | fixed | 1330 | 0.85 | 39.5% | +0.006 | 1.02 | -33.1 | 4/6 |
| lim25 | fixed | 2049 | 1.31 | 42.1% | +0.033 | 1.07 | -48.4 | 4/6 |
| lim50 | fixed | 1623 | 1.04 | 38.0% | +0.126 | 1.23 | -33.6 | 5/6 |
| stop10 | fixed | 2516 | 1.61 | 42.6% | +0.064 | 1.16 | -33.9 | 6/6 |
| stop25 | fixed | 2499 | 1.60 | 43.9% | +0.048 | 1.13 | -31.9 | 6/6 |
| tp1.5 | fixed | 2521 | 1.61 | 45.7% | +0.045 | 1.12 | -20.5 | 6/6 |
| tp2 | fixed | 2516 | 1.61 | 44.4% | +0.053 | 1.14 | -22.9 | 6/6 |
| tp3 | fixed | 2510 | 1.60 | 43.4% | +0.063 | 1.17 | -23.4 | 6/6 |
| part1 | fixed | 2509 | 1.60 | 50.0% | +0.049 | 1.14 | -23.6 | 6/6 |
| part1.5 | fixed | 2508 | 1.60 | 45.8% | +0.050 | 1.14 | -27.4 | 6/6 |
| trail2 | fixed | 2510 | 1.60 | 48.1% | +0.054 | 1.15 | -31.9 | 5/6 |
| trail4 | fixed | 2496 | 1.59 | 35.9% | +0.043 | 1.09 | -58.9 | 3/6 |
| noLN | fixed | 1673 | 1.07 | 46.1% | +0.097 | 1.25 | -20.4 | 6/6 |
| noAS | fixed | 1687 | 1.08 | 40.9% | +0.027 | 1.07 | -39.0 | 4/6 |
| cut30 | fixed | 2496 | 1.59 | 43.1% | +0.059 | 1.16 | -33.8 | 6/6 |
| cut60 | fixed | 2473 | 1.58 | 42.9% | +0.055 | 1.14 | -38.7 | 5/6 |
| ea_le1.0 | fixed | 1279 | 0.82 | 43.9% | +0.101 | 1.23 | -22.5 | 6/6 |
| ea_le1.5 | fixed | 2079 | 1.33 | 44.8% | +0.087 | 1.22 | -28.7 | 5/6 |
| ea_ge0.5 | fixed | 2414 | 1.54 | 43.2% | +0.055 | 1.15 | -34.2 | 5/6 |
| news30 | fixed | 2261 | 1.44 | 43.0% | +0.052 | 1.14 | -32.4 | 5/6 |
| news60 | fixed | 2183 | 1.39 | 43.0% | +0.054 | 1.14 | -32.4 | 5/6 |
| cap1 | fixed | 1938 | 1.24 | 42.6% | +0.064 | 1.17 | -37.1 | 6/6 |
| cap2 | fixed | 2414 | 1.54 | 42.9% | +0.066 | 1.17 | -34.2 | 6/6 |
| sess1 | fixed | 2289 | 1.46 | 42.9% | +0.071 | 1.19 | -36.4 | 6/6 |

## Previously seen 2022-01-01 → 2026-11-13 (frozen 2021 picks; access logged)

| Book | Setting | Trades | /day | WR | R/trade | PF | Max DD (R) | Yrs+ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| BASE | d1_ema | 2055 | 1.62 | 43.1% | +0.094 | 1.24 | -28.5 | 5/5 |
| F1 | rej_only | 1937 | 1.53 | 43.7% | +0.104 | 1.26 | -28.6 | 5/5 |
| F2 | wait1 | 1738 | 1.37 | 39.4% | +0.136 | 1.35 | -27.0 | 5/5 |
| F3 | lim50 | 1316 | 1.04 | 36.7% | +0.148 | 1.27 | -47.9 | 5/5 |
| F4 | stop10 | 2062 | 1.62 | 42.7% | +0.101 | 1.25 | -29.3 | 4/5 |
| F5 | tp3 | 2056 | 1.62 | 43.5% | +0.072 | 1.18 | -21.3 | 5/5 |
| F6 | part1.5 | 2055 | 1.62 | 46.2% | +0.066 | 1.17 | -21.3 | 5/5 |
| F7 | trail2 | 2058 | 1.62 | 48.0% | +0.052 | 1.14 | -30.5 | 5/5 |
| F8 | perpair | 1431 | 1.13 | 43.7% | +0.088 | 1.22 | -21.5 | 5/5 |
| F9 | cut30 | 2048 | 1.61 | 43.1% | +0.094 | 1.24 | -28.5 | 5/5 |
| F10 | ea_le1.5 | 1760 | 1.39 | 44.5% | +0.115 | 1.28 | -24.9 | 5/5 |
| F11 | news30 | 1825 | 1.44 | 43.5% | +0.118 | 1.30 | -24.7 | 5/5 |
| F12 | sess1 | 1872 | 1.47 | 42.8% | +0.086 | 1.22 | -27.2 | 5/5 |
| COMBO | perpair+wait1 | 1210 | 0.95 | 38.2% | +0.098 | 1.24 | -24.9 | 5/5 |

## Sanity checks (OOS 2016–21 trade rows)

| Book | n | mean R | median R | max R | mean R excl. top-10 |
|---|---:|---:|---:|---:|---:|
| base | 2508 | +0.058 | −0.129 | 13.6 | +0.013 |
| lim50 | 1623 | +0.126 | −0.753 | 27.5 | +0.039 |
| wait1 | 2152 | +0.294 | −0.208 | **522.1** | −0.023 |
| ea_le1.0 | 1279 | +0.101 | −0.184 | 13.6 | +0.013 |
| noLN | 1673 | +0.097 | −0.067 | 13.6 | +0.029 |

F2 (`wait1`) is an artifact: one GBPUSD 2020 trade of +522R (delayed entry next to the stop; the 0.3×ATR min-risk floor is not re-applied). It fails the hold rules anyway (3/6 years, DD −55.8). lim50's edge survives removing its top-10 trades (+0.039 vs base +0.013).

## Verdict

- OOS 2016–21: F3 `lim50` beats baseline on R/trade (+0.126 vs +0.058), PF (1.23 vs 1.15), years 5/6 (2019 −4.1R), same max DD (−33.6). Trades/day drop 1.60 → 1.04 (≈35% of signals never fill).
- Not statistically significant after BH (q 0.159). Treat as a modest, unproven improvement.
- 2022–26: R/trade +0.148 vs +0.094, PF 1.27 vs 1.24, 5/5 years, but **max DD −47.9 vs −28.5** — fails the drawdown rule in the confirmation window. Partial confirmation only.
- Wired behind `config/e3_refine.yaml` `entry_mode` (env `FXBT_E3_ENTRY`); **default `market` = frozen E3-B, live bot unchanged.**

## 2 Dec 2026 replay

- Baseline: XAUUSD Asia SELL at 3647.20 at 10:55 Lagos (WAT), SL 3654.74 hit at 11:27 WAT → −1R.
- lim50: same setup; the limit sell at 3650.97 filled at 11:14 WAT, SL 3654.74 hit at 11:27 WAT → −1R (same R, half the price risk). No other pair changes.
