#!/usr/bin/env bash
# docs/analysis_plan_learners.md on the cluster (audit finding 7): learned maps with widened grids and clipped
# predictions.  Analysis only, no GPU.  Argument 1 is the stage:
#   dry     : code test that shows no result of the plan: unit tests on synthetic frames, then one direction with one
#             fold, three learners and the target stimuli shuffled, then the report on that (results/learners_dry/)
#   analyze : scripts/xa_learners.py for the four primary directions in parallel
#   report  : scripts/xa_learners_report.py -> docs/learners_results.md
# LEARNERS_THREADS (default 4): threads per process; analyze runs four processes.
set -uo pipefail
source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"          # the new module is taken from the working tree
T=${LEARNERS_THREADS:-4}; export OMP_NUM_THREADS=$T MKL_NUM_THREADS=$T OPENBLAS_NUM_THREADS=$T
OUT=results/learners
case "${1:-}" in
dry)
  if python -c "import pytest" 2>/dev/null; then python -m pytest -q tests/test_learners_ext.py || { echo "TESTS FAILED"; exit 1; }
  else echo "pytest is not installed: unit tests skipped"; fi
  python scripts/xa_learners.py --pair 0 --dry || { echo "DRY FAILED"; exit 1; }
  python scripts/xa_learners_report.py --res results/learners_dry || { echo "DRY REPORT FAILED"; exit 1; }
  echo "DRY DONE" ;;
analyze)
  mkdir -p $OUT; pids=""; ok=1
  for i in 0 1 2 3; do ( python scripts/xa_learners.py --pair $i --out $OUT > $OUT/pair_$i.log 2>&1 ) & pids="$pids $!"; done
  for p in $pids; do wait $p || ok=0; done
  tail -n 2 $OUT/pair_*.log | cut -c1-400
  [ $ok = 1 ] && echo "ANALYZE DONE" || { echo "ANALYZE FAILED"; exit 1; } ;;
report)
  python scripts/xa_learners_report.py || { echo "REPORT FAILED"; exit 1; } ;;
*) echo "usage: job_learners.sbatch dry | analyze | report"; exit 2 ;;
esac
