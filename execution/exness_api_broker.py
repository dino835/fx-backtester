"""Exness Trader API adapter (REST + WebSocket, works on Linux). PRIMARY execution target.

Follows docs/vendor/exness_trading.public.yaml (OpenAPI v1.0.2) and the developer portal pages on request signing,
access-point discovery and runtime semantics (https://www.exness-api.com, read 19 Nov 2026).

SAFETY. Nothing in the repo has ever connected to Exness, and this module refuses to do so by default:
  * dry_run=True (default): mutating calls (place, modify, cancel, close) are logged and NOT sent.
  * Network is OFF unless BOTH allow_network=True is passed AND env FXBT_ALLOW_NETWORK=1 is set. Without both,
    every request (even a GET) raises NetworkDisabled. Tests use an injected fake transport.
  * Secrets are read from environment variables or a git-ignored secrets file (config/secrets.yaml), never from the repo.

Things the docs do not pin down are marked "ASSUMPTION" below.
"""
from __future__ import annotations
import base64, hashlib, json, logging, os, threading, time, uuid
from dataclasses import dataclass
from decimal import Decimal, ROUND_DOWN
from pathlib import Path
from typing import Callable
from urllib.parse import urlencode, quote

from .broker import Broker, Order, Position, OrderStatus

log = logging.getLogger("exness_api")
ROOT = Path(__file__).resolve().parents[1]
EMPTY_BODY_HASH = "47DEQpj8HBSa-_TImW-5JCeuQeRkm5NMpJWZG3hSuFU"     # documented value for an empty body
ENV = {"api_key": "EXN_API_KEY", "private_key": "EXN_PRIVATE_KEY", "private_key_path": "EXN_PRIVATE_KEY_PATH",
       "account_id": "EXN_ACCOUNT_ID", "discovery_base_url": "EXN_DISCOVERY_BASE_URL", "api_base_url": "EXN_API_BASE_URL"}
RETRYABLE_503 = {"SYSTEM_TEMPORARY_UNAVAILABLE", "MARKET_NO_QUOTES"}


class NetworkDisabled(RuntimeError): ...
class ExnessApiError(RuntimeError):
    def __init__(self, status, code, message, body=None):
        super().__init__(f"HTTP {status} {code}: {message}"); self.status, self.code, self.body = status, code, body
class RateLimited(ExnessApiError): ...


