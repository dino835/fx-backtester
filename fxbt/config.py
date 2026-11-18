"""Config loading helpers."""
from __future__ import annotations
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
