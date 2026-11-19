# Broker cost comparison (Nov 2026 published/sampled figures)

All-in round-trip cost = spread × contract × quote→USD + 2 × commission, in USD per 1 standard lot.
FX conversions use approximate Nov 2026 rates: USDJPY 150, USDCAD 1.38, EURUSD 1.16.
Sources, dates and 'unverified' flags for each figure are in config/costs.yaml.

| symbol | Exness name (API/MT5) | Exness Raw spread | Raw comm/side | **Raw RT $/lot** | Zero RT $/lot | HeadWay Pro spread | HW comm/side | **HW RT $/lot** | cheaper (* = Zero figures assumed) | Exness API? |
|---|---|---|---|---|---|---|---|---|---|---|
| EURUSD | EURUSD | 0.02 pip | $3.5 | **$7.20** | $7.00 | 0.70 pip | $1.5 | **$10.00** | Exness (Zero*≈Raw) | yes |
| GBPUSD | GBPUSD | 0.08 pip | $3.5 | **$7.80** | $7.00 | 0.90 pip | $1.5 | **$12.00** | Exness (Zero*≈Raw) | yes |
| USDJPY | USDJPY | 0.13 pip | $3.5 | **$7.87** | $7.00 | 1.00 pip | $1.5 | **$9.67** | Exness (Zero*≈Raw) | yes |
| AUDUSD | AUDUSD | 0.10 pip | $3.5 | **$8.00** | $7.00 | 0.80 pip | $1.5 | **$11.00** | Exness (Zero*≈Raw) | yes |
| USDCAD | USDCAD | 0.09 pip | $3.5 | **$7.65** | $7.00 | 1.40 pip | $1.5 | **$13.14** | Exness (Zero*≈Raw) | yes |
| EURJPY | EURJPY | 0.24 pip | $3.5 | **$8.60** | $8.60 | 0.80 pip | $1.5 | **$8.33** | HeadWay | yes |
| GBPJPY | GBPJPY | 0.57 pip | $3.5 | **$10.80** | $10.80 | 2.10 pip | $1.5 | **$17.00** | Exness Raw | yes |
| XAUUSD | XAUUSD | 0.40 pip | $3.5 | **$11.00** | $15.00 | 3.20 pip | $1.5 | **$35.00** | Exness Raw | yes |
| SPX500 | US500 | 0.50 pip | $0.125 | **$0.75** | $0.50 | 2.12 pip | $1.5 | **$5.12** | Exness (Zero*≈Raw) | no (MT5 only) |
| NAS100 | USTEC | 1.00 pip | $0.3125 | **$1.62** | $1.25 | not offered | – | – | Exness (Zero*≈Raw) | no (MT5 only) |
| GER40 | DE30 | 1.00 pip | $0.3125 | **$1.78** | $1.80 | 4.84 pip | $1.5 | **$8.61** | Exness Raw | no (MT5 only) |

Index 'pip' = 1 index point; gold pip = $0.10.

**Verdict:**
- **Exness is cheaper than HeadWay Pro on 9 of the 10 symbols both offer.** The exception is EURJPY, which is effectively a tie ($8.60 vs $8.33, and the Exness EURJPY spread is borrowed from the Zero row). Overall Exness is clearly cheaper, most of all on gold ($11 vs $35) and indices. HeadWay's lower commission ($1.5 vs $3.5 per side) is swamped by spreads that are 5–30× wider. Example, EURUSD round trip per lot: about $7.2 at Exness Raw vs about $10 at HeadWay.
- Exness *Zero comes out about equal to Raw on FX, but its per-pair FX commission isn't readable and was assumed equal to Raw. Zero costs more on gold ($5.5/side) and is roughly the same on indices.
- Exness Raw (and Zero) spreads come from a third-party 24h-average feed (ibfxw.com). Real fills around rollover and news are wider. The backtest also adds the instruments.yaml slippage on every fill and is reported at 1.5× costs.
- **For execution, only Exness has an API** (Exness Trader API: FX and metals). HeadWay is MT4/MT5 only.
