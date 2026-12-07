#!/usr/bin/env bash
# docs/analysis_plan_sidefix.md, rule 2, the analyses not covered by job_sidefix_all.sh: metrics and the two
# three-connectome analyses, in the main repository (the side rule wiring_matched is the default since 2026-12-06).
# Earlier outputs are archived under results/published_soma_labels first.  Analysis only.
set -u
cd "${SLURM_SUBMIT_DIR:-.}"; set -a; source cluster/site.env; set +a; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model" FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official FLYALIGN_BANC_RAW="$DATA/banc_raw"
A=results/published_soma_labels
for d in metrics threeanimal2_sensory; do [ -d $A/$d ] || cp -r results/$d $A/$d; done
mkdir -p $A/threeanimal2; cp -n results/threeanimal2/*.json results/threeanimal2/*.log $A/threeanimal2/ 2>/dev/null
for f in docs/metrics_results.md docs/threeanimal2_results.md docs/threeanimal2_sensory_results.md; do [ -f $f ] && cp -n $f docs/published_soma_labels/; done
echo "== metrics $(date +%T)"; export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4; ok=1; pids=""
for i in 0 1 2 3 4 5 6 7; do ( python scripts/xa_metrics.py --pair $i > results/metrics/pair_$i.log 2>&1 ) & pids="$pids $!"; done
for p in $pids; do wait $p || ok=0; done; [ $ok = 1 ] && python scripts/xa_metrics_report.py || { echo METRICS FAILED; tail -n 6 results/metrics/pair_*.log; }
echo "== threeanimal2 $(date +%T)"; FLYALIGN_X3_RES=results/threeanimal2 bash cluster/job_threeanimal2.sbatch analyze 2>&1 | tail -n 5
echo "== threeanimal2_sensory $(date +%T)"; bash cluster/job_threeanimal2_sensory.sh 2>&1 | tail -n 5
echo "SIDEFIX REST DONE"
