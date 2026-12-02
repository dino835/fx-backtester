# E3-B for MetaTrader 5 (MQL5)

Port of the **live Python E3-B signal bot** (this repo, `main` at `95dfc8e`) to MT5. **Signals only by default.**
No refinements, entry mode `market`, D1 EMA50/200 trend filter on the last *completed* daily bar.

| File | What it is |
|---|---|
| `E3B_Indicator.mq5` | Chart indicator: buy/sell arrows, entry/SL/TP lines, session range boxes, `Alert()` + push. Never trades. |
| `E3B_EA.mq5` | Optional EA, same logic. `InpAllowTrading = false` by default: alerts and push only, never calls `OrderSend`/`CTrade`. |
| `E3B_Core.mqh` | The strategy (ported from `fxbt/signals/e3b.py` and the E1/E2 helpers). Shared by both. |
| `E3B_Common.mqh` | Server-time setup, alert text, `Alert`/push helpers. Shared by both. |
| `tests/` | Off-terminal test kit (C++ shim + Python reference). Not needed to use the indicator. |

> Test on a **demo** account first. Not financial advice. Nothing here connects to a broker or places a trade on its own.

## 1. What the strategy does (same as the Python)

* Sessions (all on UTC, converted to New York / London wall clock with each region's own DST):
  * **Asia hunt**: from 08:00 London to 07:00 New York. Range = previous NY-day 19:00 NY up to the 08:00 London bar, plus the last M15 swing high/low of the last 24 h.
  * **London-open hunt**: same window as Asia. Range = previous weekday 08:00-16:00 NY, plus the same M15 swings.
  * **NY-open hunt**: from 08:00 NY to 15:00 NY. Range = 08:00 London to 08:00 NY, plus the M15 swings.
* D1 filter: EMA50 vs EMA200 on the **last completed UTC daily close**. EMA50 > EMA200 allows only BUYs (sweep of the range low); EMA50 < EMA200 allows only SELLs (sweep of the range high).
* Sweep + rejection candle (or break of structure), "E2" location rules (entry within 0.15 x range or 0.35 x ATR of the sweep extreme, entry on the correct half of the range), then entry at the **open of the next M5 bar**.
* Stop = sweep extreme -/+ 0.15 x ATR(14). TP = **1R reference** target (as in the Telegram message). Session flatten: 08:00 NY (Asia/London) or 16:00 NY (NY).
* At most 4 legs per New York day per symbol (across the three sessions).
* Evaluated on **closed M5 bars only**. A signal needs its fill bar to close first (the Python re-checks the cap, ATR and stop on that bar), so the alert fires about **5 minutes after the entry price printed**. Signals never repaint.

## 2. Install

Copy files, then compile in MetaEditor. Quoted `#include "..."` only looks in the *same folder*, so the two `.mqh` files must sit next to each `.mq5`:

1. MT5: **File > Open Data Folder**, then open `MQL5`.
2. Indicator: create `MQL5\Indicators\E3B\` and copy `E3B_Indicator.mq5`, `E3B_Core.mqh`, `E3B_Common.mqh` into it.
3. EA (optional): create `MQL5\Experts\E3B\` and copy `E3B_EA.mq5`, `E3B_Core.mqh`, `E3B_Common.mqh` into it.
   (Alternative: put the two `.mqh` in `MQL5\Include\E3B\` and change the two include lines to `#include <E3B\E3B_Common.mqh>` / `<E3B\E3B_Core.mqh>`.)
4. Open the `.mq5` in MetaEditor (double-click, or F4 from MT5) and press **F7** (Compile). It must say `0 errors`.
5. Back in MT5: right-click the **Navigator** panel > **Refresh**. Drag *E3B > E3B_Indicator* onto an **M5 chart** (EA: *Experts > E3B > E3B_EA*).
6. No DLL imports or WebRequest permissions are needed.

Recommended chart: **M5**, one chart per symbol (XAUUSD, EURUSD, GBPUSD, USDJPY, USDCAD). Other timeframes work (signals are computed from M5 data) but boxes/arrows are easiest to read on M5.

## 3. Push notifications to your phone

1. Install the MetaTrader 5 app on your phone, open **Settings > Chat and messages**, note the **MetaQuotes ID**.
2. Desktop MT5: **Tools > Options > Notifications**, tick *Enable Push Notifications*, paste the MetaQuotes ID, press **Test**.
3. Keep `InpAlertPush = true` (default). Limits: 255 characters, about 2 pushes per second and 10 per minute. A message looks like:
   `E3-B SELL XAUUSD [Asia] entry 3647.20 SL 3654.74 TP 3639.66 | bar 2026.12.02 10:55 server / 09:55 UTC`
4. The popup (`InpAlertPopup`) and the Experts-log line (`InpAlertLog`) can be switched off independently.

## 4. Algo Trading button

* **Indicator:** the Algo Trading button does not matter. It never trades.
* **EA, signals only (default):** you can leave **Algo Trading OFF**. Alerts and push still work. Keep it off unless you deliberately want orders.
* **EA with orders:** both are needed: `InpAllowTrading = true` **and** the Algo Trading button ON. On a real account the EA also needs `InpAllowLiveAccount = true`; otherwise it refuses and only alerts.
  Orders use `InpRiskPercent` of equity (default 0.5 %), SL from the signal, TP = 1R from the actual fill (`InpTpR`), magic `InpMagic`, max `InpMaxPositions` open. Lots are rounded **down**; if the minimum lot would exceed the risk budget the trade is skipped. A trade is skipped if price drifted more than `InpMaxDriftATR` x ATR from the signal entry, or the SL/TP is inside the broker stop level.
  Positions are closed at the session flatten time. If you set `InpAllowTrading = false` later, the EA stops managing existing positions (it never touches CTrade while false), so close them by hand.
* The EA does **not** implement the Python backtest's chandelier trailing stop. It uses SL, 1R TP and the session flatten, the same exits the live bot's tracking uses.

## 5. Server time (important)

The strategy runs on **UTC**; MT5 bar times are broker **server time**. The code converts using these inputs (same in indicator and EA):

| Input | Meaning |
|---|---|
| `InpServerUTCOffsetHours` | Server offset from UTC in **standard (winter)** time, in hours (e.g. `0`, `2`). |
| `InpServerDST` | How the server clock changes in summer: `NONE` (fixed), `EU` (+1 h on EU DST dates), `US` (+1 h on US DST dates). |
| `InpAutoDetectOffset` | If true, reads the *current* offset from `TimeTradeServer() - TimeGMT()` (rounded to 30 min) and derives the winter base from it using `InpServerDST`. **Not available in the Strategy Tester** (TimeGMT is simulated there); the tester falls back to the manual values. It also needs your PC clock/time zone to be correct. |

| Broker | Server time | Settings |
|---|---|---|
| **Exness** | Always **UTC+0**, no DST (Exness help centre: "Our trading servers follow the UTC+0 timezone"). | `InpServerDST = NONE`, offset `0`. Auto-detect is fine. |
| **HeadWay** | **GMT+2 in winter, GMT+3 in summer**, changing with **EU DST** (their notices: GMT+3 -> GMT+2 on 26 Oct 2025, GMT+3 from 30 Mar 2025). | `InpServerDST = EU`, offset `2`. Auto-detect is fine (it keeps base 2 in winter and summer). |

Always verify on your own account: open Market Watch, compare the server clock (top of the Market Watch window or the Data Window time) with UTC at time.is/UTC. If your broker's clock changes on **US** dates instead (many "NY-close" servers), use `InpServerDST = US`.
Wrong offset = wrong sessions = wrong signals (the hunts would start at the wrong hour).

DST rules match Python's `zoneinfo` for 2007 onward: US = second Sunday of March to first Sunday of November; London/EU = last Sunday of March to last Sunday of October (switching 01:00 UTC). The Python quirks around DST Mondays (`Timestamp - Timedelta(days=1)` is an absolute 24 h) are reproduced on purpose.

## 6. Symbol names

The strategy is symbol-agnostic: **run the indicator/EA on the chart symbol**, whatever it is called.

* **Exness** (Help Centre, "Account type suffixes"): Standard `m` (`XAUUSDm`, `EURUSDm`), Standard Cent `c`, Pro no suffix (`XAUUSD`), Raw Spread no suffix (the table also lists `r`, e.g. `XAUUSDr`), Zero `z` (the table also lists a no-suffix variant). Exness also states that platforms do not use account suffixes, so **check Market Watch** for the exact name on your account.
* **HeadWay**: the instrument pages list plain `XAUUSD`, `EURUSD`, ... for Cent/Standard/Pro on MT5. **Check Market Watch** (right-click > Symbols) for any suffix on your account.
* **EA scanning several symbols from one chart:** set `InpScanList = true`, list base names in `InpBaseSymbols` (default `EURUSD,GBPUSD,USDJPY,XAUUSD,USDCAD`) and put the broker suffix in `InpSymbolSuffix` (e.g. `m`). Each name must exist in the server's symbol list. With `InpScanList = false` the EA uses the chart symbol and ignores the suffix.
* The indicator always uses its own chart symbol.

## 7. Known differences from the Python engine

1. **Data feed.** The Python bot reads Yahoo Finance (`{PAIR}=X` for FX, COMEX gold futures `GC=F` for XAUUSD, often 10-15 min late). MT5 uses your broker's spot bid prices. Ranges, ATR and sweeps differ a little, so some signals will differ in price, timing, or exist on one side only. XAUUSD differs most (futures vs spot, different session gaps).
2. **D1 filter data.** Python uses the Yahoo daily frame (about 2 years). MT5 builds **UTC-day closes from H1 bars** (weekdays only; default 800 days) and computes the EMAs exactly like pandas (`ewm(adjust=False, min_periods=n)`). This does not depend on the broker's D1 candle boundary. The EMA seed starts at the first loaded day, so values converge to the Python ones within a few decimals. Needs about 205+ days of H1 history on the server; open an H1 chart and scroll back if the log says "not enough D1 history".
3. **Fill price.** Entry = open of the fill M5 bar (the Python uses the first M1 open of that bar; identical when M1 data exists). Zero cost, as in the bot. Real fills are bid/ask; buys fill at the ask.
4. **Alert delay.** Alert after the fill bar closes (~5 min after entry), same as the bot's design. The EA enters at the then-current price (guarded by `InpMaxDriftATR`).
5. **TP.** 1R reference target, not the backtest's chandelier trail. (The Python's own backtest has no hard TP.)
6. **History window.** `InpHistoryDays` (default 30) of M5. ATR is Wilder-seeded at the start of the window; it converges after a few hundred bars. The first London date in the loaded data is skipped (it may be a partial day).
7. **Weekends** (UTC Saturday/Sunday bars) are dropped, as in the Python (`weekdays_only`). Brokers with Sunday candles are handled.
8. **Missing bars / holidays.** If the broker has gaps, bar indexes shift the same way they would in a Python frame with gaps; the Python's M1 path is not modelled.
9. **Cap.** 4 legs per NY day per symbol is enforced inside the signal logic (not by the EA position count). `InpMaxPositions` is an extra EA-only limit.
10. **Duplicate protection.** Alerts are de-duplicated per symbol with a terminal Global Variable (`E3B_IND_<symbol>_last`, `E3B_EA_<symbol>_last`) and a freshness window (`InpFreshMinutes`, default 20 like the bot). Removing the indicator for longer than that window means missed signals are not replayed.

