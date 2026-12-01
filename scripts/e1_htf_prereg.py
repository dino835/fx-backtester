#!/usr/bin/env python
"""E1-HTF: E1 entries only in the higher-timeframe trend direction.

Pre-registered in reports/e1_htf/prereg.md (commit ced8764) before this engine existed.

  python scripts/e1_htf_prereg.py official
  python scripts/e1_htf_prereg.py holdout
"""
from __future__ import annotations
import os, sys, json, math, argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.chdir(ROOT)

import numpy as np, pandas as pd
from fxbt.config import instruments
from fxbt.data.store import load_bars
from fxbt.indicators import ema
from fxbt.artifacts import artifact_dir, ensure_dirs
import day_trend_prereg as DT
import e1_prereg as E1
import tick_resolver as TR

OUT = artifact_dir("e1_htf_ced8764", "/workspace/e1_htf_ced8764")
REPO_OUT = ROOT / "reports" / "e1_htf"
RUNS = OUT / "results"
TRADES = OUT / "trades"


def _ensure_out():
    ensure_dirs(OUT, RUNS, TRADES, REPO_OUT)

# Registration SHA of reports/e1_htf/prereg.md, committed before this engine.
PREREG_SHA = "ced876421e8ff4bf2b81ad152679a395553bed8f"
MARKETS = E1.MARKETS
TEST_YEARS = E1.TEST_YEARS
N_PRIOR = 75
N_TESTS = 2
N_TOTAL = N_PRIOR + N_TESTS
WARMUP_DAYS = 420
FAMILIES = ("E1-HTF-A", "E1-HTF-B")  # A = D1 EMA50/EMA200; B = H4 structure
E1_OOS_TRADES = Path("/workspace/e1_6a5a99e/trades/E1_oos.csv")
E1_OFFICIAL = Path("/workspace/e1_6a5a99e/results/official.json")
DT_OFFICIAL = Path("/workspace/day_trend_3ec2ecb/results/official.json")

TR.fetch_hour = lambda *a, **k: "skip-no-network"


def completed_before(df: pd.DataFrame, t, freq: str) -> pd.DataFrame:
    """Bars whose *end* is at or before t. Left-labelled bars end at index + freq.

    This is the no-lookahead rule: the in-progress D1 or H4 bar is excluded.
    """
    t = pd.Timestamp(t)
    if getattr(t, "tzinfo", None) is None:
        t = t.tz_localize("UTC")
    else:
        t = t.tz_convert("UTC")
    idx = df.index
    if getattr(idx, "tz", None) is None:
        df = df.copy()
        df.index = idx.tz_localize("UTC")
    off = pd.tseries.frequencies.to_offset(freq)
    return df[(df.index + off) <= t]


def d1_ema_dir(d1: pd.DataFrame, t) -> int:
    """+1 if last completed D1 EMA50 > EMA200, -1 if <, 0 if undefined."""
    sl = completed_before(d1, t, "1D")
    if sl.empty:
        return 0
    a, b = sl["ema50"].iloc[-1], sl["ema200"].iloc[-1]
    if not (np.isfinite(a) and np.isfinite(b)):
        return 0
    if a > b:
        return 1
    if a < b:
        return -1
    return 0


def d1_ema_slope(d1: pd.DataFrame, t) -> str:
    sl = completed_before(d1, t, "1D")
    if len(sl) < 2 or not np.isfinite(sl["ema50"].iloc[-1]) or not np.isfinite(sl["ema50"].iloc[-2]):
        return "undefined"
    return "rising" if sl["ema50"].iloc[-1] > sl["ema50"].iloc[-2] else (
        "falling" if sl["ema50"].iloc[-1] < sl["ema50"].iloc[-2] else "flat"
    )


def last_two_swings(h: np.ndarray, l: np.ndarray, times) -> tuple:
    sh, slv = DT.confirmed_swings(np.asarray(h, float), np.asarray(l, float))
    hi = np.flatnonzero(np.isfinite(sh))
    lo = np.flatnonzero(np.isfinite(slv))

    def last2(ix, arr):
        if len(ix) < 2:
            return None
        i1, i2 = int(ix[-2]), int(ix[-1])
        return (float(arr[i1]), times[i1], float(arr[i2]), times[i2])

    return last2(hi, sh), last2(lo, slv)


