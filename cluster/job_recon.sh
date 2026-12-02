#!/bin/bash
# Reconstruction-only pair, FlyWire v630 against v783 (docs/analysis_plan_recon.md).
# Run from the repository root on the node that holds the data:  bash cluster/job_recon.sh sim|analyze   (sim needs one GPU)
set -u
source cluster/site.env; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA=$DATA/Drosophila_brain_model FLYALIGN_FW_ANNOT=$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv
export FLYALIGN_MALE=$DATA/malecns_prebuilt FLYALIGN_MALE_RAW=$DATA/malecns_raw FLYALIGN_MALE_SOURCE=official
case "${1:-}" in
sim)     for s in left right; do python scripts/rc_run.py --side $s || { echo "SIM FAILED ($s)"; exit 1; }; done ;;
analyze) python scripts/rc_analyze.py > results/recon/analyze.log 2>&1 || { echo "ANALYZE FAILED"; tail -n 12 results/recon/analyze.log; exit 1; }
         tail -n 1 results/recon/analyze.log; python scripts/rc_report.py ;;
*) echo "usage: job_recon.sh sim | analyze"; exit 2 ;;
esac