def b64url(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def body_hash(body: bytes) -> str:
    return b64url(hashlib.sha256(body).digest())


# ------------------------------------------------------------------ credentials
@dataclass
class ExnessCredentials:
    api_key: str
    private_key: str              # 128-hex (Exness-generated: seed32 + pub32) or PKCS#8 PEM (self-generated)
    account_id: str
    discovery_base_url: str | None = None   # Gateway host from the DNS widget in Key Management
    api_base_url: str | None = None         # account Access Point (normally discovered, not configured)

    def __repr__(self):                     # never print secrets
        return f"ExnessCredentials(api_key={self.api_key[:6]}…, account_id={self.account_id}, private_key=<hidden>)"

    @classmethod
    def load(cls, secrets_file: str | Path | None = None) -> "ExnessCredentials":
        """Env vars first; else the git-ignored YAML file (default config/secrets.yaml, key `exness_api`)."""
        vals = {k: os.environ.get(v) for k, v in ENV.items()}
        f = Path(secrets_file or os.environ.get("FXBT_SECRETS_FILE", ROOT / "config" / "secrets.yaml"))
        if not (vals["api_key"] and (vals["private_key"] or vals["private_key_path"]) and vals["account_id"]) and f.exists():
            import yaml
            d = (yaml.safe_load(open(f)) or {}).get("exness_api", {})
            vals = {k: vals.get(k) or d.get(k) for k in ENV}
        if not vals.get("private_key") and vals.get("private_key_path"):
            vals["private_key"] = Path(os.path.expanduser(vals["private_key_path"])).read_text()
        missing = [k for k in ("api_key", "private_key", "account_id") if not vals.get(k)]
        if missing: raise RuntimeError(f"Exness credentials missing: {missing} (set {[ENV[m] for m in missing]} or config/secrets.yaml)")
        return cls(vals["api_key"], vals["private_key"], str(vals["account_id"]), vals.get("discovery_base_url"), vals.get("api_base_url"))


# ------------------------------------------------------------------ signing
class ExnessSigner:
    """Request signing per 'Request signing' docs: EXN-DATA = base64url(compact JSON payload), EXN-SIGN = Ed25519 over
    the decoded payload bytes. GETs (and the WS handshake) carry an empty EXN-IDEMPOTENCY-KEY header."""

    def __init__(self, api_key: str, private_key_text: str):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives import serialization
        t = private_key_text.strip(); self.api_key = api_key
        if "BEGIN" in t:
            self._key = serialization.load_pem_private_key(t.encode(), password=None)
        else:
            raw = bytes.fromhex(t)
            if len(raw) not in (32, 64): raise ValueError("Exness private key must be 128 hex chars (seed+public) or PEM")
            self._key = Ed25519PrivateKey.from_private_bytes(raw[:32])
            if len(raw) == 64:
                pub = self._key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
                if pub != raw[32:]: raise ValueError("Exness private key: public half does not match the seed")

    def payload(self, method: str, path: str, body: bytes, idempotency_key: str, timestamp_ms: int) -> bytes:
        p = {"api_key": self.api_key, "idempotency_key": idempotency_key, "timestamp": timestamp_ms, "sign_version": 1,
             "method": method.upper(), "path": path, "body_hash": body_hash(body)}
        # ASSUMPTION: key order as listed in the docs' decoded-payload table; the server verifies the signature over the
        # exact bytes we send in EXN-DATA, so any deterministic order is valid.
        return json.dumps(p, separators=(",", ":"), ensure_ascii=False).encode()

    def headers(self, method: str, path: str, body: bytes = b"", idempotency_key: str = "", timestamp_ms: int | None = None) -> dict:
        ts = int(time.time() * 1000) if timestamp_ms is None else timestamp_ms
        if method.upper() == "GET": idempotency_key = ""
        data = self.payload(method, path, body, idempotency_key, ts)
        return {"EXN-API-KEY": self.api_key, "EXN-IDEMPOTENCY-KEY": idempotency_key, "EXN-TIMESTAMP": str(ts),
                "EXN-SIGN-VERSION": "1", "EXN-DATA": b64url(data), "EXN-SIGN": b64url(self._key.sign(data))}


# ------------------------------------------------------------------ transport / rate limit
Transport = Callable[[str, str, dict, bytes, float], tuple]        # (method, url, headers, body, timeout) -> (status, headers, body)


def urllib_transport(method, url, headers, body, timeout):
    """Stdlib HTTP with redirects DISABLED (docs: never replay signed headers to a redirect target)."""
    import urllib.request, urllib.error
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    op = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(url, data=body or None, method=method, headers={**headers, "Content-Type": "application/json"})
    try:
        with op.open(req, timeout=timeout) as r: return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), e.read()


class TokenBucket:
    """Client-side throttle. ASSUMPTION: default 5 req/s burst 5; call apply_limits() with GET /limits to use the
    account's real numbers (the schema exposes them; the exact values are per account)."""
    def __init__(self, rate: float = 5.0, burst: int = 5, clock=time.monotonic, sleep=time.sleep):
        self.rate, self.cap, self.tokens, self.clock, self.sleep, self.t = rate, burst, float(burst), clock, sleep, clock()
        self.lock = threading.Lock()

    def take(self):
        with self.lock:
            while True:
                now = self.clock(); self.tokens = min(self.cap, self.tokens + (now - self.t) * self.rate); self.t = now
                if self.tokens >= 1: self.tokens -= 1; return
                self.sleep((1 - self.tokens) / self.rate)