def structure_dir(hi_t, lo_t) -> int:
    """+1 HH+HL, -1 LH+LL, 0 mixed or undefined."""
    if not hi_t or not lo_t:
        return 0
    h1, _t1, h2, _t2 = hi_t
    l1, _u1, l2, _u2 = lo_t
    hh, hl = h2 > h1, l2 > l1
    if hh and hl:
        return 1
    if (not hh) and (not hl):
        return -1
    return 0


def structure_label(direction: int) -> str:
    return {1: "HH+HL (bullish)", -1: "LH+LL (bearish)"}.get(direction, "mixed or undefined")


def h4_struct_dir(h4: pd.DataFrame, t) -> int:
    sl = completed_before(h4, t, "4h")
    if len(sl) < 7:
        return 0
    hi, lo = last_two_swings(sl["high"].to_numpy(), sl["low"].to_numpy(), sl.index)
    return structure_dir(hi, lo)


def resample_htf(ohlc: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    agg = {"open": "first", "high": "max", "low": "min", "close": "last"}
    d1 = ohlc.resample("1D", label="left", closed="left").agg(agg).dropna()
    h4 = ohlc.resample("4h", label="left", closed="left").agg(agg).dropna()
    d1 = d1.copy()
    h4 = h4.copy()
    d1["ema50"] = ema(d1["close"], 50)
    d1["ema200"] = ema(d1["close"], 200)
    h4["ema50"] = ema(h4["close"], 50)
    h4["ema200"] = ema(h4["close"], 200)
    return d1, h4


def prep(inst, start, end):
    """E1 prep with a long enough warmup for D1 EMA200, plus HTF frames."""
    early = (pd.Timestamp(start, tz="UTC") - pd.Timedelta(days=WARMUP_DAYS)).strftime("%Y-%m-%d")
    D = E1.prep(inst, early, end)
    ohlc = pd.DataFrame(
        {"open": D["o"], "high": D["h"], "low": D["l"], "close": D["c"]},
        index=D["index"],
    )
    d1, h4 = resample_htf(ohlc)
    D["d1"] = d1
    D["h4"] = h4
    return D


def attach_htf_dirs(D, days):
    d1s, h4s = {}, {}
    for a, z, fh, day_id in days:
        t = D["index"][a]
        d1s[int(day_id)] = d1_ema_dir(D["d1"], t)
        h4s[int(day_id)] = h4_struct_dir(D["h4"], t)
    D["htf_d1"] = d1s
    D["htf_h4"] = h4s
    return D


def apply_htf(signals, D, which: str):
    """Keep a signal only when its side matches a defined HTF direction."""
    key = "htf_d1" if which == "d1" else "htf_h4"
    table = D[key]
    out = []
    for s in signals:
        d = int(table.get(int(s["day_id"]), 0))
        if d != 0 and d == int(s["side"]):
            out.append(s)
    return out


def job(args):
    inst, start, end = args
    TR.AMB.clear()
    if E1.prep._cal is None:
        E1.prep._cal = E1._load_cal()
    D = prep(inst, start, end)
    days = DT.day_slices(D, inst)
    attach_htf_dirs(D, days)
    res = {"_n_days": len(days)}
    for fam, which in (("E1-HTF-A", "d1"), ("E1-HTF-B", "h4")):
        res[fam] = {}
        for cname, cell in E1.E1_CELLS.items():
            sigs = apply_htf(E1.sig_e1(D, cell, days, inst), D, which)
            res[fam][cname] = E1.simulate_list(D, sigs)
    return inst, res


def _run_window(start, end, label, unlock=False):
    from fxbt import validation as V
    V.guard(start, end, unlock, label)
    if E1.prep._cal is None:
        E1.prep._cal = E1._load_cal()
    jobs = [(i, start, end) for i in MARKETS]
    from multiprocessing import Pool
    with Pool(min(6, len(MARKETS))) as pool:
        raw = dict(pool.map(job, jobs))
    frames, n_days = {f: {} for f in FAMILIES}, {}
    for inst, res in raw.items():
        n_days[inst] = res.get("_n_days")
        for fam in FAMILIES:
            frames[fam][inst] = {c: E1.to_df(res[fam][c], inst, c) for c in E1.E1_CELLS}
    return frames, n_days


def collect_prior_75():
    prior_ps = DT.collect_prior_ps()
    extra = []
    for path in (DT_OFFICIAL, E1_OFFICIAL):
        if not path.exists():
            continue
        try:
            d = json.loads(path.read_text())
            for fam in d.get("families", {}).values():
                po = fam.get("pooled") or {}
                if po.get("p_one_sided") is not None:
                    extra.append(float(po["p_one_sided"]))
        except Exception:
            pass
    prior = (list(prior_ps) + extra)[:N_PRIOR]
    if len(prior) < N_PRIOR:
        prior = prior + [1.0] * (N_PRIOR - len(prior))
    return prior


def overlay_removed(frames_note=None):
    """Descriptive: how many frozen official E1 OOS trades each HTF filter drops."""
    out = {"E1-HTF-A": {}, "E1-HTF-B": {}}
    if not E1_OOS_TRADES.exists():
        return out
    raw = pd.read_csv(E1_OOS_TRADES)
    raw["entry"] = pd.to_datetime(raw["dts"].astype("int64"), unit="ns", utc=True)
    by_inst = {}
    for inst, g in raw.groupby("inst"):
        by_inst[inst] = g
        ic = instruments()[inst]
        t0 = g.entry.min() - pd.Timedelta(days=WARMUP_DAYS)
        t1 = g.entry.max() + pd.Timedelta(days=5)
        b5 = load_bars(inst, "M5", ic, t0.strftime("%Y-%m-%d"), t1.strftime("%Y-%m-%d"))
        ohlc = b5[["open", "high", "low", "close"]]
        d1, h4 = resample_htf(ohlc)
        dirs_a, dirs_b = [], []
        for ts, side in zip(g.entry, g.side.to_numpy()):
            # Session open: 08:00 London (FX/gold) or 09:30 NY (indices), same day as the fill.
            if inst in E1.INDEX:
                open_t = ts.tz_convert(E1.NY)
                open_t = open_t.normalize() + pd.Timedelta(hours=9, minutes=30)
                open_t = open_t.tz_convert("UTC")
            else:
                open_t = ts.tz_convert(E1.LON).normalize() + pd.Timedelta(hours=8)
                open_t = open_t.tz_convert("UTC")
            dirs_a.append(d1_ema_dir(d1, open_t))
            dirs_b.append(h4_struct_dir(h4, open_t))
        g = g.copy()
        g["htf_a"] = dirs_a
        g["htf_b"] = dirs_b
        by_inst[inst] = g
    allg = pd.concat(by_inst.values(), ignore_index=True)
    for fam, col in (("E1-HTF-A", "htf_a"), ("E1-HTF-B", "htf_b")):
        keep = (allg[col] != 0) & (allg[col] == allg["side"])
        removed = allg.loc[~keep]
        kept = allg.loc[keep]
        out[fam] = {
            "e1_n": int(len(allg)),
            "kept_n": int(len(kept)),
            "removed_n": int(len(removed)),
            "removed_avgR_1x": float(removed["r1"].mean()) if len(removed) else None,
            "removed_avgR_15x": float(removed["r15"].mean()) if len(removed) else None,
            "kept_avgR_1x": float(kept["r1"].mean()) if len(kept) else None,
            "kept_avgR_15x": float(kept["r15"].mean()) if len(kept) else None,
        }
    (RUNS / "overlay.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def official():
    print("E1-HTF official start, prereg", PREREG_SHA, flush=True)
    frames, n_days = _run_window(
        "2012-01-01", "2022-01-01",
        "E1-HTF official 2012-2021 (hold-out locked)", unlock=False,
    )
    report = {
        "prereg_sha": PREREG_SHA, "n_prior": N_PRIOR, "n_total": N_TOTAL,
        "window": ["2012-01-01", "2022-01-01"], "oos_years": TEST_YEARS,
        "n_days": n_days, "picks": {}, "families": {},
    }
    oos_map = {}
    prior = collect_prior_75()
    ps = []
    for fam in FAMILIES:
        O, picks = E1.walk_forward(frames[fam])
        oos_map[fam] = O
        report["picks"][fam] = picks
        rows, pooled = E1.per_market_block(O, MARKETS, year_lo=2016, year_hi=2021)
        report["families"][fam] = {"markets": rows, "pooled": pooled, "n": int(len(O))}
        if len(O):
            O.assign(family=fam).to_csv(TRADES / f"{fam}_oos.csv", index=False)
        p = pooled.get("p_one_sided", 1.0) if pooled.get("n") else 1.0
        ps.append(p)
        pooled["p_one_sided"] = p
    qs = DT.bh_q(prior + ps)[len(prior):]
    for fam, q, p in zip(FAMILIES, qs, ps):
        po = report["families"][fam]["pooled"]
        po["q_bh"] = float(q)
        po["p_bonf"] = min(1.0, (p or 1) * N_TOTAL)
        DT.verdict_of(po)
        print(fam, "n", po.get("n"), "avgR", po.get("avgR"), "1.5x", po.get("avgR_15x"),
              "PF", po.get("PF"), "yrs", po.get("years_positive"),
              "mean_td", po.get("mean_td"), "q", po.get("q_bh"),
              "VERDICT", po["verdict"], flush=True)
    report["overlay"] = overlay_removed()
    (RUNS / "official.json").write_text(json.dumps(report, indent=1, default=float))
    write_md(report, official=True)
    print("WROTE", RUNS / "official.json", flush=True)
    return report


def holdout():
    os.environ.setdefault("FXBT_HOLDOUT_NOTE", "E1-HTF previously-seen 2022-2026 confirmation only")
    off = RUNS / "official.json"
    if not off.exists():
        raise SystemExit("official results must be written before the previously-seen check")
    official_rep = json.loads(off.read_text())
    frames, n_days = _run_window(
        "2022-01-01", "2026-11-14",
        "E1-HTF previously-seen 2022-2026 (confirmation only, not for tuning)",
        unlock=True,
    )
    report = {
        "prereg_sha": PREREG_SHA, "window": ["2022-01-01", "2026-11-13"],
        "label": "previously-seen", "n_days": n_days, "picks": {}, "families": {},
    }
    for fam in FAMILIES:
        picks = official_rep.get("picks", {}).get(fam, {})
        freeze = {inst: picks.get(f"{inst}|2021") for inst in MARKETS}
        report["picks"][fam] = freeze
        parts = []
        for inst in MARKETS:
            cell = freeze.get(inst)
            if not cell:
                continue
            parts.append(frames[fam][inst][cell].assign(pick=cell, inst=inst))
        O = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
        rows, pooled = E1.per_market_block(O, MARKETS, year_lo=2022, year_hi=2026, end_date="2026-11-13")
        pooled["verdict"] = "previously-seen (confirmation only, not a pass gate)"
        report["families"][fam] = {"markets": rows, "pooled": pooled, "n": int(len(O))}
        if len(O):
            O.assign(family=fam).to_csv(TRADES / f"{fam}_holdout.csv", index=False)
        print(fam, "holdout n", pooled.get("n"), "avgR", pooled.get("avgR"),
              "1.5x", pooled.get("avgR_15x"), "mean_td", pooled.get("mean_td"), flush=True)
    (RUNS / "holdout.json").write_text(json.dumps(report, indent=1, default=float))
    write_md(report, official=False)
    print("WROTE", RUNS / "holdout.json", flush=True)
    return report


def _e1_pooled():
    if not E1_OFFICIAL.exists():
        return None
    return json.loads(E1_OFFICIAL.read_text())["families"]["E1"]["pooled"]


def write_md(report, official=True):
    dest_repo = REPO_OUT / "results.md"
    dest_out = RUNS / ("official.md" if official else "holdout.md")
    L = []
    if official:
        L += [
            "# E1-HTF — official 2012–2021 results",
            "",
            f"Pre-registration: `reports/e1_htf/prereg.md`, commit **`{PREREG_SHA}`** "
            "(committed before any E1-HTF engine or run).",
            "E1 entry rules are unchanged. Two official tests: E1-HTF-A (D1 EMA50 vs EMA200) and "
            "E1-HTF-B (H4 HH+HL / LH+LL structure). Walk-forward OOS 2016–2021, six markets, "
            "Exness raw, 2× spread on news, M5 signals, M1 path. BH N = 77 (75 prior + 2).",
            "Pass requires 1.5× avg R > 0, PF at 1× ≥ 1.15, ≥ 4/6 years positive, BH q < 0.10, "
            "and mean trades/day across the six-market basket ≥ 4.",
            "",
        ]
        e1 = _e1_pooled()
        if e1:
            L += [
                "## Change versus official E1 (2016–2021 OOS basket)",
                "",
                "| | Trades | WR | Exp 1× | Exp 1.5× | PF | Max DD R | Years + | Mean t/d | Med t/d | % days <4 |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
            def row(name, po):
                ny = po.get("n_years", 6)
                if not po.get("n"):
                    return (f"| {name} | 0 | — | — | — | — | — | 0/{ny} | "
                            f"{DT.fmt(po.get('mean_td'), 3)} | {DT.fmt(po.get('median_td'), 3)} | "
                            f"{DT.fmt(po.get('pct_lt4'), 1, pct=True)} |")
                return (
                    f"| {name} | {po['n']} | {DT.fmt(100*po['wr'], 1, pct=True)} | "
                    f"{DT.fmt(po.get('avgR'), 3, signed=True)} | {DT.fmt(po.get('avgR_15x'), 3, signed=True)} | "
                    f"{DT.fmt(po.get('PF'), 2)} | {DT.fmt(po.get('maxDD_R'), 1)} | "
                    f"{po.get('years_positive')}/{ny} | {DT.fmt(po.get('mean_td'), 3)} | "
                    f"{DT.fmt(po.get('median_td'), 3)} | {DT.fmt(po.get('pct_lt4'), 1, pct=True)} |"
                )
            L.append(row("E1 (baseline)", e1))
            for fam in FAMILIES:
                L.append(row(fam, report["families"][fam]["pooled"]))
            L.append("")
        ov = report.get("overlay") or {}
        if ov:
            L += [
                "## Overlay: official E1 trades dropped by the HTF filter",
                "",
                "Descriptive only (not a third official test). The already-frozen 2016–2021 E1 OOS book, "
                "re-tagged with each filter at the session open. Average R is at 1× Exness raw.",
                "",
                "| Filter | E1 trades | Removed | Removed avg R (1×) | Removed avg R (1.5×) | Kept | Kept avg R (1×) |",
                "|---|---:|---:|---:|---:|---:|---:|",
            ]
            for fam in FAMILIES:
                o = ov.get(fam) or {}
                L.append(
                    f"| {fam} | {o.get('e1_n', 0)} | {o.get('removed_n', 0)} | "
                    f"{DT.fmt(o.get('removed_avgR_1x'), 3, signed=True) if o.get('removed_avgR_1x') is not None else '—'} | "
                    f"{DT.fmt(o.get('removed_avgR_15x'), 3, signed=True) if o.get('removed_avgR_15x') is not None else '—'} | "
                    f"{o.get('kept_n', 0)} | "
                    f"{DT.fmt(o.get('kept_avgR_1x'), 3, signed=True) if o.get('kept_avgR_1x') is not None else '—'} |"
                )
            L.append("")
        for fam in FAMILIES:
            po = report["families"][fam]["pooled"]
            L += [
                f"## {fam} — {po.get('verdict', '')}",
                "",
                f"Basket frequency: mean **{DT.fmt(po.get('mean_td'), 3)}** trades/day, "
                f"median **{DT.fmt(po.get('median_td'), 3)}**, "
                f"**{DT.fmt(po.get('pct_lt4'), 1, pct=True)}** of weekdays have fewer than 4 trades. "
                f"BH q = {DT.fmt(po.get('q_bh'), 3)}. Overnight holds: {po.get('overnight_n', 0)}.",
                "",
            ]
            E1._table(L, report["families"][fam], 6)
        text = "\n".join(L) + "\n"
        dest_repo.write_text(text)
        dest_out.write_text(text)
    else:
        L += [
            "## Previously-seen 2022-01-01 to 2026-11-13 (confirmation only)",
            "",
            "Cells frozen from each HTF family's official 2018–2021 train pick (the cell used for OOS year 2021). "
            "Not used for tuning or for a pass. Data ends 13 Nov 2026.",
            "",
        ]
        for fam in FAMILIES:
            po = report["families"][fam]["pooled"]
            L += [
                f"### {fam}",
                "",
                f"Basket: mean **{DT.fmt(po.get('mean_td'), 3)}** trades/day, "
                f"median **{DT.fmt(po.get('median_td'), 3)}**, "
                f"**{DT.fmt(po.get('pct_lt4'), 1, pct=True)}** of weekdays have fewer than 4 trades. "
                f"Exp 1× {DT.fmt(po.get('avgR'), 3, signed=True)}, 1.5× {DT.fmt(po.get('avgR_15x'), 3, signed=True)}, "
                f"PF {DT.fmt(po.get('PF'), 2)}, years+ {po.get('years_positive')}/{po.get('n_years', 5)}.",
                "",
            ]
            E1._table(L, report["families"][fam], 5)
        extra = "\n".join(L) + "\n"
        dest_out.write_text(extra)
        if dest_repo.exists():
            dest_repo.write_text(dest_repo.read_text().rstrip() + "\n\n" + extra)
        else:
            dest_repo.write_text(extra)
    print("WROTE markdown", dest_out, flush=True)


def main():
    _ensure_out()
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["official", "holdout", "overlay"])
    a = ap.parse_args()
    if a.cmd == "official":
        official()
    elif a.cmd == "holdout":
        holdout()
    else:
        print(json.dumps(overlay_removed(), indent=1, default=float))


if __name__ == "__main__":
    main()
