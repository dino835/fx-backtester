#!/usr/bin/env python
"""Compare the MQL core (via the C++ harness) with the frozen Python E3-B on real bars.

  compare.py <repo_root> <testdata_dir> <build_dir>

For each instrument and each server-time scheme (utc / eu / us) runs both implementations on the full
data and on several truncated "now" times (prefix test = what the live indicator sees) and diffs the signals.
"""
import subprocess, sys, os, pandas as pd

root, td, build = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
PY = os.environ.get("REF_PY", sys.executable)
os.makedirs(f"{build}/in", exist_ok=True)

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"{cmd}\n{p.stderr}")
    return [l for l in p.stdout.strip().splitlines() if l], p.stderr

def parse(lines):
    out = []
    for l in lines:
        t = l.split(",")
        out.append((int(t[0]), int(t[1]), int(t[2])) + tuple(float(x) for x in t[3:7]) + (int(t[7]), int(t[8])))
    return out

def same(a, b):
    if len(a) != len(b): return False
    for x, y in zip(a, b):
        if x[:3] != y[:3] or x[7:] != y[7:]: return False
        if any(abs(u - v) > 1e-7 * max(1.0, abs(u)) for u, v in zip(x[3:7], y[3:7])): return False
    return True

tot_sig = tot_ok = tot_cases = 0
fails = []
for inst in ["EURUSD", "GBPUSD", "USDJPY", "USDCAD", "XAUUSD"]:
    m5p, h1p = f"{td}/{inst}_m5.csv", f"{td}/{inst}_h1.csv"
    m5 = pd.read_csv(m5p, index_col=0); m5.index = pd.to_datetime(m5.index, utc=True)
    last = m5.index[-1] + pd.Timedelta(minutes=5)
    nows = [last] + [m5.index[int(len(m5) * f)] + pd.Timedelta(minutes=5) for f in (0.35, 0.5, 0.62, 0.75, 0.88, 0.95)]
    for mode, base in (("utc", 0), ("eu", 2), ("us", 2)):
        for p, tag in ((m5p, "m5"), (h1p, "h1")):
            subprocess.run([sys.executable, f"{here}/make_inputs.py", p, f"{build}/in/{inst}_{tag}_{mode}.csv", mode], check=True)
        code = {"utc": 0, "eu": 1, "us": 2}[mode]
        for now in nows:
            ns = int(now.timestamp())
            ref, _ = run([PY, f"{here}/py_reference.py", root, m5p, h1p, str(ns), inst])
            # server-clock "now" = utc now + offset at that instant (use the same zoneinfo rule)
            if mode == "utc": off = 0
            else:
                z = now.tz_convert("Europe/London" if mode == "eu" else "America/New_York")
                off = 7200 + (3600 if z.dst().total_seconds() > 0 else 0)
            got, err = run([f"{build}/harness", f"{build}/in/{inst}_m5_{mode}.csv", f"{build}/in/{inst}_h1_{mode}.csv",
                            str(code), str(base), str(ns + off)])
            a, b = parse(ref), parse(got)
            tot_cases += 1; tot_sig += len(a)
            if same(a, b): tot_ok += 1
            else:
                fails.append((inst, mode, str(now), len(a), len(b)))
                sa, sb = set(a), set(b)
                print("MISMATCH", inst, mode, now, "py", len(a), "mql", len(b))
                for r in sorted(sa - sb)[:5]: print("  py only ", r)
                for r in sorted(sb - sa)[:5]: print("  mql only", r)
            if now is nows[0] and mode == "utc":
                print(f"{inst}: full-run signals py={len(a)} mql={len(b)} ({err.strip()})")
print(f"cases={tot_cases} identical={tot_ok} total_py_signals_compared={tot_sig} failures={len(fails)}")
sys.exit(1 if fails else 0)
