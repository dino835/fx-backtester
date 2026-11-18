# Improvement loop: diagnosis of the losers (discovery data 2012-2021 only)

Pool: walk-forward OOS trades 2016-2021 of the ICT trend-continuation family (variants A/B/C, 48 configs per market, best train config picked each year), 5 markets, 986 trades. Pooled: avg R -0.042 at 0x, -0.145 at 1x, -0.198 at 1.5x; PF 0.73; win rate 45%; 0.63 trades/week per market; max DD -152.0R; years positive 0/6.

**WIN** marks a subset with n >= 100, avg R > 0 at 1x and positive in at least 4 of 6 years. These are descriptive (found on the pool itself); the iterations only use filters re-learned on each walk-forward train window.


### By how the trade died

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| reversed after +1R **WIN** | 151 | 15% | 99% | +0.520 | +0.415 | +0.298 | +62.6 | 6/6 |
| stopped +0.5..1R | 154 | 16% | 0% | -0.884 | -1.077 | -1.116 | -165.9 | 0/6 |
| stopped before +0.5R | 300 | 30% | 0% | -0.961 | -1.080 | -1.120 | -323.9 | 0/6 |
| target **WIN** | 168 | 17% | 100% | +1.412 | +1.380 | +1.337 | +231.9 | 6/6 |
| timeout **WIN** | 213 | 22% | 61% | +0.315 | +0.246 | +0.202 | +52.3 | 6/6 |

### By cost at entry as % of risk

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| 10-15% | 262 | 27% | 50% | +0.037 | -0.041 | -0.103 | -10.8 | 2/6 |
| 15-20% | 142 | 14% | 42% | -0.047 | -0.216 | -0.252 | -30.6 | 1/6 |
| 20-30% | 129 | 13% | 40% | -0.196 | -0.347 | -0.427 | -44.7 | 0/6 |
| <10% | 401 | 41% | 46% | -0.028 | -0.076 | -0.101 | -30.3 | 1/6 |
| >30% | 52 | 5% | 31% | -0.156 | -0.512 | -0.702 | -26.6 | 1/6 |

### By market

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| EURUSD | 236 | 24% | 50% | +0.047 | -0.038 | -0.083 | -8.9 | 2/6 |
| GBPUSD | 202 | 20% | 45% | -0.032 | -0.140 | -0.186 | -28.2 | 2/6 |
| SPX500 | 144 | 15% | 44% | -0.099 | -0.186 | -0.216 | -26.7 | 2/6 |
| USDJPY | 190 | 19% | 41% | -0.142 | -0.279 | -0.372 | -52.9 | 0/6 |
| XAUUSD | 214 | 22% | 45% | -0.024 | -0.123 | -0.167 | -26.3 | 1/6 |

### By variant

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| A | 260 | 26% | 46% | -0.064 | -0.160 | -0.203 | -41.6 | 0/6 |
| B | 726 | 74% | 45% | -0.035 | -0.140 | -0.196 | -101.5 | 1/6 |

### By session

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| London | 458 | 46% | 47% | -0.027 | -0.136 | -0.200 | -62.2 | 1/6 |
| NY | 528 | 54% | 44% | -0.056 | -0.153 | -0.196 | -80.9 | 0/6 |

### By New York hour of the BOS

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| 2 | 189 | 19% | 51% | +0.057 | -0.074 | -0.151 | -14.1 | 3/6 |
| 3 | 171 | 17% | 44% | -0.095 | -0.201 | -0.270 | -34.4 | 2/6 |
| 4 | 95 | 10% | 42% | -0.098 | -0.169 | -0.201 | -16.1 | 2/6 |
| 5 | 3 | 0% | 100% | +0.787 | +0.769 | +0.760 | +2.3 | 2/2 |
| 8 | 89 | 9% | 54% | +0.222 | +0.074 | +0.018 | +6.6 | 4/6 |
| 9 | 236 | 24% | 46% | -0.065 | -0.146 | -0.189 | -34.3 | 1/6 |
| 10 | 173 | 18% | 34% | -0.201 | -0.308 | -0.346 | -53.2 | 0/6 |
| 11 | 30 | 3% | 57% | +0.035 | +0.004 | -0.016 | +0.1 | 3/6 |

