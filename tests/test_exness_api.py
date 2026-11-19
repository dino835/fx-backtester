"""Mocked tests for the Exness Trader API adapter. No test touches the network: every client uses a fake transport."""
import base64, json, os
import pytest

pytest.importorskip("cryptography")
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from execution.exness_api_broker import (ExnessSigner, ExnessClient, ExnessCredentials, ExnessApiBroker, NetworkDisabled,
                                         RateLimited, ExnessApiError, EMPTY_BODY_HASH, body_hash, fmt_decimal, TokenBucket)
from execution.broker import Order

ROOT = os.path.dirname(os.path.dirname(__file__))


def b64d(s): return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def keypair_hex():
    k = Ed25519PrivateKey.generate()
    seed = k.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
    pub = k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return k, (seed + pub).hex()


class Fake:
    def __init__(self, responses=None):
        self.calls, self.responses = [], list(responses or [])

    def __call__(self, method, url, headers, body, timeout):
        self.calls.append(dict(method=method, url=url, headers=headers, body=body))
        if self.responses:
            st, b = self.responses.pop(0); return st, {}, json.dumps(b).encode()
        if "/access-point" in url: return 200, {}, json.dumps({"access_point": "https://ap.example/", "account_id": "42"}).encode()
        return 200, {}, json.dumps({"status": "accepted", "operation_id": "op1", "client_request_id": headers["EXN-IDEMPOTENCY-KEY"]}).encode()


def client(fake=None, **kw):
    _, hx = keypair_hex()
    cr = ExnessCredentials("exnsk-test", hx, "42", "https://gw.example")
    return ExnessClient(cr, transport=fake or Fake(), sleep=lambda s: None, bucket=TokenBucket(1000, 1000, sleep=lambda s: None), **kw)


def test_empty_body_hash_matches_docs():
    assert body_hash(b"") == EMPTY_BODY_HASH


def test_signature_verifies_and_payload_fields():
    k, hx = keypair_hex(); s = ExnessSigner("exnsk-abc", hx)
    h = s.headers("POST", "/v1/trading/accounts/42/positions", b'{"a":1}', "idem-1", timestamp_ms=1700000000000)
    data = b64d(h["EXN-DATA"]); p = json.loads(data)
    assert p == {"api_key": "exnsk-abc", "idempotency_key": "idem-1", "timestamp": 1700000000000, "sign_version": 1,
                 "method": "POST", "path": "/v1/trading/accounts/42/positions", "body_hash": body_hash(b'{"a":1}')}
    assert b" " not in data and "=" not in h["EXN-DATA"] and "=" not in h["EXN-SIGN"]
    k.public_key().verify(b64d(h["EXN-SIGN"]), data)              # raises if invalid
    assert h["EXN-TIMESTAMP"] == "1700000000000" and h["EXN-SIGN-VERSION"] == "1" and h["EXN-API-KEY"] == "exnsk-abc"


def test_get_has_empty_idempotency_key():
    _, hx = keypair_hex(); h = ExnessSigner("k", hx).headers("GET", "/x?a=1", b"", "should-be-dropped")
    assert h["EXN-IDEMPOTENCY-KEY"] == "" and json.loads(b64d(h["EXN-DATA"]))["idempotency_key"] == ""


def test_pem_key_and_bad_hex():
    k = Ed25519PrivateKey.generate()
    pem = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
    h = ExnessSigner("k", pem).headers("GET", "/p")
    k.public_key().verify(b64d(h["EXN-SIGN"]), b64d(h["EXN-DATA"]))
    _, hx = keypair_hex(); bad = hx[:64] + "00" * 32
    with pytest.raises(ValueError): ExnessSigner("k", bad)


