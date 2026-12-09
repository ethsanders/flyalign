#!/usr/bin/env bash
# Stream A2 (docs/analysis_plan_revision2_stats.md): rerun the existing analyses unchanged, with the capture hook
# (scripts/r2s_hook/sitecustomize.py) recording the per-stimulus vector behind every Wilcoxon test.  Analysis only; no
# simulation.  Run from the repository root of a working copy on <cluster-login-host> (the node that holds the data):
#   sbatch -p general --nodelist=nvidia-l40s -c 8 --mem=64G -t 120 -o logs/r2s-%j.out scripts/r2s_capture.sh <stage>
# Each stage writes captures to results/revision2_stats/capture/<stage>/; the regenerated result files of the original
# analyses are compared with the committed ones afterwards (git diff) and then restored.
set -u
cd "${SLURM_SUBMIT_DIR:-.}"; set -a; source cluster/site.env; set +a; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model" FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official FLYALIGN_BANC_RAW="$DATA/banc_raw" FLYALIGN_CODEX="$DATA/codex_fafb_783"
export CPU_NODE=nvidia-l40s
S=${1:?stage}; CAP=$PWD/results/revision2_stats/capture/$S; rm -rf "$CAP"; mkdir -p "$CAP"
export R2S_CAPTURE=$CAP PYTHONPATH="$PWD/scripts/r2s_hook:$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
T=${R2S_THREADS:-8}; export OMP_NUM_THREADS=$T MKL_NUM_THREADS=$T OPENBLAS_NUM_THREADS=$T
O=results/crossanimal_official
echo "== $S $(date +%T) on $(hostname)"
case $S in
  main)      python scripts/xa_analyze.py --res $O > /dev/null ;;
  mismatchA) python scripts/xa_analyze.py --res ${O}_mismatch_A > /dev/null ;;
  mismatchB) python scripts/xa_analyze.py --res ${O}_mismatch_B > /dev/null ;;
  controls)  python scripts/xa_controls.py --res $O --out results/controls > /dev/null ;;
  revision)  FLYALIGN_XA_RES=$O python scripts/rv_analyze.py ;;
  change)    python scripts/xa_change.py --res $O --out results/change > /dev/null ;;
  shuffle)   python scripts/xa_shuffle.py --res $O --out results/shuffle > /dev/null ;;
  coarse)    python scripts/xa_coarse.py --res $O --out results/coarse > /dev/null ;;
  matching)  python scripts/xa_matching.py > /dev/null ;;
  recon)     python scripts/rc_analyze.py > /dev/null ;;
  syndet)    python scripts/sd_analyze.py > /dev/null ;;
  edgesplit) cp -n ~/flyalign/results/edgesplit/counts_* ~/flyalign/results/edgesplit/meta_* results/edgesplit/; python scripts/es_analyze.py > /dev/null ;;
  central)   export FLYALIGN_XA_DRIVEN=results/central/driven_types.json FLYALIGN_XA_RES=results/central
             python scripts/xa_analyze.py --res results/central > /dev/null
             python scripts/xa_controls.py --res results/central --out results/central/controls > /dev/null
             python scripts/xa_change.py --res results/central --out results/central/change --repro "" > /dev/null ;;
  modelclass) for c in het het_indep cond rate; do python scripts/xa_analyze.py --res results/modelclass_$c > /dev/null & done; wait ;;
  replib)    for s in 20261211 20261212 20261213 20261214 20261215; do d=results/replib/s$s
               ( python scripts/xa_analyze.py --res $d > /dev/null && python scripts/xa_controls.py --res $d --out $d/controls > /dev/null ) & done; wait ;;
  calib)     for m in 0.5 0.7 0.85 1.2 1.4 2.0; do for r in nominal informed; do d=results/calib/m${m}_$r
               cp $O/library.json $O/counts_flywire_*.npz $O/meta_flywire_*.json results/calib/sim_m$m/counts_male_*.npz results/calib/sim_m$m/meta_male_*.json $d/
               ( [ $r = informed ] && export FLYALIGN_MALE_WMULT=$m; python scripts/xa_analyze.py --res $d > /dev/null && python scripts/xa_controls.py --res $d --out $d/controls > /dev/null; rm -f $d/counts_*.npz ) &
             done; wait; done ;;
  baselines) for i in 0 1 2 3 4 5 6 7; do python scripts/xa_baselines.py --pair $i --ext results/crossanimal_ext --out results/baselines > /dev/null & done; wait ;;
  learners)  for i in 0 1 2 3; do python scripts/xa_learners.py --pair $i --out results/learners > /dev/null & done; wait ;;
  metrics)   for i in 0 1 2 3 4 5 6 7; do python scripts/xa_metrics.py --pair $i > /dev/null & done; wait ;;
  banc)      export FLYALIGN_X3_RES=results/threeanimal2 FLYALIGN_X3_PLAN=docs/analysis_plan_threeanimal2_sensory.md
             export FLYALIGN_X3_RULE=$(python -c "import json; print(json.load(open('results/threeanimal2/rule.json'))['rule'])")
             for i in 0 1 2; do python scripts/x3_analyze.py --pair $i --sensory-groups channel --out results/threeanimal2_sensory > /dev/null & done; wait ;;
  xstim)     python scripts/xs_analyze.py > /dev/null ;;
  *) echo "unknown stage $S"; exit 2 ;;
esac
echo "== $S done $(date +%T): $(ls $CAP | wc -l) capture files"
