#!/usr/bin/env python
"""Build the markdown tables for reports/session_sweep/round2.md from round2_results.json (no hand-copied numbers)."""
import json, sys
from pathlib import Path
import pandas as pd
OUT = Path(__file__).resolve().parents[1] / "reports" / "session_sweep"
R = json.loads((OUT / "round2_results.json").read_text())
INSTS = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "SPX500", "BTCUSD"]


def f(x, k=".3f", pct=False):
    if x is None:
        return "-"
    if isinstance(x, float) and x == float("inf"):
        return "inf"
    return f"{100 * x:.1f}%" if pct else format(x, k)


def headline(tr):
    rows = []
    for i in INSTS:
        w = R["wf"][i][tr]; o = w["oos_x1"]; o15 = w["oos_x1.5"]
        rows.append({"Instrument": i, "OOS yrs": f"{w['windows'][0]['test']}-2021", "Trades": o["trades"], "Trades/day": f(o["tpd"]),
                     "Win rate": f(o["wr"], pct=True), "PF": f(o["pf"], ".2f"), "Exp R (x1)": f(o["exp"]), "Exp R (x1.5)": f(o15["exp"]),
                     "Max DD (R)": f(o["maxdd_r"], ".1f"), "Sum R": f(o["sum_r"], ".1f"),
                     "Fallback windows": f"{w['fallback_windows']}/{len(w['windows'])}"})
    return pd.DataFrame(rows).to_markdown(index=False)


def comparison():
    rows = []
    for tr in ["spec", "loose"]:
        for i in INSTS:
            r1 = R["r1ref"][i][f"{tr}_x1.0"]; r1s = R["r1ref"][i][f"{tr}_x1.5"]; w = R["wf"][i][tr]; o = w["oos_x1"]
            rows.append({"Track": tr, "Instrument": i,
                         "R1 full: n / WR / exp": f"{r1['full']['trades']} / {f(r1['full']['wr'], pct=True)} / {f(r1['full']['exp'])}",
                         "R1 same yrs: n / WR / PF / exp": f"{r1['oos_years']['trades']} / {f(r1['oos_years']['wr'], pct=True)} / {f(r1['oos_years']['pf'], '.2f')} / {f(r1['oos_years']['exp'])}",
                         "R2 WF-OOS: n / WR / PF / exp": f"{o['trades']} / {f(o['wr'], pct=True)} / {f(o['pf'], '.2f')} / {f(o['exp'])}",
                         "Δ exp (R2-R1 same yrs)": f((o["exp"] - r1["oos_years"]["exp"]) if (o["exp"] is not None and r1["oos_years"]["exp"] is not None) else None, "+.3f"),
                         "R1 / R2 DD (R)": f"{f(r1['oos_years']['maxdd_r'], '.1f')} / {f(o['maxdd_r'], '.1f')}"})
    return pd.DataFrame(rows).to_markdown(index=False)


def overfit():
    rows = []
    for tr in ["spec", "loose"]:
        for i in INSTS:
            w = R["wf"][i][tr]; b = w["in_sample_best"]; o = w["oos_x1"]
            rows.append({"Track": tr, "Instrument": i, "Variants": w["n_variants"],
                         "In-sample best (whole window)": (b.get("combo") or "-").replace("|", ", "),
                         "IS best: n / WR / exp": f"{b.get('trades', '-')} / {f(b.get('wr'), pct=True)} / {f(b.get('exp'))}" if b.get("combo") else "-",
                         "WF-OOS exp": f(o["exp"]), "Deflated SR prob.": f(w["dsr"], ".2f")})
    return pd.DataFrame(rows).to_markdown(index=False)


def carry():
    rows = []
    for tr in ["spec", "loose"]:
        for i in INSTS:
            w = R["wf"][i][tr]; c = w["carry_in_sample"] or {}; c15 = w["carry_in_sample_x1.5"]
            fin = R.get("final", {}).get(i, {}).get(tr, {}).get("summary", {})
            rows.append({"Track": tr, "Instrument": i, "Carry-forward setting (chosen on 2018-21)": w["carry_forward"].replace("|", ", "),
                         "IS n": c.get("trades"), "Trades/day": f(fin.get("trades_per_day"), ".3f"), "WR": f(c.get("wr"), pct=True), "PF": f(c.get("pf"), ".2f"),
                         "Exp x1": f(c.get("exp")), "Exp x1.5": f(c15.get("exp")), "Max DD %": f(fin.get("max_drawdown"), pct=True), "Sharpe": f(fin.get("sharpe"), ".2f")})
    return pd.DataFrame(rows).to_markdown(index=False)


def switches(tr):
    out = []
    dims = ["exit", "sess", "stop", "news"] + (["weekly"] if tr == "spec" else [])
    for dim in dims + ["anchor", "frame"]:
        rows = []
        for i in INSTS:
            sw = R["wf"][i][tr]["switch_wf"]
            if dim not in sw:
                continue
            s = sw[dim]; base = R["wf"][i][tr]["default_oos"]
            ins = " · ".join(f"{k}: {v['trades']}/{f(v['wr'], pct=True)}/{f(v['exp'], '+.2f')}" for k, v in s["in_sample"].items())
            rows.append({"Instrument": i, "In-sample by option (n / WR / exp)": ins,
                         "Default OOS (n / WR / exp)": f"{base['trades']} / {f(base['wr'], pct=True)} / {f(base['exp'])}",
                         "Switch-WF OOS (n / WR / exp)": f"{s['oos']['trades']} / {f(s['oos']['wr'], pct=True)} / {f(s['oos']['exp'])}",
                         "WF picks": ", ".join(f"{k}×{v}" for k, v in s["picks"].items())})
        if rows:
            out.append(f"**{dim}**\n\n" + pd.DataFrame(rows).to_markdown(index=False))
    return "\n\n".join(out)


def windows(tr):
    out = []
    for i in INSTS:
        w = R["wf"][i][tr]
        df = pd.DataFrame(w["windows"])
        df["chosen"] = df["chosen"].str.replace("|", ", ", regex=False)
        out.append(f"*{i}*\n\n" + df.to_markdown(index=False))
    return "\n\n".join(out)


def breakdowns(tr, inst, by):
    b = R.get("final", {}).get(inst, {}).get(tr, {}).get("breakdowns", {}).get(by)
    return pd.DataFrame(b).to_markdown(index=False, floatfmt=".3f") if b else "_no trades_"


if __name__ == "__main__":
    print(headline(sys.argv[1] if len(sys.argv) > 1 else "loose"))