def test_network_disabled_by_default():
    _, hx = keypair_hex()
    c = ExnessClient(ExnessCredentials("k", hx, "42", "https://gw.example"))      # real transport, no opt-in
    with pytest.raises(NetworkDisabled): c.snapshot()
    os.environ["FXBT_ALLOW_NETWORK"] = "1"
    try:
        with pytest.raises(NetworkDisabled): c.snapshot()                         # env alone is not enough
    finally:
        del os.environ["FXBT_ALLOW_NETWORK"]


def test_access_point_discovery_cached_and_signed_path():
    f = Fake(); c = client(f)
    c.snapshot(); c.account()
    disc = [x for x in f.calls if "/access-point" in x["url"]]
    assert len(disc) == 1 and disc[0]["url"] == "https://gw.example/v1/trading/access-point?account_id=42"
    assert json.loads(b64d(disc[0]["headers"]["EXN-DATA"]))["path"] == "/v1/trading/access-point?account_id=42"
    assert f.calls[1]["url"] == "https://ap.example/v1/trading/accounts/42/snapshot"
    assert f.calls[2]["url"] == "https://ap.example/v1/configuration/accounts/42/account"


def test_candles_query_signed_exactly_as_sent():
    f = Fake(); c = client(f); c._access_point = "https://ap.example"
    f.responses = [(200, {"candles": [{"time": "2026-01-02T00:00:00Z", "open": 1, "high": 2, "low": 0.5, "close": 1.5}]})]
    out = c.candles("EURUSD", "H4", "2026-01-01T00:00:00Z", count=10)
    call = f.calls[0]; path = call["url"].replace("https://ap.example", "")
    assert path.startswith("/v1/market-data/accounts/42/candles?instrument=EURUSD&price_type=bid&timeframe=H4&from=2026-01-01T00:00:00Z&count=10")
    assert json.loads(b64d(call["headers"]["EXN-DATA"]))["path"] == path and out[0]["close"] == 1.5


def test_503_retried_with_same_idempotency_key_then_ok():
    f = Fake([(503, {"error": {"code": "SYSTEM_TEMPORARY_UNAVAILABLE", "message": "x"}}),
              (200, {"status": "accepted", "operation_id": "op9"})])
    c = client(f); c._access_point = "https://ap.example"
    r = c.open_position({"instrument": "EURUSD", "side": "buy", "volume": "0.10"}, idem="fixed-key")
    assert r["operation_id"] == "op9" and len(f.calls) == 2
    assert {x["headers"]["EXN-IDEMPOTENCY-KEY"] for x in f.calls} == {"fixed-key"}


def test_429_not_retried_and_4xx_raises():
    f = Fake([(429, {"error": {"code": "REQUEST_RATE_LIMIT", "message": "slow down"}})]); c = client(f); c._access_point = "https://ap.example"
    with pytest.raises(RateLimited): c.snapshot()
    assert len(f.calls) == 1
    f.responses = [(400, {"error": {"code": "VALIDATION", "message": "bad"}})]
    with pytest.raises(ExnessApiError): c.snapshot()


COND = {"EURUSD": {"point_digits": 5, "volume_step": "0.01", "volume_min": "0.01", "contract_size": "100000"}}


def test_dry_run_sends_nothing():
    f = Fake(); b = ExnessApiBroker(client(f), {"EURUSD": "EURUSD"}, conditions=COND)          # dry_run default True
    assert b.dry_run is True
    oid = b.place_order(Order("EURUSD", 1, 12345, "market", None, 1.08, [(1.10, 12345)]))
    assert oid.startswith("dry-") and f.calls == [] and b.sent[0]["kind"] == "open_position"


