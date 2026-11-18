# Actions minute estimate (GitHub Free, private repo)

Included every month: **2,000 Linux minutes** and **500 MB** of Actions storage (artifacts and caches share that 500 MB). These workflows use `ubuntu-latest` only (1× minute multiplier). They do not use larger runners, macOS, or Windows.

Numbers below are wall-clock minutes for one `ubuntu-latest` job. A matrix sums every job. `pip install` is about 1–2 minutes per job because pip is not cached (a pip cache would eat the 500 MB quota).

| What you click | Jobs | Expected minutes |
|---|---|---|
| `tests` | 1 | 2–4 |
| `backtest`, one instrument, tuning, placeholder `config/backtest.yaml` | plan + 1 | 8–15 |
| `backtest`, one instrument, walk-forward, small grid (4 combos) | plan + 1 | 20–45 |
| `backtest`, all 6 instruments, tuning | plan + 6, two at a time | 50–90 |
| `holdout`, one instrument | plan + 1 | 8–15 |
| `build-data`, one FX pair, first time, spread off | plan + release + 1 | 15–30 |
| `build-data`, BTCUSD, first time | plan + release + 1 | 25–50 |
| `build-data`, ALL, spread `auto` and it is skipped, calendar skipped | plan + release + 6 | 90–160 |
| `build-data`, spread actually downloads (20 min cap per instrument) | + up to 20 each | +20–120 |
| `build-data`, calendar scrape succeeds | + 1 job | +20–40 |
| `build-data`, monthly refresh of one instrument | plan + release + 1 | 8–20 |
| Probe fails (HistData, Bitstamp, Dukascopy, or ForexFactory blocks the runner) | that job stops | 1–3 |

A full first `build-data` plus one EURUSD tuning smoke is about **100–180 minutes** if every source answers, or about **10 minutes** if the probes are blocked. Stay under **1,000 minutes in a month** so a retry still fits. There is no schedule, so nothing runs unless you press the button. A second click of the same workflow waits; it does not cancel the first one (that would waste the minutes already used).

Storage, not minutes:

- Release assets are not Actions artifacts. One instrument archive should be a few hundred MB and the workflow refuses anything over 1.9 GiB. Six archives can be a few GB. GitHub does not bill release storage on the Actions meter; do not turn on Git LFS or a paid storage pack for this.
- The backtest cache is optional and per instrument, keyed by the release tag and the asset's update time. Saving more than one instrument can pass 500 MB. The save step is allowed to fail, and the run still uses the release download. Do not raise the account spending limit to keep a bigger cache.
- Report artifacts are markdown, json, and png only, kept for 7 days. Expect well under 5 MB per run.

Do not enable: larger GitHub-hosted runners, macOS or Windows runners, `schedule` triggers, artifact retention above 7 days, or a spending limit above $0.
