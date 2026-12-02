# E3-B on TradingView (Pine v5)

Port of the **live E3-B** logic on `main` @ `95dfc8e` (`fxbt/signals/e3b.py`, `fxbt/live/scan.py`): `entry_mode=market`, trend filter `d1_ema` (D1 EMA50 vs EMA200 of the last *completed* day), F10 off, no refinements. Signals only; nothing here trades by itself.

| File | What it is |
|---|---|
| `e3b_strategy.pine` | `strategy()`: entries, SL, trail, session flatten, 1R TP reference lines, Strategy Tester. |
| `e3b_indicator.pine` | `indicator()`: same logic, labels/lines, `alertcondition()` BUY/SELL and an `alert()` with dynamic text. |

## Add to a chart
1. Open a chart, set the timeframe to **5 minutes** (the scripts stop with an error on any other timeframe).
2. Pine Editor (bottom panel) -> **Open -> New blank indicator** -> delete the template -> paste the whole file -> **Save** -> **Add to chart**. Do this once per file (strategy and indicator are separate scripts; you need only one of them for alerts).
3. Repeat on one chart per pair: EURUSD, GBPUSD, USDJPY, XAUUSD, USDCAD.

### Alerts (indicator)
- **Alert condition version:** Alerts (clock icon) -> Create Alert -> Condition: `E3-B sig` -> pick **E3-B BUY** or **E3-B SELL** -> Trigger: *Once Per Bar Close* -> Notifications as you like -> Create. Message is prefilled: `E3-B SELL XAUUSD | entry <Entry> SL <SL> TP(1R) <TP> | trail Chandelier(22,3xATR14), flat ...` (uses `{{ticker}}` and the plotted Entry/SL/TP). Make one BUY and one SELL alert per chart.
- **Dynamic-text version:** Create Alert -> Condition: `E3-B sig` -> **Any alert() function call** -> Once Per Bar Close. One alert covers BUY and SELL and adds the session name. Use either this or the BUY/SELL pair, not both (you would get duplicates).
- Strategy alerts: Create Alert -> Condition: `E3-B` -> *Order fills only* (default message `{{strategy.order.action}} ...`).

## What you see
Orange / aqua / purple lines = the Asia / London / NY working range (anchor high and low) while that session is hunting. Background green/red = D1 filter bullish/bearish (buys only after a low sweep, sells only after a high sweep). Label + three lines at each signal: grey entry, red SL, green TP (1R reference, like the Telegram bot; the backtest itself has no hard TP).

## Chart settings that must match
- **Timeframe: M5.** The engine runs on M5 bars (ATR(14), swings, Chandelier(22) are all M5). Backtest fills used M1 opens; on M5 the next-bar open is the same price.
- **Timezone: nothing to match.** All session logic uses the explicit inputs `America/New_York` and `Europe/London` (DST-aware, same as Python), independent of the chart timezone. Leave those two inputs alone. Your chart timezone only changes the axis labels (e.g. Lagos UTC+1: London 08:00 shows as 09:00 in winter).
- **Session times used (NY / London clock):** Asia and London hunts run from 08:00 London until 07:00 NY; the NY hunt runs 08:00-15:00 NY. A sweep can only *start* in the first 30 minutes of a session. Asia anchor = high/low from NY 19:00 (previous day) to London 08:00; London anchor = previous weekday's 08:00-16:00 NY range; NY anchor = London 08:00 to NY 08:00; each also takes the last confirmed M15 3-bar swing (<=24h old). Trades are flattened at **08:00 NY** (Asia/London) or **16:00 NY** (NY). Max 4 signals per NY day.
- **Symbols:** use a 24h spot-FX feed with the whole week of M5 history, e.g. `OANDA:EURUSD`, `OANDA:GBPUSD`, `OANDA:USDJPY`, `OANDA:USDCAD`, `OANDA:XAUUSD`. Note the live Telegram bot reads **Yahoo**, where gold is the COMEX future (`GC=F`, shown on TradingView as `COMEX:GC1!`), not spot; to compare with bot messages use `COMEX:GC1!`. Other feeds shift levels by the spot/futures basis, so prices (and occasionally whether a sweep happens) differ.
- **History:** needs ~10 months of daily bars for EMA200 and about 2 days of M5 bars. Free plans cap intraday history, so the Strategy Tester only covers what TradingView loads (it will not reproduce the 2016-2021 backtest).