def test_live_mode_market_and_limit_bodies():
    f = Fake(); c = client(f); c._access_point = "https://ap.example"
    b = ExnessApiBroker(c, {"EURUSD": "EURUSD"}, conditions=COND, dry_run=False)
    b.place_order(Order("EURUSD", 1, 12345, "market", None, 1.081234567, [(1.10, 12345), (1.12, 0)], client_id="s1-eu-1"))
    m = f.calls[-1]; body = json.loads(m["body"])
    assert m["method"] == "POST" and m["url"].endswith("/v1/trading/accounts/42/positions")
    assert body == {"instrument": "EURUSD", "side": "buy", "volume": "0.12", "stop_loss_price": "1.08123",
                    "take_profit_price": "1.10000", "comment": "s1-eu-1"}
    assert m["headers"]["EXN-IDEMPOTENCY-KEY"] == "s1-eu-1"
    b.place_order(Order("EURUSD", -1, 50000, "limit", 1.2, 1.21, []))
    body = json.loads(f.calls[-1]["body"]); assert f.calls[-1]["url"].endswith("/orders")
    assert body["type"] == "limit" and body["price"] == "1.20000" and body["side"] == "sell" and body["volume"] == "0.50"


def test_close_cancel_and_snapshot_parsing():
    snap = {"orders": [{"order_id": "77", "position_id": "5", "order_type": "stop", "state": "placed", "stop_loss_price": "1.07", "take_profit_price": "1.1"},
                       {"order_id": "88", "order_type": "limit", "state": "placed", "direction": "buy", "instrument": "EURUSD", "volume": "0.10", "price": "1.05"}],
            "positions": [{"position_id": "5", "direction": "sell", "instrument": "EURUSD", "state": "open", "create_time": "t", "volume": "0.20", "open_price": "1.09"}],
            "account_state": {"balance": "1000.00", "equity": "1012.50", "used_margin": "10.00"}}
    f = Fake(); c = client(f); c._access_point = "https://ap.example"
    b = ExnessApiBroker(c, {"EURUSD": "EURUSD"}, conditions=COND, dry_run=False)
    f.responses = [(200, snap)]; ps = b.positions()
    assert ps[0].side == -1 and ps[0].units == 20000 and ps[0].stop_loss == 1.07 and ps[0].id == "5"
    f.responses = [(200, snap)]; oo = b.open_orders(); assert [o.id for o in oo] == ["88"]
    f.responses = [(200, snap)]; assert b.account_equity() == 1012.5
    f.responses = [(200, snap)]; b.modify_stop("5", 1.075)
    assert f.calls[-1]["method"] == "PATCH" and f.calls[-1]["url"].endswith("/orders/77") and json.loads(f.calls[-1]["body"]) == {"stop_loss_price": "1.07500"}
    b.cancel_order("88"); assert f.calls[-1]["method"] == "DELETE" and f.calls[-1]["url"].endswith("/orders/88")
    b.client.close_position("5", "0.10"); assert f.calls[-1]["url"].endswith("/positions/5?volume=0.10")


def test_volume_below_min_rejected_and_decimal_format():
    b = ExnessApiBroker(None, conditions=COND)
    assert b.lots("EURUSD", 500) is None and b.lots("EURUSD", 1999) == "0.01"
    assert fmt_decimal(1.2345678, 3) == "1.235" and fmt_decimal(0.129, "0.01") == "0.12"


def test_credentials_from_env_and_repr_hides_secret(monkeypatch):
    _, hx = keypair_hex()
    monkeypatch.setenv("EXN_API_KEY", "exnsk-zzz"); monkeypatch.setenv("EXN_PRIVATE_KEY", hx); monkeypatch.setenv("EXN_ACCOUNT_ID", "9")
    cr = ExnessCredentials.load(secrets_file="/nonexistent.yaml")
    assert cr.account_id == "9" and hx not in repr(cr)


def test_secrets_are_gitignored():
    gi = open(os.path.join(ROOT, ".gitignore")).read()
    assert "config/secrets.yaml" in gi and "*.pem" in gi and ".env" in gi


def test_ws_messages():
    assert json.loads(ExnessClient.ticks_subscribe_msg(["EURUSD"], 3)) == {"id": 3, "subscribe": {"event": "ticks", "instruments": ["EURUSD"]}}
    assert json.loads(ExnessClient.events_subscribe_msg("transactions")) == {"id": 1, "subscribe": {"event": "transactions"}}
