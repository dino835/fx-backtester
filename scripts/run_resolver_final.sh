cd /workspace/fx-backtester
while ! grep -q ALLDONE logs/frozen_m1pass.log; do sleep 20; done
.venv/bin/python - <<'P'
import json
H=set()
for f in ['frozen_m1pass_amb.json','core_m1pass_amb.json','h5_resolver_amb.json']:
    try: a=json.load(open('reports/ignition_prereg/runs/'+f))
    except Exception: continue
    H |= {(i, t - t % (3600*10**9)) for i,t in a}
json.dump([list(x) for x in sorted(H)], open('reports/ignition_prereg/runs/tick_hours_p2.json','w')); print(len(H))
P
cp reports/ignition_prereg/runs/h5_resolver_amb.json reports/ignition_prereg/runs/h5_m1pass_amb.json 2>/dev/null
.venv/bin/python scripts/tick_fetch.py reports/ignition_prereg/runs/tick_hours_p2.json > logs/tick_fetch_p2.log 2>&1
.venv/bin/python scripts/frozen_tick_diag.py frozen_resolver > logs/frozen_resolver.log 2>&1
.venv/bin/python scripts/ignition_prereg.py core --resolver > logs/ign_core_resolver.log 2>&1
.venv/bin/python scripts/ignition_prereg.py h5 --resolver > logs/ign_h5_resolver.log 2>&1
.venv/bin/python scripts/frozen_tick_decomp.py > logs/frozen_decomp.log 2>&1
echo FINAL_DONE > logs/final_pass.done
