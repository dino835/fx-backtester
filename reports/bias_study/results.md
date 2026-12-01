# E1 daily-bias accuracy study (analysis only)

## Verdict (read this first)

**Does the bias beat a coin flip?** Only slightly, and only on one scoring. On (a), NY close vs London open, Asia bias hits 52.3% in 2016–2021 (CI 51–53%, p<0.001) and 53.8% in 2022–2026; Asia+D1 hits 53.5% and 55.5%. That edge is mostly equity drift: on NAS100/SPX500 the Asia call hits 57.3%, exactly the share of up days (always-up = 57.3%), while on gold and the four FX pairs it is 49.8% in 2016–2021 (coin flip). Asia alone does not beat the always-up reference (52.3% vs 52.6% overall); Asia+D1 is about a point above it (53.5% vs 52.6%, and on only half the days). On (c), the bigger half of the range, nothing beats a coin: Asia 49.0%, Asia+D1 48.5%, D1 alone 49.4% in 2016–2021, and 50.0%/49.9%/49.9% in 2022–2026. The 69–70% hit rate on (b) is mechanical (the Asia move is inside "NY close vs Asia open"); the clean version (b2) is 50.0% in 2016–2021.

**Does it beat D1 alone?** Marginally, on (a) only. D1 alone hits 51.1% on (a); Asia+D1 hits 53.5% on the 51% of days it calls, and D1 is right 53.5% of the time when Asia agrees vs 48.9% when it disagrees (p<0.001). That gain is gone on (b2) in 2016–2021 (51.1% vs 51.1%) and on (c). Asia alone vs D1 alone on the same days: no significant difference on (a) in 2016–2021 (McNemar p=0.16), a small one in 2022–2026 (p=0.02).

**Big days (the ones boss wants to ride):** no edge, and a worse-than-coin result for the trend filters. On the top-25% range days in 2016–2021, Asia hits 51.4% on (a) and 48.2% on (c) (both n.s.), while D1 alone hits 44.3% on (c) (p<0.001) and Asia+D1 42.3% (p<0.001). Big days skew against the D1 trend (the always-up reference is only 46.3% on (c)), so the trend filter points the wrong way more often than not on exactly those days. The pattern holds in 2022–2026 (D1 47.9%, Asia+D1 45.9% on (c)). Caveat: the "big" label uses the day's own realised range, so it cannot be pre-selected.

**Notes.** About 100 cells are tested without correction, so isolated p<0.05 cells (e.g. EURUSD big days) are expected by chance; only the pooled patterns above are worth weight. Asia bias makes a call on 97% of days, Asia+D1 on 51%, D1 on 100%. The engine's NAS100/SPX500 Asia window includes overnight hours, not just the prior cash session as the prereg text says (see implementation note below). Nothing here is a trading rule; dry_run stays on.

