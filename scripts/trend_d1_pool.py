#!/usr/bin/env python
"""Pool the per-instrument trend_d1 digests and apply the pre-registered pass rule (reports/trend_d1/prereg.md).

stdlib only. Reads every ci_<INSTRUMENT>_<t1|t2>.json under a directory, prints a markdown verdict and, when
$GITHUB_STEP_SUMMARY is set, writes it there too.

  python scripts/trend_d1_pool.py pool/
"""
import sys, os, json, math
from pathlib import Path
from statistics import NormalDist

CORE = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "SPX500"]
CANDS = {"t1": "T1 donchian-50", "t2": "T2 tsmom-252"}
N_TRIALS = 56               # 54 earlier candidates + 2 here (prereg.md)
MIN_POS_YEARS = 6
MAX_SHARE = 0.60


def load(root: Path) -> dict:
    out = {}
    for f in sorted(root.rglob("ci_*_t[12].json")):
        d = json.loads(f.read_text())
        out[(d["instrument"], d["cand"])] = d
    return out


def evaluate(rows: list) -> dict:
    """rows: the digests of one candidate. Returns pooled stats and the four gates."""
    present = [d["instrument"] for d in rows]
    missing = [m for m in CORE if m not in present]
    r = [x for d in rows for x in d["r"]]
    n = len(r)
    mean = sum(r) / n if n else 0.0
    sd = math.sqrt(sum((x - mean) ** 2 for x in r) / (n - 1)) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n > 1 else float("nan")
    z = mean / se if se and se > 0 else 0.0
    p = 1 - NormalDist().cdf(z) if n > 1 else 1.0
    wins, losses = sum(x for x in r if x > 0), -sum(x for x in r if x <= 0)
    years: dict = {}
    for d in rows:
        for y, v in d["by_year"].items():
            years[y] = years.get(y, 0.0) + v["sum_r"]
    eligible = sorted(y for y in years if any(d["by_year"].get(y, {}).get("n", 0) for d in rows))
    pos_years = sum(1 for y in eligible if years[y] > 0)
    pos_mkts = [d for d in rows if d["sum_r"] > 0]
    pos_total = sum(d["sum_r"] for d in pos_mkts)
    top_share = max((d["sum_r"] / pos_total for d in pos_mkts), default=float("nan")) if pos_total > 0 else float("nan")
    g1 = n > 0 and mean > 0
    g2 = pos_years >= MIN_POS_YEARS
    g3 = len(pos_mkts) >= 3
    g4 = pos_total > 0 and top_share <= MAX_SHARE
    verdict = "INCOMPLETE" if missing else ("PASS (not refuted)" if all((g1, g2, g3, g4)) else "FAIL")
    return {"n": n, "mean": mean, "se": se, "p": p, "pf": (wins / losses) if losses > 0 else float("inf"),
            "years": {y: years[y] for y in eligible}, "pos_years": pos_years, "pos_mkts": len(pos_mkts),
            "top_share": top_share, "gates": [g1, g2, g3, g4], "missing": missing, "verdict": verdict}


def render(data: dict) -> str:
    ok = lambda g: "pass" if g else "FAIL"
    out = ["## trend_d1 verdict (pre-registered rule, costs x1, 3%/yr financing, 2012-2021, hold-out untouched)", ""]
    res = {}
    for tag, label in CANDS.items():
        rows = [d for (i, c), d in sorted(data.items()) if c == tag]
        res[tag] = evaluate(rows) if rows else None
    out += ["| candidate | verdict | trades | pooled avg R | SE | PF (R) | p (1-sided) | Bonferroni 0.05/56 |",
            "|---|---|---|---|---|---|---|---|"]
    for tag, label in CANDS.items():
        e = res[tag]
        if e is None:
            out.append(f"| {label} | NO DATA | | | | | | |")
            continue
        out.append(f"| {label} | **{e['verdict']}** | {e['n']} | {e['mean']:+.3f} | {e['se']:.3f} | {e['pf']:.2f} | "
                   f"{e['p']:.3f} | {'sig' if e['p'] < 0.05 / N_TRIALS else 'not sig'} |")
    out += ["", "| candidate | 1 avg R > 0 | 2 yearly R > 0 in >= 6 years | 3 >= 3 of 5 markets > 0 | 4 top market <= 60% of profit |",
            "|---|---|---|---|---|"]
    for tag, label in CANDS.items():
        e = res[tag]
        if e is None:
            continue
        g = e["gates"]
        out.append(f"| {label} | {ok(g[0])} ({e['mean']:+.3f}) | {ok(g[1])} ({e['pos_years']} of {len(e['years'])}) | "
                   f"{ok(g[2])} ({e['pos_mkts']} of {len(CORE)}) | {ok(g[3])} ({e['top_share']:.0%}) |"
                   if not math.isnan(e["top_share"]) else
                   f"| {label} | {ok(g[0])} ({e['mean']:+.3f}) | {ok(g[1])} ({e['pos_years']} of {len(e['years'])}) | "
                   f"{ok(g[2])} ({e['pos_mkts']} of {len(CORE)}) | {ok(g[3])} (no profitable market) |")
    out += ["", "### Per market (avg R / sum R / trades)", "", "| market | T1 donchian-50 | T2 tsmom-252 |", "|---|---|---|"]
    for m in CORE:
        cells = []
        for tag in CANDS:
            d = data.get((m, tag))
            cells.append(f"{d['avg_r']:+.3f} / {d['sum_r']:+.1f} / {d['trades']}" if d else "missing")
        out.append(f"| {m} | {cells[0]} | {cells[1]} |")
    out += ["", "### Pooled R per year", "", "| year | T1 | T2 |", "|---|---|---|"]
    ys = sorted({y for tag in CANDS if res[tag] for y in res[tag]["years"]})
    for y in ys:
        cells = [f"{res[t]['years'][y]:+.1f}" if res[t] and y in res[t]["years"] else "-" for t in CANDS]
        out.append(f"| {y} | {cells[0]} | {cells[1]} |")
    miss = sorted({m for tag in CANDS if res[tag] for m in res[tag]["missing"]})
    if miss:
        out += ["", f"**Incomplete: no results for {', '.join(miss)}.** The rule needs all five markets."]
    out += ["", "PASS only means not refuted: about 500 trades cannot separate +0.1R from zero, and the hold-out is spent. "
                "The next step after a pass is a forward paper test (prereg.md). A FAIL closes the slow-trend family."]
    return "\n".join(out)


def main(argv):
    root = Path(argv[1]) if len(argv) > 1 else Path(".")
    data = load(root)
    if not data:
        raise SystemExit(f"no ci_*_t1/t2.json digests under {root}")
    md = render(data)
    print(md)
    gs = os.environ.get("GITHUB_STEP_SUMMARY")
    if gs:
        with open(gs, "a") as f:
            f.write(md + "\n")


if __name__ == "__main__":
    main(sys.argv)
