# Live E3-B signals

A GitHub Actions bot that watches the frozen **E3-B** setup (Asia, London-open and NY-open sweeps; buy only at the swept low, sell only at the swept high; D1 EMA50/200 filter; 0.15×ATR stop; Chandelier(22, 3×ATR14) trail; session flatten) and posts **signals only** to Telegram. It never places orders, never talks to a broker, and does not change the repo `dry_run=True` default.

## Data source and delay

**Yahoo Finance** via `yfinance`, no account and no API key. The source is pluggable (`fxbt/live/source.py`).

| Market | Yahoo symbol | Typical delay (just-closed bars, tested 1 Dec 2026) |
|---|---|---|
| EURUSD, GBPUSD, USDJPY, USDCAD | `{PAIR}=X` | M5 ~0–5 minutes; M1 was near-live (seconds) |
| XAUUSD | `GC=F` (COMEX gold futures) | Often 10–15 minutes behind FX |

Quirks:

- `XAUUSD=X` is not listed. Gold is the front COMEX future, not spot, so the level can differ from a broker's XAUUSD quote (basis). `GC=F` also has Globex session gaps.
- Intraday FX stamps come back in `Europe/London`, gold in `America/New_York`. The bot converts everything to UTC before running E3.
- Only **just-closed** bars are used (the still-forming M5/M1 bar is dropped). The in-progress daily bar is kept but the D1 filter uses only completed days, same as the backtest.
- Yahoo caps intraday history (about 7 days of 1-minute, 60 days of 5-minute). Daily history is long enough for EMA200.
- Prices are Yahoo mid/last, not a broker bid/ask. Do not use `EUR=X` (that series is inverted).
- Yahoo daily uses a midnight session, not the backtest's 22:00 UTC FX rollover, so the D1 EMA50/200 flip can differ on a rare close near the crossover.
- GitHub cron itself can lag **5–15 minutes**, on top of the feed delay.

## What a Telegram post contains

A header that this is signals only and not financial advice; pair; session (Asia / London / New York); BUY or SELL; entry; SL; a **1R reference target** (the backtest has no hard take-profit); the word **trail** with `Chandelier(22, 3×ATR14) from the trade extreme`; the session flatten time in America/New_York and Africa/Lagos; and a timestamp in **Africa/Lagos**.

## De-dupe

Posted signal IDs (`pair|session|NY-date|side|bar-time`) live in `reports/live_signals/state.json`. Entries older than 7 days are pruned. The workflow commits the file back with `[skip ci]` under a `live-signals` concurrency group so two runs cannot race. The file is also touched at least once a day (even with no new signal) so the scheduled workflow is not auto-disabled after 60 days of no repo activity.

## Repo secrets

Settings → Secrets and variables → Actions → New repository secret. Add both:

- `TELEGRAM_BOT_TOKEN` — token for `@spicyviper_copy_bot`
- `TELEGRAM_CHAT_ID` — destination chat id

Never commit them. The GitHub CLI on the build box is not logged in, so these have to be set in the GitHub UI (or by someone who can write Actions secrets).

## Manual run and pause

Actions tab → **live-signals** → Run workflow.

- Leave `test_message` off to scan and post any fresh E3-B setup.
- Turn `test_message` on to send a heartbeat only.

To pause: on that same workflow page, click **Disable workflow**. Re-enable the same way. You can also stop a single run with Cancel.

## Local dry-run

```bash
python scripts/live_signals.py --dry-run
python scripts/live_signals.py --test-message --dry-run
```

Live posting reads `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` from the environment. Do not echo those values.