# ------------------------------------------------------------------ client
class ExnessClient:
    def __init__(self, creds: ExnessCredentials, transport: Transport | None = None, allow_network: bool = False,
                 max_retries: int = 3, backoff_s: float = 1.0, timeout_s: float = 10.0, bucket: TokenBucket | None = None,
                 sleep=time.sleep):
        self.c = creds; self.signer = ExnessSigner(creds.api_key, creds.private_key)
        self._fake = transport is not None
        self.transport = transport or urllib_transport
        self.allow_network = allow_network
        self.max_retries, self.backoff_s, self.timeout_s, self.sleep = max_retries, backoff_s, timeout_s, sleep
        self.bucket = bucket or TokenBucket(sleep=sleep); self._access_point = creds.api_base_url

    def _check_network(self):
        if self._fake: return
        if not (self.allow_network and os.environ.get("FXBT_ALLOW_NETWORK") == "1"):
            raise NetworkDisabled("Exness network access disabled (needs allow_network=True AND FXBT_ALLOW_NETWORK=1)")

    # -- discovery
    def access_point(self) -> str:
        """GET {gateway}/v1/trading/access-point?account_id=N, cached (the endpoint is rate limited)."""
        if self._access_point: return self._access_point
        if not self.c.discovery_base_url: raise RuntimeError("EXN_DISCOVERY_BASE_URL (Gateway host from the DNS widget) not set")
        r = self._request("GET", "/v1/trading/access-point", {"account_id": self.c.account_id}, base=self.c.discovery_base_url.rstrip("/"))
        self._access_point = r["access_point"].rstrip("/")
        return self._access_point

    def _request(self, method, path, query=None, body=None, idempotency_key=None, base=None):
        self._check_network()
        q = ("?" + urlencode(query, quote_via=quote, safe=":")) if query else ""     # signed exactly as sent
        full_path = path + q
        raw = b"" if body is None else json.dumps(body, separators=(",", ":"), ensure_ascii=False).encode()
        idem = "" if method == "GET" else (idempotency_key or str(uuid.uuid4()))
        base = base or self.access_point()
        last = None
        for attempt in range(self.max_retries + 1):
            self.bucket.take()
            hdr = self.signer.headers(method, full_path, raw, idem)            # fresh timestamp per attempt, same idem key
            try:
                status, rh, rb = self.transport(method, base + full_path, hdr, raw, self.timeout_s)
            except OSError as e:                                             # network error: retry (same idempotency key)
                last = e; self.sleep(self.backoff_s * 2 ** attempt); continue
            if 200 <= status < 300:
                return json.loads(rb or b"{}")
            try: err = json.loads(rb or b"{}")
            except ValueError: err = {}
            e = err.get("error", err) if isinstance(err, dict) else {}
            code = (e or {}).get("code") or err.get("error_code"); msg = (e or {}).get("message") or err.get("error_message") or ""
            if status == 429:
                raise RateLimited(status, code or "REQUEST_RATE_LIMIT", msg, err)   # docs: do not retry in a loop; check /limits
            if status == 503 and (code in RETRYABLE_503 or code is None) and attempt < self.max_retries:
                ra = (rh or {}).get("Retry-After"); self.sleep(float(ra) if ra else self.backoff_s * 2 ** attempt); continue
            raise ExnessApiError(status, code, msg, err)
        raise ExnessApiError(0, "NETWORK", str(last))

    def acct(self, suffix): return f"/v1/{suffix[0]}/accounts/{self.c.account_id}{suffix[1]}"

    # -- reads
    def account(self): return self._request("GET", self.acct(("configuration", "/account")))
    def instruments(self): return self._request("GET", self.acct(("configuration", "/instruments")))
    def conditions(self, instrument): return self._request("GET", self.acct(("configuration", f"/instruments/{quote(instrument, safe='')}/conditions")))
    def limits(self): return self._request("GET", self.acct(("configuration", "/limits")))
    def snapshot(self): return self._request("GET", self.acct(("trading", "/snapshot")))
    def operation(self, op_id): return self._request("GET", self.acct(("trading", f"/operations/{op_id}")))

    def candles(self, instrument, timeframe, start_iso, end_iso=None, count=None, price_type="bid"):
        """getCandleHistory: `from` inclusive (required), `to` exclusive, or `count`. H1+ has full history."""
        q = {"instrument": instrument, "price_type": price_type, "timeframe": timeframe, "from": start_iso}
        if end_iso: q["to"] = end_iso
        if count: q["count"] = int(count)
        return self._request("GET", self.acct(("market-data", "/candles")), q).get("candles", [])

    # -- mutations (ACK only; the final result arrives as a transaction_event / via operation status)
    def open_position(self, body, idem=None): return self._request("POST", self.acct(("trading", "/positions")), body=body, idempotency_key=idem)
    def place_pending(self, body, idem=None): return self._request("POST", self.acct(("trading", "/orders")), body=body, idempotency_key=idem)
    def modify_order(self, order_id, body, idem=None): return self._request("PATCH", self.acct(("trading", f"/orders/{order_id}")), body=body, idempotency_key=idem)
    def cancel_order(self, order_id, idem=None): return self._request("DELETE", self.acct(("trading", f"/orders/{order_id}")), idempotency_key=idem)

    def close_position(self, position_id, volume=None, idem=None):
        return self._request("DELETE", self.acct(("trading", f"/positions/{position_id}")), {"volume": volume} if volume else None, idempotency_key=idem)

    # -- websocket
    def ws_connect(self, stream: str = "ticks"):
        """Signed WS handshake (signed as GET; EXN-DATA.path = the WS path; subprotocol exness-ws-protocol).
        Needs `websocket-client`. ASSUMPTION: wss:// on the Access Point host."""
        self._check_network()
        import websocket                                                    # lazy: optional dependency
        path = self.acct(("server-events", f"/ws/{stream}"))
        url = self.access_point().replace("https://", "wss://").replace("http://", "ws://") + path
        hdr = self.signer.headers("GET", path)
        return websocket.create_connection(url, header=[f"{k}: {v}" for k, v in hdr.items()], subprotocols=["exness-ws-protocol"],
                                           timeout=self.timeout_s)

    @staticmethod
    def ticks_subscribe_msg(instruments, msg_id=1):
        return json.dumps({"id": msg_id, "subscribe": {"event": "ticks", "instruments": list(instruments)}})

    @staticmethod
    def events_subscribe_msg(event="transactions", instruments=None, msg_id=1):
        sub = {"event": event}
        if instruments: sub["instruments"] = list(instruments)
        return json.dumps({"id": msg_id, "subscribe": sub})


