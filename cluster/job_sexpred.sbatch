#!/usr/bin/env bash
# docs/analysis_plan_sexpred.md: predicted female-versus-male differences.  Analysis only, no GPU.
# Argument 1: dry (target responses reassigned to other stimuli, no real score) | analyze (the frozen analysis)
#   sbatch -p general --nodelist=$CPU_NODE -c 8 --mem=40G -t 60 -o logs/sexpred-%x-%j.out cluster/job_sexpred.sbatch dry
set -uo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"; source cluster/site.env; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
case "${1:-}" in
dry)     python scripts/xa_sexpred.py --out results/sexpred_dry --dry && echo "DRY OK" ;;
analyze) python scripts/xa_sexpred.py --out results/sexpred && echo "ANALYZE DONE" ;;
silent)  python scripts/xa_silent_check.py && echo "SILENT OK" ;;
sideflip) python scripts/xa_sideflip.py && FLYALIGN_MALE_SIDE_RULE=root_for_ascending python scripts/xa_sideflip.py && echo "SIDEFLIP OK" ;;
sidebanc) export FLYALIGN_BANC_RAW="$DATA/banc_raw"; python scripts/xa_sideflip.py banc && echo "SIDEBANC OK" ;;
sidecheck) FLYALIGN_MALE_SIDE_RULE=wiring_matched python scripts/xa_sideflip.py && echo "SIDECHECK OK" ;;
*) echo "usage: job_sexpred.sbatch dry | analyze | silent"; exit 2 ;;
esac
