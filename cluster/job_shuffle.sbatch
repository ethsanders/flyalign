#!/usr/bin/env bash
# docs/analysis_plan_shuffle.md: cell-type matches shuffled in the target wiring.  Analysis only, no GPU.
# Argument 1: dry (target responses reassigned to other stimuli, two seeds) | analyze (the frozen analysis)
#   sbatch -p general --nodelist=$CPU_NODE -c 8 --mem=40G -t 60 -o logs/shuffle-%x-%j.out cluster/job_shuffle.sbatch dry
set -uo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"; source cluster/site.env; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
case "${1:-}" in
dry)     python scripts/xa_shuffle.py --res results/crossanimal_official --out results/shuffle_dry --dry --seeds 2 && echo "DRY OK" ;;
analyze) python scripts/xa_shuffle.py --res results/crossanimal_official --out results/shuffle && python scripts/xa_shuffle_report.py && echo "ANALYZE DONE" ;;
*) echo "usage: job_shuffle.sbatch dry | analyze"; exit 2 ;;
esac
