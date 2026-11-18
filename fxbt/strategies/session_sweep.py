"""Boss's "Session Sweep Strategy" (spec: /workspace/shared/session-sweep-strategy.md).

Flow per traded session (London, New York), evaluated bar by bar on M5 closes:
  1. Bias: daily + 4H swing structure (HH/HL long, LH/LL short, mixed = none), weekly can veto/override.
  2. Levels: prior session high/low (Asian for London, London for NY) [+ optional previous-day H/L].
  3. Sweep (first `sweep_window_min` after the open): price trades through the level on the bias side
     (high for shorts, low for longs) and closes back inside. More than `max_closes_outside` closes
     beyond the level = breakout = no trade.
  4. Confirmation: MSS = close through the last confirmed small swing (fractal `mss_swing_len`) formed
     before the sweep extreme, before the entry deadline (`entry_deadline_min` after the open, ~12:00 London).
  5. Entry: resting limit at the FVG the MSS leg left (`entry_at` edge|mid). No FVG = no trade.
  6. Location: entry must sit in premium (>0.5) of the current session's range for shorts, discount for longs.
  7. Stop: sweep extreme +/- `atr_mult` x ATR(14). Skip if costs > `max_cost_to_risk` of the risk.
  8. Target: opposite extreme of the swept range. If the MSS (breakout) candle range > `runner_atr`
     x ATR: take `partial_frac` there, stop to break-even, trail the rest; else close all at target.
  9. Everything is flat by `flat_utc_hour`. Each session's outcome (signal or skip reason) is journaled.

Times: the spec says "Times are UTC+1" (boss is in Lagos, UTC+1 all year). Default `clock="fixed"`:
Asian 23:00-08:00 UTC, London 08:00-13:00 UTC, New York from 13:00 UTC. `clock="local"` instead
tracks London/NY daylight saving (London open 08:00 Europe/London, NY open 08:00 America/New_York),
which equals the fixed clock in winter. `clock="utc"` reads the same session hours on UTC (a "UTC-day"
framing used for BTC). `ny_open="cash"` anchors the NY session at the 09:30 America/New_York cash-equity
open (14:30 UTC in winter, 13:30 UTC in summer) instead of boss's 14:00 UTC+1; the London session then runs
until that open, so the NY reference range is everything from the London open to the cash open.

Round 2 adds switchable exits (`exit_mode`): spec (opposite extreme + runner, round 1), mid (50% of the
swept range), rX (fixed X R target, e.g. r1.5 / r2). The non-spec exits take `partial_frac` at `partial_r` R
then move the stop to break-even. `news_skip_ny` skips the whole NY session on days with a USD NFP/CPI/FOMC
release (journal reason `news_day`); the +/-30 min entry blackout is the engine's news filter (config).
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from .base import Strategy, register
from ..engine.backtester import Signal
from .. import indicators as I
from .. import structure as ST
from .. import confluence as CF
from ..data.store import resample

ASIA, LONDON, NY = 1, 2, 3
NAMES = {LONDON: "london", NY: "ny"}


def _map_htf(htf_index, values, tf_delta, base_close_ns):
    """Map HTF values (labelled by bar open) to base bars: value of the last HTF bar fully closed
    at or before each base bar's close."""
    known = (htf_index + tf_delta).as_unit("ns").asi8
    pos = np.searchsorted(known, base_close_ns, side="right") - 1
    out = np.where(pos >= 0, np.asarray(values)[np.clip(pos, 0, None)], 0)
    return out