## 8. Objects and buffers

* Objects are named `E3B_...` and removed when the indicator is removed. Boxes show each hunt's **anchor** range (blue Asia, orange London, purple New York); the live working range expands after the first 30 minutes of a hunt.
* Buffers for `iCustom`/`CopyBuffer` (0.0 = none): `0` buy price, `1` sell price, `2` entry, `3` SL, `4` TP, `5` session (1 Asia, 2 London, 3 NY). A signal sits on the chart bar that holds the fill bar. Read shift 1 on an M5 chart.

## 9. How it was tested

`tests/` converts `E3B_Core.mqh` mechanically to C++ (`build.sh`) and runs it on real M5/H1 bars (Yahoo, 5 symbols, about 2.5-3 months of M5 and 2 years of H1) next to the **unchanged Python** `fxbt.signals.e3b` (`py_reference.py`, `compare.py`): signals, entry, SL, TP, ATR, flatten time, rejection/BOS flag, on the full series and on truncated "now" times (what a live indicator sees), under UTC, EU-DST and US-DST server clocks. See the report in the commit message for the numbers.

**Compile status:** the `.mq5`/`.mqh` files were **not** compiled with MetaEditor by the author (no Windows/MetaEditor on the build box; a Wine + MetaEditor attempt did not produce a compile log). `E3B_Core.mqh` (the logic) was compiled as C++ through the shim and verified as above; `E3B_Common.mqh`, `E3B_Indicator.mq5` and `E3B_EA.mq5` were reviewed by hand against the MQL5 reference. If F7 shows any error or warning, send the exact text and it is a quick fix.
