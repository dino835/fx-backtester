"""De-dupe state for posted live signals.

A small JSON file (default reports/live_signals/state.json) of posted IDs,
pruned after 7 days. The workflow commits it back with [skip ci].
"""
from __future__ import annotations
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

DEFAULT_PATH = Path("reports/live_signals/state.json")
PRUNE_DAYS = 7
KEEPALIVE_HOURS = 24
ERROR_NOTICE_HOURS = 6


def _now(now=None) -> datetime:
    if now is None:
        return datetime.now(timezone.utc)
    t = now if isinstance(now, datetime) else datetime.fromisoformat(str(now))
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return t.astimezone(timezone.utc)


def load(path: Path = DEFAULT_PATH) -> dict:
    if not path.exists():
        return {"posted": [], "updated_at": None, "last_error_at": None, "last_error": None}
    try:
        data = json.loads(path.read_text())
    except Exception:
        return {"posted": [], "updated_at": None, "last_error_at": None, "last_error": None}
    if not isinstance(data, dict):
        return {"posted": [], "updated_at": None, "last_error_at": None, "last_error": None}
    data.setdefault("posted", [])
    data.setdefault("updated_at", None)
    data.setdefault("last_error_at", None)
    data.setdefault("last_error", None)
    return data


def prune(data: dict, now=None, days: int = PRUNE_DAYS) -> dict:
    now = _now(now)
    cut = (now - timedelta(days=days)).isoformat()
    posted = [p for p in data.get("posted", []) if str(p.get("at") or "") >= cut]
    out = dict(data)
    out["posted"] = posted
    return out


def signal_id(inst: str, session: str, side: int, bar_ts_iso: str, day: str) -> str:
    side_s = "BUY" if int(side) > 0 else "SELL"
    return f"{inst}|{session}|{day}|{side_s}|{bar_ts_iso}"


def already_posted(data: dict, sid: str) -> bool:
    return any(p.get("id") == sid for p in data.get("posted", []))


def mark_posted(data: dict, sid: str, now=None) -> dict:
    now = _now(now)
    if already_posted(data, sid):
        return data
    posted = list(data.get("posted", []))
    posted.append({"id": sid, "at": now.isoformat()})
    out = dict(data)
    out["posted"] = posted
    out["updated_at"] = now.isoformat()
    return out


def mark_error(data: dict, message: str, now=None) -> dict:
    now = _now(now)
    out = dict(data)
    out["last_error_at"] = now.isoformat()
    out["last_error"] = message[:500]
    out["updated_at"] = now.isoformat()
    return out


def should_send_error_notice(data: dict, now=None, hours: int = ERROR_NOTICE_HOURS) -> bool:
    now = _now(now)
    raw = data.get("last_error_at")
    if not raw:
        return True
    try:
        prev = datetime.fromisoformat(str(raw))
        if prev.tzinfo is None:
            prev = prev.replace(tzinfo=timezone.utc)
    except Exception:
        return True
    return (now - prev.astimezone(timezone.utc)) >= timedelta(hours=hours)


def needs_keepalive_commit(data: dict, now=None, hours: int = KEEPALIVE_HOURS) -> bool:
    """Commit at least daily so GitHub does not disable the scheduled workflow after 60 idle days."""
    now = _now(now)
    raw = data.get("updated_at")
    if not raw:
        return True
    try:
        prev = datetime.fromisoformat(str(raw))
        if prev.tzinfo is None:
            prev = prev.replace(tzinfo=timezone.utc)
    except Exception:
        return True
    return (now - prev.astimezone(timezone.utc)) >= timedelta(hours=hours)


def save(data: dict, path: Path = DEFAULT_PATH, now=None) -> None:
    now = _now(now)
    data = prune(data, now=now)
    data["updated_at"] = now.isoformat()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")