### By day of week

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| Fri | 167 | 17% | 40% | -0.105 | -0.217 | -0.253 | -36.3 | 0/6 |
| Mon | 206 | 21% | 49% | -0.009 | -0.112 | -0.155 | -23.0 | 2/6 |
| Thu | 208 | 21% | 48% | -0.007 | -0.080 | -0.129 | -16.6 | 3/6 |
| Tue | 188 | 19% | 46% | -0.030 | -0.152 | -0.227 | -28.6 | 2/6 |
| Wed | 217 | 22% | 43% | -0.070 | -0.178 | -0.235 | -38.6 | 1/6 |

### By D1 ATR percentile (1y)

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| q1 | 321 | 33% | 42% | -0.093 | -0.221 | -0.281 | -71.0 | 1/6 |
| q2 | 190 | 19% | 53% | +0.091 | -0.031 | -0.078 | -5.8 | 1/6 |
| q3 | 148 | 15% | 45% | -0.052 | -0.134 | -0.197 | -19.8 | 1/6 |
| q4 | 174 | 18% | 45% | -0.032 | -0.118 | -0.174 | -20.6 | 2/6 |
| q5 | 153 | 16% | 42% | -0.105 | -0.169 | -0.199 | -25.9 | 1/6 |

### By trend strength (D1 20-day efficiency ratio, signed with trade)

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| against | 156 | 16% | 42% | -0.038 | -0.168 | -0.239 | -26.3 | 2/6 |
| flat | 214 | 22% | 43% | -0.028 | -0.151 | -0.213 | -32.2 | 1/6 |
| mild | 289 | 29% | 43% | -0.139 | -0.233 | -0.286 | -67.3 | 0/6 |
| strong | 327 | 33% | 50% | +0.032 | -0.053 | -0.090 | -17.3 | 1/6 |

### By distance to nearest opposing liquidity (R)

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| 1-2R | 44 | 4% | 41% | -0.160 | -0.332 | -0.425 | -14.6 | 3/6 |
| 2-3R | 5 | 1% | 60% | +0.084 | +0.015 | -0.019 | +0.1 | 1/2 |
| <1R | 937 | 95% | 45% | -0.038 | -0.137 | -0.188 | -128.6 | 0/6 |

### By zone that triggered the entry

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| fvg | 804 | 82% | 47% | -0.002 | -0.104 | -0.152 | -83.5 | 2/6 |
| ifvg | 87 | 9% | 36% | -0.261 | -0.347 | -0.382 | -30.2 | 1/6 |
| ob | 95 | 10% | 40% | -0.182 | -0.309 | -0.419 | -29.4 | 3/6 |

### By OB+FVG overlap

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| OB+FVG overlap | 200 | 20% | 44% | -0.080 | -0.201 | -0.291 | -40.3 | 0/6 |
| no OB+FVG overlap | 786 | 80% | 46% | -0.033 | -0.131 | -0.174 | -102.8 | 1/6 |

### By D1/H4 agreement

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| D1 agrees with H4 | 457 | 46% | 47% | -0.056 | -0.140 | -0.182 | -64.2 | 1/6 |
| D1 not agreeing | 529 | 54% | 44% | -0.030 | -0.149 | -0.211 | -78.9 | 0/6 |