## Strategy mechanics (`e3b_strategy.pine`)
Orders go in at the **close of the setup candle** and fill at the **next bar's open**, which is the backtester's fill. On the next bar's close the script re-checks the fill-dependent rules (entry cap, correct half, 0.3xATR minimum risk); if they fail it closes the trade at the next open (comment `fill checks failed`; about 11% of orders in 2019-20, small P&L either way). Stop = sweep extreme +/- 0.15xATR. Exit = ratcheting stop: tighter of `extreme -/+ 3xATR(14)` and Chandelier(22,3), updated on M5 closes, then flatten at session end. Tick the input *Hard TP at 1R* to use the 1R line as a real take-profit (not the backtest behaviour). Sizing: 0.5% of equity risked per trade, zero commission/slippage (zero-cost, as in the study). One position at a time.

## Known differences from the Python engine
1. **Feed:** Python used HistData spot M1 (backtest) and Yahoo (live bot); TradingView uses its own bars. Expect small level differences and a few different signals.
2. **D1 filter:** TradingView's daily bar rolls at 17:00 NY; Python used UTC-midnight days (backtest) / Yahoo days (live). The sign of EMA50 vs EMA200 only differs on rare days right at a crossover. EMA seeding differs slightly (converged).
3. **Intrabar order:** Python walked M1 bars for SL/trail; TradingView walks its own M5 O-H-L-C path. If a bar touches both a stop and a favourable level the result can differ. (Modelled on M5 bars, the exit path reproduced the official R within 0.02R on all 781 test trades; TradingView's emulator can differ a little from that model.)
4. **First-bar stop:** the initial stop on the fill bar uses ATR of the setup candle; Python uses the fill bar's ATR (difference <= 0.15 x the ATR change of one bar, a few ticks). The final stop is the Python value from the next close.
5. **Asia vs London on the same morning:** Python resolves all Asia signals before London; Pine takes them in time order (it applies the same "one signal per fill bar" rule: if both fire on the same bar, Asia wins). The 4-per-day cap is first-come in Pine.
6. **LN anchor quirks:** on a market holiday Python has no prior-NY range, and Pine copies that. Python also has a pandas DST quirk (first Monday after the US clocks change) where the prior-NY window is empty, so Python skips the LN prior-NY anchor that day; Pine uses the correct window. Result: 4 extra London signals over 2019-2021 (see check below).
7. **Realtime:** the indicator prints at the close of the bar *after* the setup candle (as the live bot sees it), so an alert arrives ~5 minutes after the entry price. The strategy orders at the setup candle's close.
8. **No news filter, no spread:** same as the zero-cost study. Pine drawings are capped at 500 lines/labels.

## Checks done off-TradingView (Pine cannot run on the build box)
- The `hunt()` state machine, anchors, M15 swings, D1 filter, caps and day cap were transliterated line by line to Python (`mirror2.py`, not committed) and run against `fxbt.signals.sig_e3` on 5 markets, 2019-2021: **1,275 of 1,275 signals identical (entry and stop to 1e-9), plus 4 extra London signals** (the DST-Monday quirk in 6 above). Both Pine files parse with `pynescript`; there is no free Pine compiler, so the first load in TradingView is the real compile test.
- **2 Dec 2026, Yahoo bars:** the logic fires exactly one signal: XAUUSD Asia SELL, setup candle 10:50 Lagos, entry bar 10:55 Lagos at 3647.20, SL 3654.74, TP(1R) 3639.66 (BOS entry), M5 stop-out in the 11:25 Lagos bar = -1R. No other pair signals (EURUSD/GBPUSD bearish, need a high sweep; USDJPY/USDCAD bullish, need a low sweep). Gold's D1 filter is bearish (EMA50 3959 < EMA200 4200).
