"""Same-bar TP/stop resolver (ignition prereg, section 4) + Dukascopy tick cache helpers.
Order of evidence inside an ambiguous bar: Dukascopy ticks (if cached) -> HistData M1 bars -> stop first.
Tick files live OUTSIDE the repo under data/raw/dukascopy_ticks (git-ignored), free Dukascopy datafeed."""
import lzma, subprocess, tempfile, os, time
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TICKS = ROOT / "data" / "raw" / "dukascopy_ticks"
URL = "https://datafeed.dukascopy.com/datafeed/{sym}/{y:04d}/{m0:02d}/{d:02d}/{h:02d}h_ticks.bi5"
AMB = []          # unresolved (no ticks) M1-level ambiguities: (inst, minute_ts_ns)
STATS = {"m5_amb": 0, "m1_amb": 0, "tick_resolved": 0}
_IC = {}


def _ic(inst):
    if inst not in _IC:
        from fxbt.config import instruments
        _IC[inst] = instruments()[inst]
    return _IC[inst]


def tick_path(inst, hour_ns):
    t = pd.Timestamp(hour_ns, tz="UTC")
    return TICKS / _ic(inst)["symbol"] / f"{t.year:04d}" / f"{t.month:02d}" / f"{t.day:02d}_{t.hour:02d}.bi5"


def fetch_hour(inst, hour_ns, tries=1):
    p = tick_path(inst, hour_ns)
    if p.exists(): return "cached"
    t = pd.Timestamp(hour_ns, tz="UTC")
    url = URL.format(sym=_ic(inst)["symbol"], y=t.year, m0=t.month - 1, d=t.day, h=t.hour)
    for k in range(tries):
        fd, tmp = tempfile.mkstemp(suffix=".bi5"); os.close(fd)
        try:
            r = subprocess.run(["curl", "-s", "-m", "40", "-A", "Mozilla/5.0", "-o", tmp, "-w", "%{http_code}", url],
                               capture_output=True, text=True, timeout=60)
            code = int(r.stdout.strip() or 0)
            if code in (200, 404):
                p.parent.mkdir(parents=True, exist_ok=True)
                data = open(tmp, "rb").read() if code == 200 else b""
                p.with_suffix(".part").write_bytes(data); p.with_suffix(".part").replace(p)
                return "ok" if data else "empty"
        except Exception:
            code = 0
        finally:
            os.unlink(tmp)
        if k + 1 < tries: time.sleep(min(60, 2 ** k))
    return f"fail{code}"


_TC = {}


def load_ticks(inst, hour_ns):
    """DataFrame-free arrays (t_ns, bid, ask) for one UTC hour, or None if not cached."""
    key = (inst, hour_ns)
    if key in _TC: return _TC[key]
    p = tick_path(inst, hour_ns)
    if not p.exists(): return None
    b = p.read_bytes()
    if not b: out = (np.zeros(0, np.int64), np.zeros(0), np.zeros(0))
    else:
        a = np.frombuffer(lzma.decompress(b), dtype=np.dtype([("t", ">u4"), ("ask", ">u4"), ("bid", ">u4"), ("av", ">f4"), ("bv", ">f4")]))
        pt = float(_ic(inst)["point"])
        out = (hour_ns + a["t"].astype(np.int64) * 10**6, a["bid"] / pt, a["ask"] / pt)
    if len(_TC) > 2000: _TC.clear()
    _TC[key] = out
    return out


def tick_count(inst, t0, t1):
    n, h = 0, t0 - t0 % (3600 * 10**9)
    while h < t1:
        T = load_ticks(inst, h)
        if T is None: return None
        n += int(((T[0] >= t0) & (T[0] < t1)).sum()); h += 3600 * 10**9
    return n


def load_m1(inst, D):
    from fxbt import runner
    b = runner.get_bars(inst, "M1", "2012-01-01", "2022-01-01")
    ts = b.index.asi8.copy()
    if ts.max() < 1e17: ts = ts * 1000
    i5 = np.clip(np.searchsorted(D["ts"], ts, "right") - 1, 0, len(D["ts"]) - 1)
    return dict(ts=ts, o=b.open.to_numpy(float), h=b.high.to_numpy(float), l=b.low.to_numpy(float), c=b.close.to_numpy(float), i5=i5)


