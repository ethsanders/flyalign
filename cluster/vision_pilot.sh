#!/bin/bash
# Vision testability pilot (allowed before freezing): every candidate visual channel alone at 100 Hz, 0.5 s, two trials,
# in FlyWire and the male CNS, both sides, exactly as the main study's pilot (scripts/gpu_run.py --stage pilot).
# Run under cluster/vision.sh.  Optional $1: pilot rate (exploratory if not 100); $2: output folder.
R=${1:-100}; O=${2:-$FLYALIGN_XA_RES}; mkdir -p $O; nvidia-smi --query-gpu=index,name --format=csv,noheader
for b in flywire male; do for s in left right; do
  python scripts/gpu_run.py --device cuda --batch 64 --male-source official --brain $b --side $s --stage pilot --pilot-rate $R --out $O | tail -n 1 || exit 1
done; done
python scripts/mod_pilot_look.py --dirs $O | tail -n 20; echo PILOT DONE
