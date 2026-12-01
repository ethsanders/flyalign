#!/usr/bin/env bash
# docs/analysis_plan_baselines.md on the cluster.  Argument 1 is the stage:
#   sim     : the additional fitting stimuli, all four instances, GPU runner, official male brain (one GPU)
#   analyze : scripts/xa_baselines.py for the eight directed pairs in parallel (one GPU, used by the MLP)
#   report  : scripts/xa_baselines_report.py -> docs/baselines_results.md
set -uo pipefail
source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
EXT=results/crossanimal_ext; OUT=results/baselines; ok=1
case "${1:-}" in
sim)
  set -e
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
  python scripts/xa_ext_library.py --out $EXT
  for b in flywire male; do for s in left right; do
    python scripts/gpu_run.py --device cuda --batch 128 --brain $b --side $s --stage mix --male-source official --lib $EXT/library.json --out $EXT | tail -n 1
  done; done
  echo "SIM DONE" ;;
analyze)
  export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4; mkdir -p $OUT; pids=""
  for i in 0 1 2 3 4 5 6 7; do ( python scripts/xa_baselines.py --pair $i --ext $EXT --out $OUT > $OUT/pair_$i.log 2>&1 ) & pids="$pids $!"; done
  for p in $pids; do wait $p || ok=0; done
  tail -n 2 $OUT/pair_*.log | cut -c1-400
  [ $ok = 1 ] && echo "ANALYZE DONE" || { echo "ANALYZE FAILED"; exit 1; } ;;
report)
  set -e
  python scripts/xa_baselines_report.py ;;
*) echo "usage: job_baselines.sbatch sim | analyze | report"; exit 2 ;;
esac
