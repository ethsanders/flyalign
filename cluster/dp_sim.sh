#!/bin/bash
# Depth study simulations (docs/analysis_plan_depth.md): the four instances of one library directory, one GPU, in sequence.
#   sbatch ... --wrap "bash cluster/dp_sim.sh results/depth/pilot_C1"
set -e; RES="$1"
SEC=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['seconds'])" "$RES/library.json")
for b in flywire male; do for s in left right; do
  bash cluster/dp_env.sh python scripts/gpu_run.py --brain $b --side $s --stage mix --lib "$RES/library.json" --seconds "$SEC" --out "$RES" --batch 64 --device cuda | tail -n 1
done; done
echo SIM DONE "$RES"
