#!/bin/bash
# Environment for the depth study (docs/analysis_plan_depth.md) on <cluster-login-host> (nvidia-l40s) or RG: data variables as in logs/rv.sh.
set -a; source cluster/site.env; set +a; source $VENV/bin/activate
export FLYALIGN_FW_DATA=$DATA/Drosophila_brain_model FLYALIGN_FW_ANNOT=$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv FLYALIGN_MALE=$DATA/malecns_prebuilt FLYALIGN_MALE_RAW=$DATA/malecns_raw FLYALIGN_MALE_SOURCE=official FLYALIGN_XA_RES=results/crossanimal_official OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
export PYTHONPATH=scripts:${PYTHONPATH:-}
echo "host $(hostname) CVD=${CUDA_VISIBLE_DEVICES:-} job ${SLURM_JOB_ID:-none}"
"$@"
