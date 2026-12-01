"""Lazy study-output directories. Nothing here touches the filesystem at import."""
from __future__ import annotations
import os
from pathlib import Path

from .config import ROOT


def artifact_dir(slug: str, legacy: str | os.PathLike) -> Path:
    """Resolve a bulky output directory without creating it.

    ``FXBT_ARTIFACT_DIR/<slug>`` wins. Otherwise keep the historical box path
    (``/workspace/<slug>``) when that parent exists and is writable, so research
    runs keep writing where they always have. Otherwise ``<repo>/artifacts/<slug>``.
    """
    env = os.environ.get("FXBT_ARTIFACT_DIR", "").strip()
    if env:
        return Path(env) / slug
    legacy_path = Path(legacy)
    parent = legacy_path.parent
    try:
        if parent.is_dir() and os.access(parent, os.W_OK):
            return legacy_path
    except OSError:
        pass
    return ROOT / "artifacts" / slug


def ensure_dirs(*paths: Path) -> None:
    for p in paths:
        p.mkdir(parents=True, exist_ok=True)