### By market x session

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| EURUSD|London | 124 | 13% | 52% | +0.067 | -0.035 | -0.093 | -4.4 | 3/6 |
| EURUSD|NY | 112 | 11% | 47% | +0.025 | -0.040 | -0.072 | -4.5 | 2/6 |
| GBPUSD|London | 117 | 12% | 44% | -0.101 | -0.203 | -0.261 | -23.8 | 2/6 |
| GBPUSD|NY | 85 | 9% | 47% | +0.063 | -0.052 | -0.082 | -4.4 | 4/6 |
| SPX500|NY | 144 | 15% | 44% | -0.099 | -0.186 | -0.216 | -26.7 | 2/6 |
| USDJPY|London | 104 | 11% | 40% | -0.178 | -0.308 | -0.408 | -32.0 | 1/6 |
| USDJPY|NY | 86 | 9% | 41% | -0.098 | -0.244 | -0.329 | -20.9 | 0/6 |
| XAUUSD|London | 113 | 11% | 50% | +0.087 | -0.018 | -0.061 | -2.0 | 3/6 |
| XAUUSD|NY | 101 | 10% | 40% | -0.148 | -0.241 | -0.286 | -24.3 | 1/6 |

### By market x variant

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| EURUSD|A | 60 | 6% | 52% | +0.032 | -0.074 | -0.123 | -4.4 | 1/4 |
| EURUSD|B | 176 | 18% | 49% | +0.052 | -0.025 | -0.070 | -4.4 | 1/2 |
| GBPUSD|A | 84 | 9% | 46% | -0.043 | -0.135 | -0.166 | -11.3 | 2/5 |
| GBPUSD|B | 118 | 12% | 44% | -0.024 | -0.143 | -0.200 | -16.9 | 0/1 |
| SPX500|A | 29 | 3% | 48% | +0.021 | -0.039 | -0.052 | -1.1 | 2/3 |
| SPX500|B | 115 | 12% | 43% | -0.129 | -0.223 | -0.258 | -25.6 | 0/3 |
| USDJPY|A | 65 | 7% | 42% | -0.190 | -0.258 | -0.303 | -16.8 | 0/3 |
| USDJPY|B | 125 | 13% | 40% | -0.116 | -0.289 | -0.408 | -36.1 | 0/3 |
| XAUUSD|A | 22 | 2% | 36% | -0.148 | -0.360 | -0.467 | -7.9 | 0/2 |
| XAUUSD|B | 192 | 19% | 46% | -0.010 | -0.096 | -0.133 | -18.4 | 1/4 |

### Where the R goes (1x)

Loss budget by exit type: reversed after +1R: +63R; stopped +0.5..1R: -166R; stopped before +0.5R: -324R; target: +232R; timeout: +52R. Total -143R; costs alone -101R.


## Round-4 sweep families (replayed walk-forward picks, Dukascopy spread model), 6724 OOS trades

Pooled avg R +0.009 at 0x, -0.134 at 1x, -0.200 at 1.5x; win rate 40%; 4.29 trades/week per market. Exit types are approximate (no partials in this family).


### By how the trade died

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| reversed after +1R | 333 | 5% | 0% | -0.627 | -1.070 | -1.103 | -356.2 | 0/6 |
| stopped +0.5..1R | 860 | 13% | 0% | -0.823 | -1.071 | -1.104 | -921.4 | 0/6 |
| stopped before +0.5R | 2477 | 37% | 0% | -0.971 | -1.068 | -1.101 | -2645.7 | 0/6 |
| timeout (not stopped) | 365 | 5% | 0% | -0.127 | -0.344 | -0.420 | -125.5 | 0/6 |
| won **WIN** | 2689 | 40% | 100% | +1.274 | +1.171 | +1.061 | +3149.6 | 6/6 |

### By cost at entry as % of risk

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| 10-15% | 2011 | 30% | 41% | +0.007 | -0.118 | -0.171 | -236.7 | 0/6 |
| 15-20% | 2418 | 36% | 39% | +0.013 | -0.149 | -0.226 | -359.9 | 0/6 |
| 20-30% | 1206 | 18% | 37% | +0.012 | -0.192 | -0.287 | -231.4 | 0/6 |
| <10% | 1089 | 16% | 42% | -0.001 | -0.065 | -0.101 | -71.0 | 0/6 |

