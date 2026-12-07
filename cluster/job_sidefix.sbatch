#!/usr/bin/env bash
# docs/analysis_plan_sidefix.md: the main analysis rerun with the male side labels of the flagged types exchanged.  No GPU.
#   sbatch -p general --nodelist=$CPU_NODE -c 8 --mem=48G -t 120 -o logs/sidefix-%x-%j.out cluster/job_sidefix.sbatch
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"; source cluster/site.env; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
export FLYALIGN_MALE_SIDE_RULE=wiring_matched OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
SRC=results/crossanimal_official; R=results/crossanimal_official_sidefix; mkdir -p $R
cp $SRC/library.json $SRC/counts_*.npz $SRC/meta_*.json $R/
python scripts/xa_analyze.py --res $R > $R/analyze.log 2>&1
rm -f $R/counts_*.npz $R/meta_*.json
tail -n 40 $R/analyze.log; echo "SIDEFIX DONE"
