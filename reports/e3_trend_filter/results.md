# E3-B trend-filter study — results

Pre-registration: `reports/e3_trend_filter/PREREG.md`, commit `9304183` (before any code or run).
Runner: `scripts/e3_trend_filter.py` (reuses the official E3 `prep`/`sig_e3`/`simulate_list`). HistData M1/M5, zero-cost main result.
BASE reproduces the official E3-B OOS book exactly (2508 trades, +0.058 R, PF 1.15, max DD −33.6, 6/6).

## Out-of-sample 2016–2021 (walk-forward, 4y train / 1y test)

| Variant | Trades | Trades/day | Win rate | R/trade 0× | PF 0× | Max DD R | Years + | R/trade generic | PF generic | p vs BASE | BH q vs BASE | WF picks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| BASE D1 EMA50/200 | 2508 | 1.602 | 43.1% | +0.058 | 1.15 | -33.6 | 6/6 | -0.036 | 0.91 | — | — | d1_ema |
| A SuperTrend(10,3) H4 or H1 | 1819 | 1.162 | 43.3% | +0.023 | 1.06 | -68.9 | 4/6 | -0.071 | 0.83 | 0.82 | 0.82 | st_h1, st_h4 |
| B EMA21/50 stack H4+H1 | 1221 | 0.780 | 44.3% | +0.034 | 1.09 | -43.5 | 4/6 | -0.058 | 0.86 | 0.71 | 0.82 | ema_stack |
| C ADX14+DMI H4 >20 or >25 | 1083 | 0.692 | 44.2% | +0.021 | 1.06 | -72.7 | 4/6 | -0.072 | 0.82 | 0.78 | 0.82 | adx_h4_20, adx_h4_25 |

Yearly R (0×):

- BASE: 2016 +25.6, 2017 +40.1, 2018 +1.7, 2019 +46.0, 2020 +7.9, 2021 +24.6
- A: 2016 +21.8, 2017 +55.6, 2018 +13.8, 2019 +12.8, 2020 -59.4, 2021 -2.5
- B: 2016 +20.6, 2017 +32.5, 2018 +9.8, 2019 +13.4, 2020 -11.7, 2021 -23.6
- C: 2016 +33.1, 2017 +28.9, 2018 +23.1, 2019 +1.7, 2020 -23.7, 2021 -40.2

## Previously seen 2022-01-01 → 2026-11-13 (setting frozen from the 2021 pick; not used for selection)

| Variant | Setting | Trades | Trades/day | Win rate | R/trade 0× | PF 0× | Max DD R | Years + | R/trade generic | PF generic |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BASE D1 EMA50/200 | d1_ema | 2055 | 1.618 | 43.1% | +0.094 | 1.24 | -28.5 | 5/5 | +0.010 | 1.02 |
| A SuperTrend(10,3) H4 or H1 | st_h1 | 1404 | 1.106 | 43.4% | +0.071 | 1.18 | -36.7 | 5/5 | -0.034 | 0.92 |
| B EMA21/50 stack H4+H1 | ema_stack | 1128 | 0.888 | 45.7% | +0.109 | 1.29 | -18.9 | 5/5 | +0.023 | 1.06 |
| C ADX14+DMI H4 >20 or >25 | adx_h4_20 | 1197 | 0.943 | 43.4% | +0.089 | 1.23 | -28.8 | 3/5 | -0.008 | 0.98 |

## Decision

**No candidate beats BASE out-of-sample.** All three have lower R/trade and PF, 2 extra losing OOS years (2020–21), and deeper drawdowns; none is better after BH (q = 0.82 for each vs BASE; absolute mean>0 q = 1.0 in the N = 88 family). Per the pre-registered rule BASE (D1 EMA50/200) is kept. Best candidate on OOS R/trade: B (EMA21/50 stack H4+H1), +0.034 R, PF 1.09 — it does better in 2022–26 (+0.109 R, PF 1.29 vs BASE +0.094, 1.24), but that window is previously seen and cannot be used to select.

Config switch: `config/e3_trend.yaml` `trend_filter` (or env `FXBT_E3_TREND`) = d1_ema | st_h4 | st_h1 | ema_stack | adx_h4_20 | adx_h4_25. Default stays `d1_ema`, so the live bot is unchanged.

## 2 Dec 2026 live replay (Yahoo, same live path, to 16:41 Africa/Lagos)

| Filter | XAUUSD read at 09:00 Lagos | 10:55 XAUUSD SELL fires? | Other signals |
|---|---|---|---|
| BASE d1_ema | −1 | yes (SL hit 11:27, −1R) | none |
| A1 st_h4 | +1 | no | none |
| A2 st_h1 | −1 | yes (−1R) | none |
| B ema_stack | −1 | yes (−1R) | none |
| C1 adx_h4_20 | 0 (ADX < 20) | no | none |
| C2 adx_h4_25 | 0 | no | none |

