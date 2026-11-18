# Reports

**Boss's Session Sweep Strategy: see [`session_sweep/round1.md`](session_sweep/round1.md)** (round 1, tuning window only) and [`session_sweep/round2.md`](session_sweep/round2.md) (round 2).

Placeholder runs below:

> All `ema_cross` results are a **PLACEHOLDER strategy** (EMA 20/50 cross + EMA200 trend filter, 1.5×ATR stop, 2R target, M15,
> 0.5% risk, London+NY entries, max 3 trades/day). They exist only to prove the pipeline end to end and are **not boss's strategy**.
> Every run is on the tuning window (2012-2021, BTC 2014-2021); the 2022+ hold-out is locked and untouched.

| run | period | trades | win rate | PF | expectancy (R) | max DD | Sharpe | trades/day |
|---|---|---|---|---|---|---|---|---|
| BTCUSD_ema_cross_2014_2022 | 2014-01-01 → 2021-12-31 | 1901 | 27.88% | 0.397 | -0.552 | -99.52% | -5.367 | 0.651 |
| EURUSD_ema_cross_2012_2022 | 2012-01-02 → 2021-12-31 | 2042 | 31.83% | 0.807 | -0.151 | -79.84% | -1.536 | 0.654 |
| EURUSD_ema_cross_newsfilter_2012_2022 | 2012-01-02 → 2021-12-31 | 1982 | 31.79% | 0.801 | -0.154 | -79.53% | -1.547 | 0.635 |
| GBPUSD_ema_cross_2012_2022 | 2012-01-02 → 2021-12-31 | 2049 | 29.97% | 0.722 | -0.196 | -88.62% | -1.954 | 0.657 |
| GBPUSD_ema_cross_newsfilter_2012_2022 | 2012-01-02 → 2021-12-31 | 2001 | 29.99% | 0.721 | -0.196 | -87.97% | -1.935 | 0.641 |
| SPX500_ema_cross_2012_2022 | 2012-01-03 → 2021-12-31 | 1982 | 24.97% | 0.521 | -0.338 | -96.75% | -3.339 | 0.639 |
| SPX500_ema_cross_newsfilter_2012_2022 | 2012-01-03 → 2021-12-31 | 1943 | 25.12% | 0.529 | -0.334 | -96.34% | -3.257 | 0.626 |
| USDJPY_ema_cross_2012_2022 | 2012-01-02 → 2021-12-31 | 1730 | 29.25% | 0.690 | -0.240 | -88.09% | -2.181 | 0.554 |
| USDJPY_ema_cross_newsfilter_2012_2022 | 2012-01-02 → 2021-12-31 | 1703 | 29.36% | 0.691 | -0.237 | -87.38% | -2.135 | 0.546 |
| XAUUSD_ema_cross_2012_2022 | 2012-01-02 → 2021-12-31 | 1942 | 29.25% | 0.747 | -0.195 | -86.75% | -1.978 | 0.624 |
| XAUUSD_ema_cross_newsfilter_2012_2022 | 2012-01-02 → 2021-12-31 | 1916 | 29.44% | 0.755 | -0.188 | -85.49% | -1.896 | 0.616 |

Takeaway for the placeholder: with costs set to zero it is break-even (PF ≈ 0.99 on EURUSD), so the engine has no built-in bias;
realistic spread + commission + slippage on tight M15 stops cost ~0.15-0.35R per trade, which turns it clearly negative.
Any real intraday strategy needs an edge well above that cost per trade, or wider stops/targets.

Other files: `data_quality.md` (data coverage and defects), `calendar_coverage.md` (economic calendar),
`EURUSD_walkforward.md` and `EURUSD_sweep.md` (validation-tool demos on the placeholder), `*_trades.csv` (every trade, with
session and regime labels).
