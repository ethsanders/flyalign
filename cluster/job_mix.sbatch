#!/usr/bin/env bash
set -euo pipefail
source "$VENV/bin/activate"
BR=(flywire flywire male male); SD=(left right left right); i=$SLURM_ARRAY_TASK_ID
python scripts/gpu_run.py --fw-data $DATA/Drosophila_brain_model --fw-annot $DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv --male $DATA/malecns_prebuilt \
  --brain ${BR[$i]} --side ${SD[$i]} --stage mix --lib "$LIB" --out "$OUT" --device cuda --batch 128