def sim_resolved(D, s, P, cm):
    """entry_loop.sim on the M1 path (fills + management), ticks inside an ambiguous M1 bar. Same costs, same cost check."""
    ic, sp5, m1, inst = D["ic"], D["sp"], D["m1"], D["inst"]
    side, i, ex = s["side"], s["i"], s["ex"]
    slip0 = lambda p: ic.get("slippage", 0.0) + p * ic.get("slippage_pct", 0.0); comm0 = ic.get("commission_per_million", 0.0) / 1e6
    slip = lambda p: slip0(p) * cm; comm = comm0 * cm
    e0 = s["lim"]; dist0 = (e0 - s["stop"]) * side
    if dist0 <= 0 or dist0 < 0.3 * D["atr"][i]: return None
    stop = e0 - side * dist0
    if (sp5[i] + 2 * slip0(e0) + 2 * comm0 * e0) / dist0 > P["maxcost"]: return None
    T1 = m1["ts"]; o, h, l, i5 = m1["o"], m1["h"], m1["l"], m1["i5"]
    a = np.searchsorted(T1, D["ts"][i + 1]); zf = np.searchsorted(T1, D["ts"][min(s["exp"], ex)]); zx = np.searchsorted(T1, D["ts"][ex])
    fill = None
    for j in range(a, zf):
        spj = sp5[i5[j]] * cm
        if side > 0:
            if l[j] + spj <= e0: fill = min(e0, o[j] + spj); j0 = j; break
        elif h[j] >= e0: fill = max(e0, o[j]); j0 = j; break
    if fill is None: return None
    risk = (fill - stop) * side
    if risk <= 0: return None
    tR = P["tR"] or s["tgt"][1]; tp = fill + side * tR * risk
    pa, pf_, be_at = P["part_at"], P["part"], P["be_at"]
    S = dict(rem=1.0, rr=0.0, st=stop, mfe=0.0, part=False, be=False, cls=1, done=False)

    def step(op, lo_, hi_, stopx):          # one bar/tick, stop first within it (as entry_loop.sim)
        if (lo_ <= S["st"]) if side > 0 else (hi_ >= S["st"]):
            px = (min(op, S["st"]) - slip(S["st"])) if side > 0 else (max(op, S["st"]) + slip(S["st"]))
            S["rr"] += S["rem"] * (px - fill) * side / risk; S["cls"] = 2 if S["mfe"] < 0.5 else 3 if S["mfe"] < 1.0 else 4; S["done"] = True; return
        fav = hi_ if side > 0 else lo_
        S["mfe"] = max(S["mfe"], (fav - fill) * side / risk)
        if pf_ > 0 and not S["part"] and S["mfe"] >= pa: S["rr"] += pf_ * pa; S["rem"] -= pf_; S["part"] = True
        if be_at is not None and not S["be"] and S["mfe"] >= be_at: S["st"] = fill; S["be"] = True
        if (fav - tp) * side >= 0: S["rr"] += S["rem"] * (tp - fill) * side / risk; S["cls"] = 0; S["done"] = True

    xi = zx
    for j in range(j0, zx):
        spj = sp5[i5[j]] * cm
        lo_, hi_ = (l[j], h[j]) if side > 0 else (l[j] + spj, h[j] + spj)
        hit = (lo_ <= S["st"]) if side > 0 else (hi_ >= S["st"])
        fav = hi_ if side > 0 else lo_; mf = (fav - fill) * side / risk
        nxt = min([x for x, on in ((pa, pf_ > 0 and not S["part"]), (be_at if be_at is not None else 1e9, not S["be"]), (tR, True)) if on])
        if hit and mf >= nxt:
            STATS["m1_amb"] += 1
            hr = T1[j] - T1[j] % (3600 * 10**9); Tk = load_ticks(inst, hr)
            if Tk is not None and len(Tk[0]):
                k = (Tk[0] >= T1[j]) & (Tk[0] < T1[j] + 60 * 10**9)
                if k.any():
                    STATS["tick_resolved"] += 1
                    px = Tk[1][k] if side > 0 else Tk[2][k]
                    for p_ in px:
                        step(p_, p_, p_, None)
                        if S["done"]: break
                    if not S["done"]:                       # ticks didn't touch the M1 extreme (feed mismatch) -> fall back
                        step(o[j] + (0 if side > 0 else spj), lo_, hi_, None)
                    if S["done"]: xi = j; break
                    continue
            AMB.append((inst, int(T1[j])))
        step(o[j] + (0 if side > 0 else spj), lo_, hi_, None)
        if S["done"]: xi = j; break
    if not S["done"]:
        jx = min(zx, len(o) - 1); spx = sp5[i5[jx]] * cm
        px = (o[jx] - slip(o[jx])) if side > 0 else (o[jx] + spx + slip(o[jx]))
        S["rr"] += S["rem"] * (px - fill) * side / risk
    rr = S["rr"] - comm * 2 * fill / risk
    xi5 = int(i5[min(xi, len(o) - 1)])
    return rr, (sp5[i5[j0]] * cm + slip(fill) + comm * 2 * fill) / risk, S["mfe"], S["cls"], max(xi5, i + 1), dist0 / D["atr"][i], 0
