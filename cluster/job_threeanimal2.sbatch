#!/usr/bin/env bash
# docs/analysis_plan_threeanimal2.md on the cluster.  Argument 1 is the stage:
#   sim     : for each regime rule, in the plan's order, the pilot of the six instances until one rule passes; then the
#             library by the pilot rule and the mixtures of the six instances.  With two GPUs the left instances run on
#             one and the right instances on the other.
#   analyze : scripts/x3_analyze.py for the three animal pairs in parallel, then scripts/x3_report.py --second (no GPU)
set -uo pipefail
source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official FLYALIGN_BANC_RAW="$DATA/banc_raw"
export FLYALIGN_X3_RES=results/threeanimal2 FLYALIGN_X3_PLAN=docs/analysis_plan_threeanimal2.md
RES=$FLYALIGN_X3_RES; ok=1
IFS=, read -ra GPUS <<< "${CUDA_VISIBLE_DEVICES:-0}"
six() {                                          # $1 stage, $2 output folder: the six instances, one worker per side
  local pids="" good=1 s
  for s in left right; do
    ( [ $s = left ] && export CUDA_VISIBLE_DEVICES=${GPUS[0]} || export CUDA_VISIBLE_DEVICES=${GPUS[1]:-${GPUS[0]}}
      for b in flywire male banc; do python scripts/x3_run.py --brain $b --side $s --stage "$1" --out "$2" | tail -n 1 || exit 1; done ) &
    pids="$pids $!"
  done
  for p in $pids; do wait $p || good=0; done
  [ $good = 1 ]
}
case "${1:-}" in
sim)
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader; mkdir -p $RES
  [ -e $RES/rule.json ] && { echo "a rule has already been chosen in $RES; not running the pilots again"; exit 1; }
  python -m pytest tests/test_regime.py tests/test_banc.py -q -rs | tail -n 2 || exit 1
  chosen=""
  for rule in sign sign_ei sign_ei_t5; do
    export FLYALIGN_X3_RULE=$rule
    six pilot $RES/pilot_$rule || { echo "PILOT FAILED (rule $rule)"; exit 1; }
    python scripts/x3_rule.py --rule $rule; rc=$?
    if [ $rc = 0 ]; then chosen=$rule; break; fi
    [ $rc = 3 ] || { echo "RULE DECISION FAILED (rule $rule)"; exit 1; }
  done
  if [ -z "$chosen" ]; then echo "no rule passes the pilot: NOT TESTABLE, no mixtures run"; exit 0; fi
  export FLYALIGN_X3_RULE=$chosen
  python scripts/x3_library.py || exit 1
  six mix $RES || { echo "MIX FAILED"; exit 1; }
  echo "SIM DONE (rule $chosen)" ;;
analyze)
  [ -e $RES/rule.json ] || { echo "no rule chosen: nothing to analyse"; exit 1; }
  export FLYALIGN_X3_RULE=$(python -c "import json; print(json.load(open('$RES/rule.json'))['rule'])")
  export OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 OPENBLAS_NUM_THREADS=6; pids=""
  for i in 0 1 2; do ( python scripts/x3_analyze.py --pair $i > $RES/analyze_$i.log 2>&1 ) & pids="$pids $!"; done
  for p in $pids; do wait $p || ok=0; done
  [ $ok = 1 ] || { echo "ANALYZE FAILED"; tail -n 5 $RES/analyze_*.log; exit 1; }
  python scripts/x3_report.py --second ;;
*) echo "usage: job_threeanimal2.sbatch sim | analyze"; exit 2 ;;
esac
