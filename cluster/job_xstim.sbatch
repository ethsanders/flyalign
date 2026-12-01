#!/usr/bin/env bash
# docs/analysis_plan_xstim.md on the cluster.  Argument 1 is the stage:
#   prep            : scripts/xs_prepare.py for the four primary pairs (no GPU, no simulation)
#   sim "<pairs>"   : scripts/xs_run.py, all five conditions at four doses, for the listed pairs (one GPU)
#   analyze         : scripts/xs_analyze.py and scripts/xs_report.py (no GPU)
set -uo pipefail
source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
ok=1
case "${1:-}" in
prep)
  mkdir -p results/xstim; pids=""
  for i in 0 1 2 3; do ( python scripts/xs_prepare.py --pair $i > results/xstim/prep_$i.log 2>&1 ) & pids="$pids $!"; done
  for p in $pids; do wait $p || ok=0; done
  tail -n 1 results/xstim/prep_*.log
  [ $ok = 1 ] && echo "PREP DONE" || { echo "PREP FAILED"; exit 1; } ;;
sim)
  set -e
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
  for i in ${2:?pairs}; do python scripts/xs_run.py --pair $i | grep -E "^done|rror"; done
  echo "SIM DONE" ;;
analyze)
  set -e
  python scripts/xs_analyze.py
  python scripts/xs_report.py ;;
*) echo "usage: job_xstim.sbatch prep | sim \"<pairs>\" | analyze"; exit 2 ;;
esac
