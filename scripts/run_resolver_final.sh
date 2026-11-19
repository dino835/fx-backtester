#!/bin/bash
# Final tick/M1-resolved re-runs (ignition prereg section 4). Ticks cached for the frozen candidate's ambiguous hours.
cd /workspace/fx-backtester
.venv/bin/python scripts/frozen_tick_diag.py frozen_resolver > logs/frozen_resolver.log 2>&1
.venv/bin/python scripts/ignition_prereg.py core --resolver > logs/ign_core_resolver.log 2>&1
IGN_WORKERS=3 .venv/bin/python scripts/ignition_prereg.py h5 --resolver > logs/ign_h5_resolver.log 2>&1
.venv/bin/python scripts/frozen_tick_decomp.py > logs/frozen_decomp.log 2>&1
echo FINAL_DONE > logs/final_pass.done
