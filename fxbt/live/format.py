"""Telegram message text. Times are reported in Africa/Lagos."""
from __future__ import annotations
from dataclasses import dataclass
import pandas as pd

LAGOS = "Africa/Lagos"
NY = "America/New_York"
SESS_NAME = {"AS": "Asia", "LN": "London", "NY": "New York"}
HEADER = "E3-B signal — signals only, not an order, not financial advice."
TRAIL_RULE = "Chandelier(22, 3×ATR14) from the trade extreme"


def lagos(ts) -> pd.Timestamp:
    t = pd.Timestamp(ts)
    if t.tzinfo is None:
        t = t.tz_localize("UTC")
    else:
        t = t.tz_convert("UTC")
    return t.tz_convert(LAGOS)


def fmt_px(inst: str, px: float) -> str:
    if inst in ("EURUSD", "GBPUSD", "USDCAD"):
        return f"{px:.5f}"
    if inst == "USDJPY":
        return f"{px:.3f}"
    return f"{px:.2f}"


def flatten_times(session: str, entry) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Session flatten in New York, also expressed in Africa/Lagos."""
    e = lagos(entry).tz_convert(NY)
    hours = 8 if session in ("AS", "LN") else 16
    flat_ny = e.normalize() + pd.Timedelta(hours=hours)
    return flat_ny, flat_ny.tz_convert(LAGOS)


@dataclass
class Signal:
    inst: str
    session: str
    side: int
    entry: float
    stop: float
    target_1r: float
    bar_ts: pd.Timestamp
    fill_ts: pd.Timestamp
    flatten_ny: pd.Timestamp
    flatten_lagos: pd.Timestamp
    atr: float
    sid: str


def format_signal(sig: Signal, now=None) -> str:
    side = "BUY" if int(sig.side) > 0 else "SELL"
    sess = SESS_NAME.get(sig.session, sig.session)
    when = lagos(now if now is not None else sig.fill_ts)
    flat_ny = sig.flatten_ny.tz_convert(NY)
    flat_lag = sig.flatten_lagos.tz_convert(LAGOS)
    return "\n".join([
        HEADER,
        "",
        f"{sig.inst}  |  {sess}  |  {side}",
        f"Entry: {fmt_px(sig.inst, sig.entry)}",
        f"SL: {fmt_px(sig.inst, sig.stop)}",
        f"TP: {fmt_px(sig.inst, sig.target_1r)}  (1R reference target — not a hard take-profit)",
        f"Trail: {TRAIL_RULE}; flatten {flat_ny.strftime('%H:%M')} America/New_York "
        f"({flat_lag.strftime('%H:%M')} Africa/Lagos).",
        f"Time: {when.strftime('%-d %b %Y, %H:%M')} Africa/Lagos",
    ])


def format_heartbeat(now=None, source_note: str = "") -> str:
    when = lagos(now if now is not None else pd.Timestamp.now(tz="UTC"))
    lines = [
        "E3-B live signals — heartbeat (test message).",
        "Signals only, not an order, not financial advice.",
        f"Time: {when.strftime('%-d %b %Y, %H:%M')} Africa/Lagos",
    ]
    if source_note:
        lines.append(source_note)
    return "\n".join(lines)


def format_error(message: str, now=None) -> str:
    when = lagos(now if now is not None else pd.Timestamp.now(tz="UTC"))
    return "\n".join([
        "E3-B live signals — data or scan error (rate-limited notice).",
        f"Time: {when.strftime('%-d %b %Y, %H:%M')} Africa/Lagos",
        message[:400],
    ])
