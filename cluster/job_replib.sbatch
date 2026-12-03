#!/usr/bin/env bash
# docs/analysis_plan_replib.md on the cluster: the main result on further stimulus libraries drawn with other seeds.
# Argument 1 is the stage:
#   lib     : the libraries (a pure function of the main study's channel list and each seed); no GPU, seconds
#   sim     : one array task per (library, connectome, side): SLURM_ARRAY_TASK_ID = 4 * library index + instance index
#   analyze : for each library the main analysis, the controls analysis and its results document; then the summary
set -uo pipefail
source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
RES=results/replib; SEEDS=(20261211 20261212 20261213 20261214 20261215)
G="python scripts/gpu_run.py --device cuda --batch 128 --male-source official"
lib() { python scripts/rl_library.py --seeds "${SEEDS[@]}" --out $RES; }
sim() {
  local i=${SLURM_ARRAY_TASK_ID:?run as an array task}; local BR=(flywire flywire male male) SD=(left right left right)
  local s=${SEEDS[$((i / 4))]} k=$((i % 4)); local d=$RES/s$s b=${BR[$k]} sd=${SD[$k]}
  echo "library $s, $b $sd, $(nvidia-smi --query-gpu=name --format=csv,noheader -i ${CUDA_VISIBLE_DEVICES:-0} 2>/dev/null | head -n 1)"
  [ -e $d/meta_${b}_$sd.json ] && { echo "already simulated"; return 0; }
  $G --brain $b --side $sd --stage mix --lib $d/library.json --out $d | tail -n 1 || { echo "SIM FAILED ($s $b $sd)"; return 1; }
}
one() {                                           # $1 seed
  local s=$1 d=$RES/s$1; mkdir -p $d/controls; rm -f $d/FAILED
  python scripts/xa_analyze.py --res $d > $d/analyze.log 2>&1 && python scripts/xa_controls.py --res $d --out $d/controls > $d/controls/analyze.log 2>&1 \
    && python scripts/xa_controls_report.py --res $d/controls --out docs/replib_s${s}_results.md --plan docs/analysis_plan_replib.md \
         --title "The two-connectome result on a further stimulus library (seed $s)" > $d/controls/report.log 2>&1 \
    && echo "ok $s" || { echo "ANALYSIS FAILED $s" | tee $d/FAILED; }
}
analyze() {
  export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4; local pids=""
  for s in "${SEEDS[@]}"; do ( one $s ) & pids="$pids $!"; done
  for p in $pids; do wait $p; done
  python scripts/rl_report.py; echo "ANALYZE DONE"
}
case "${1:-}" in
lib)     lib ;;
sim)     sim ;;
analyze) analyze ;;
*) echo "usage: job_replib.sbatch lib | sim (array 0-19) | analyze"; exit 2 ;;
esac