Descriptive study. No trades, no new rules, no tuning. Bias calls come from the frozen E1 / E1-HTF engine functions (`e1_prereg.asia_ohlc` + E1's neutral rule, `e1_htf_prereg.d1_ema_dir`); no lookahead. Script: `scripts/bias_study.py`. Days: 16846 market-days, 2016 to 13 Nov 2026, six markets (XAUUSD, NAS100, SPX500, EURUSD, GBPUSD, USDJPY). Hit rate = share of *called* days where the call matched the day's direction; flat days (no move) are dropped. 95% CI is Wilson; p is an exact two-sided binomial test against 50%.

**Versions:** A = Asia close vs open (neutral if |move| < 0.3 x ATR14); AD = A only when it agrees with D1 EMA50/200; D = D1 EMA50/200 alone; CF = coin flip (50% theory + seeded random simulation); UP = always-up reference (= share of up days, a drift check).

**Scoring:** (a) NY 16:00 close vs London 08:00 open; (b) NY 16:00 close vs Asia-window open; (c) bigger half of the session range (open to high vs open to low). (b2) is an extra diagnostic: NY close vs Asia-window *close*. Note (b) overlaps the Asia call by construction (the Asia move is part of the thing being predicted), so (b) flatters A and AD; (a), (b2) and (c) do not.

**Engine cross-check:** XAUUSD: 104 E1-A signal days, 0 side mismatches; NAS100: 81 E1-A signal days, 0 side mismatches; SPX500: 85 E1-A signal days, 0 side mismatches; EURUSD: 221 E1-A signal days, 0 side mismatches; GBPUSD: 234 E1-A signal days, 0 side mismatches; USDJPY: 77 E1-A signal days, 0 side mismatches.

**Implementation note (important):** for NAS100/SPX500 the prereg text says the Asia window is the prior cash session 09:30–16:00 NY, but the engine function runs from 09:30 NY of the *previous* NY date to the session open, so it also contains the overnight/London hours. The study reuses the engine as built. On Mondays the previous NY date is Sunday, so the index window is only the Monday pre-open bars.

## Overall hit rate, 2016-2021 (out-of-sample era)

| version | coverage | (a) NY close vs London open | (b) vs Asia open | (b2) vs Asia close | (c) bigger half |
|---|---:|---|---|---|---|
| A Asia | 97% | 52.3% [51%–53%] n=8969 p=<0.001 | 69.0% [68%–70%] n=8973 p=<0.001 | 50.0% [49%–51%] n=8966 p=0.958 | 49.0% [48%–50%] n=8973 p=0.055 |
| AD Asia+D1 | 51% | 53.5% [52%–55%] n=4708 p=<0.001 | 70.4% [69%–72%] n=4707 p=<0.001 | 51.1% [50%–52%] n=4707 p=0.153 | 48.5% [47%–50%] n=4706 p=0.043 |
| D D1 alone | 100% | 51.1% [50%–52%] n=9280 p=0.032 | 52.1% [51%–53%] n=9283 p=<0.001 | 50.9% [50%–52%] n=9276 p=0.087 | 49.4% [48%–50%] n=9285 p=0.221 |
| UP always-up | 100% | 52.6% [52%–54%] n=9280 p=<0.001 | 53.2% [52%–54%] n=9283 p=<0.001 | 52.4% [51%–53%] n=9276 p=<0.001 | 50.1% [49%–51%] n=9285 p=0.884 |
| CF coin flip | 100% | 50% (sim 49.0%–51.1% for A's n) | 50% (sim 49.0%–51.1% for A's n) | 50% (sim 49.0%–51.0% for A's n) | 50% (sim 49.0%–51.0% for A's n) |

The simulated coin-flip band uses A's scored days; AD and D bands are in `stats.csv` (they are within a point or so).

## Overall hit rate, 2022-2026 (previously seen)

| version | coverage | (a) NY close vs London open | (b) vs Asia open | (b2) vs Asia close | (c) bigger half |
|---|---:|---|---|---|---|
| A Asia | 97% | 53.8% [53%–55%] n=7288 p=<0.001 | 69.9% [69%–71%] n=7291 p=<0.001 | 51.4% [50%–53%] n=7288 p=0.021 | 50.0% [49%–51%] n=7290 p=1.000 |
| AD Asia+D1 | 51% | 55.5% [54%–57%] n=3828 p=<0.001 | 71.7% [70%–73%] n=3830 p=<0.001 | 53.0% [51%–55%] n=3828 p=<0.001 | 49.9% [48%–52%] n=3830 p=0.936 |
| D D1 alone | 100% | 52.0% [51%–53%] n=7552 p=<0.001 | 52.9% [52%–54%] n=7555 p=<0.001 | 51.9% [51%–53%] n=7550 p=0.001 | 49.9% [49%–51%] n=7554 p=0.918 |
| UP always-up | 100% | 52.8% [52%–54%] n=7552 p=<0.001 | 53.0% [52%–54%] n=7555 p=<0.001 | 52.5% [51%–54%] n=7550 p=<0.001 | 50.1% [49%–51%] n=7554 p=0.936 |
| CF coin flip | 100% | 50% (sim 48.9%–51.1% for A's n) | 50% (sim 48.9%–51.2% for A's n) | 50% (sim 48.8%–51.1% for A's n) | 50% (sim 48.9%–51.1% for A's n) |

The simulated coin-flip band uses A's scored days; AD and D bands are in `stats.csv` (they are within a point or so).

## Big days (top 25% by range, expanding percentile, no lookahead on the threshold)

The label uses the day's own realised range, so this is hindsight selection: it tells us how right the bias is on days that turned out big, not on days we could pre-select.

### Big days, 2016-2021

| version | (a) | (b) | (c) |
|---|---|---|---|
| A Asia | 51.4% [49%–54%] n=1887 p=0.250 | 63.0% [61%–65%] n=1886 p=<0.001 | 48.2% [46%–50%] n=1887 p=0.129 |
| AD Asia+D1 | 44.3% [41%–48%] n=923 p=<0.001 | 55.7% [53%–59%] n=922 p=<0.001 | 42.3% [39%–45%] n=923 p=<0.001 |
| D D1 alone | 43.1% [41%–45%] n=1938 p=<0.001 | 42.7% [41%–45%] n=1935 p=<0.001 | 44.3% [42%–46%] n=1938 p=<0.001 |
| UP always-up | 47.5% [45%–50%] n=1938 p=0.031 | 46.5% [44%–49%] n=1935 p=0.002 | 46.3% [44%–49%] n=1938 p=0.001 |

### Big days, 2022-2026

| version | (a) | (b) | (c) |
|---|---|---|---|
| A Asia | 51.1% [49%–53%] n=2090 p=0.325 | 60.5% [58%–63%] n=2090 p=<0.001 | 48.3% [46%–50%] n=2090 p=0.131 |
| AD Asia+D1 | 47.9% [45%–51%] n=1019 p=0.188 | 57.2% [54%–60%] n=1019 p=<0.001 | 45.9% [43%–49%] n=1019 p=0.010 |
| D D1 alone | 47.0% [45%–49%] n=2160 p=0.005 | 46.7% [45%–49%] n=2160 p=0.002 | 47.9% [46%–50%] n=2160 p=0.055 |
| UP always-up | 48.4% [46%–50%] n=2160 p=0.138 | 46.7% [45%–49%] n=2160 p=0.002 | 47.4% [45%–49%] n=2160 p=0.015 |

## Per market, (a) NY close vs London open, 2016-2021

| market | days | A | AD | D | up-day share | A big days |
|---|---:|---|---|---|---|---|
| XAUUSD | 1546 | 49.4% (n=1485, p=0.640) | 50.1% (n=771, p=1.000) | 50.3% (n=1545, p=0.839) | 51.4% | 52.8% (n=335, p=0.325) |
| NAS100 | 1541 | 56.3% (n=1512, p=<0.001) | 59.7% (n=852, p=<0.001) | 54.6% (n=1541, p=<0.001) | 56.7% | 53.3% (n=454, p=0.173) |
| SPX500 | 1541 | 58.3% (n=1508, p=<0.001) | 62.6% (n=819, p=<0.001) | 55.5% (n=1535, p=<0.001) | 57.9% | 54.0% (n=376, p=0.135) |
| EURUSD | 1554 | 49.5% (n=1485, p=0.716) | 50.6% (n=723, p=0.766) | 50.7% (n=1553, p=0.577) | 49.5% | 39.9% (n=148, p=0.017) |
| GBPUSD | 1554 | 50.3% (n=1475, p=0.835) | 48.7% (n=772, p=0.494) | 48.6% (n=1553, p=0.264) | 49.9% | 47.8% (n=341, p=0.448) |
| USDJPY | 1554 | 50.2% (n=1504, p=0.897) | 47.7% (n=771, p=0.221) | 47.1% (n=1553, p=0.026) | 50.5% | 53.6% (n=233, p=0.295) |

## Per market, (a) NY close vs London open, 2022-2026

| market | days | A | AD | D | up-day share | A big days |
|---|---:|---|---|---|---|---|
| XAUUSD | 1257 | 52.5% (n=1213, p=0.085) | 54.8% (n=626, p=0.018) | 52.5% (n=1256, p=0.075) | 52.0% | 52.8% (n=445, p=0.255) |
| NAS100 | 1255 | 55.7% (n=1229, p=<0.001) | 57.3% (n=682, p=<0.001) | 52.6% (n=1254, p=0.075) | 53.3% | 50.9% (n=389, p=0.761) |
| SPX500 | 1255 | 58.6% (n=1222, p=<0.001) | 59.8% (n=662, p=<0.001) | 52.2% (n=1255, p=0.127) | 53.5% | 53.8% (n=370, p=0.160) |
| EURUSD | 1263 | 50.4% (n=1206, p=0.796) | 48.7% (n=602, p=0.541) | 48.4% (n=1263, p=0.260) | 48.9% | 48.0% (n=254, p=0.572) |
| GBPUSD | 1263 | 52.3% (n=1203, p=0.119) | 53.1% (n=608, p=0.133) | 51.0% (n=1262, p=0.517) | 50.6% | 50.5% (n=220, p=0.946) |
| USDJPY | 1263 | 53.5% (n=1215, p=0.016) | 58.3% (n=648, p=<0.001) | 55.5% (n=1262, p=<0.001) | 58.4% | 49.3% (n=412, p=0.805) |

## Per market, (c) bigger half of range, 2016-2021

| market | days | A | AD | D | up-day share | A big days |
|---|---:|---|---|---|---|---|
| XAUUSD | 1546 | 48.9% (n=1486, p=0.421) | 48.2% (n=771, p=0.349) | 49.2% (n=1546, p=0.525) | 49.9% | 51.6% (n=335, p=0.585) |
| NAS100 | 1541 | 48.6% (n=1512, p=0.292) | 49.3% (n=852, p=0.706) | 50.5% (n=1541, p=0.721) | 51.2% | 45.8% (n=454, p=0.082) |
| SPX500 | 1541 | 50.5% (n=1512, p=0.738) | 50.2% (n=819, p=0.944) | 49.6% (n=1540, p=0.779) | 50.9% | 48.7% (n=376, p=0.643) |
| EURUSD | 1554 | 47.6% (n=1484, p=0.073) | 49.5% (n=721, p=0.823) | 51.5% (n=1552, p=0.233) | 48.5% | 35.8% (n=148, p=<0.001) |
| GBPUSD | 1554 | 48.9% (n=1475, p=0.405) | 47.9% (n=772, p=0.265) | 49.3% (n=1553, p=0.577) | 49.6% | 48.7% (n=341, p=0.665) |
| USDJPY | 1554 | 49.3% (n=1504, p=0.624) | 45.8% (n=771, p=0.021) | 46.1% (n=1553, p=0.002) | 50.4% | 54.5% (n=233, p=0.190) |

## Per market, (c) bigger half of range, 2022-2026

| market | days | A | AD | D | up-day share | A big days |
|---|---:|---|---|---|---|---|
| XAUUSD | 1257 | 51.9% (n=1214, p=0.197) | 52.8% (n=627, p=0.174) | 51.1% (n=1257, p=0.463) | 51.8% | 51.5% (n=445, p=0.570) |
| NAS100 | 1255 | 46.8% (n=1230, p=0.028) | 47.9% (n=682, p=0.301) | 50.9% (n=1255, p=0.535) | 49.6% | 45.5% (n=389, p=0.085) |
| SPX500 | 1255 | 49.3% (n=1222, p=0.627) | 49.2% (n=662, p=0.727) | 49.8% (n=1255, p=0.910) | 49.5% | 48.1% (n=370, p=0.499) |
| EURUSD | 1263 | 48.5% (n=1205, p=0.327) | 46.3% (n=602, p=0.080) | 47.7% (n=1262, p=0.109) | 48.2% | 45.3% (n=254, p=0.149) |
| GBPUSD | 1263 | 50.8% (n=1204, p=0.584) | 51.0% (n=608, p=0.656) | 50.2% (n=1263, p=0.910) | 49.6% | 48.6% (n=220, p=0.736) |
| USDJPY | 1263 | 52.7% (n=1215, p=0.066) | 52.2% (n=649, p=0.272) | 49.9% (n=1262, p=0.978) | 51.6% | 49.5% (n=412, p=0.883) |

## Indices vs FX and gold (pooled)

| group | period | score | A | AD | D | UP (up-day share) |
|---|---|---|---|---|---|---|
| NAS100+SPX500 | 2016-2021 | a | 57.3% (n=3020, p=<0.001) | 61.2% (n=1671, p=<0.001) | 55.0% (n=3076, p=<0.001) | 57.3% (n=3076, p=<0.001) |
| NAS100+SPX500 | 2016-2021 | c | 49.5% (n=3024, p=0.623) | 49.7% (n=1671, p=0.845) | 50.0% (n=3081, p=0.971) | 51.1% (n=3081, p=0.249) |
| NAS100+SPX500 | 2022-2026 | a | 57.1% (n=2451, p=<0.001) | 58.6% (n=1344, p=<0.001) | 52.4% (n=2509, p=0.018) | 53.4% (n=2509, p=<0.001) |
| NAS100+SPX500 | 2022-2026 | c | 48.0% (n=2452, p=0.055) | 48.6% (n=1344, p=0.313) | 50.4% (n=2510, p=0.734) | 49.6% (n=2510, p=0.675) |
| XAUUSD+4 FX | 2016-2021 | a | 49.8% (n=5949, p=0.815) | 49.3% (n=3037, p=0.425) | 49.2% (n=6204, p=0.200) | 50.3% (n=6204, p=0.621) |
| XAUUSD+4 FX | 2016-2021 | c | 48.7% (n=5949, p=0.046) | 47.8% (n=3035, p=0.018) | 49.0% (n=6204, p=0.124) | 49.6% (n=6204, p=0.534) |
| XAUUSD+4 FX | 2022-2026 | a | 52.2% (n=4837, p=0.003) | 53.8% (n=2484, p=<0.001) | 51.9% (n=5043, p=0.009) | 52.4% (n=5043, p=<0.001) |
| XAUUSD+4 FX | 2022-2026 | c | 51.0% (n=4838, p=0.172) | 50.6% (n=2486, p=0.534) | 49.7% (n=5044, p=0.704) | 50.3% (n=5044, p=0.683) |

## Per year, all six markets pooled (hit rate, n)

### Scoring (a)

| year | A | AD | D | up-day share |
|---|---|---|---|---|
| 2016 | 51.2% (1484) | 49.5% (756) | 48.0% (1548) | 50.7% |
| 2017 | 51.8% (1473) | 53.7% (807) | 52.0% (1533) | 54.4% |
| 2018 | 51.6% (1505) | 53.7% (766) | 52.0% (1549) | 50.4% |
| 2019 | 52.5% (1498) | 53.7% (795) | 51.4% (1551) | 54.4% |
| 2020 | 54.2% (1502) | 55.7% (828) | 51.8% (1549) | 53.5% |
| 2021 | 52.8% (1507) | 54.5% (756) | 51.6% (1550) | 52.4% |
| 2022 | 53.4% (1496) | 56.4% (740) | 52.7% (1553) | 50.0% |
| 2023 | 52.5% (1491) | 52.2% (768) | 50.1% (1542) | 53.4% |
| 2024 | 54.3% (1496) | 56.7% (834) | 53.2% (1556) | 54.5% |
| 2025 | 54.6% (1491) | 54.9% (813) | 51.0% (1548) | 54.5% |
| 2026 | 54.5% (1314) | 57.5% (673) | 53.1% (1353) | 51.4% |

### Scoring (c)

| year | A | AD | D | up-day share |
|---|---|---|---|---|
| 2016 | 48.1% (1485) | 46.9% (754) | 48.9% (1549) | 49.9% |
| 2017 | 49.3% (1476) | 48.3% (809) | 48.9% (1537) | 49.6% |
| 2018 | 49.9% (1504) | 50.1% (765) | 49.9% (1548) | 48.4% |
| 2019 | 48.2% (1498) | 46.9% (795) | 48.6% (1551) | 49.6% |
| 2020 | 48.8% (1504) | 49.0% (828) | 50.0% (1551) | 52.6% |
| 2021 | 49.6% (1506) | 49.8% (755) | 49.8% (1549) | 50.4% |
| 2022 | 51.1% (1497) | 53.3% (741) | 51.9% (1554) | 47.7% |
| 2023 | 48.1% (1492) | 46.1% (768) | 48.2% (1543) | 50.4% |
| 2024 | 50.4% (1497) | 50.4% (834) | 50.0% (1557) | 51.2% |
| 2025 | 49.5% (1491) | 49.1% (814) | 49.8% (1548) | 51.2% |
| 2026 | 51.1% (1313) | 51.0% (673) | 49.7% (1352) | 49.7% |

## Does the Asia call add anything to D1 alone? (days where both A and D1 call)

| period | days | score | A hit | D1 hit | McNemar p | D1 hit when A agrees (n) | D1 hit when A disagrees (n) | p |
|---|---|---|---|---|---|---|---|---|
| 2016-2021 | 8969 | a | 52.3% | 51.3% | 0.159 | 53.5% (4708) | 48.9% (4261) | <0.001 |
| 2016-2021 | 8973 | b | 69.0% | 52.3% | <0.001 | 70.4% (4707) | 32.5% (4266) | <0.001 |
| 2016-2021 | 8966 | b2 | 50.0% | 51.1% | 0.159 | 51.1% (4707) | 51.1% (4259) | 0.970 |
| 2016-2021 | 8973 | c | 49.0% | 49.5% | 0.520 | 48.5% (4706) | 50.5% (4267) | 0.060 |
| 2022-2026 | 7288 | a | 53.8% | 51.9% | 0.018 | 55.5% (3828) | 48.0% (3460) | <0.001 |
| 2022-2026 | 7291 | b | 69.9% | 52.9% | <0.001 | 71.7% (3830) | 32.1% (3461) | <0.001 |
| 2022-2026 | 7288 | b2 | 51.4% | 51.8% | 0.575 | 53.0% (3828) | 50.5% (3460) | 0.030 |
| 2022-2026 | 7290 | c | 50.0% | 49.9% | 0.932 | 49.9% (3830) | 49.9% (3460) | 0.994 |

AD's calls are by construction D1's calls on the days A agrees, so AD's hit rate equals the 'D1 hit when A agrees' column. If agreement carried information, that column would beat the disagree column.
