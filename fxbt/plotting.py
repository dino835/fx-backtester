"""Annotated M5 candlestick charts for session-sweep trades and skipped setups."""
from __future__ import annotations
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd


def candles(ax, df):
    x = np.arange(len(df))
    up = df.close >= df.open
    ax.vlines(x, df.low, df.high, color="k", lw=0.6)
    ax.bar(x[up], (df.close - df.open)[up], bottom=df.open[up], color="#2ca02c", width=0.7)
    ax.bar(x[~up], (df.open - df.close)[~up], bottom=df.close[~up], color="#d62728", width=0.7)
    return x


def plot_setup(bars: pd.DataFrame, rec: dict, trade: dict | None, path, title: str, clock="fixed"):
    """rec = journal row (date, session, ref_high, ref_low, sweep_time, mss_time, entry, sl, tp, fvg_*)."""
    day = pd.Timestamp(rec["date"], tz="UTC")
    start = day - pd.Timedelta(hours=1)                    # Asian open 23:00 UTC (00:00 UTC+1)
    end = day + pd.Timedelta(hours=21)
    if trade is not None and pd.notna(trade.get("exit_time")):
        end = max(end, pd.Timestamp(trade["exit_time"]) + pd.Timedelta(hours=1))
    df = bars[(bars.index >= start) & (bars.index < end)]
    if df.empty:
        return
    fig, ax = plt.subplots(figsize=(15, 6.5))
    x = candles(ax, df)
    pos = lambda t: np.searchsorted(df.index.values, np.datetime64(pd.Timestamp(t).tz_convert("UTC").tz_localize(None), "ns")) if t is not None and pd.notna(t) else None
    lon = pos(day + pd.Timedelta(hours=8)); ny = pos(day + pd.Timedelta(hours=13))
    for t, lab in [(lon, "London 09:00 (UTC+1)"), (ny, "NY 14:00 (UTC+1)")]:
        if t is not None:
            ax.axvline(t, color="grey", ls=":", lw=1); ax.text(t, ax.get_ylim()[1], lab, fontsize=8, va="top")
    s0 = lon if rec["session"] == "london" else ny
    s1 = s0 + 36 if s0 is not None else None
    if pd.notna(rec.get("ref_high")):
        ref0 = pos(day - pd.Timedelta(hours=1)) if rec["session"] == "london" else lon
        ax.hlines([rec["ref_high"], rec["ref_low"]], ref0, s1, colors="tab:blue", lw=1.2)
        ax.text(ref0, rec["ref_high"], " prior-session high", color="tab:blue", fontsize=8, va="bottom")
        ax.text(ref0, rec["ref_low"], " prior-session low", color="tab:blue", fontsize=8, va="top")
    for key, col, lab in [("sweep_time", "purple", "sweep"), ("mss_time", "orange", "MSS")]:
        t = pos(rec.get(key)) if rec.get(key) is not None else None
        if t is not None and t < len(df):
            ax.annotate(lab, (t, df.high.iloc[t]), xytext=(t, df.high.iloc[t] + (df.high.max() - df.low.min()) * 0.06),
                        arrowprops=dict(arrowstyle="->", color=col), color=col, fontsize=9, ha="center")
    if pd.notna(rec.get("fvg_bottom", np.nan)):
        t = pos(rec.get("mss_time")) or s0
        ax.add_patch(Rectangle((t - 2, rec["fvg_bottom"]), 14, rec["fvg_top"] - rec["fvg_bottom"], color="gold", alpha=0.4, label="FVG"))
    for key, col in [("entry", "black"), ("sl", "red"), ("tp", "green")]:
        v = rec.get(key)
        if v is not None and pd.notna(v):
            ax.hlines(v, s0, min(len(df) - 1, (s0 or 0) + 80), colors=col, ls="--", lw=1)
            ax.text(min(len(df) - 1, (s0 or 0) + 80), v, f" {key} {v:.5g}", color=col, fontsize=8, va="center")
    if trade is not None:
        e, xo = pos(trade["entry_time"]), pos(trade["exit_time"])
        ax.scatter([e], [trade["entry"]], marker="v" if trade["side"] < 0 else "^", s=90, color="blue", zorder=5)
        if xo is not None and xo < len(df):
            ax.scatter([xo], [trade["exit"]], marker="x", s=90, color="black", zorder=5)
    step = max(1, len(df) // 16)
    ax.set_xticks(x[::step]); ax.set_xticklabels([t.strftime("%H:%M") for t in df.index[::step]], fontsize=8)
    ax.set_title(title, fontsize=10); ax.set_xlabel("UTC"); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(path, dpi=100); plt.close(fig)
