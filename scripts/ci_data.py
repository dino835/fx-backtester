#!/usr/bin/env python
"""Helpers for the manual GitHub Actions workflows.

Price files stay under data/ (git-ignored) or in a private Release asset.
Nothing here commits market data. `probe` is the only subcommand that uses the network.
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

MAX_ASSET_BYTES = 1900 * 1024 * 1024  # stay under GitHub's 2 GB asset limit
UNLOCK_PHRASE = "UNLOCK-HOLDOUT"
TAG_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")


def _data_root(data_root: Path | None) -> Path:
    if data_root is not None:
        return data_root
    from fxbt.config import DATA
    return DATA


def known_instruments() -> list[str]:
    text = (ROOT / "config" / "instruments.yaml").read_text()
    names = re.findall(r"(?m)^  ([A-Z][A-Z0-9]+):\s*$", text)
    if len(names) < 1:
        raise SystemExit("could not parse instrument names from config/instruments.yaml")
    return names


def parse_names(raw: str, known: list[str] | None = None) -> list[str]:
    known = known or known_instruments()
    text = raw.strip()
    if text.upper() == "ALL":
        return list(known)
    names = [n for n in text.replace(",", " ").split() if n]
    bad = [n for n in names if n not in known]
    if not names or bad:
        raise SystemExit(f"instruments must be ALL or a subset of {known}. Unknown: {bad or raw!r}")
    # preserve order, drop duplicates
    out = []
    for n in names:
        if n not in out:
            out.append(n)
    return out


def check_tag(tag: str) -> str:
    tag = tag.strip()
    if not TAG_RE.fullmatch(tag):
        raise SystemExit("tag must be 1-64 characters: letters, digits, '.', '_' or '-'")
    return tag


def check_date(raw: str, label: str, allow_empty: bool = False) -> dt.date | None:
    raw = (raw or "").strip()
    if not raw and allow_empty:
        return None
    try:
        return dt.date.fromisoformat(raw)
    except ValueError:
        raise SystemExit(f"{label} must be YYYY-MM-DD") from None


def check_choice(raw: str, allowed: set[str], label: str) -> str:
    raw = raw.strip().lower()
    if raw not in allowed:
        raise SystemExit(f"{label} must be one of {sorted(allowed)}")
    return raw


def check_config(path_s: str) -> Path:
    p = Path(path_s)
    if p.is_absolute() or ".." in p.parts or p.suffix not in {".yaml", ".yml"}:
        raise SystemExit("config must be a relative .yaml/.yml path inside the repo")
    full = ROOT / p
    if not full.is_file():
        raise SystemExit(f"config not found: {p}")
    return p


def check_grid(raw: str) -> None:
    raw = (raw or "").strip()
    if not raw:
        return
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError as e:
        raise SystemExit(f"grid is not JSON: {e}") from None
    if not isinstance(obj, dict):
        raise SystemExit("grid must be a JSON object of parameter names to lists")


def _github_output(pairs: dict) -> None:
    """Write job outputs. JSON values use the heredoc form so quotes survive."""
    out = os.environ.get("GITHUB_OUTPUT")
    for k, v in pairs.items():
        print(f"{k}={v}")
    if not out:
        return
    with open(out, "a") as f:
        for k, v in pairs.items():
            f.write(f"{k}<<__EOF__\n{v}\n__EOF__\n")


def cmd_plan(a) -> None:
    known = known_instruments()
    names = parse_names(os.environ.get("INSTRUMENTS", ""), known)
    tag = check_tag(os.environ.get("TAG", ""))
    check_date(os.environ.get("REFRESH_FROM", ""), "refresh_from", allow_empty=True)
    check_date(os.environ.get("END", ""), "end", allow_empty=True)
    check_choice(os.environ.get("SPREAD", "auto"), {"auto", "off", "on"}, "spread")
    check_choice(os.environ.get("CALENDAR", "auto"), {"auto", "off", "on"}, "calendar")
    _github_output({"instruments": json.dumps(names), "tag": tag})
    print(f"plan ok: tag={tag} instruments={names}", file=sys.stderr)


def cmd_check_run(a) -> None:
    names = parse_names(os.environ.get("INSTRUMENTS", ""))
    tag = check_tag(os.environ.get("TAG", ""))
    check_config(os.environ.get("CONFIG", ""))
    mode = check_choice(os.environ.get("MODE", "tuning"), {"tuning", "walkforward"}, "mode")
    check_grid(os.environ.get("GRID", ""))
    _github_output({"instruments": json.dumps(names), "tag": tag, "mode": mode})


def cmd_confirm(a) -> None:
    got = os.environ.get("CONFIRM", "")
    if got != UNLOCK_PHRASE:
        print(
            f"::error::Refusing to run the hold-out. Type {UNLOCK_PHRASE} in the confirm input. "
            "Nothing was downloaded.",
            flush=True,
        )
        raise SystemExit(1)
    print(f"hold-out confirmation accepted ({UNLOCK_PHRASE})")


def cmd_check_holdout(a) -> None:
    cmd_confirm(a)
    names = parse_names(os.environ.get("INSTRUMENTS", ""))
    tag = check_tag(os.environ.get("TAG", ""))
    check_config(os.environ.get("CONFIG", ""))
    _github_output({"instruments": json.dumps(names), "tag": tag})


def _inst(name: str) -> dict:
    from fxbt.config import instruments
    inst = instruments()
    if name not in inst:
        raise SystemExit(f"unknown instrument {name}")
    return inst[name]


def cmd_source_of(a) -> None:
    print(_inst(a.instrument)["source"])


def _fail(msg: str) -> None:
    print(f"::error::{msg}", flush=True)
    raise SystemExit(1)


def cmd_probe(a) -> None:
    kind = a.kind
    if kind == "histdata":
        _probe_histdata()
    elif kind == "bitstamp":
        _probe_bitstamp()
    elif kind == "dukascopy":
        _probe_dukascopy()
    elif kind == "forexfactory":
        _probe_forexfactory()
    else:
        raise SystemExit(f"unknown probe {kind}")
    print(f"probe {kind}: ok")


def _probe_histdata() -> None:
    import requests
    url = "https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/eurusd/2020"
    try:
        r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0 (fx-backtester research)"})
    except requests.RequestException as e:
        _fail(f"HistData is not reachable from this runner ({e}). Not retrying. Build the parquet store locally and re-run build-data so it can resume from the release asset.")
    if r.status_code != 200 or 'name="tk"' not in r.text:
        _fail(
            f"HistData blocked this runner or changed its download page (HTTP {r.status_code}, "
            "download token missing). Not retrying. Build locally, then re-run build-data to upload the asset."
        )


def _probe_bitstamp() -> None:
    import requests
    url = "https://www.bitstamp.net/api/v2/ohlc/btcusd/"
    try:
        r = requests.get(url, params={"step": 60, "limit": 1}, timeout=30)
    except requests.RequestException as e:
        _fail(f"Bitstamp is not reachable from this runner ({e}). Not retrying.")
    if r.status_code != 200 or "ohlc" not in r.text:
        _fail(f"Bitstamp blocked this runner (HTTP {r.status_code}). Not retrying. Build BTCUSD locally and re-run build-data.")


def _probe_dukascopy() -> None:
    url = "https://datafeed.dukascopy.com/datafeed/EURUSD/2020/00/BID_candles_hour_1.bi5"
    fd, tmp = __import__("tempfile").mkstemp(suffix=".bi5")
    os.close(fd)
    try:
        r = subprocess.run(
            ["curl", "-sS", "-m", "25", "-A", "Mozilla/5.0", "-o", tmp, "-w", "%{http_code}", url],
            capture_output=True, text=True, timeout=40,
        )
        code = int((r.stdout or "0").strip() or "0")
        size = os.path.getsize(tmp)
    except (subprocess.SubprocessError, ValueError) as e:
        _fail(f"Dukascopy probe failed ({e}). Not retrying. Spread model will not be built on this runner.")
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass
    if code not in (200, 404) or (code == 200 and size < 10):
        _fail(
            f"Dukascopy blocked or throttled this runner (HTTP {code}, {size} bytes). "
            "Not retrying the hourly spread download. M1 bars still publish; the engine falls back to spread_default."
        )


def _probe_forexfactory() -> None:
    import requests
    url = "https://www.forexfactory.com/calendar?week=jan5.2020"
    try:
        r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0 (fx-backtester research)"})
    except requests.RequestException as e:
        _fail(f"ForexFactory is not reachable from this runner ({e}). Not scraping further.")
    if r.status_code != 200 or '"dateline"' not in r.text:
        _fail(
            f"ForexFactory blocked this runner or did not return a calendar page (HTTP {r.status_code}). "
            "Not scraping hundreds of weeks. Build the calendar locally; build-data resumes from cached HTML in the release asset."
        )


def _rm(path: Path, deleted: list[str]) -> None:
    if path.exists():
        path.unlink()
        deleted.append(str(path))


def prune_instrument(name: str, start: dt.date, data_root: Path | None = None) -> list[str]:
    """Drop cached raw/parquet covering `start` and later so the next download refreshes that range."""
    data = _data_root(data_root)
    inst = _inst(name)
    y0, m0 = start.year, start.month
    deleted: list[str] = []
    m1 = data / "m1" / name
    if m1.exists():
        for p in m1.glob("*.parquet"):
            if p.stem.isdigit() and int(p.stem) >= y0:
                _rm(p, deleted)
    sym = inst.get("histdata_symbol")
    raw_hd = data / "raw" / "histdata" / sym if sym else None
    if raw_hd and raw_hd.exists():
        for p in raw_hd.glob("*.zip"):
            stem = p.stem
            if len(stem) == 4 and stem.isdigit() and int(stem) >= y0:
                _rm(p, deleted)
            elif len(stem) == 6 and stem.isdigit() and (int(stem[:4]), int(stem[4:])) >= (y0, m0):
                _rm(p, deleted)
    if inst.get("source") == "bitstamp":
        raw_bs = data / "raw" / "bitstamp" / inst["symbol"]
        if raw_bs.exists():
            for p in raw_bs.glob("*/*.parquet"):
                if p.parent.name.isdigit() and p.stem.isdigit() and (int(p.parent.name), int(p.stem)) >= (y0, m0):
                    _rm(p, deleted)
    if inst.get("spread_source") == "dukascopy_h1":
        raw_h1 = data / "raw" / "dukascopy_h1" / inst["symbol"]
        if raw_h1.exists():
            for p in raw_h1.glob("*.bi5"):
                ym = p.stem.split("_", 1)[0]
                if len(ym) == 6 and ym.isdigit() and (int(ym[:4]), int(ym[4:])) >= (y0, m0):
                    _rm(p, deleted)
    return deleted


def _instrument_files(name: str, data: Path) -> list[Path]:
    inst = _inst(name)
    cands = [data / "m1" / name, data / "spread" / f"{name}.parquet", data / "manifest" / f"{name}.json"]
    if inst.get("histdata_symbol"):
        cands.append(data / "raw" / "histdata" / inst["histdata_symbol"])
    if inst.get("source") == "bitstamp":
        cands.append(data / "raw" / "bitstamp" / inst["symbol"])
    if inst.get("spread_source") == "dukascopy_h1":
        cands.append(data / "raw" / "dukascopy_h1" / inst["symbol"])
    return [p for p in cands if p.exists()]


def _write_manifest(name: str, data: Path) -> None:
    m1 = data / "m1" / name
    years = sorted(int(p.stem) for p in m1.glob("*.parquet")) if m1.exists() else []
    man = data / "manifest"
    man.mkdir(parents=True, exist_ok=True)
    payload = {
        "instrument": name,
        "years": years,
        "spread": (data / "spread" / f"{name}.parquet").exists(),
        "packed_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    (man / f"{name}.json").write_text(json.dumps(payload, indent=2) + "\n")


def _tar_create(out: Path, rels: list[str], root: Path) -> None:
    if not rels:
        raise SystemExit("nothing to pack")
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    if shutil.which("zstd") is None:
        raise SystemExit("zstd is not installed (apt-get install zstd). Refusing to upload an uncompressed asset.")
    subprocess.check_call(["tar", "-I", "zstd -T0", "-cf", str(out), *rels], cwd=root)


def check_size(path: Path) -> None:
    size = path.stat().st_size
    if size >= MAX_ASSET_BYTES:
        raise SystemExit(
            f"{path.name} is {size / 1024**3:.2f} GiB, over the {MAX_ASSET_BYTES / 1024**3:.2f} GiB safety cap "
            "(GitHub rejects release assets at 2 GB). Not uploading."
        )
    print(f"{path.name}: {size / 1024**2:.1f} MiB")


def cmd_pack(a) -> None:
    from fxbt.config import DATA
    data = DATA
    out = Path(a.out)
    if a.calendar:
        rels = []
        for p in (data / "calendar", data / "raw" / "forexfactory"):
            if p.exists():
                rels.append(str(p.relative_to(ROOT)))
        if not (data / "calendar" / "economic_calendar.csv").exists():
            raise SystemExit("calendar csv was not written; not packing an empty asset")
    else:
        _write_manifest(a.instrument, data)
        files = _instrument_files(a.instrument, data)
        if not any((data / "m1" / a.instrument).glob("*.parquet")):
            raise SystemExit(f"no M1 parquet for {a.instrument}; not packing")
        rels = [str(p.relative_to(ROOT)) for p in files]
    _tar_create(out, rels, ROOT)
    check_size(out)


def cmd_require_m1(a) -> None:
    from fxbt.config import PARQUET
    files = list((PARQUET / a.instrument).glob("*.parquet"))
    if not files:
        _fail(
            f"No M1 parquet for {a.instrument}. The source likely blocked this runner before any year completed. "
            "Not retrying. See the log above."
        )
    print(f"{a.instrument}: {len(files)} yearly parquet files")


def cmd_cache_stage(a) -> None:
    from fxbt.config import DATA, PARQUET
    bundle = Path(a.bundle)
    if bundle.exists():
        shutil.rmtree(bundle)
    src = PARQUET / a.instrument
    if not any(src.glob("*.parquet")):
        raise SystemExit(f"no M1 parquet to cache for {a.instrument}")
    shutil.copytree(src, bundle / "m1")
    sp = DATA / "spread" / f"{a.instrument}.parquet"
    if sp.exists():
        (bundle / "spread").mkdir(parents=True)
        shutil.copy2(sp, bundle / "spread" / sp.name)
    print(f"staged cache bundle {bundle}")


def cmd_cache_restore(a) -> None:
    from fxbt.config import DATA, PARQUET
    bundle = Path(a.bundle)
    src = bundle / "m1"
    if not src.exists():
        raise SystemExit(f"cache bundle {bundle} has no m1 directory")
    dest = PARQUET / a.instrument
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)
    sp = bundle / "spread" / f"{a.instrument}.parquet"
    if sp.exists():
        out = DATA / "spread"
        out.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sp, out / sp.name)
    print(f"restored {a.instrument} from cache")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan").set_defaults(func=cmd_plan)
    sub.add_parser("check-run").set_defaults(func=cmd_check_run)
    sub.add_parser("confirm-holdout").set_defaults(func=cmd_confirm)
    sub.add_parser("check-holdout").set_defaults(func=cmd_check_holdout)
    p = sub.add_parser("source-of")
    p.add_argument("instrument")
    p.set_defaults(func=cmd_source_of)
    p = sub.add_parser("probe")
    p.add_argument("kind", choices=["histdata", "bitstamp", "dukascopy", "forexfactory"])
    p.set_defaults(func=cmd_probe)
    p = sub.add_parser("prune")
    p.add_argument("--instrument", required=True)
    p.add_argument("--from", dest="start", required=True)
    p.set_defaults(func=lambda a: print("\n".join(prune_instrument(a.instrument, check_date(a.start, "refresh_from"))) or "nothing to prune"))
    p = sub.add_parser("pack")
    p.add_argument("--instrument", default="")
    p.add_argument("--calendar", action="store_true")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_pack)
    p = sub.add_parser("require-m1")
    p.add_argument("instrument")
    p.set_defaults(func=cmd_require_m1)
    p = sub.add_parser("cache-stage")
    p.add_argument("--instrument", required=True)
    p.add_argument("--bundle", required=True)
    p.set_defaults(func=cmd_cache_stage)
    p = sub.add_parser("cache-restore")
    p.add_argument("--instrument", required=True)
    p.add_argument("--bundle", required=True)
    p.set_defaults(func=cmd_cache_restore)
    a = ap.parse_args()
    if a.cmd == "pack" and not a.calendar and not a.instrument:
        raise SystemExit("pack needs --instrument or --calendar")
    a.func(a)


if __name__ == "__main__":
    main()
