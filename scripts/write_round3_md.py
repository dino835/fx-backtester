#!/usr/bin/env python
"""Write reports/session_sweep/round3.md (short) from round3_results.json; prints a summary for the report."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import round3_tables as T
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
R3, R2, I = T.R3, T.R2, T.INSTS
F = R3["final"]
# R1/R2/R3 chart
fig, axs = plt.subplots(1, 3, figsize=(15, 4.5)); xs = np.arange(len(I)); w = 0.27
for k, (lab, get) in enumerate([("R1", lambda i: R2["r1ref"][i]["loose_x1.0"]["oos_years"]), ("R2", lambda i: R2["wf"][i]["loose"]["oos_x1"]), ("R3", lambda i: F[i]["oos_x1"])]):
    axs[0].bar(xs + (k - 1) * w, [get(i)["exp"] or 0 for i in I], w, label=lab)
    axs[1].bar(xs + (k - 1) * w, [100 * (get(i)["wr"] or 0) for i in I], w, label=lab)
    axs[2].bar(xs + (k - 1) * w, [get(i)["tpd"] or 0 for i in I], w, label=lab)
for ax, t in zip(axs, ["expectancy R/trade (x1)", "win rate %", "trades/day"]):
    ax.set_xticks(xs, I, fontsize=8); ax.set_title(t); ax.axhline(0, color="k", lw=.5)
axs[0].legend(); fig.suptitle("Walk-forward out-of-sample years (2016-2021; BTC 2018-2021): R1 vs R2 vs R3")
fig.tight_layout(); fig.savefig(T.OUT / "round3_vs_r1_r2.png", dpi=110); plt.close(fig)

prof = [i for i in I if (F[i]["oos_x1.5"]["exp"] or -1) > 0 and (F[i]["oos_x1"]["exp"] or -1) > 0]
unprof = [i for i in I if i not in prof]
md = f"""# Session Sweep - Round 3 (tuning window only; 2022+ hold-out locked and untouched)

Sweep core + researched confluences (`research/confluences.yaml`) + extra setups. Per instrument, forward stepwise selection
(one switch per step, max {R3['meta']['max_steps']} steps, score = mean R − 1 SE, ≥{R3['meta']['min_train']} train trades) inside each rolling 4y-train / 1y-test
walk-forward window. Costs x1, with x1.5 stress (same trades). Numbers below are **out-of-sample test years only**.

## Headline (walk-forward OOS)

{T.headline()}

**Profitable OOS at x1 and x1.5:** {', '.join(prof) or 'none'}. **Not profitable:** {', '.join(unprof)}.
Target: 1-2 profitable trades/pair/day.

![OOS cumulative R](round3_oos_cumR.png)

## R1 vs R2 vs R3 (same OOS years, loose track)

{T.comparison()}

![R1 vs R2 vs R3](round3_vs_r1_r2.png)

## Base (round-2 carry candidates, no round-3 moves), OOS

{T.base_table()}

## Which moves helped (single move vs base, walk-forward per move, all instruments)

{T.move_summary()}

## Overfitting

{T.overfit()}

Deflated SR = probability that the carry-forward config's per-trade Sharpe is > 0 after the number of variants evaluated (≥0.95 would be credible).

## M1 entries (ablation: base and carry-forward re-run on M1 bars)

{T.m1()}

Per-instrument details (selection path per window, single-move tables, carry-forward reports with equity PNGs and breakdowns by
year/session/regime/direction/exit): `round3_results.json`, `round3/`.
"""
(T.OUT / "round3.md").write_text(md)
print(T.headline()); print(T.comparison()); print(T.overfit()); print(T.move_summary()); print(T.m1()); print(T.base_table())
for i in I:
    print(i, "carry:", F[i]["carry_changes"], "| windows:", [w["changes"] for w in F[i]["windows"]])
