"""Markdown + PNG report for a backtest result."""
from __future__ import annotations
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from . import metrics as M
from . import validation as V
from .config import REPORTS


def _fmt(d: dict) -> str:
    pct = {"win_rate", "total_return", "cagr", "max_drawdown"}
    lines = ["| metric | value |", "|---|---|"]
    for k, v in d.items():
        if isinstance(v, float):
            v = f"{v:.2%}" if k in pct else f"{v:,.3f}"
        lines.append(f"| {k} | {v} |")
    return "\n".join(lines)


def equity_png(res, path, title):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True, gridspec_kw={"height_ratios": [3, 1]})
    eq = res.equity.resample("1h").last().dropna()
    a1.plot(eq.index, eq.values, lw=1); a1.set_title(title); a1.set_ylabel("equity (USD)"); a1.grid(alpha=.3)
    dd = eq / eq.cummax() - 1
    a2.fill_between(dd.index, dd.values * 100, 0, color="tab:red", alpha=.5); a2.set_ylabel("drawdown %"); a2.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def write(res, summary: dict, name: str, label: str, out_stem: str, note: str = "", out_dir=None, regime_tf=None) -> tuple:
    out_dir = out_dir or REPORTS
    out_dir.mkdir(parents=True, exist_ok=True)
    tr = M.enrich(res, regime_tf=regime_tf)
    png = out_dir / f"{out_stem}_equity.png"
    md_path = out_dir / f"{out_stem}.md"
    equity_png(res, png, f"{name} - {label}")
    parts = [f"# {name}: {label}", "", note, "", "## Headline", "", _fmt(summary), ""]
    if len(tr):
        yr = M.yearly_returns(res.equity)
        by_year = M.breakdown(tr, "year").merge(pd.DataFrame({"year": yr.index.year, "equity_return": yr.values}), on="year", how="left")
        by_year["year"] = by_year["year"].astype(str)
        for title, df in [("By year", by_year), ("By session (entry hour, UTC)", M.breakdown(tr, "session")),
                          (f"By trend regime ({regime_tf or 'bar'} ADX14 >= 25 = trend)", M.breakdown(tr, "trend_regime")),
                          (f"By volatility regime ({regime_tf or 'bar'} ATR% percentile vs trailing ~60 days)", M.breakdown(tr, "vol_regime")),
                          ("Trend x volatility", M.breakdown(tr.assign(regime=tr.trend_regime + "/" + tr.vol_regime), "regime")),
                          ("By direction", M.breakdown(tr, "side_name")), ("By weekday", M.breakdown(tr, "weekday")),
                          ("By exit reason", M.breakdown(tr, "exit_reason"))]:
            df = df.copy(); df["trades"] = df["trades"].astype(int).astype(str)
            parts += [f"## {title}", "", df.to_markdown(index=False, floatfmt=".3f"), ""]
        mc = V.monte_carlo(tr, n_sims=1000, risk_pct=res.run_cfg.get("risk_pct", 0.5))
        parts += ["## Monte Carlo (1000 sims, R-multiples compounded at the run's risk %)", "",
                  pd.DataFrame(mc).T.to_markdown(floatfmt=".3f"), ""]
        tr.to_csv(out_dir / f"{out_stem}_trades.csv", index=False)
    j = getattr(res, "journal", None)
    if j is not None and len(j):
        j.to_csv(out_dir / f"{out_stem}_journal.csv", index=False)
        funnel = j.groupby(["session", "reason"]).size().unstack(0).fillna(0).astype(int)
        funnel["total"] = funnel.sum(axis=1)
        parts += ["## Setup journal: outcome of every session (skip reasons)", "", funnel.sort_values("total", ascending=False).to_markdown(), ""]
    ol = getattr(res, "order_log", None)
    if ol is not None and len(ol):
        parts += ["## Limit-order events", "", ol.groupby(["tag", "event"]).size().unstack(0).fillna(0).astype(int).to_markdown(), ""]
    parts += [f"![equity]({png.name})", "", "## Run config", "", "```json", json.dumps(res.run_cfg, indent=1, default=str), "```"]
    md_path.write_text("\n".join(parts))
    return md_path, png
