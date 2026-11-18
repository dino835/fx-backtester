#!/usr/bin/env python
"""Round 4 PART 1: the ONE hold-out evaluation (boss approved option B). Frozen configs from config/frozen (commit FROZEN_COMMIT).
Runs each frozen config once on 2022-01-01..today at costs x1 and x1.5 (cost filter pinned -> same trades). No tuning afterwards.
Refuses to run twice."""
import os, sys, json, pickle, hashlib, yaml, copy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ.setdefault("FXBT_SPREAD_DIR", str(ROOT / "data" / "spread_r2"))
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from session_sweep_round2 import rstats, year_slice
from session_sweep_round3 import skey, CACHE, start_for

FROZEN_COMMIT = sys.argv[1]
OUT = ROOT / "reports" / "session_sweep"
J = OUT / "round4_holdout.json"
RAW = OUT / "round4_holdout_raw.pkl"   # raw trades saved right after the single pass; reports rebuild from it, never re-run
RAWD = pickle.loads(RAW.read_bytes()) if RAW.exists() else None
HS = "2022-01-01"
END = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d")
INSTS = ["SPX500", "XAUUSD", "BTCUSD"]
from fxbt import runner

def tstats(t, s, e):
    d = rstats(t, s, e)
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()}

R = {"frozen_commit": FROZEN_COMMIT, "run_utc": pd.Timestamp.now(tz="UTC").isoformat(), "period": [HS, END], "inst": {}}
curves = {}
raw = dict(RAWD or {})
for inst in INSTS:
    doc = yaml.safe_load((ROOT / "config" / "frozen" / f"round4_{inst}.yaml").read_text())
    out = {"status": doc["status"], "source": doc["source"]}
    for cm in (1.0, 1.5):
        cfg, p = copy.deepcopy(doc["run_cfg"]), copy.deepcopy(doc["strategy_params"])
        if cm != 1.0:
            cfg.update(spread_mult=cm, slippage_mult=cm, commission_mult=cm); p["cost_filter_base_costs"] = True
        if (inst, cm) not in raw:
            s, res = runner.run(inst, HS, None, cfg, p, unlock_holdout=True,
                                label=f"round4 FINAL hold-out single pass (frozen @{FROZEN_COMMIT}) {inst} costs x{cm}")
            raw[(inst, cm)] = (res.trades.copy(), {"max_drawdown": s.get("max_drawdown")})
            RAW.write_bytes(pickle.dumps(raw))
        t, s = raw[(inst, cm)]
        out[f"x{cm}"] = tstats(t, HS, END)
        out[f"x{cm}_years"] = {y: tstats(year_slice(t, y, y + 1), f"{y}-01-01", min(f"{y+1}-01-01", END)) for y in range(2022, 2027)}
        if cm == 1.0:
            curves[inst] = t[["entry_time", "r"]].copy()
            out["max_dd_pct"] = s.get("max_drawdown")
    # walk-forward-era comparison: same frozen config on the tuning-window OOS years (from round-3 cache)
    st = doc["switches"]; y0 = 2018 if inst == "BTCUSD" else 2016
    for cm in (1.0, 1.5):
        f = CACHE / (hashlib.md5(f"{inst}|{skey(st)}|x{cm}|M5".encode()).hexdigest() + ".pkl")
        if f.exists():
            tt = pickle.loads(f.read_bytes())["trades"]
            out[f"tuning_oos_x{cm}"] = tstats(year_slice(tt, y0, 2022), f"{y0}-01-01", "2022-01-01")
    R["inst"][inst] = out
J.write_text(json.dumps(R, indent=1, default=str))

# chart
fig, ax = plt.subplots(figsize=(10, 4.5))
for inst, t in curves.items():
    if len(t):
        ax.plot(pd.to_datetime(t["entry_time"], utc=True), t["r"].cumsum(), label=f"{inst} ({len(t)} trades)")
ax.axhline(0, color="k", lw=0.6); ax.set_ylabel("cumulative R (costs x1)"); ax.legend()
ax.set_title(f"Round 4 hold-out {HS} to {END}: frozen configs, single pass"); fig.tight_layout()
fig.savefig(OUT / "round4_holdout_cumR.png", dpi=110)

# markdown
def f(v, pct=False):
    if v is None: return "-"
    return f"{v*100:.1f}%" if pct else (f"{v:.3f}" if isinstance(v, float) else str(v))
L = [f"# Round 4: hold-out test (single pass)\n",
     f"Frozen configs committed at `{FROZEN_COMMIT}` before unlocking. One evaluation on **{HS} to {END}** at costs x1 and x1.5 (same trades). "
     "No tuning afterwards. Every run is listed in `reports/holdout_access_log.md`. Dropped: GBPUSD, USDJPY (negative OOS), EURUSD (break-even, not in the freeze list).\n",
     "| Instrument | Status | Trades | Trades/day | Win rate | PF | Exp R x1 | Exp R x1.5 | Max DD (R) | Sum R |", "|---|---|---|---|---|---|---|---|---|---|"]
for i, o in R["inst"].items():
    a, b = o["x1.0"], o["x1.5"]
    L.append(f"| {i} | {o['status']} | {a['trades']} | {f(a['tpd'])} | {f(a['wr'],1)} | {f(a['pf'])} | {f(a['exp'])} | {f(b['exp'])} | {f(a['maxdd_r'])} | {f(a['sum_r'])} |")
L += ["\n## By year (costs x1; exp at x1.5 in brackets)\n", "| Instrument | " + " | ".join(str(y) for y in range(2022, 2027)) + " |", "|---|---|---|---|---|---|"]
for i, o in R["inst"].items():
    cells = []
    for y in range(2022, 2027):
        a, b = o["x1.0_years"][y], o["x1.5_years"][y]
        cells.append(f"{a['trades']} tr, WR {f(a['wr'],1)}, {f(a['exp'])} ({f(b['exp'])})" if a["trades"] else "0 tr")
    L.append(f"| {i} | " + " | ".join(cells) + " |")
L += ["\n## Hold-out vs tuning-era OOS years (same frozen config)\n", "| Instrument | Tuning OOS yrs n / WR / exp x1 / exp x1.5 / PF | Hold-out n / WR / exp x1 / exp x1.5 / PF |", "|---|---|---|"]
for i, o in R["inst"].items():
    a, b = o.get("tuning_oos_x1.0"), o.get("tuning_oos_x1.5")
    tu = f"{a['trades']} / {f(a['wr'],1)} / {f(a['exp'])} / {f(b['exp']) if b else '-'} / {f(a['pf'])}" if a else "-"
    h, hb = o["x1.0"], o["x1.5"]
    L.append(f"| {i} | {tu} | {h['trades']} / {f(h['wr'],1)} / {f(h['exp'])} / {f(hb['exp'])} / {f(h['pf'])} |")
L.append("\nSPX's tuning-era numbers are partly in-sample: its switches were picked on 2018-2021. The honest round-3 walk-forward OOS for SPX was +0.065R. BTC is watch-only (low sample).\n\n![hold-out](round4_holdout_cumR.png)\n")
(OUT / "round4_holdout.md").write_text("\n".join(L))
print("\n".join(L))
