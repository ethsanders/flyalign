#!/usr/bin/env bash
# docs/analysis_plan_calib.md on the cluster: how the main result depends on the male brain's weight scale.
# Argument 1 is the stage:
#   sim     : the male brain at each multiplier of its calibrated scale, both sides, official library (one GPU)
#   analyze : for each multiplier and each reading (nominal: the analysis is not told; informed: it is), the main
#             analysis and the controls analysis; a multiplier whose analysis fails is marked and the others go on
#   report  : scripts/cs_report.py -> docs/calib_results.md
#   all     : sim, analyze, report
set -uo pipefail
source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
OFF=results/crossanimal_official; RES=results/calib; MULTS="0.5 0.7 0.85 1.2 1.4 2.0"
G="python scripts/gpu_run.py --device cuda --batch 128 --male-source official"
sim() {
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
  for m in $MULTS; do
    d=$RES/sim_m$m; mkdir -p $d
    for s in left right; do $G --brain male --side $s --stage mix --lib $OFF/library.json --w-mult $m --out $d | tail -n 1 || { echo "SIM FAILED (m $m, $s)"; return 1; }; done
  done
  echo "SIM DONE"
}
one() {                                           # $1 multiplier, $2 reading
  local m=$1 r=$2 d=$RES/m${1}_$2
  mkdir -p $d/controls; cp $OFF/library.json $OFF/counts_flywire_*.npz $OFF/meta_flywire_*.json $RES/sim_m$m/counts_male_*.npz $RES/sim_m$m/meta_male_*.json $d/
  [ $r = informed ] && export FLYALIGN_MALE_WMULT=$m
  python scripts/xa_analyze.py --res $d > $d/analyze.log 2>&1 && python scripts/xa_controls.py --res $d --out $d/controls > $d/controls/analyze.log 2>&1 \
    && echo "ok m $m $r" || { echo "ANALYSIS FAILED m $m $r" | tee $d/FAILED; }
  rm -f $d/counts_*.npz                           # copies of the inputs; metadata, results and logs stay
}
analyze() {
  export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4; local pids
  for r in nominal informed; do                   # six analyses at a time, to keep the memory request moderate
    pids=""
    for m in $MULTS; do ( one $m $r ) & pids="$pids $!"; done
    for p in $pids; do wait $p; done
  done
  echo "ANALYZE DONE"
}
case "${1:-}" in
sim)     sim ;;
analyze) analyze ;;
report)  python scripts/cs_report.py ;;
all)     sim && analyze && python scripts/cs_report.py ;;
*) echo "usage: job_calib.sbatch sim | analyze | report | all"; exit 2 ;;
esac
