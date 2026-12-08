#!/bin/bash
# Vision study simulations (docs/analysis_plan_vision.md), one Slurm array task per instance:
#   0 flywire left, 1 flywire right, 2 male left, 3 male right.  Run under cluster/vision.sh with
#   FLYALIGN_SENSORY_SIGN=1 FLYALIGN_VIS_DRA=1 FLYALIGN_XA_RES=results/vision/rule1 (library.json written there first).
I=${SLURM_ARRAY_TASK_ID:?}; b=$([ $I -lt 2 ] && echo flywire || echo male); s=$([ $((I % 2)) -eq 0 ] && echo left || echo right)
python scripts/gpu_run.py --device cuda --batch 64 --male-source official --brain $b --side $s --stage mix --lib $FLYALIGN_XA_RES/library.json --out $FLYALIGN_XA_RES | tail -n 1 && echo "SIM DONE $b $s"
