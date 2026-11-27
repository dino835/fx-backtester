"""Glue: config -> bars -> strategy -> backtest -> metrics. Guards the hold-out."""
from __future__ import annotations
import copy
import pandas as pd
from .config import load_yaml, instruments, CONFIG
from .costs import apply_cost_profile, resolve_overnight
from .data.store import load_bars
from .engine.backtester import Backtester
from .strategies import base as strat_base
from . import metrics as M
from . import validation as V
from . import news as N

_BAR_CACHE: dict = {}


def get_bars(name, tf, start, end):
    key = (name, tf)
    if key not in _BAR_CACHE:
        _BAR_CACHE[key] = load_bars(name, tf, instruments()[name])
    b = _BAR_CACHE[key]
    s = pd.Timestamp(start, tz="UTC") if start else b.index[0]
    e = pd.Timestamp(end, tz="UTC") if end else b.index[-1] + pd.Timedelta(seconds=1)
    return b[(b.index >= s) & (b.index < e)]


def run(name: str, start=None, end=None, cfg: dict | None = None, params: dict | None = None,
        unlock_holdout=False, label="", warmup_days=30):
    cfg = copy.deepcopy(cfg or load_yaml(CONFIG / "backtest.yaml"))
    V.guard(start, end, unlock_holdout, label or f"{name} {cfg['strategy']['name']}")
    sc = cfg["strategy"]
    Strat = strat_base.get(sc["name"])
    strat = Strat(**{**sc.get("params", {}), **(params or {})})
    tf = sc.get("timeframe") or strat.timeframe
    ic = instruments()[name]
    # Overnight cost: only an explicit cost_profile applies costs.yaml (never active_profile
    # by default, or trend_d1 would silently leave the official 3%/yr financing path).
    if cfg.get("cost_profile"):
        ic = apply_cost_profile(ic, name, cfg["cost_profile"])
    cfg, ic = resolve_overnight(cfg, ic)
    strat.ic, strat.rc = ic, cfg
    strat.symbol = name
    # warm-up: load extra history before `start` so indicators are ready, then ignore its trades
    ws = (pd.Timestamp(start) - pd.Timedelta(days=warmup_days)) if start else None
    bars = get_bars(name, tf, ws, end)
    filters = []
    nf = cfg.get("news_filter", {})
    if nf.get("enabled"):
        cal = N.load_calendar()
        filters.append(N.NewsFilter(cal, instrument=name, categories=nf.get("categories"), impacts=nf.get("impacts"),
                                    before=nf.get("before_min", 30), after=nf.get("after_min", 30)))
    if start:
        st = pd.Timestamp(start, tz="UTC")
        filters.append(lambda t, st=st: t < st)  # no entries during warm-up
    res = Backtester(bars, strat, ic, cfg, filters).run()
    if start:
        st = pd.Timestamp(start, tz="UTC")
        res.equity = res.equity[res.equity.index >= st]
        res.bars = res.bars  # keep warm-up bars for regime labels
    return M.summary(res), res
