#!/usr/bin/env bash
# docs/analysis_plan_central.md: the two-connectome study with central (non-sensory) cell types as stimulus channels.
# Argument 1: pick (candidate types; no GPU) | sim (pilot, library, mixtures; one GPU) | analyze (no GPU)
set -uo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"; source cluster/site.env; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
NEW=results/central; D=$NEW/driven_types.json; G="python scripts/gpu_run.py --device cuda --batch 128 --male-source official"
case "${1:-}" in
pick) python scripts/xa_central_pick.py --out $D && echo "PICK DONE" ;;
sim)
  export FLYALIGN_XA_DRIVEN=$D FLYALIGN_XA_RES=$NEW; nvidia-smi --query-gpu=name --format=csv,noheader
  [ -e $NEW/library.json ] && { echo "a library already exists in $NEW"; exit 1; }
  for b in flywire male; do for s in left right; do $G --brain $b --side $s --stage pilot --out $NEW | tail -n 1 || { echo "PILOT FAILED ($b $s)"; exit 1; }; done; done
  python scripts/xa_library.py || { echo "LIBRARY FAILED"; exit 1; }
  n=$(python -c "import json;print(len(json.load(open('$NEW/library.json'))['channels']))"); [ "$n" -ge 10 ] || { echo "NOT TESTABLE: $n channels survive the pilot"; exit 0; }
  for b in flywire male; do for s in left right; do $G --brain $b --side $s --stage mix --lib $NEW/library.json --out $NEW | tail -n 1 || { echo "MIX FAILED ($b $s)"; exit 1; }; done; done
  echo "SIM DONE" ;;
analyze|dry)
  export FLYALIGN_XA_DRIVEN=$D FLYALIGN_XA_RES=$NEW OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
  if [ "$1" = dry ]; then python scripts/xa_change.py --res $NEW --out $NEW/change_dry --repro "" --dry && echo "DRY OK"; exit; fi
  python scripts/xa_analyze.py --res $NEW > $NEW/analyze.log 2>&1 || { echo "ANALYZE FAILED"; tail -n 15 $NEW/analyze.log; exit 1; }
  mkdir -p $NEW/controls $NEW/change
  python scripts/xa_controls.py --res $NEW --out $NEW/controls > $NEW/controls/analyze.log 2>&1 || { echo "CONTROLS FAILED"; tail -n 15 $NEW/controls/analyze.log; exit 1; }
  python scripts/xa_controls_report.py --res $NEW/controls --out docs/central_results.md --plan docs/analysis_plan_central.md --title "The two-connectome result with central cell types as stimulus channels (FlyWire and male CNS)"
  python scripts/xa_change.py --res $NEW --out $NEW/change --repro "" || { echo "CHANGE FAILED"; exit 1; }
  python scripts/xa_change_report.py --res $NEW/change --out docs/central_change_results.md --plan docs/analysis_plan_central.md --title "Central channels: predicted change against simulated change"
  echo "ANALYZE DONE" ;;
*) echo "usage: job_central.sbatch pick | sim | dry | analyze"; exit 2 ;;
esac
