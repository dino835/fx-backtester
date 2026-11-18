# ICT trend-continuation: rule sheet (plain English)

These are the rules exactly as they were tested. Times are local: London time for the London session, New York time for the New York session. Results are in [results.md](results.md).

## Words used
- **Swing high / swing low:** a 15-minute candle whose high (or low) is above (or below) the two candles on each side. It only counts once those two later candles have closed, so nothing is known in advance.
- **Break of structure (BOS):** a candle closes beyond the most recent swing high (up) or swing low (down) that hasn't already been broken.
- **Market structure shift (MSS):** the first break of structure in the session in the direction we want. It shows the session has turned our way.
- **Displacement leg:** the strong move that produced the break, from its starting low (or high) to the breaking candle.
- **Fair value gap (FVG):** a three-candle gap. For an up move, the third candle's low is above the first candle's high, leaving a price "hole". Price often comes back to fill it.
- **Inverted FVG (IFVG):** an old gap in the *opposite* direction that the displacement leg closed straight through. It flips from resistance to support (or the reverse).
- **Order block (OB):** the last opposite-colour candle where the displacement leg started, for example the last down candle before a strong up move.
- **Liquidity:** obvious highs and lows where stop orders sit: the Asian range, the London morning range, the prior hour, the prior day.
- **Liquidity grab:** price briefly trades through one of those lows (for a long) or highs (for a short) before turning.
- **Premium / discount:** above or below the middle of the prior day's range. Buy in discount, sell in premium.
- **R:** the money at risk on the trade. +1R means you made what you risked.

## Step 1: the day's trend (before the session)
1. Daily chart: find the breaks of structure. The daily trend is **up** if the last two breaks were both up, **down** if both were down, otherwise **no trend**, so no trade.
2. 4-hour chart: same rule.
3. Tested variants: daily trend only, 4-hour trend only, or both must agree.

## Step 2: the opening (confirm the session agrees)
1. Watch the London window (07:00-10:00 London) and the New York window (08:30-11:00 New York; S&P 500: 09:30-12:00 New York).
2. Wait for the first 15-minute break of structure **in the trend direction**. That is the entry signal.
3. Optional: require a **liquidity grab** first. Before the break, price must have taken out the Asian range (London session) or the London-morning range (New York session), or the previous hour's low (long) or high (short).

## Step 3: entry on the pullback
1. Find the zones left by the displacement leg: the FVG, the IFVG and the OB.
2. Place a **limit order** at the near edge of the chosen zone. Tested variants: FVG only, IFVG only, OB only, or whichever is nearest (ANY).
3. The order stays live until 12:00 London (London session) or 13:00 New York (New York session; S&P 500 14:00).
4. Cancel the order if price reaches the target first, or falls through the stop, before filling.
5. **Confluence count (optional filter).** Count how many of these are true, and require at least N (tested N = 0, 1, 2, 3):
   - the OB and FVG overlap;
   - the entry is in discount (longs) or premium (shorts) versus the prior day's range;
   - the break happened in the killzone (07:00-09:00 London; 08:30-10:00 New York; S&P 500 09:30-11:00);
   - the entry sits inside an unfilled 1-hour FVG pointing the same way (from the last 48 hours).
6. At most one trade per session: up to 2 a day (S&P 500: 1).

## Step 4: stop, target and exit
1. **Stop:** just beyond the zone, or beyond the swing that started the move (tested both). Add a small buffer of 0.1× the hourly ATR (ATR = average range of a candle). The stop is never closer than 0.5× the hourly ATR, so spreads don't eat the trade.
2. **Target:** a fixed 2R, or the next opposing liquidity (prior-day high/low, the Asian or London-morning range, or the session extreme). It uses the nearest one at least 1R away, capped at 4R.
3. **Manage:** at +1R, take half off and move the stop to break-even (the entry price).
4. **Time exit:** close anything still open at 16:00 London (London trades) or 16:00 New York (New York trades).

## Costs and testing
- Every trade pays the real spread, slippage and commission. Results are shown at normal costs and at 1.5× costs.
- Settings were picked on 4 years of data and tested on the next, unseen year (2016-2021). Every combination tried (384 per market) is counted when judging whether a result could be luck.
