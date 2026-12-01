#!/usr/bin/env bash
# docs/analysis_plan_official_rerun.md on the cluster.  Argument 1 is the stage:
#   check   : the loader test of plan step 1, and an added check that the GPU runner reproduces the NumPy results of
#             the prebuilt male brain on the whole library, for the main study and both mismatch variants (so that
#             any difference seen later comes from the connectome and not from the runner)
#   sim     : plan steps 3 and 4 and the simulations of step 6, GPU runner, official male brain
#   analyze : plan steps 2 and 5 and the analyses of step 6 (no GPU), plus a re-analysis of the prebuilt-based study
#             on this machine to confirm that the analysis itself reproduces
#   report  : plan step 7, scripts/xa_official_report.py -> docs/official_rerun_results.md (no GPU)
set -uo pipefail
source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw"
OLD=results/crossanimal; NEW=results/crossanimal_official; CHK=results/gpu_check_prebuilt; ok=1
G="python scripts/gpu_run.py --device cuda --batch 128"
VA="--set v_th=-0.04325"; VB="--set t_mbr=0.016 --w-mult 1.25"      # the two variants of docs/analysis_plan_mismatch.md
case "${1:-}" in
check)
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
  echo "== loader test (plan step 1)"
  out=$(python -m pytest tests/test_malecns_official.py -q -rs 2>&1); echo "$out"; echo "$out" | grep -q '1 passed' || ok=0
  echo "== GPU runner against the NumPy results, prebuilt male brain, whole library"
  for s in left right; do
    echo "-- main study, male $s";  $G --brain male --side $s --stage mix --lib $OLD/library.json     --out $CHK/main       --check $OLD || ok=0
    echo "-- variant A, male $s";   $G --brain male --side $s --stage mix --lib $OLD/library.json $VA --out $CHK/mismatch_A --check ${OLD}_mismatch_A || ok=0
    echo "-- variant B, male $s";   $G --brain male --side $s --stage mix --lib $OLD/library.json $VB --out $CHK/mismatch_B --check ${OLD}_mismatch_B || ok=0
  done
  rm -f $CHK/*/counts_*.npz                                             # the check files and metadata are kept, the copies of the counts are not
  [ $ok = 1 ] && echo "CHECK PASSED" || echo "CHECK FAILED" ;;
sim)
  set -e
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader; mkdir -p $NEW
  echo "== plan step 3: male pilot, both sides, official files"
  for s in left right; do $G --brain male --side $s --stage pilot --male-source official --out $NEW; done
  for s in left right; do cp $OLD/pilot_flywire_$s.json $OLD/pilot_flywire_$s.npz $NEW/; done     # FlyWire does not depend on the male files
  FLYALIGN_XA_RES=$NEW python scripts/xa_library.py
  same=$(OLD=$OLD NEW=$NEW python - <<'PY'
import json, os, sys
a, b = (json.load(open(os.path.join(os.environ[k], 'library.json'))) for k in ('OLD', 'NEW'))
print('dropped before:', a['dropped_ignition'], '| dropped now:', b['dropped_ignition'], file=sys.stderr)
print(int(set(a['dropped_ignition']) == set(b['dropped_ignition']) and a['channels'] == b['channels'] and a['mixtures'] == b['mixtures']))
PY
)
  if [ "$same" = 1 ]; then
    echo "PILOT RULE: the same channels are dropped, the library is identical, the FlyWire runs are reused"
    for s in left right; do cp $OLD/counts_flywire_$s.npz $OLD/meta_flywire_$s.json $NEW/; done
  else
    echo "PILOT RULE: the set of dropped channels DIFFERS: new library, all four instances are rerun"
    for s in left right; do $G --brain flywire --side $s --stage mix --lib $NEW/library.json --out $NEW; done
  fi
  echo "== plan step 4: male mixtures, both sides"
  for s in left right; do $G --brain male --side $s --stage mix --male-source official --lib $NEW/library.json --out $NEW; done
  echo "== plan step 6: both mismatch variants on the official male brain"
  for v in A B; do
    d=${NEW}_mismatch_$v; mkdir -p $d; cp $NEW/library.json $d/
    for s in left right; do cp $NEW/counts_flywire_$s.npz $NEW/meta_flywire_$s.json $d/; done
    if [ $v = A ]; then V="$VA"; else V="$VB"; fi
    for s in left right; do $G --brain male --side $s --stage mix --male-source official --lib $NEW/library.json $V --out $d; done
  done
  echo "SIM DONE" ;;
analyze)
  set -e
  R=results/crossanimal_prebuilt_reanalysis; mkdir -p $R; cp $OLD/library.json $OLD/counts_*.npz $OLD/meta_*.json $R/
  ( FLYALIGN_MALE_SOURCE=prebuilt python scripts/xa_analyze.py --res $R > $R/analyze.log 2>&1 ) & p0=$!
  export FLYALIGN_MALE_SOURCE=official
  ( python scripts/xa_analyze.py --res $NEW > $NEW/analyze.log 2>&1 ) & p1=$!
  ( FLYALIGN_XA_RES=$NEW python scripts/xa_exploratory.py > $NEW/exploratory.log 2>&1 ) & p2=$!
  ( python scripts/xa_analyze.py --res ${NEW}_mismatch_A > ${NEW}_mismatch_A/analyze.log 2>&1 ) & p3=$!
  ( python scripts/xa_analyze.py --res ${NEW}_mismatch_B > ${NEW}_mismatch_B/analyze.log 2>&1 ) & p4=$!
  for p in $p0 $p1 $p2 $p3 $p4; do wait $p || ok=0; done
  rm -f $R/counts_*.npz $R/meta_*.json $R/library.json                  # copies of the inputs; results.json and the log stay
  tail -n 3 $R/analyze.log $NEW/analyze.log $NEW/exploratory.log ${NEW}_mismatch_A/analyze.log ${NEW}_mismatch_B/analyze.log
  [ $ok = 1 ] && echo "ANALYZE DONE" || { echo "ANALYZE FAILED"; exit 1; } ;;
report)
  set -e
  python scripts/xa_official_report.py ;;
*) echo "usage: job_official_rerun.sbatch check | sim | analyze | report"; exit 2 ;;
esac
