#!/bin/bash
# Model against recorded auditory activity by neuropil (docs/analysis_plan_pacheco.md).
# Run from the repository root on the node that holds the data, with one GPU:  bash cluster/job_pacheco.sh sim|analyze
set -u
source cluster/site.env; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA=$DATA/Drosophila_brain_model FLYALIGN_FW_ANNOT=$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv
export FLYALIGN_MALE=$DATA/malecns_prebuilt FLYALIGN_MALE_RAW=$DATA/malecns_raw FLYALIGN_MALE_SOURCE=official FLYALIGN_BANC_RAW=$DATA/banc_raw FLYALIGN_X3_RULE=none
case "${1:-}" in
sim)
  for b in flywire male; do python scripts/pa_run.py --brain $b --out results/pacheco/sim || { echo "SIM FAILED ($b)"; exit 1; }; done ;;
analyze)
  python scripts/pa_analyze.py --h5 $DATA/pacheco_raw/median_auditory_responses_wildtype.h5 --neuropil $DATA/flywire_neuropil > results/pacheco/analyze.log 2>&1 || { echo "ANALYZE FAILED"; tail -n 12 results/pacheco/analyze.log; exit 1; }
  tail -n 1 results/pacheco/analyze.log; python scripts/pa_report.py ;;
*) echo "usage: job_pacheco.sh sim | analyze"; exit 2 ;;
esac
