"""Config loading helpers."""
from __future__ import annotations
import os
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
PARQUET = DATA / "m1"
REPORTS = ROOT / "reports"
CONFIG = ROOT / "config"


def load_yaml(path) -> dict:
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    with open(p) as f:
        return yaml.safe_load(f)


def instruments() -> dict:
    return load_yaml(CONFIG / "instruments.yaml")["instruments"]


def fetch_tries(default: int) -> int:
    """Retry budget for a single HTTP fetch. FXBT_FETCH_TRIES overrides it (CI sets a small value)."""
    raw = os.environ.get("FXBT_FETCH_TRIES", "").strip()
    if not raw:
        return default
    try:
        n = int(raw)
    except ValueError:
        raise RuntimeError(f"FXBT_FETCH_TRIES={raw!r} is not an integer") from None
    if not 1 <= n <= 20:
        raise RuntimeError("FXBT_FETCH_TRIES must be between 1 and 20")
    return n
