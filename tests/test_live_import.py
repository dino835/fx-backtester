"""The live scan must import on a GitHub runner that cannot create /workspace."""
from __future__ import annotations
import os
import subprocess
import sys
from pathlib import Path


def test_live_scan_import_has_no_workspace_side_effect(tmp_path):
    repo = Path(__file__).resolve().parents[1]
    workspace = Path("/workspace")
    before = sorted(p.name for p in workspace.iterdir()) if workspace.is_dir() else None
    env = os.environ.copy()
    env["HOME"] = str(tmp_path)
    env["PYTHONPATH"] = str(repo)
    env.pop("FXBT_ARTIFACT_DIR", None)
    code = """
import importlib.util
import sys
from pathlib import Path
repo = Path(sys.argv[1])
sys.path.insert(0, str(repo))
import fxbt.live.scan as scan
spec = importlib.util.spec_from_file_location(
    "live_signals_script", repo / "scripts" / "live_signals.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
from tests.test_live_signals import _session_frames
from fxbt.live.source import LiveBars
m5, m1, d1, now = _session_frames()
bars = LiveBars(inst="EURUSD", m5=m5, m1=m1, d1=d1, source="fixture", delay_note="test")
sigs = scan.signals_from_bars(bars, now=now, fresh_minutes=30)
assert any(s.side > 0 for s in sigs), sigs
print("signals", len(sigs))
"""
    proc = subprocess.run(
        [sys.executable, "-c", code, str(repo)],
        cwd=tmp_path, env=env, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    after = sorted(p.name for p in workspace.iterdir()) if workspace.is_dir() else None
    assert after == before
    assert not (tmp_path / "day_trend_3ec2ecb").exists()
    assert not (repo / "artifacts").exists()
