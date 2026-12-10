#!/bin/bash
# Exploratory diagnosis (docs/analysis_plan_diag_pacheco.md, docs/analysis_plan_diag_vision.md), CPU only.
#   sbatch -p general --nodelist=nvidia-l40s -c 8 --mem=96G -t 60 cluster/job_diag.sh pacheco|vision [extra args]
set -u
set -a; source cluster/site.env; set +a; source $VENV/bin/activate
export PYTHONPATH=$PWD/src:$PWD/scripts
export FLYALIGN_FW_DATA=$DATA/Drosophila_brain_model FLYALIGN_FW_ANNOT=$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv
export FLYALIGN_MALE=$DATA/malecns_prebuilt FLYALIGN_MALE_RAW=$DATA/malecns_raw FLYALIGN_MALE_SOURCE=official FLYALIGN_BANC_RAW=$DATA/banc_raw
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
echo "host=$(hostname) job=${SLURM_JOB_ID:-} mode=${1:-}"
case "${1:-}" in
pacheco) FLYALIGN_X3_RULE=none python scripts/diag_pacheco.py --h5 $DATA/pacheco_raw/median_auditory_responses_wildtype.h5 --neuropil $DATA/flywire_neuropil "${@:2}" ;;
vision)  FLYALIGN_XA_CLASSES=visual FLYALIGN_XA_RES=results/vision/rule1 FLYALIGN_SENSORY_SIGN=1 FLYALIGN_VIS_DRA=1 python scripts/diag_vision.py ;;
*) echo "usage: job_diag.sh pacheco|vision"; exit 2 ;;
esac
