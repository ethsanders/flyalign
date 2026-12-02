#!/bin/bash
# Corrected sensory grouping in the second three-animal analysis (docs/analysis_plan_threeanimal2_sensory.md; post hoc).
# Analysis only: reads the simulations in results/threeanimal2, writes results/threeanimal2_sensory.
# Run from the repository root on the node that holds the data:  bash cluster/job_threeanimal2_sensory.sh
set -u
source cluster/site.env; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA=$DATA/Drosophila_brain_model FLYALIGN_FW_ANNOT=$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv
export FLYALIGN_MALE=$DATA/malecns_prebuilt FLYALIGN_MALE_RAW=$DATA/malecns_raw FLYALIGN_MALE_SOURCE=official FLYALIGN_BANC_RAW=$DATA/banc_raw
export FLYALIGN_X3_RES=results/threeanimal2 FLYALIGN_X3_PLAN=docs/analysis_plan_threeanimal2_sensory.md
export FLYALIGN_X3_RULE=$(python -c "import json; print(json.load(open('results/threeanimal2/rule.json'))['rule'])")
export OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 OPENBLAS_NUM_THREADS=6
OUT=results/threeanimal2_sensory; mkdir -p $OUT; ok=1; pids=""
for i in 0 1 2; do ( python scripts/x3_analyze.py --pair $i --sensory-groups channel --out $OUT > $OUT/analyze_$i.log 2>&1 ) & pids="$pids $!"; done
for p in $pids; do wait $p || ok=0; done
[ $ok = 1 ] || { echo "ANALYZE FAILED"; tail -n 8 $OUT/analyze_*.log; exit 1; }
python scripts/x3_sensory_report.py
