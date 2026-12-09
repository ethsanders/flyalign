#!/bin/bash
# Depth study: GPU check (V3), then the four pilot conditions, on one GPU.  docs/analysis_plan_depth.md
set -e
bash cluster/dp_env.sh python scripts/gpu_run.py --brain male --side left --stage mix --limit 16 --check results/crossanimal_official --out results/depth/gpu_check --batch 32 --device cuda | tail -n 2
bash cluster/dp_env.sh python scripts/dp_library.py pilot
for c in C1 C2 C3 C4; do bash cluster/dp_sim.sh results/depth/pilot_$c; done
bash cluster/dp_env.sh python scripts/dp_pilot.py
echo PILOT DONE