# ------------------------------------------------------------------ Broker adapter
def fmt_decimal(x: float, step_or_digits) -> str:
    """Decimal string as the API wants. step (e.g. 0.01) -> floor to step; int digits -> round to point_digits."""
    if isinstance(step_or_digits, int):
        return f"{Decimal(str(x)).quantize(Decimal(1).scaleb(-step_or_digits)):f}"
    st = Decimal(str(step_or_digits))
    return f"{((Decimal(str(x)) / st).to_integral_value(ROUND_DOWN) * st).quantize(st):f}"


class ExnessApiBroker(Broker):
    """Abstract-Broker implementation on the Exness Trader API. Units in Order/Position are base units; they are
    converted to lots with the instrument's contract_size and volume_step (from /conditions, or the config fallback)."""

    def __init__(self, client: ExnessClient | None = None, symbols: dict | None = None, dry_run: bool = True,
                 conditions: dict | None = None, comment: str = "fxbt"):
        self.client, self.dry_run, self.comment = client, dry_run, comment
        self.symbols = symbols or {}; self.rev = {v: k for k, v in self.symbols.items()}
        self._cond = dict(conditions or {}); self.sent: list[dict] = []     # dry-run journal

    @classmethod
    def from_config(cls, live_cfg: dict, dry_run: bool = True, transport=None, allow_network=False):
        ex = live_cfg.get("exness_api", {})
        client = None
        try:
            client = ExnessClient(ExnessCredentials.load(), transport=transport, allow_network=allow_network)
        except RuntimeError as e:
            if not dry_run: raise
            log.warning("dry run without credentials: %s", e)
        return cls(client, ex.get("symbols", {}), dry_run=dry_run, conditions=ex.get("conditions_fallback", {}))

    def sym(self, s): return self.symbols.get(s, s)

    def cond(self, inst) -> dict:
        if inst not in self._cond and self.client is not None:
            try: self._cond[inst] = self.client.conditions(inst)
            except NetworkDisabled: log.warning("conditions for %s: network disabled, using config fallback", inst)
        c = self._cond.get(inst) or {}
        return {"point_digits": int(c.get("point_digits", 5)), "volume_step": c.get("volume_step", "0.01"),
                "volume_min": float(c.get("volume_min", 0.01)), "contract_size": float(c.get("contract_size", 100000))}

    def lots(self, inst, units):
        c = self.cond(inst); v = fmt_decimal(units / c["contract_size"], c["volume_step"])
        return v if float(v) >= c["volume_min"] else None

    def _send(self, kind, fn, *args):
        rec = {"kind": kind, "args": args, "ts": time.time()}
        if self.dry_run:
            rec["result"] = {"status": "dry_run", "operation_id": f"dry-{len(self.sent) + 1}"}
            log.info("DRY RUN %s %s", kind, args); self.sent.append(rec); return rec["result"]
        if self.client is None: raise RuntimeError("no Exness client (credentials missing)")
        rec["result"] = fn(*args); self.sent.append(rec); return rec["result"]

    # --- Broker API
    def place_order(self, order: Order) -> str:
        inst = self.sym(order.symbol); d = self.cond(inst)["point_digits"]
        vol = self.lots(inst, order.units)
        if vol is None: order.status = OrderStatus.REJECTED; return ""
        body = {"instrument": inst, "side": "buy" if order.side == 1 else "sell", "volume": vol,
                "stop_loss_price": fmt_decimal(order.stop_loss, d)}
        if order.take_profits:
            # ASSUMPTION: the API attaches ONE SL/TP pair per position, so only the first take-profit is sent.
            # Multi-target exits must be managed client-side (partial closes).
            body["take_profit_price"] = fmt_decimal(order.take_profits[0][0], d)
        if order.client_id: body["comment"] = order.client_id[:31]
        idem = order.client_id or str(uuid.uuid4())
        if order.order_type == "market":
            r = self._send("open_position", lambda b, i: self.client.open_position(b, i), body, idem)
        else:
            body.update({"type": "limit", "price": fmt_decimal(order.price, d)})
            r = self._send("place_pending", lambda b, i: self.client.place_pending(b, i), body, idem)
        order.id = str(r.get("operation_id") or r.get("client_request_id") or idem)
        return order.id

    def cancel_order(self, order_id: str) -> bool:
        self._send("cancel_order", lambda o: self.client.cancel_order(o), order_id); return True

    def modify_stop(self, position_id: str, new_stop: float) -> bool:
        """ASSUMPTION: a position's SL lives on its attached SLTP order. If the snapshot shows an order with this
        position_id, PATCH its stop_loss_price; otherwise create a new `sltp` order for the position."""
        if self.dry_run:
            self._send("modify_stop", None, position_id, new_stop); return True
        snap = self.client.snapshot()
        pos = next((p for p in snap.get("positions", []) if str(p["position_id"]) == str(position_id)), None)
        if pos is None: return False
        d = self.cond(pos["instrument"])["point_digits"]
        o = next((o for o in snap.get("orders", []) if str(o.get("position_id")) == str(position_id)), None)
        if o is not None:
            self._send("modify_order", lambda i, b: self.client.modify_order(i, b), o["order_id"], {"stop_loss_price": fmt_decimal(new_stop, d)})
        else:
            self._send("place_pending", lambda b: self.client.place_pending(b),
                       {"position_id": str(position_id), "type": "sltp", "stop_loss_price": fmt_decimal(new_stop, d)})
        return True

    def close_position(self, position_id: str, units: float | None = None) -> bool:
        vol = None
        if units is not None and not self.dry_run:
            pos = next((p for p in self.positions() if p.id == str(position_id)), None)
            if pos: vol = self.lots(self.sym(pos.symbol), units)
        self._send("close_position", lambda p, v: self.client.close_position(p, v), position_id, vol); return True

    def _snap(self):
        if self.client is None: return None
        try: return self.client.snapshot()
        except NetworkDisabled:
            if self.dry_run: return None
            raise

    def positions(self) -> list[Position]:
        snap = self._snap(); out = []
        if snap is None: return []
        sl = {str(o.get("position_id")): o for o in snap.get("orders", []) if o.get("position_id")}
        for p in snap.get("positions", []):
            if p.get("state", "open") != "open": continue
            inst = p["instrument"]; cs = self.cond(inst)["contract_size"]; o = sl.get(str(p["position_id"]), {})
            tp = o.get("take_profit_price")
            out.append(Position(symbol=self.rev.get(inst, inst), side=1 if p["direction"] == "buy" else -1,
                                units=float(p["volume"]) * cs, entry=float(p.get("open_price") or 0),
                                stop_loss=float(o.get("stop_loss_price") or 0), take_profits=[(float(tp), float(p["volume"]) * cs)] if tp else [],
                                id=str(p["position_id"])))
        return out

    def open_orders(self) -> list[Order]:
        snap = self._snap(); out = []
        if snap is None: return []
        for o in snap.get("orders", []):
            if o.get("order_type") not in ("limit", "stop", "stoplimit") or o.get("position_id"): continue
            inst = o.get("instrument", ""); cs = self.cond(inst)["contract_size"]
            out.append(Order(symbol=self.rev.get(inst, inst), side=1 if o.get("direction") == "buy" else -1,
                             units=float(o.get("volume") or 0) * cs, order_type="limit", price=float(o.get("price") or 0),
                             stop_loss=float(o.get("stop_loss_price") or 0),
                             take_profits=[(float(o["take_profit_price"]), 0.0)] if o.get("take_profit_price") else [],
                             id=str(o["order_id"])))
        return out

    def account_equity(self) -> float:
        snap = self._snap()
        return float("nan") if snap is None else float(snap["account_state"]["equity"])

    def candles_df(self, symbol, timeframe, start_iso, end_iso=None, count=None):
        import pandas as pd
        c = self.client.candles(self.sym(symbol), timeframe, start_iso, end_iso, count)
        if not c: return pd.DataFrame(columns=["open", "high", "low", "close"])
        df = pd.DataFrame(c); df.index = pd.to_datetime(df.pop("time"), utc=True)
        return df[["open", "high", "low", "close"]].astype(float)
