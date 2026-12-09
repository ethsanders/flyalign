#!/usr/bin/env bash
# docs/analysis_plan_hemibrain.md: hemibrain (female) against FlyWire (female), central channels; male CNS for the comparison.
# Argument 1: pick (no GPU) | pilot (one GPU) | library (no GPU) | mix BRAIN SIDE (one GPU) | analyze | dry (no GPU)
set -uo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"; source cluster/site.env; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official FLYALIGN_HB_RAW="$DATA/hemibrain_raw"
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-4} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-4} OPENBLAS_NUM_THREADS=${SLURM_CPUS_PER_TASK:-4}
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"   # this worktree's package, not the main checkout's editable install
NEW=results/hemibrain; D=$NEW/driven_types.json
case "${1:-}" in
pick) python scripts/hb_pick.py --out $D && echo "PICK DONE" ;;
pilot)
  export FLYALIGN_HB_DRIVEN=$D; nvidia-smi --query-gpu=name --format=csv,noheader
  for bs in "flywire left" "flywire right" "hemibrain right" "male right"; do set -- $bs; python scripts/hb_run.py --brain $1 --side $2 --stage pilot | tail -n 1 || { echo "PILOT FAILED ($bs)"; exit 1; }; done
  echo "PILOT DONE" ;;
library) export FLYALIGN_HB_DRIVEN=$D; python scripts/hb_library.py && echo "LIBRARY DONE" ;;
mix)
  export FLYALIGN_HB_DRIVEN=$D; nvidia-smi --query-gpu=name --format=csv,noheader
  python scripts/hb_run.py --brain $2 --side $3 --stage mix --batch ${BATCH:-64} | tail -n 1 && echo "MIX DONE $2 $3" ;;
dry) export FLYALIGN_HB_DRIVEN=$D; python scripts/hb_analyze.py --dry --out $NEW/analysis_dry && echo "DRY DONE" ;;
dry_disjoint) export FLYALIGN_HB_DRIVEN=$D; python scripts/hb_analyze.py --dry --disjoint --out $NEW/analysis_dry_disjoint && echo "DRY DONE" ;;  # post hoc diagnostic of the dry check
analyze) export FLYALIGN_HB_DRIVEN=$D; python scripts/hb_analyze.py --out $NEW/analysis && python scripts/hb_report.py && echo "ANALYZE DONE" ;;
*) echo "usage: job_hemibrain.sbatch pick | pilot | library | mix BRAIN SIDE | dry | analyze"; exit 2 ;;
esac
