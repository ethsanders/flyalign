#!/bin/bash
# Controls for the two-animal result (docs/analysis_plan_controls.md).  Analysis only, CPU.
# Run from the repository root on the node that holds the data:  bash cluster/job_controls.sh
set -u
source cluster/site.env; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA=$DATA/Drosophila_brain_model FLYALIGN_FW_ANNOT=$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv
export FLYALIGN_MALE=$DATA/malecns_prebuilt FLYALIGN_MALE_RAW=$DATA/malecns_raw FLYALIGN_MALE_SOURCE=official
export OMP_NUM_THREADS=16 MKL_NUM_THREADS=16 OPENBLAS_NUM_THREADS=16
mkdir -p results/controls
python scripts/xa_controls.py --res results/crossanimal_official --out results/controls > results/controls/analyze.log 2>&1 || { echo "CONTROLS FAILED"; tail -n 12 results/controls/analyze.log; exit 1; }
tail -n 1 results/controls/analyze.log
python scripts/xa_controls_report.py
