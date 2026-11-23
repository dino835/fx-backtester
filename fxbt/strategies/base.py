"""Strategy interface.

A strategy has two methods:
  prepare(bars) -> DataFrame   compute indicators ONCE, vectorised, CAUSAL only (rolling/ewm/shift;
                               never use future rows, never centre windows, never fit on the whole set)
  on_bar(i, feats, ctx) -> Signal | [Signal] | None
                               called after bar i closes; returned signals fill at bar i+1's open.
ctx = {"positions": [...open Position objects], "equity": float, "trades_today": int}
"""
from __future__ import annotations
import pandas as pd


class Strategy:
    name = "base"
    timeframe = "M15"
    default_params: dict = {}

    def __init__(self, **params):
        self.params = {**self.default_params, **params}

    def prepare(self, bars: pd.DataFrame) -> pd.DataFrame:
        return bars

    def on_bar(self, i: int, feats: pd.DataFrame, ctx: dict):
        return None


REGISTRY: dict[str, type] = {}


def register(cls):
    REGISTRY[cls.name] = cls
    return cls


def get(name: str):
    from . import ema_cross, session_sweep, trend_d1  # noqa: F401  (import modules that register strategies)
    return REGISTRY[name]
