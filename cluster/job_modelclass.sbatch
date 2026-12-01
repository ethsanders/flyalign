#!/usr/bin/env bash
# docs/analysis_plan_modelclass.md on the cluster.  Argument 1 is the stage:
#   anchor  : the Shiu model through the new code path must reproduce results/crossanimal_official exactly (one GPU)
#   sim     : per class, pilot of all four instances, library by the pilot rule, mixtures of all four instances (one GPU)
#   analyze : scripts/xa_analyze.py, unchanged, on every class folder (no GPU)
#   report  : scripts/mc_report.py -> docs/modelclass_results.md (no GPU)
set -uo pipefail
source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
REF=results/crossanimal_official; CLASSES="het het_indep cond rate"; ok=1
case "${1:-}" in
anchor)
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
  for b in flywire male; do for s in left right; do
    python scripts/mc_run.py --model lif --brain $b --side $s --stage mix --lib $REF/library.json --out results/modelclass_anchor --check $REF || ok=0
  done; done
  rm -f results/modelclass_anchor/counts_*.npz
  [ $ok = 1 ] && echo "ANCHOR PASSED" || echo "ANCHOR FAILED" ;;
sim)
  set -e
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
  for c in $CLASSES; do
    d=results/modelclass_$c; mkdir -p $d
    echo "== class $c: pilot"
    for b in flywire male; do for s in left right; do python scripts/mc_run.py --model $c --brain $b --side $s --stage pilot --out $d | tail -n 1; done; done
    n=$(FLYALIGN_XA_RES=$d python scripts/xa_library.py | tee /dev/stderr | sed -n 's/.*; \([0-9]*\) channels;.*/\1/p')
    if [ "${n:-0}" -lt 15 ]; then echo "class $c: $n channels survive the pilot, fewer than 15: NOT TESTABLE, no mixtures run"; continue; fi
    echo "== class $c: mixtures ($n channels)"
    for b in flywire male; do for s in left right; do python scripts/mc_run.py --model $c --brain $b --side $s --stage mix --out $d | tail -n 1; done; done
  done
  echo "SIM DONE" ;;
analyze)
  pids=""
  for c in $CLASSES; do
    d=results/modelclass_$c
    [ -f $d/counts_male_right.npz ] || { echo "class $c: no mixtures, skipped"; continue; }
    ( python scripts/xa_analyze.py --res $d > $d/analyze.log 2>&1 ) & pids="$pids $!"
  done
  for p in $pids; do wait $p || ok=0; done
  for c in $CLASSES; do tail -n 2 results/modelclass_$c/analyze.log 2>/dev/null; done
  [ $ok = 1 ] && echo "ANALYZE DONE" || { echo "ANALYZE FAILED"; exit 1; } ;;
report)
  set -e
  python scripts/mc_report.py ;;
*) echo "usage: job_modelclass.sbatch anchor | sim | analyze | report"; exit 2 ;;
esac
