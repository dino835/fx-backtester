"""Performance metrics and breakdowns (year / session / regime)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import indicators as I
from . import sessions as S


def max_drawdown(eq: pd.Series):
    peak = eq.cummax()
    dd = eq / peak - 1
    mdd = dd.min()
    # longest time below a previous peak
    under = dd < 0
    longest, start = pd.Timedelta(0), None
    for t, u in under.items():
        if u and start is None:
            start = t
        elif not u and start is not None:
            longest = max(longest, t - start); start = None
    if start is not None:
        longest = max(longest, eq.index[-1] - start)
    return float(mdd), longest


def trade_stats(tr: pd.DataFrame) -> dict:
    if tr is None or len(tr) == 0:
        return {"trades": 0}
    wins, losses = tr[tr.pnl > 0], tr[tr.pnl <= 0]
    gp, gl = wins.pnl.sum(), -losses.pnl.sum()
    return {
        "trades": int(len(tr)),
        "win_rate": float(len(wins) / len(tr)),
        "profit_factor": float(gp / gl) if gl > 0 else float("inf"),
        "expectancy_r": float(tr.r.mean()),
        "expectancy_usd": float(tr.pnl.mean()),
        "avg_win_r": float(wins.r.mean()) if len(wins) else 0.0,
        "avg_loss_r": float(losses.r.mean()) if len(losses) else 0.0,
        "net_pnl": float(tr.pnl.sum()),
        "total_costs": float(tr.costs.sum()),
        "sum_r": float(tr.r.sum()),
    }


def summary(res) -> dict:
    tr, eq = res.trades, res.equity
    out = trade_stats(tr)
    daily = eq.resample("1D").last().dropna()
    rets = daily.pct_change().dropna()
    rets = rets[daily.index[1:].day_of_week < 5] if res.inst_cfg.get("source") != "bitstamp" else rets
    ann = 365 if res.inst_cfg.get("source") == "bitstamp" else 252
    mdd, mdd_dur = max_drawdown(eq)
    yrs = max((eq.index[-1] - eq.index[0]).days / 365.25, 1e-9)
    downside = rets[rets < 0].std()
    trading_days = pd.Series(eq.index.normalize()).nunique()
    out.update({
        "start": str(eq.index[0].date()), "end": str(eq.index[-1].date()),
        "initial_equity": res.initial_equity, "final_equity": float(eq.iloc[-1]),
        "total_return": float(eq.iloc[-1] / res.initial_equity - 1),
        "cagr": float((eq.iloc[-1] / res.initial_equity) ** (1 / yrs) - 1) if eq.iloc[-1] > 0 else -1.0,
        "max_drawdown": mdd, "max_dd_duration_days": mdd_dur.days,
        "sharpe": float(rets.mean() / rets.std() * np.sqrt(ann)) if rets.std() > 0 else 0.0,
        "sortino": float(rets.mean() / downside * np.sqrt(ann)) if downside and downside > 0 else 0.0,
        "trades_per_day": float(out.get("trades", 0) / max(trading_days, 1)),
    })
    if out.get("trades"):
        out["calmar"] = float(out["cagr"] / abs(mdd)) if mdd < 0 else float("inf")
    return out


def regime_labels(bars: pd.DataFrame, adx_n=14, adx_trend=25, atr_n=14, vol_window_bars=None) -> pd.DataFrame:
    """Per-bar regime labels using only past data: trend/range from ADX, hi/lo vol from the
    ATR percentile over a trailing window (~60 trading days by default)."""
    if vol_window_bars is None:
        per_day = max(1, int(round(pd.Timedelta("1D") / (bars.index[1] - bars.index[0]))) if len(bars) > 1 else 1)
        vol_window_bars = per_day * 60
    a = I.adx(bars, adx_n)
    pr = I.rolling_pct_rank(I.atr(bars, atr_n) / bars["close"], vol_window_bars)
    return pd.DataFrame({
        "trend": np.where(a >= adx_trend, "trend", "range"),
        "vol": np.where(pr >= 0.5, "high_vol", "low_vol"),
        "adx": a, "atr_pct_rank": pr,
    }, index=bars.index)


def enrich(res, regime_tf: str | None = None) -> pd.DataFrame:
    """Add year/session/regime/weekday/direction labels to trades. regime_tf='D1' computes the
    trend/vol regime on daily bars (value of the last COMPLETED day at signal time)."""
    tr = res.trades.copy()
    if tr.empty:
        return tr
    st = pd.DatetimeIndex(tr.signal_time).as_unit("ns")
    if regime_tf:
        from .data.store import resample, TF
        hb = resample(res.bars, regime_tf)
        reg_h = regime_labels(hb, vol_window_bars=60 if regime_tf == "D1" else None)
        known = (hb.index + pd.Timedelta(TF[regime_tf])).as_unit("ns").asi8
        pos = np.searchsorted(known, st.asi8, side="right") - 1
        reg = reg_h.iloc[np.clip(pos, 0, None)].set_axis(st)
        reg.loc[pos < 0] = np.nan
    else:
        reg = regime_labels(res.bars).reindex(st)
    tr["year"] = pd.DatetimeIndex(tr.entry_time).year
    tr["session"] = [S.bucket(h) for h in pd.DatetimeIndex(tr.entry_time).hour]
    if "tag" in tr and tr["tag"].isin(["london", "ny"]).all():
        tr["session"] = tr["tag"]
    tr["trend_regime"] = reg["trend"].values
    tr["vol_regime"] = reg["vol"].values
    tr["weekday"] = pd.DatetimeIndex(tr.entry_time).day_name()
    tr["side_name"] = np.where(tr.side > 0, "long", "short")
    return tr


def breakdown(tr: pd.DataFrame, by: str) -> pd.DataFrame:
    rows = []
    for k, g in tr.groupby(by):
        s = trade_stats(g)
        rows.append({by: k, **{x: s[x] for x in ("trades", "win_rate", "profit_factor", "expectancy_r", "net_pnl", "sum_r")}})
    return pd.DataFrame(rows)


def yearly_returns(eq: pd.Series) -> pd.Series:
    y = eq.resample("YE").last()
    first = eq.iloc[0]
    return y.pct_change().fillna(y.iloc[0] / first - 1)
