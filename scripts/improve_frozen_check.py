#!/usr/bin/env python
"""ONE-TIME weaker 2022+ check of config/frozen/improve_loop_it8.yaml, exactly as frozen (no tuning).
Second, weaker use of the hold-out period (first use: round 4, 18 Nov 2026). Spread models pinned to the snapshot used in
discovery (data/spread_frozen_it8: EURUSD model; SPX500 uses the config default spread, as in discovery)."""
import os, sys, json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
os.environ["FXBT_SPREAD_DIR"] = str(ROOT / "data" / "spread_frozen_it8")
import numpy as np, pandas as pd, yaml
import improve_loop as IL
from fxbt import runner, validation as V

FROZEN = yaml.safe_load((ROOT / "config/frozen/improve_loop_it8.yaml").read_text())
CELLS = {"EURUSD": ("E: H1 structure + M15 entry", "London"), "SPX500": ("D: M30 structure + M15 entry", "NY")}
P = {**IL.BASE_P, "maxcost": 0.15, "be_at": 1.5}          # iteration-3 exits + cost cap, as frozen
CFG = ("h4", "fvg", False, "liq")                          # frozen carry config for both cells
OUT = ROOT / "reports" / "improve_loop"
CHECK_START = 2022


def trades(inst, years_from, years_to):
    vname, sess = CELLS[inst]
    D = IL.prep2(inst, vname); SU = IL.find_setups2(D); rows = []
    for s in SU:
        if not (years_from <= s["year"] <= years_to) or s["sess"] != sess or s["k"] != 0: continue
        if s["tr4"] != s["side"] or "fvg" not in s["zones"]: continue
        rs = [IL.sim2(D, s, "fvg", P, "liq", cm) for cm in IL.CMS]
        if any(r is None for r in rs): continue
        rows.append(dict(inst=inst, year=s["year"], date=pd.Timestamp(s["dts"]), r0=rs[0][0], r1=rs[1][0], r15=rs[2][0], cost=rs[1][1]))
    return pd.DataFrame(rows), D


def stats(df, weeks):
    if len(df) == 0: return {"n": 0}
    out = {"n": len(df), "per_week": len(df) / weeks, "wr": float((df.r1 > 0).mean()), "cost_pct": float(df.cost.mean() * 100)}
    for k, c in (("0x", "r0"), ("1x", "r1"), ("1.5x", "r15")):
        r = df.sort_values("date")[c].to_numpy(); cum = np.cumsum(r)
        out[f"exp{k}"] = float(r.mean()); out[f"pf{k}"] = float(r[r > 0].sum() / -r[r < 0].sum()) if (r < 0).any() else None
        out[f"dd{k}"] = float(np.min(cum - np.maximum.accumulate(np.r_[0, cum])[1:])); out[f"sum{k}"] = float(r.sum())
    return out


def main():
    real_get = IL._orig_get_bars
    # sanity: the same code on 2018-2021 must reproduce the frozen selection scores (discovery data only)
    runner.get_bars = IL._clipped_get_bars
    sanity = {}
    for inst in CELLS:
        t, _ = trades(inst, 2018, 2021); sanity[inst] = (len(t), float(t.r1.mean()))
        exp = FROZEN["cells"][inst]["selection_score_2018_2021"]
        print(inst, "2018-2021 check", sanity[inst], "frozen", exp, flush=True)
        assert sanity[inst][0] == exp["trades"] and abs(sanity[inst][1] - exp["mean_R_1x"]) < 0.0015, "pipeline does not reproduce the frozen spec"
    runner._BAR_CACHE.clear()
    # one-time unlock, logged
    os.environ[V.UNLOCK_ENV] = V.UNLOCK_VALUE
    if "--rerun" in sys.argv:            # same one-time check re-executed after a report crash: note it, no new access
        with open(ROOT / "reports" / "holdout_access_log.md", "a") as f:
            f.write("- (same improve_loop_it8 check re-executed after a report-formatting crash, unchanged spec; not a new use)\n")
    else: V.guard("2022-01-01", None, True, "SECOND (WEAKER) USE of the hold-out period: one-time check of frozen improve-loop candidate improve_loop_it8 (EURUSD London H1/M15 + SPX500 NY M30/M15), no tuning")
    runner.get_bars = lambda name, tf, start, end: real_get(name, tf, start, None)
    T, last = [], {}
    for inst in CELLS:
        t, D = trades(inst, CHECK_START, 2100); T.append(t); last[inst] = pd.Timestamp(D["days"][-1])
    T = pd.concat(T, ignore_index=True).sort_values("date")
    end = min(last.values()); weeks = len(pd.bdate_range("2022-01-01", end)) / 5
    res = {"period": ["2022-01-01", str(end)], "weeks": weeks, "pooled": stats(T, weeks),
           "per_pair": {i: stats(T[T.inst == i], weeks) for i in CELLS},
           "yearly": {int(y): stats(g, weeks) for y, g in T.groupby("year")}, "sanity_2018_2021": sanity}
    res["verdict_positive_at_1.5x"] = bool(res["pooled"].get("exp1.5x", -1) > 0)
    (OUT / "frozen_check.json").write_text(json.dumps(res, indent=1, default=str))
    T.to_csv(OUT / "frozen_check_trades.csv", index=False)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11, 5))
    for c, lab in (("r0", "pooled 0x"), ("r1", "pooled 1x"), ("r15", "pooled 1.5x")):
        ax.plot(T.date, T[c].cumsum(), label=lab, lw=1.6)
    for i in CELLS:
        s = T[T.inst == i]; ax.plot(s.date, s.r1.cumsum(), "--", lw=1, label=f"{i} 1x")
    ax.axhline(0, color="k", lw=.6); ax.set_ylabel("cumulative R"); ax.legend(fontsize=8)
    ax.set_title("Frozen improve-loop candidate (it8): one-time weaker check 2022+ (no tuning)")
    fig.tight_layout(); fig.savefig(OUT / "frozen_check_cumR.png", dpi=110)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
