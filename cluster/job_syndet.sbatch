#!/usr/bin/env bash
# docs/analysis_plan_syndet.md on the cluster.  Argument 1 is the stage:
#   sim     : the three new brains (fwP, fwP1, maleP), both sides, on one GPU; builds the Princeton connectome on first use
#   analyze : scripts/sd_analyze.py, then scripts/sd_report.py (no GPU)
#   all     : sim, then analyze
set -uo pipefail
source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
export FLYALIGN_CODEX="$DATA/codex_fafb_783"
sim() {
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader; mkdir -p results/syndet
  for v in fwP fwP1 maleP; do for s in left right; do
    python scripts/sd_run.py --variant $v --side $s | tail -n 1 || { echo "SIM FAILED ($v $s)"; return 1; }
  done; done
  echo "SIM DONE"
}
analyze() {
  export OMP_NUM_THREADS=16 MKL_NUM_THREADS=16 OPENBLAS_NUM_THREADS=16
  python scripts/sd_analyze.py > results/syndet/analyze.log 2>&1 || { echo "ANALYZE FAILED"; tail -n 15 results/syndet/analyze.log; return 1; }
  tail -n 1 results/syndet/analyze.log; python scripts/sd_report.py
}
case "${1:-}" in
sim)     sim ;;
analyze) analyze ;;
all)     sim && analyze ;;
*) echo "usage: job_syndet.sbatch sim | analyze | all"; exit 2 ;;
esac
