#!/bin/bash
# Stream B (vision, docs/analysis_plan_vision.md) on <cluster-login-host>, nvidia-l40s: environment for every vision step.
#   sbatch ... cluster/vision.sh python scripts/<script>.py [args]
set -a; source cluster/site.env; set +a; source $VENV/bin/activate
export PYTHONPATH=$PWD/src:$PWD/scripts
export FLYALIGN_FW_DATA=$DATA/Drosophila_brain_model FLYALIGN_FW_ANNOT=$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv
export FLYALIGN_MALE=$DATA/malecns_prebuilt FLYALIGN_MALE_RAW=$DATA/malecns_raw FLYALIGN_MALE_SOURCE=official
export FLYALIGN_XA_CLASSES=${FLYALIGN_XA_CLASSES:-visual} FLYALIGN_XA_RES=${FLYALIGN_XA_RES:-results/vision}
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-8} MKL_NUM_THREADS=${OMP_NUM_THREADS:-8} OPENBLAS_NUM_THREADS=${OMP_NUM_THREADS:-8}
echo "host=$(hostname) CVD=$CUDA_VISIBLE_DEVICES job=$SLURM_JOB_ID"; "$@"