### By family

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| brk_hour | 2275 | 34% | 41% | +0.017 | -0.123 | -0.175 | -279.3 | 0/3 |
| disp_asia | 488 | 7% | 39% | +0.041 | -0.117 | -0.196 | -57.3 | 2/6 |
| disp_hour | 3397 | 51% | 40% | +0.009 | -0.133 | -0.203 | -451.0 | 0/6 |
| fade_asia | 25 | 0% | 32% | -0.193 | -0.243 | -0.265 | -6.1 | 0/1 |
| fade_hour | 519 | 8% | 36% | -0.029 | -0.180 | -0.277 | -93.5 | 0/4 |
| fade_pd | 20 | 0% | 20% | -0.500 | -0.594 | -0.637 | -11.9 | 0/1 |

### By market

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| EURUSD | 496 | 7% | 35% | +0.001 | -0.155 | -0.241 | -76.8 | 1/6 |
| GBPUSD | 3232 | 48% | 42% | +0.012 | -0.130 | -0.197 | -421.3 | 0/6 |
| SPX500 | 1544 | 23% | 38% | +0.021 | -0.103 | -0.153 | -158.7 | 1/6 |
| USDJPY | 933 | 14% | 39% | +0.032 | -0.133 | -0.202 | -124.1 | 0/6 |
| XAUUSD | 519 | 8% | 35% | -0.081 | -0.228 | -0.317 | -118.3 | 0/6 |

### By session

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| Asia 19-02 NY | 67 | 1% | 36% | -0.041 | -0.220 | -0.304 | -14.8 | 0/2 |
| London 02-08 NY | 2993 | 45% | 42% | +0.065 | -0.085 | -0.153 | -255.4 | 1/6 |
| NY 08-17 | 3664 | 54% | 38% | -0.036 | -0.172 | -0.237 | -628.9 | 0/6 |

### By New York hour

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| 0 | 5 | 0% | 20% | -0.631 | -0.716 | -0.850 | -3.6 | 0/1 |
| 1 | 6 | 0% | 33% | -0.334 | -0.413 | -0.450 | -2.5 | 0/1 |
| 2 | 470 | 7% | 42% | +0.088 | -0.057 | -0.127 | -26.7 | 3/6 |
| 3 | 843 | 13% | 41% | +0.047 | -0.118 | -0.176 | -99.6 | 1/6 |
| 4 | 834 | 12% | 42% | +0.046 | -0.107 | -0.174 | -89.6 | 1/6 |
| 5 | 183 | 3% | 46% | +0.135 | +0.007 | -0.087 | +1.4 | 2/4 |
| 6 | 131 | 2% | 44% | +0.022 | -0.112 | -0.177 | -14.6 | 1/5 |
| 7 | 532 | 8% | 43% | +0.090 | -0.049 | -0.123 | -26.3 | 1/6 |
| 8 | 680 | 10% | 38% | -0.034 | -0.168 | -0.242 | -114.1 | 1/6 |
| 9 | 905 | 13% | 39% | -0.043 | -0.170 | -0.251 | -154.2 | 0/6 |
| 10 | 914 | 14% | 39% | -0.040 | -0.179 | -0.237 | -163.4 | 0/6 |
| 11 | 571 | 8% | 39% | -0.052 | -0.175 | -0.225 | -100.1 | 0/6 |
| 12 | 175 | 3% | 31% | -0.184 | -0.323 | -0.391 | -56.5 | 0/4 |
| 13 | 124 | 2% | 44% | +0.132 | -0.014 | -0.062 | -1.7 | 3/6 |
| 14 | 130 | 2% | 37% | +0.042 | -0.150 | -0.212 | -19.4 | 0/5 |
| 15 | 149 | 2% | 35% | +0.003 | -0.150 | -0.192 | -22.3 | 1/4 |
| 16 | 10 | 0% | 70% | +0.284 | +0.130 | +0.061 | +1.3 | 2/2 |
| 17 | 1 | 0% | 0% | -0.408 | -0.615 | -0.716 | -0.6 | 0/1 |
| 18 | 5 | 0% | 80% | +0.500 | +0.407 | +0.267 | +2.0 | 1/1 |
| 19 | 9 | 0% | 56% | +0.167 | +0.091 | +0.055 | +0.8 | 1/2 |
| 20 | 11 | 0% | 45% | +0.342 | +0.219 | -0.041 | +2.4 | 1/2 |
| 21 | 11 | 0% | 36% | -0.086 | -0.214 | -0.272 | -2.4 | 0/1 |
| 22 | 15 | 0% | 47% | +0.163 | +0.080 | +0.043 | +1.2 | 1/1 |
| 23 | 10 | 0% | 0% | -0.435 | -1.077 | -1.113 | -10.8 | 0/1 |

