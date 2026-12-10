#!/bin/bash
# docs/analysis_plan_baker_inhibition.md.  Run from the repository root on nvidia-l40s:
#   sim     : sbatch -p general --nodelist=nvidia-l40s --gres=gpu:l40s:1 -c 4 --mem=48G -t 60 cluster/job_bakerinhib.sh sim
#   analyze : sbatch -p general --nodelist=nvidia-l40s -c 8 --mem=96G -t 60 cluster/job_bakerinhib.sh analyze      (CPU only)
set -u
set -a; source cluster/site.env; set +a; source $VENV/bin/activate
export FLYALIGN_FW_DATA=$DATA/Drosophila_brain_model FLYALIGN_FW_ANNOT=$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv
export FLYALIGN_MALE=$DATA/malecns_prebuilt FLYALIGN_MALE_RAW=$DATA/malecns_raw FLYALIGN_MALE_SOURCE=official FLYALIGN_BANC_RAW=$DATA/banc_raw FLYALIGN_X3_RULE=none
export OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
echo "host=$(hostname) job=${SLURM_JOB_ID:-} mode=${1:-} CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-}"
case "${1:-}" in
sim)     timeout 3300 python -I scripts/bi_run.py --sim --device cuda ;;
analyze) timeout 1700 python -I scripts/bi_analyze.py --baker && timeout 1700 python -I scripts/bi_analyze.py --pacheco --h5 $DATA/pacheco_raw/median_auditory_responses_wildtype.h5 --neuropil $DATA/flywire_neuropil ;;
*) echo "usage: job_bakerinhib.sh sim|analyze"; exit 2 ;;
esac
