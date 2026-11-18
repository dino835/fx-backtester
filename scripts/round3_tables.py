#!/usr/bin/env python
"""Markdown tables for round3.md from round3_results.json (+ round2_results.json for the R1/R2 columns)."""
import json
from pathlib import Path
import pandas as pd
OUT = Path(__file__).resolve().parents[1] / "reports" / "session_sweep"
R3 = json.loads((OUT / "round3_results.json").read_text())
R2 = json.loads((OUT / "round2_results.json").read_text())
INSTS = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "SPX500", "BTCUSD"]


def f(x, k=".3f", pct=False):
    if x is None:
        return "-"
    if isinstance(x, float) and x == float("inf"):
        return "inf"
    return f"{100 * x:.1f}%" if pct else format(x, k)


def headline():
    rows = []
    for i in INSTS:
        F = R3["final"][i]; o, o15 = F["oos_x1"], F["oos_x1.5"]
        rows.append({"Instrument": i, "Test yrs": f"{F['windows'][0]['test']}-2021", "Trades": o["trades"], "Trades/day": f(o["tpd"], ".2f"),
                     "Days with ≥1 trade": f(o["day_share"], pct=True), "Win rate": f(o["wr"], pct=True), "PF": f(o["pf"], ".2f"),
                     "Exp R x1": f(o["exp"]), "Exp R x1.5": f(o15["exp"]), "Max DD (R)": f(o["maxdd_r"], ".1f"), "Sum R": f(o["sum_r"], ".1f"),
                     "Winning trades/day": f(o["wins_per_day"], ".2f")})
    return pd.DataFrame(rows).to_markdown(index=False)


def base_table():
    rows = []
    for i in INSTS:
        F = R3["final"][i]; o, o15 = F["base_oos"], F["base_oos_x1.5"]
        rows.append({"Instrument": i, "Base config": ", ".join(f"{k}={v}" for k, v in R3["meta"]["base"][i].items() if k in ("exit", "stop", "sess")),
                     "Trades": o["trades"], "Trades/day": f(o["tpd"], ".2f"), "WR": f(o["wr"], pct=True), "PF": f(o["pf"], ".2f"),
                     "Exp x1": f(o["exp"]), "Exp x1.5": f(o15["exp"]), "Max DD (R)": f(o["maxdd_r"], ".1f")})
    return pd.DataFrame(rows).to_markdown(index=False)


def comparison():
    rows = []
    for i in INSTS:
        r1 = R2["r1ref"][i]["loose_x1.0"]["oos_years"]; r2 = R2["wf"][i]["loose"]["oos_x1"]; r3 = R3["final"][i]["oos_x1"]
        rows.append({"Instrument": i,
                     "R1 n / tpd / WR / exp": f"{r1['trades']} / {f(r1['tpd'], '.2f')} / {f(r1['wr'], pct=True)} / {f(r1['exp'])}",
                     "R2 n / tpd / WR / exp": f"{r2['trades']} / {f(r2['tpd'], '.2f')} / {f(r2['wr'], pct=True)} / {f(r2['exp'])}",
                     "R3 n / tpd / WR / exp": f"{r3['trades']} / {f(r3['tpd'], '.2f')} / {f(r3['wr'], pct=True)} / {f(r3['exp'])}",
                     "PF R1 / R2 / R3": f"{f(r1['pf'], '.2f')} / {f(r2['pf'], '.2f')} / {f(r3['pf'], '.2f')}",
                     "Max DD R1 / R2 / R3 (R)": f"{f(r1['maxdd_r'], '.1f')} / {f(r2['maxdd_r'], '.1f')} / {f(r3['maxdd_r'], '.1f')}"})
    return pd.DataFrame(rows).to_markdown(index=False)


def overfit():
    rows = []
    for i in INSTS:
        F = R3["final"][i]; c = F["carry_is"]
        rows.append({"Instrument": i, "Variants evaluated": F["variants"],
                     "Carry-forward changes vs base": ", ".join(f"{k}={v}" for k, v in F["carry_changes"].items()) or "(none)",
                     "Carry IS n / WR / exp": f"{c['trades']} / {f(c['wr'], pct=True)} / {f(c['exp'])}",
                     "Carry IS exp x1.5": f(F["carry_is_x1.5"]["exp"]), "WF-OOS exp": f(F["oos_x1"]["exp"]),
                     "Deflated SR prob.": f(F["dsr"], ".2f")})
    return pd.DataFrame(rows).to_markdown(index=False)


def windows(i):
    return pd.DataFrame(R3["final"][i]["windows"]).to_markdown(index=False)


def single_moves(i, top=None):
    rows = []
    b = R3["final"][i]["base_oos"]
    for m in R3["final"][i]["single_moves"]:
        s, w = m["is"], m["wf_oos"]
        rows.append({"Move": m["move"], "Group": m["group"], "IS n": s["trades"], "IS tpd": f(s["tpd"], ".2f"), "IS WR": f(s["wr"], pct=True),
                     "IS exp": f(s["exp"]), "WF picked": m["picked"], "WF-OOS n": w["trades"], "WF-OOS WR": f(w["wr"], pct=True),
                     "WF-OOS exp": f(w["exp"]), "Δ vs base OOS": f((w["exp"] - b["exp"]) if (w["exp"] is not None and b["exp"] is not None) else None, "+.3f")})
    df = pd.DataFrame(rows)
    return df.to_markdown(index=False)


def move_summary():
    """Across instruments: how often each single move improved walk-forward OOS expectancy vs the base."""
    agg = {}
    for i in INSTS:
        b = R3["final"][i]["base_oos"]["exp"]
        for m in R3["final"][i]["single_moves"]:
            a = agg.setdefault(m["move"], {"group": m["group"], "d": [], "tpd": []})
            w = m["wf_oos"]["exp"]
            if w is not None and b is not None:
                a["d"].append(w - b)
            a["tpd"].append(m["is"]["tpd"] / max(R3["final"][i]["base_is"]["tpd"], 1e-9))
    rows = []
    for mv, a in agg.items():
        d = a["d"]
        rows.append({"Move": mv, "Group": a["group"], "Instruments": len(a["tpd"]),
                     "Helped OOS (>+0.01R)": sum(x > 0.01 for x in d), "Hurt OOS (<-0.01R)": sum(x < -0.01 for x in d),
                     "Mean Δ OOS exp": round(sum(d) / len(d), 3) if d else None,
                     "Trade count vs base (IS, median x)": round(float(pd.Series(a["tpd"]).median()), 2)})
    return pd.DataFrame(rows).sort_values("Mean Δ OOS exp", ascending=False).to_markdown(index=False)


def m1():
    if "m1" not in R3:
        return "_not run_"
    rows = []
    for i in INSTS:
        m = R3["m1"][i]
        rows.append({"Instrument": i, **{f"{lab} (OOS yrs) n / WR / exp": f"{m[lab]['oos_years']['trades']} / {f(m[lab]['oos_years']['wr'], pct=True)} / {f(m[lab]['oos_years']['exp'])}"
                                         for lab in ("base_M5", "base_M1", "carry_M5", "carry_M1")}})
    return pd.DataFrame(rows).to_markdown(index=False)


def breakdown(i, by):
    b = R3["final"][i].get("carry_breakdowns", {}).get(by)
    return pd.DataFrame(b).to_markdown(index=False, floatfmt=".3f") if b else "_no trades_"