### By day of week

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| Fri | 1385 | 21% | 39% | -0.035 | -0.166 | -0.233 | -230.1 | 0/6 |
| Mon | 1140 | 17% | 41% | +0.044 | -0.111 | -0.178 | -126.7 | 1/6 |
| Sun | 18 | 0% | 44% | +0.189 | +0.057 | -0.126 | +1.0 | 1/2 |
| Thu | 1468 | 22% | 39% | -0.007 | -0.146 | -0.212 | -214.9 | 1/6 |
| Tue | 1357 | 20% | 40% | -0.010 | -0.154 | -0.226 | -209.6 | 0/6 |
| Wed | 1356 | 20% | 42% | +0.057 | -0.088 | -0.147 | -118.7 | 1/6 |

### By D1 ATR percentile

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| q1 | 1136 | 17% | 39% | -0.020 | -0.174 | -0.248 | -197.9 | 0/6 |
| q2 | 933 | 14% | 40% | +0.015 | -0.146 | -0.215 | -136.1 | 0/6 |
| q3 | 1161 | 17% | 40% | +0.006 | -0.138 | -0.198 | -160.4 | 1/6 |
| q4 | 1417 | 21% | 40% | +0.004 | -0.133 | -0.208 | -188.1 | 1/6 |
| q5 | 2077 | 31% | 40% | +0.026 | -0.104 | -0.163 | -216.7 | 0/6 |

### By trend strength

| bucket | n | share | win rate | avg R 0x | avg R 1x | avg R 1.5x | sum R 1x | years + |
|---|---|---|---|---|---|---|---|---|
| against | 2586 | 38% | 41% | +0.010 | -0.124 | -0.186 | -320.4 | 1/6 |
| flat | 1684 | 25% | 41% | +0.019 | -0.130 | -0.206 | -219.2 | 0/6 |
| mild | 1418 | 21% | 39% | +0.015 | -0.129 | -0.184 | -182.4 | 0/6 |
| strong | 1036 | 15% | 38% | -0.020 | -0.171 | -0.248 | -177.1 | 0/6 |

![diagnosis](diagnosis.png)

## Headline

- **Costs are ~70% of the loss.** Before costs the family is near zero (-0.04R); costs take another -0.10R per trade. Trades whose entry cost is 20%+ of risk (18% of trades) lose even before costs (-0.20R), so expensive entries are also worse entries.
- **The loss sits in early stops.** 46% of trades are stopped before reaching +1R (-490R in total); 30% never reach +0.5R. Every trade that reaches +1R or the target makes money. Exits are roughly fine; the problem is entry quality and cost.
- **IFVG/OB entries are clearly worse** than FVG entries before costs (-0.26/-0.18R vs -0.00R).
- **No entry-condition subset wins** (needs n >= 100, positive at 1x, 4 of 6 years). The nearest are EURUSD London, XAUUSD London (-0.02 to -0.04R, 3/6 years), strong D1 trend (-0.05R), and NY hour 8 (+0.07R, n=89, 4/6 years, too small). Low-volatility regimes (bottom ATR quintile) are the worst (-0.22R).
- The walk-forward never picked variant C; it picked A and B (C reappears after the cost filter).
- The sweep families show the same picture: +0.01R before costs and -0.13R after; London hours are better than NY hours; no subset wins.