@register
class SessionSweep(Strategy):
    name = "session_sweep"
    timeframe = "M5"
    default_params = {
        "clock": "fixed",            # fixed UTC+1 clock (spec) | local (DST-aware London/NY)
        "trade_sessions": ["london", "ny"],
        "weekdays_only": True,       # BTC trades 24/7 but the session model is a weekday FX concept
        "min_ref_bars": 12,          # prior session needs >= 1h of M5 bars to define a range
        # bias
        "htf_swing_len": 2,          # fractal half-width for D1/H4/W1 swings
        "bias_strict": False,        # False: per-TF bias = direction of the last close through a swing (the spec's
                                     # flip rule; HH/HL-LH/LL is what such a trend looks like). True: also require
                                     # the last two confirmed swing highs AND lows to agree (much stricter)
        "require_h4": True,          # D1 and H4 must agree
        "weekly_mode": "veto",       # veto | override | ignore
        # levels / sweep
        "levels": "session",         # session | session_pd | list of: session, pd, nbar, round, orb
        "sweep_window_min": 90,
        "sweep_min_atr": 0.0,        # min penetration beyond level, in ATRs
        "max_closes_outside": 2,     # M5 closes beyond the level tolerated (<=10 min) before it is a breakout
        # confirmation / entry
        "mss_swing_len": 2,          # fractal half-width of the "small swing" on M5
        "entry_deadline_min": 180,   # MSS must happen by open + this (12:00 London on boss's clock)
        "fvg_min_atr": 0.1,          # min FVG size in ATRs
        "entry_at": "edge",          # edge (first touch of the gap) | mid (50% of the gap)
        "fill_expiry_min": 60,       # unfilled limit cancelled after this
        "fib_range": "session",      # session (current session H/L so far) | ref (prior-session range) | none
        # risk shape
        "atr_n": 14,
        "atr_tf": "M5",              # timeframe of ATR(14) for stop buffer / runner test / FVG size
        "atr_mult": 0.5,
        "max_cost_to_risk": 0.15,    # skip if (spread + slippage + commission) > this share of the stop distance
        "min_rr": 1.0,               # target must be >= this many R away (judgment call; spec has none)
        "partial_frac": 0.5,
        "runner_atr": 1.5,
        "runner_trail_atr": 3.0,
        "flat_utc_hour": 21,
        # round-2 switches (defaults reproduce round 1)
        "exit_mode": "spec",         # spec | mid | r<X> (e.g. r1.5, r2)
        "partial_r": 1.0,            # non-spec exits: partial at this R, then stop to break-even
        "ny_open": "boss",           # boss (14:00 UTC+1 on the chosen clock) | cash (09:30 America/New_York)
        "d1_offset_h": 22,           # D1 bar rollover hour (UTC) for the bias; 0 = UTC midnight (BTC UTC-day framing)
        "news_skip_ny": False,       # skip NY session on USD NFP/CPI/FOMC days
        "news_skip_categories": ["NFP", "CPI", "FOMC"],
        # round-3 setup generation (defaults reproduce rounds 1-2)
        "bias_mode": "hard",         # hard (mixed bias = no trade; trade only with bias) | soft (mixed bias = trade both
                                     # sides; clear bias = with-bias only) | none (both sides always; bias kept in meta)
        "max_setups": 1,             # setups per session; >1 re-arms after a setup ends (signal or post-sweep skip)
        "nbar_n": 20, "nbar_tf": "H1",   # 'nbar' level: N completed bars' high/low before the session opens
        "round_grid": None,          # 'round' level grid (price units), e.g. 0.005 for EURUSD
        "orb_minutes": 30, "orb_max_range_atr": 1.2,   # 'orb' level: opening range of the session (skip if > x H1 ATR)
        # plug-in confluences (fxbt/confluence.py registry)
        "trigger": "mss_fvg",        # name or {"name":..., **params}
        "filters": [],               # extra filters, e.g. ["news_day", {"name": "location", "range": "ref"}]
        "cost_filter_base_costs": False,  # True: the cost filter ignores the run's cost multipliers, so a cost
                                          # stress test keeps the same trade set and only changes the P&L
    }

    # ------------------------------------------------------------------ prepare (vectorised)
    def prepare(self, bars):
        p = self.params
        bars = bars.copy()
        bars.index = bars.index.as_unit("ns")   # pandas 3 may infer us resolution; all *_ns math below assumes ns
        idx = bars.index
        n = len(bars)
        self.idx = idx
        self.o, self.h, self.l, self.c = (bars[k].to_numpy() for k in ("open", "high", "low", "close"))
        self.spread = bars["spread"].to_numpy() if "spread" in bars else np.zeros(n)
        step = idx[1] - idx[0] if n > 1 else pd.Timedelta("5min")
        self.step = pd.Timedelta("5min") if step > pd.Timedelta("5min") else step
        close_ns = (idx + self.step).asi8

        # --- session clock
        if p["clock"] in ("fixed", "utc"):
            bc = idx + pd.Timedelta(hours=1 if p["clock"] == "fixed" else 0)   # boss clock (UTC+1) | UTC
            hr = bc.hour.to_numpy() + bc.minute.to_numpy() / 60
            day = (bc.normalize().asi8 // 86_400_000_000_000).astype(np.int64)
            ny_open_hr = np.full(n, 14.0)
            dow = bc.day_of_week.to_numpy()
        else:
            lt = idx.tz_convert("Europe/London")
            bc = lt.tz_localize(None) + pd.Timedelta(hours=1)    # London local +1 == boss clock in winter
            hr = bc.hour.to_numpy() + bc.minute.to_numpy() / 60
            day = (bc.normalize().asi8 // 86_400_000_000_000).astype(np.int64)
            nyt = idx.tz_convert("America/New_York")
            # NY 08:00 local expressed on the same boss-clock axis
            offset = (bc - nyt.tz_localize(None)) / pd.Timedelta(hours=1)
            ny_open_hr = 8.0 + np.asarray(offset, dtype=float)
            dow = bc.day_of_week.to_numpy()
        if p["ny_open"] == "cash":
            nyt = idx.tz_convert("America/New_York")
            offset = (bc - nyt.tz_localize(None).tz_localize("UTC")) / pd.Timedelta(hours=1) if bc.tz is not None else \
                (bc - nyt.tz_localize(None)) / pd.Timedelta(hours=1)
            ny_open_hr = 9.5 + np.asarray(offset, dtype=float)
        if p["clock"] in ("fixed", "utc"):
            ny_end_hr = p["flat_utc_hour"] + (1 if p["clock"] == "fixed" else 0) + 1
        else:
            ny_end_hr = ny_open_hr + 8
        sess = np.zeros(n, np.int8)
        sess[(hr >= 0) & (hr < 9)] = ASIA
        sess[(hr >= 9) & (hr < ny_open_hr)] = LONDON
        sess[(hr >= ny_open_hr) & (hr < ny_end_hr)] = NY
        if p["weekdays_only"]:
            sess[dow >= 5] = 0
        open_hr = np.where(sess == LONDON, 9.0, np.where(sess == NY, ny_open_hr, 0.0))
        self.mins = (hr - open_hr) * 60
        self.sess, self.day = sess, day
        self.open_time_ns = idx.asi8 - (self.mins * 60e9).astype(np.int64)  # session open timestamp

        # --- prior-session ranges per day (known before the next session starts)
        df = pd.DataFrame({"day": day, "sess": sess, "h": self.h, "l": self.l})
        g = df[df.sess > 0].groupby(["day", "sess"]).agg(hi=("h", "max"), lo=("l", "min"), cnt=("h", "size"))
        def lookup(s_code):
            sub = g.xs(s_code, level="sess") if s_code in g.index.get_level_values(1) else pd.DataFrame(columns=["hi", "lo", "cnt"])
            m = pd.DataFrame({"day": day}).merge(sub, left_on="day", right_index=True, how="left")
            return m["hi"].to_numpy(float), m["lo"].to_numpy(float), m["cnt"].fillna(0).to_numpy()
        a_hi, a_lo, a_n = lookup(ASIA)
        l_hi, l_lo, l_n = lookup(LONDON)
        self.ref_hi = np.where(sess == LONDON, a_hi, np.where(sess == NY, l_hi, np.nan))
        self.ref_lo = np.where(sess == LONDON, a_lo, np.where(sess == NY, l_lo, np.nan))
        self.ref_n = np.where(sess == LONDON, a_n, np.where(sess == NY, l_n, 0))

        # --- HTF bias (D1 22:00 rollover, H4, W1 from Sunday 22:00)
        m = bars[["open", "high", "low", "close"]]
        if p["d1_offset_h"] == 22:
            d1 = resample(m, "D1")
        else:
            d1 = m.resample("24h", label="left", closed="left", offset=f"{int(p['d1_offset_h'])}h").agg(
                {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        h4 = m.resample("4h", label="left", closed="left").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        w1 = m.resample("168h", label="left", closed="left", origin=pd.Timestamp("2000-01-02 22:00", tz="UTC")).agg(
            {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        sl_ = p["htf_swing_len"]
        bd = _map_htf(d1.index, ST.structure_state(d1, sl_, p["bias_strict"]).to_numpy(), pd.Timedelta("1D"), close_ns)
        bh = _map_htf(h4.index, ST.structure_state(h4, sl_, p["bias_strict"]).to_numpy(), pd.Timedelta("4h"), close_ns)
        bw = _map_htf(w1.index, ST.structure_state(w1, sl_, p["bias_strict"]).to_numpy(), pd.Timedelta("7D"), close_ns)
        self.bias_d1, self.bias_h4, self.bias_w1 = bd, bh, bw
        self.bias = np.array([ST.combine_bias(a, b_, c_, p["weekly_mode"], p["require_h4"]) for a, b_, c_ in zip(bd, bh, bw)], dtype=np.int8)
        # previous day high/low
        self.pdh = _map_htf(d1.index, d1["high"].to_numpy(), pd.Timedelta("1D"), close_ns).astype(float)
        self.pdl = _map_htf(d1.index, d1["low"].to_numpy(), pd.Timedelta("1D"), close_ns).astype(float)

        # --- ATR
        base_tf = "M1" if self.step == pd.Timedelta("1min") else "M5"
        self.base_tf = base_tf
        if p["atr_tf"] in (None, base_tf):
            self.atr = I.atr(m, p["atr_n"]).to_numpy()
        else:
            hb = resample(m, p["atr_tf"])
            from ..data.store import TF
            self.atr = _map_htf(hb.index, I.atr(hb, p["atr_n"]).fillna(0).to_numpy(), pd.Timedelta(TF[p["atr_tf"]]), close_ns).astype(float)
            self.atr[self.atr == 0] = np.nan

        # --- H1 ATR (ORB range filter) and N-bar extremes, mapped causally
        h1 = m.resample("1h", label="left", closed="left").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        self.atr_h1 = _map_htf(h1.index, I.atr(h1, 14).fillna(0).to_numpy(), pd.Timedelta("1h"), close_ns).astype(float)
        lv = self._level_kinds()
        if "nbar" in lv:
            from ..data.store import TF
            nb = h1 if p["nbar_tf"] == "H1" else (d1 if p["nbar_tf"] == "D1" else resample(m, p["nbar_tf"]))
            dt = pd.Timedelta("1h") if p["nbar_tf"] == "H1" else (pd.Timedelta("1D") if p["nbar_tf"] == "D1" else pd.Timedelta(TF[p["nbar_tf"]]))
            self.nb_hi = _map_htf(nb.index, nb["high"].rolling(p["nbar_n"]).max().fillna(0).to_numpy(), dt, close_ns).astype(float)
            self.nb_lo = _map_htf(nb.index, nb["low"].rolling(p["nbar_n"]).min().fillna(0).to_numpy(), dt, close_ns).astype(float)
            self.nb_hi[self.nb_hi == 0] = np.nan; self.nb_lo[self.nb_lo == 0] = np.nan

        # --- small swings for MSS
        self.sw_h, self.sw_l = ST.fractal_swings(self.h, self.l, p["mss_swing_len"])
        self.swl_list, self.swh_list = [], []   # confirmed (index, price)

        # costs per unit price (set by runner via self.ic / self.rc)
        ic = getattr(self, "ic", {}) or {}; rc = getattr(self, "rc", {}) or {}
        if p.get("cost_filter_base_costs"):
            rc = {}
        self._slip_abs = ic.get("slippage", 0.0) * rc.get("slippage_mult", 1.0)
        self._slip_pct = ic.get("slippage_pct", 0.0) * rc.get("slippage_mult", 1.0)
        self._comm_rate = ic.get("commission_per_million", 0.0) / 1e6 * rc.get("commission_mult", 1.0)
        self._spread_mult = rc.get("spread_mult", 1.0)

        # plug-ins: legacy params map onto registered filters so round-1/2 configs keep working
        specs = []
        if p["fib_range"] in ("session", "ref"):
            specs.append({"name": "location", "range": p["fib_range"]})
        if p["news_skip_ny"]:
            specs.append({"name": "news_day", "categories": list(p["news_skip_categories"])})
        specs += list(p["filters"] or [])
        self.filters = [CF.build(x, CF.FILTERS) for x in specs]
        self.trigger = CF.build(p["trigger"], CF.TRIGGERS)
        for f in self.filters + [self.trigger]:
            f.prepare(self, bars)

        self.journal = []
        self.S = None
        return bars

    # ------------------------------------------------------------------ helpers
    def _cost(self, i, price):
        return self.spread[i] * self._spread_mult + 2 * (self._slip_abs + price * self._slip_pct) + 2 * price * self._comm_rate

    def _level_kinds(self):
        lv = self.params["levels"]
        if isinstance(lv, str):
            return ["session", "pd"] if lv == "session_pd" else [lv]
        return list(lv)

    def _record(self, outcome, reason, **extra):
        S = self.S
        rec = {"date": S["date"], "session": NAMES[S["sess"]], "bias": S["bias"], "outcome": outcome, "reason": reason,
               "ref_high": S["ref_hi"], "ref_low": S["ref_lo"], "sweep_time": S.get("sweep_time"), "mss_time": S.get("mss_time")}
        if self.params["max_setups"] > 1:
            rec["setup_n"] = S.get("setups", 0) + 1
        rec.update(extra)
        self.journal.append(rec)
        S["setups"] = S.get("setups", 0) + 1

    def _close_session(self, outcome, reason, **extra):
        """Session-level terminal event (pre-sweep): journal it and stop the session."""
        S = self.S
        if S is None or S.get("closed"):
            return
        S["closed"] = True
        if S.get("setups", 0) == 0 or outcome == "signal":
            self._record(outcome, reason, **extra)

    def _end_setup(self, outcome, reason, **extra):
        """A post-sweep setup ended (signal or skip). Re-arm if allowed, else close the session."""
        S = self.S
        if S is None or S.get("closed"):
            return
        self._record(outcome, reason, **extra)
        if S["setups"] < self.params["max_setups"]:
            if S.get("level") is not None:
                S["level"]["dead"] = True
            for k in ("mss_i", "mss_time", "mss_level", "fvg_tries", "pending_reason", "level", "ext", "ext_i", "sweep_time", "sweep_i", "side", "tb_n"):
                S.pop(k, None)
            S["phase"] = "wait"
            for lv in S["levels"]:
                if not lv["dead"]:
                    lv.update(out=False, closes=0, ext=np.nan, ext_i=-1)
        else:
            S["closed"] = True

    def _make_level(self, kind, side, price, opp):
        return {"price": float(price), "kind": kind, "side": side, "opp": float(opp), "out": False, "dead": False,
                "closes": 0, "ext": np.nan, "ext_i": -1}

    # ------------------------------------------------------------------ bar loop
    def on_bar(self, i, feats, ctx):
        p = self.params
        n_sw = p["mss_swing_len"]
        j = i - n_sw
        if j >= 0:
            if self.sw_l[j]:
                self.swl_list.append((j, self.l[j]))
            if self.sw_h[j]:
                self.swh_list.append((j, self.h[j]))
            if len(self.swl_list) > 50:
                self.swl_list = self.swl_list[-30:]
            if len(self.swh_list) > 50:
                self.swh_list = self.swh_list[-30:]

        s = self.sess[i]
        key = (self.day[i], s)
        S = self.S
        if S is not None and S["key"] != key:
            if S.get("phase") in ("swept", "await_fvg"):
                self._end_setup("skip", S.get("pending_reason") or "no_mss")
            self._close_session("skip", S.get("pending_reason", "no_sweep"))
            self.S = S = None
        if s not in (LONDON, NY) or NAMES[s] not in p["trade_sessions"]:
            return None
        if S is None:
            S = self.S = self._new_session(i, s, key)
        if S.get("closed"):
            return None
        mins_close = self.mins[i] + self.step / pd.Timedelta("1min")
        S["sess_hi"] = max(S["sess_hi"], self.h[i]); S["sess_lo"] = min(S["sess_lo"], self.l[i])
        h, l, c = self.h, self.l, self.c

        # opening-range levels appear once the range is complete
        if S.get("orb_pending") and mins_close >= p["orb_minutes"]:
            S["orb_pending"] = False
            hi, lo = S["sess_hi"], S["sess_lo"]
            a1 = self.atr_h1[i]
            if np.isfinite(a1) and a1 > 0 and hi - lo <= p["orb_max_range_atr"] * a1:
                for sd in S["sides"]:
                    S["levels"].append(self._make_level("orb", sd, hi if sd < 0 else lo, lo if sd < 0 else hi))
            return None

        # ---- phase: sweep detection on every candidate level
        if S["phase"] in ("wait", "outside"):
            if mins_close > p["sweep_window_min"]:
                self._close_session("skip", "breakout" if S["any_breakout"] or S["phase"] == "outside" else ("sweep_wrong_side" if S["wrong_side"] else "no_sweep"))
                return None
            if len(S["sides"]) == 1:   # note opposite-side sweeps for the journal
                sd = S["sides"][0]
                if sd < 0 and l[i] < S["ref_lo"] or sd > 0 and h[i] > S["ref_hi"]:
                    S["wrong_side"] = True
            pen = p["sweep_min_atr"] * (self.atr[i] if np.isfinite(self.atr[i]) else 0)
            for lv in S["levels"]:
                if lv["dead"]:
                    continue
                L, sd = lv["price"], lv["side"]
                through = (h[i] > L + pen) if sd < 0 else (l[i] < L - pen)
                if not lv["out"] and through:
                    lv["out"], lv["closes"], lv["ext"], lv["ext_i"] = True, 0, (h[i] if sd < 0 else l[i]), i
                elif lv["out"]:
                    if sd < 0 and h[i] > lv["ext"] or sd > 0 and l[i] < lv["ext"]:
                        lv["ext"], lv["ext_i"] = (h[i] if sd < 0 else l[i]), i
                if lv["out"]:
                    inside = (c[i] < L) if sd < 0 else (c[i] > L)
                    if inside:
                        S.update(phase="swept", level=lv, side=sd, ext=lv["ext"], ext_i=lv["ext_i"], sweep_time=self.idx[i], sweep_i=i)
                        break
                    lv["closes"] += 1
                    if lv["closes"] > p["max_closes_outside"]:
                        lv["dead"] = True
                        S["any_breakout"] = True
            else:
                S["phase"] = "outside" if any(lv["out"] and not lv["dead"] for lv in S["levels"]) else "wait"
                if S["levels"] and all(lv["dead"] for lv in S["levels"]) and not S.get("orb_pending"):
                    self._close_session("skip", "breakout")
                return None
            return None if S["phase"] != "swept" else self._after_sweep(i, S, mins_close, first=True)

        if S["phase"] in ("swept", "await_fvg"):
            return self._after_sweep(i, S, mins_close)
        return None

    def _new_session(self, i, s, key):
        p = self.params
        S = {"key": key, "sess": s, "date": str(pd.Timestamp(self.open_time_ns[i], tz="UTC").date()),
             "bias": int(self.bias[i]), "ref_hi": self.ref_hi[i], "ref_lo": self.ref_lo[i],
             "sess_hi": -np.inf, "sess_lo": np.inf, "phase": "wait", "any_breakout": False, "wrong_side": False,
             "open_ns": self.open_time_ns[i], "setups": 0, "levels": []}
        if self.ref_n[i] < p["min_ref_bars"] or not np.isfinite(S["ref_hi"]):
            S["closed"] = True
            self.journal.append({"date": S["date"], "session": NAMES[s], "bias": S["bias"], "outcome": "skip", "reason": "no_ref_range"})
            return S
        for f in self.filters:
            if f.hook == "session":
                why = f.check(self, i, S, None)
                if why:
                    S["closed"] = True
                    self.journal.append({"date": S["date"], "session": NAMES[s], "bias": S["bias"], "outcome": "skip", "reason": why})
                    return S
        bm = p["bias_mode"]
        if bm == "hard" and S["bias"] == 0:
            S["closed"] = True
            self.journal.append({"date": S["date"], "session": NAMES[s], "bias": 0, "outcome": "skip", "reason": "no_bias",
                                 "ref_high": S["ref_hi"], "ref_low": S["ref_lo"]})
            return S
        if bm == "none" or (bm == "soft" and S["bias"] == 0):
            sides = [-1, 1]
        else:
            sides = [-1 if S["bias"] < 0 else 1]
        S["sides"] = sides
        kinds = self._level_kinds()
        lv = []
        for sd in sides:
            for k in kinds:
                if k == "session":
                    lv.append(self._make_level("session", sd, S["ref_hi"] if sd < 0 else S["ref_lo"], S["ref_lo"] if sd < 0 else S["ref_hi"]))
                elif k == "pd" and np.isfinite(self.pdh[i]) and self.pdh[i] > 0:
                    lv.append(self._make_level("prev_day", sd, self.pdh[i] if sd < 0 else self.pdl[i], self.pdl[i] if sd < 0 else self.pdh[i]))
                elif k == "nbar" and np.isfinite(self.nb_hi[i]):
                    lv.append(self._make_level("nbar", sd, self.nb_hi[i] if sd < 0 else self.nb_lo[i], self.nb_lo[i] if sd < 0 else self.nb_hi[i]))
                elif k == "round" and p["round_grid"]:
                    g = float(p["round_grid"]); px = self.o[i]
                    up, dn = np.ceil(px / g) * g, np.floor(px / g) * g
                    lv.append(self._make_level("round", sd, up if sd < 0 else dn, S["ref_lo"] if sd < 0 else S["ref_hi"]))
        if "orb" in kinds:
            S["orb_pending"] = True
        S["levels"] = lv
        return S

    def _after_sweep(self, i, S, mins_close, first=False):
        p = self.params
        side = S["side"]
        h, l, c = self.h, self.l, self.c
        L = S["level"]["price"]
        if mins_close > p["entry_deadline_min"]:
            self._end_setup("skip", S.get("pending_reason") or ("no_mss" if S["phase"] == "swept" else "no_fvg"))
            return None
        if S["phase"] == "swept" and not first:
            # extend the sweep extreme; a renewed close beyond the level counts against the breakout limit
            if side < 0 and h[i] > S["ext"] or side > 0 and l[i] < S["ext"]:
                S["ext"], S["ext_i"] = (h[i] if side < 0 else l[i]), i
            beyond = (c[i] > L) if side < 0 else (c[i] < L)
            if beyond:
                S["level"]["closes"] += 1
                if S["level"]["closes"] > p["max_closes_outside"]:
                    self._end_setup("skip", "breakout")
                return None
        out = self.trigger.step(self, i, S, first)
        if out is None:
            return None
        if out[0] == "skip":
            self._end_setup("skip", out[1])
            return None
        tinfo = out[1]
        market = bool(tinfo.get("market"))
        entry = tinfo["entry"]
        atr = self.atr[S["mss_i"]] if "mss_i" in S else self.atr[i]
        if not np.isfinite(atr) or atr <= 0:
            self._end_setup("skip", "no_atr")
            return None
        stop = S["ext"] + p["atr_mult"] * atr if side < 0 else S["ext"] - p["atr_mult"] * atr
        risk = abs(stop - entry)
        em = p["exit_mode"]
        if em == "spec":
            target = S["level"]["opp"]
        elif em == "mid":
            target = (S["level"]["opp"] + S["level"]["price"]) / 2
        elif em.startswith("r"):
            target = entry + side * float(em[1:]) * risk
        else:
            raise ValueError(f"exit_mode {em}")
        info = {"entry": entry, "sl": stop, "tp": target, "side": side, "level": S["level"]["kind"],
                **{k: v for k, v in tinfo.items() if k not in ("entry", "trigger_i", "market")}}
        for f in self.filters:
            if f.hook == "setup":
                why = f.check(self, i, S, info)
                if why:
                    self._end_setup("skip", why, **info); return None
        if (target - entry) * side <= 0:
            self._end_setup("skip", "target_behind", **info); return None
        rr = abs(target - entry) / risk if risk > 0 else 0
        info["rr"] = rr
        if rr < p["min_rr"]:
            self._end_setup("skip", "low_rr", **info); return None
        cost = self._cost(i, entry)
        info["cost_to_risk"] = cost / risk if risk > 0 else np.inf
        if risk <= 0 or cost / risk > p["max_cost_to_risk"]:
            self._end_setup("skip", "cost", **info); return None
        m = tinfo.get("trigger_i", i)
        runner = em == "spec" and (h[m] - l[m]) > p["runner_atr"] * atr
        t_close = self.idx[i] + self.step
        day_flat = pd.Timestamp(self.idx[i].normalize()) + pd.Timedelta(hours=p["flat_utc_hour"])
        if day_flat <= t_close:
            day_flat += pd.Timedelta("1D")
        meta = {"session": NAMES[S["sess"]], "date": S["date"], "rr": round(rr, 3), "runner": bool(runner),
                "level": S["level"]["kind"], "fib": round(info.get("fib", np.nan), 3), "exit_mode": em}
        if p["bias_mode"] != "hard" or p["max_setups"] > 1:
            meta.update(with_bias=int(np.sign(S["bias"]) == side), setup_n=S.get("setups", 0) + 1, trigger=self.trigger.name)
        if market:
            sig = Signal(side=side, sl=stop, tag=NAMES[S["sess"]], exit_at=day_flat, meta=meta)
        else:
            sig = Signal(side=side, sl=stop, entry_limit=entry, cancel_if=target, tag=NAMES[S["sess"]],
                         expire_at=t_close + pd.Timedelta(minutes=p["fill_expiry_min"]), exit_at=day_flat, meta=meta)
        if runner:
            sig.partial_prices = [(target, p["partial_frac"])]
            sig.be_after_partial = True
            sig.trail_after_partial = True
            sig.trail_dist = p["runner_trail_atr"] * atr
        else:
            if market and em.startswith("r"):
                sig.tp_r = float(em[1:])      # R target measured from the actual fill
            else:
                sig.tp = target
            if em != "spec" and p["partial_frac"] < 1 and rr > p["partial_r"]:
                sig.partials = [(p["partial_r"], p["partial_frac"])]
                sig.be_after_partial = True
        self._end_setup("signal", "runner" if runner else ("target_only" if em == "spec" else "exit_" + em), **info)
        return sig
