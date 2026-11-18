"""Trading session windows in UTC (hour ranges, start inclusive, end exclusive).
Fixed UTC windows (no DST shift) – simple and reproducible; override in YAML if needed."""
SESSIONS = {
    "asia": (0, 7),       # Tokyo ~00:00-07:00 UTC (Sydney/Tokyo)
    "london": (7, 12),    # London morning before NY opens
    "overlap": (12, 16),  # London/NY overlap
    "ny": (16, 21),       # NY afternoon
    "late": (21, 24),     # rollover / thin liquidity
}
# Broad buckets used in the breakdown report
BUCKETS = {"asia": (0, 7), "london": (7, 12), "ny": (12, 21), "off": (21, 24)}


def in_window(hour: int, window) -> bool:
    s, e = window
    return s <= hour < e if s < e else (hour >= s or hour < e)


def bucket(hour: int) -> str:
    for k, w in BUCKETS.items():
        if in_window(hour, w):
            return k
    return "off"


def resolve(names_or_windows, custom: dict | None = None):
    """['london','ny'] or [[7,16]] -> list of (start,end) windows."""
    custom = custom or {}
    out = []
    for x in names_or_windows or []:
        if isinstance(x, str):
            out.append(tuple(custom.get(x) or SESSIONS.get(x) or BUCKETS[x]))
        else:
            out.append(tuple(x))
    return out
