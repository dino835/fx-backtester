# Health check (19 Nov 2026, Lagos)

## Data coverage
| market | source (M1, bid) | years on disk | used | spread model | notes |
|---|---|---|---|---|---|
| EURUSD, GBPUSD, USDJPY | HistData | 2012–2026 | 2012–2021 | Dukascopy hourly spread, pinned (`data/spread_pinned_entry`) | 2022+ files exist but are never loaded (the hold-out is burned) |
| XAUUSD | HistData | 2012–2026 | 2012–2021 | Dukascopy hourly (`data/spread`) | 1–2 gaps of 73–76 h per year (holiday closures) |
| SPX500 | HistData SPXUSD | 2012–2026 | 2012–2021 | Dukascopy hourly | rows/yr vary 222k–334k (session coverage changed in 2015 and 2018); one 217 h gap in 2017 |
| AUDUSD | HistData | 2012–2021 | 2012–2021 | Dukascopy hourly | |
| USDCAD, EURJPY, GBPJPY | HistData | 2012–2021 | 2012–2021 | **fixed-spread approximation** (instruments.yaml `spread_default`) | GBPJPY added this week |
| NAS100 | HistData NSXUSD | 2012–2021 | 2012–2021 | **fixed spread** 1.0 pt | one 217 h gap in 2017 |
| GER40 | HistData GRXEUR | 2012–2021 | 2012–2021 | **fixed spread** 1.0 pt | **weakest feed**: 28 gaps > 72 h, including a 226 h gap in 2017; rows/yr swing 188k–326k (2019 has extended hours, 2021 is thin) |
| BTCUSD | Bitstamp | 2014–2026 | **not used** (no BTC) | | |

- All FX pairs share the same two long gaps (2015: 75 h, 2017: 72 h), which are HistData holiday gaps. No other gaps > 72 h.
- **Broker profiles:** Exness Raw/Zero and HeadWay Pro now live in `config/costs.yaml` with a source, date and unverified flag per figure.
  - These are Nov 2026 spreads applied to 2012–2021, so they understate historical cost. Results are also reported on the Dukascopy model.
- Economic calendar: `data/calendar/economic_calendar.csv`, used for the news tags.

## Tick fill-resolver
- **Order:** Dukascopy ticks → HistData M1 → stop-first.
- **Tick cache:** `data/raw/dukascopy_ticks/<SYM>/<Y>/<MM>/<DD>_<HH>.bi5`.
- **Coverage is deliberately narrow:** only the hours that stay ambiguous at M1. There were 48 such events (3 distinct hours, EURUSD/GBPUSD), and **all 48 were resolved with ticks; 0 fell back to stop-first.**
- **Dukascopy throttling:** the datafeed returns HTTP 503 in bursts. `scripts/tick_fetch.py` retries with backoff, and fetches succeed within about 2 minutes. A bulk tick download (all hours) would be slow; it isn't needed for H4/D1 swing work.
- **Final tick-resolved re-run of the frozen portfolio_loop candidate** (WF 2016–2021):
  - trades 690 → 638
  - avgR 1x +0.044 → **+0.013**
  - avgR 1.5x +0.020 → **−0.010**
  - PF 1.10 → 1.03, p 0.13 → 0.38
  - It is not an edge.
- **Ignition H1–H5 with the resolver:** H1–H4 unchanged; H5 ≈ unchanged (+0.030 / +0.022R, PF 1.06, 3/6 years). **All FAIL.**

## M5 optimism finding (confirmed)
- The legacy M5 simulator (`entry_loop.sim`) checked the stop *before* moving it.
- So within one M5 bar a trade could take the 1R partial, move to break-even and be credited with the target, without checking whether price revisited the new break-even stop first.
- Only 1–5% of trades are affected, but each flip is worth about 2–3R. Per cell it costs −0.01 to −0.04R, which is the entire apparent edge of the frozen candidate.
- **Every earlier M5-based result (portfolio_loop, entry_loop, improve_loop) is optimistically biased by about 0.03R per trade.**
- The new swing engine simulates on the M1 path, with the stop checked first inside each M1 bar.

## Test suite
- `pytest -q`: **34 passed, 1 skipped** (local, 19 Nov). The skipped test needs the optional MetaTrader5 package.
- The remote count reported by the cloud agent was 35.

## Flaky / known issues
- **Memory:** running the ignition funnel (6 workers) alongside the H5 M1 resolver pass exhausted RAM. The H5 pass hung at 0% CPU and was killed.
  - Fix: jobs now run sequentially with ≤ 3 workers (`scripts/run_resolver_final.sh`). Rule: don't run two M1-loading pools at once.
- **Determinism:** the simulators are deterministic given the data and config. Re-runs reproduced the same trade counts.
  - Results do depend on the spread model, so `FXBT_SPREAD_DIR` must point to `data/spread_pinned_entry` to reproduce earlier loops.
- **Notion:** writes are queued asynchronously by the parent agent. A page update can land minutes after a push and must be checked, not assumed.
- **Git:** the box can't fetch or push. Pushes go via tarball → cloud agent cherry-pick, so **local SHAs differ from remote SHAs; the trees match** (e.g. local a165e73 = remote 318e796).
- **Background job:** an old `scripts/download.py --spread-only EURUSD GBPUSD` process from an earlier loop is still alive. It's harmless (spread files only) but should be stopped when idle.
- **Ticks:** only EURUSD and GBPUSD hours are cached (3 files).
