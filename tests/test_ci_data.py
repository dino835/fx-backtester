"""Offline checks for the Actions data helpers. No network and no real market data."""
import datetime as dt
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import ci_data as ci


def test_known_instruments_match_the_config():
    assert ci.known_instruments() == [
        "EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "SPX500",
        "AUDUSD", "USDCAD", "EURJPY", "GER40", "NAS100", "GBPJPY", "BTCUSD",
    ]


def test_parse_names_all_and_rejects_unknown():
    assert ci.parse_names("ALL") == ci.known_instruments()
    assert ci.parse_names("eurusd".upper() + " BTCUSD") == ["EURUSD", "BTCUSD"]
    with pytest.raises(SystemExit):
        ci.parse_names("EURUSD NOPE")
    with pytest.raises(SystemExit):
        ci.check_tag("../data-v1")
    with pytest.raises(SystemExit):
        ci.check_tag("")
    assert ci.check_tag("data-v1") == "data-v1"


def test_prune_drops_only_the_refresh_window(tmp_path):
    data = tmp_path / "data"
    hd = data / "raw" / "histdata" / "EURUSD"
    hd.mkdir(parents=True)
    (hd / "2023.zip").write_bytes(b"a")
    (hd / "2024.zip").write_bytes(b"b")
    (hd / "2025.zip").write_bytes(b"b2")
    (hd / "202511.zip").write_bytes(b"c")
    (hd / "202510.zip").write_bytes(b"d")
    m1 = data / "m1" / "EURUSD"
    m1.mkdir(parents=True)
    (m1 / "2023.parquet").write_bytes(b"e")
    (m1 / "2025.parquet").write_bytes(b"f")
    h1 = data / "raw" / "dukascopy_h1" / "EURUSD"
    h1.mkdir(parents=True)
    (h1 / "202410_BID.bi5").write_bytes(b"g")
    (h1 / "202511_ASK.bi5").write_bytes(b"h")
    bs = data / "raw" / "bitstamp" / "btcusd" / "2025"
    bs.mkdir(parents=True)
    (bs / "10.parquet").write_bytes(b"i")
    (bs / "11.parquet").write_bytes(b"j")

    deleted = ci.prune_instrument("EURUSD", dt.date(2025, 11, 1), data)
    assert not (hd / "2025.zip").exists()          # a yearly zip cannot be refreshed one month at a time
    assert (hd / "2024.zip").exists()
    assert (hd / "2023.zip").exists()
    assert not (hd / "202511.zip").exists()
    assert (hd / "202510.zip").exists()
    assert not (m1 / "2025.parquet").exists()
    assert (m1 / "2023.parquet").exists()
    assert (h1 / "202410_BID.bi5").exists()
    assert not (h1 / "202511_ASK.bi5").exists()
    # bitstamp files belong to BTCUSD, so an EURUSD prune leaves them alone
    assert (bs / "11.parquet").exists()
    assert deleted

    deleted_btc = ci.prune_instrument("BTCUSD", dt.date(2025, 11, 1), data)
    assert not (bs / "11.parquet").exists()
    assert (bs / "10.parquet").exists()
    assert any("11.parquet" in p for p in deleted_btc)


def test_confirm_and_config(monkeypatch):
    monkeypatch.delenv("CONFIRM", raising=False)
    with pytest.raises(SystemExit):
        ci.cmd_confirm(None)
    monkeypatch.setenv("CONFIRM", "UNLOCK-HOLDOUT")
    ci.cmd_confirm(None)
    with pytest.raises(SystemExit):
        ci.check_config("../config/backtest.yaml")
    assert ci.check_config("config/backtest.yaml") == Path("config/backtest.yaml")
    ci.check_grid('{"fast": [10, 20]}')
    with pytest.raises(SystemExit):
        ci.check_grid("[1, 2]")


def test_pack_roundtrip(tmp_path, monkeypatch):
    zstd = __import__("shutil").which("zstd")
    if zstd is None:
        pytest.skip("zstd is not installed")
    data = tmp_path / "repo" / "data"
    m1 = data / "m1" / "EURUSD"
    m1.mkdir(parents=True)
    (m1 / "2020.parquet").write_bytes(b"parquet-bytes")
    monkeypatch.setattr(ci, "ROOT", tmp_path / "repo")
    # pack shells out with cwd=ROOT and paths relative to it; point DATA via the module's pack path
    import fxbt.config as cfg
    monkeypatch.setattr(cfg, "DATA", data)
    monkeypatch.setattr(cfg, "ROOT", tmp_path / "repo")
    out = tmp_path / "EURUSD.tar.zst"
    ns = type("N", (), {"instrument": "EURUSD", "calendar": False, "out": str(out)})
    # cmd_pack reads DATA from fxbt.config at call time
    ci.cmd_pack(ns)
    assert out.exists() and out.stat().st_size > 0
    ci.check_size(out)
    man = data / "manifest" / "EURUSD.json"
    assert json.loads(man.read_text())["years"] == [2020]
