#!/usr/bin/env bash
# docs/analysis_plan_threeanimal.md on the cluster.  Argument 1 is the stage:
#   sim     : pilot of the six instances, library by the pilot rule, mixtures of the six instances (one GPU)
#   analyze : scripts/x3_analyze.py for the three animal pairs in parallel, then scripts/x3_report.py (no GPU)
set -uo pipefail
source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official FLYALIGN_BANC_RAW="$DATA/banc_raw"
RES=results/threeanimal; ok=1
case "${1:-}" in
sim)
  set -e
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader; mkdir -p $RES
  python -m pytest tests/test_banc.py -q -rs | tail -n 2
  for b in flywire male banc; do for s in left right; do python scripts/x3_run.py --brain $b --side $s --stage pilot --out $RES | tail -n 1; done; done
  n=$(python scripts/x3_library.py | tee /dev/stderr | sed -n 's/.*; \([0-9]*\) channels;.*/\1/p')
  if [ "${n:-0}" -lt 10 ]; then echo "$n channels survive the pilot, fewer than 10: NOT TESTABLE, no mixtures run"; exit 0; fi
  for b in flywire male banc; do for s in left right; do python scripts/x3_run.py --brain $b --side $s --stage mix --out $RES | tail -n 1; done; done
  echo "SIM DONE" ;;
analyze)
  export OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 OPENBLAS_NUM_THREADS=6; pids=""
  for i in 0 1 2; do ( python scripts/x3_analyze.py --pair $i > $RES/analyze_$i.log 2>&1 ) & pids="$pids $!"; done
  for p in $pids; do wait $p || ok=0; done
  [ $ok = 1 ] || { echo "ANALYZE FAILED"; tail -n 5 $RES/analyze_*.log; exit 1; }
  python scripts/x3_report.py ;;
*) echo "usage: job_threeanimal.sbatch sim | analyze"; exit 2 ;;
esac
