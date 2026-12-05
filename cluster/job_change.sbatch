#!/usr/bin/env bash
# docs/analysis_plan_change.md: predicted change against simulated change.  Analysis only, no GPU.
# Argument 1: dry (target responses reassigned to other stimuli) | analyze (the frozen analysis)
#   sbatch -p general --nodelist=$CPU_NODE -c 8 --mem=40G -t 60 -o logs/change-%x-%j.out cluster/job_change.sbatch dry
set -uo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"; source cluster/site.env; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
case "${1:-}" in
dry)     python scripts/xa_change.py --res results/crossanimal_official --out results/change_dry --dry && echo "DRY OK" ;;
analyze) python scripts/xa_change.py --res results/crossanimal_official --out results/change && python scripts/xa_change_report.py && echo "ANALYZE DONE" ;;
*) echo "usage: job_change.sbatch dry | analyze"; exit 2 ;;
esac
