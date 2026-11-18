#!/usr/bin/env python
"""Round 4: freeze the configs boss picked (option B) BEFORE the single hold-out run. Writes config/frozen/round4_<INST>.yaml."""
import sys, yaml
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import os; os.chdir(ROOT)
from session_sweep_round3 import BASE, build

FROZEN = {
    "SPX500": ({**BASE["SPX500"], "f_adr": "late", "f_twap": "2", "stop": "r2"}, "round-3 carry-forward config (stepwise 2018-2021)", "live candidate"),
    "XAUUSD": (dict(BASE["XAUUSD"]), "round-2 base (proposal-4 carry candidate: exit r2, stop r1, D1 hard bias, news +/-30m)", "live candidate"),
    "BTCUSD": (dict(BASE["BTCUSD"]), "round-3 config (stepwise kept the base)", "WATCH-ONLY (low sample)"),
}
DROPPED = {"GBPUSD": "negative walk-forward OOS in R1-R3", "USDJPY": "negative walk-forward OOS in R1-R3",
           "EURUSD": "break-even in R3 (+0.018R x1, -0.059R x1.5); not in boss's freeze list"}
for inst, (st, why, status) in FROZEN.items():
    cfg, p = build(inst, st, 1.0, "M5")
    doc = {"instrument": inst, "status": status, "source": why, "switches": st, "run_cfg": cfg, "strategy_params": p,
           "frozen_note": "Do not edit. Evaluated once on the 2022+ hold-out in round 4."}
    (ROOT / "config" / "frozen" / f"round4_{inst}.yaml").write_text(yaml.safe_dump(doc, sort_keys=False))
(ROOT / "config" / "frozen" / "round4_dropped.yaml").write_text(yaml.safe_dump(DROPPED, sort_keys=False))
print("frozen:", list(FROZEN))
