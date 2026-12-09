#!/bin/bash
# Depth study: main library and simulations on one GPU.  docs/analysis_plan_depth.md
set -e
bash cluster/dp_env.sh python scripts/dp_library.py main
bash cluster/dp_sim.sh results/depth/main
echo MAIN SIM DONE
