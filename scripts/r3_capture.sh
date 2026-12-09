#!/usr/bin/env bash
# docs/analysis_plan_revision3.md, engine G: rerun the existing analyses unchanged with the capture hook
# (scripts/r3_hook/sitecustomize.py), which records the per-stimulus vector behind every Wilcoxon test and the
# within-fold score matrix of every call of flyalign.translate.primary.  Analysis only; no simulation.
# Run from the root of a working copy on <cluster-login-host> (the data live on nvidia-l40s):
#   sbatch -p general --nodelist=nvidia-l40s -c 8 --mem=96G -t 120 -o logs/r3-%x-%j.out -J <stage> scripts/r3_capture.sh <stage>
# Commands are those of scripts/r2s_capture.sh (same output paths), plus vnc, hemibrain, vision and the r2c studies.
# Captures go to results/revision3/capture/<stage>/.  The result files the reruns rewrite are not committed: after all
# stages they are listed by `git status` in the working copy and restored with `git checkout -- <files>`.
set -u
cd "${SLURM_SUBMIT_DIR:-.}"; set -a; source cluster/site.env; set +a; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model" FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official FLYALIGN_BANC_RAW="$DATA/banc_raw" FLYALIGN_CODEX="$DATA/codex_fafb_783"
export FLYALIGN_HB_RAW="${R3_HB_RAW:-$DATA/hemibrain_raw}" CPU_NODE=nvidia-l40s   # R3_HB_RAW: copy checked against the sha256 in results/hemibrain/meta_hemibrain_right.json
S=${1:?stage}; CAP=$PWD/results/revision3/capture/$S; rm -rf "$CAP"; mkdir -p "$CAP"
export R3_CAPTURE=$CAP PYTHONPATH="$PWD/scripts/r3_hook:$PWD/src:$PWD/scripts"
T=${R3_THREADS:-8}; export OMP_NUM_THREADS=$T MKL_NUM_THREADS=$T OPENBLAS_NUM_THREADS=$T
O=results/crossanimal_official
echo "== $S $(date +%T) on $(hostname)"
case $S in
  revision)  FLYALIGN_XA_RES=$O python scripts/rv_analyze.py > /dev/null ;;
  controls)  python scripts/xa_controls.py --res $O --out results/controls > /dev/null ;;
  change)    python scripts/xa_change.py --res $O --out results/change > /dev/null ;;
  shuffle)   python scripts/xa_shuffle.py --res $O --out results/shuffle > /dev/null ;;
  coarse)    python scripts/xa_coarse.py --res $O --out results/coarse > /dev/null ;;
  matching)  python scripts/xa_matching.py > /dev/null ;;
  recon)     python scripts/rc_analyze.py > /dev/null ;;
  syndet)    python scripts/sd_analyze.py > /dev/null ;;
  edgesplit) cp -n ~/flyalign/results/edgesplit/counts_* ~/flyalign/results/edgesplit/meta_* results/edgesplit/; python scripts/es_analyze.py > /dev/null ;;
  central)   export FLYALIGN_XA_DRIVEN=results/central/driven_types.json FLYALIGN_XA_RES=results/central
             python scripts/xa_analyze.py --res results/central > /dev/null
             python scripts/xa_controls.py --res results/central --out results/central/controls > /dev/null ;;
  modelclass) for c in het het_indep cond rate; do python scripts/xa_analyze.py --res results/modelclass_$c > /dev/null & done; wait ;;
  replib)    for s in 20261211 20261212 20261213 20261214 20261215; do d=results/replib/s$s
               ( python scripts/xa_analyze.py --res $d > /dev/null && python scripts/xa_controls.py --res $d --out $d/controls > /dev/null ) & done; wait ;;
  calib)     for m in 0.5 0.7 0.85 1.2 1.4 2.0; do for r in nominal informed; do d=results/calib/m${m}_$r
               cp $O/library.json $O/counts_flywire_*.npz $O/meta_flywire_*.json results/calib/sim_m$m/counts_male_*.npz results/calib/sim_m$m/meta_male_*.json $d/
               ( [ $r = informed ] && export FLYALIGN_MALE_WMULT=$m; python scripts/xa_analyze.py --res $d > /dev/null && python scripts/xa_controls.py --res $d --out $d/controls > /dev/null; rm -f $d/counts_*.npz ) &
             done; wait; done ;;
  baselines) for i in 0 1 2 3 4 5 6 7; do python scripts/xa_baselines.py --pair $i --ext results/crossanimal_ext --out results/baselines > /dev/null & done; wait ;;
  learners)  for i in 0 1 2 3; do python scripts/xa_learners.py --pair $i --out results/learners > /dev/null & done; wait ;;
  baselines_[0-7]) python scripts/xa_baselines.py --pair ${S#baselines_} --ext results/crossanimal_ext --out results/baselines > /dev/null ;;
  learners_[0-3])  python scripts/xa_learners.py --pair ${S#learners_} --out results/learners > /dev/null ;;
  vnc)       python scripts/vnc_analyze.py > /dev/null ;;
  hemibrain) FLYALIGN_HB_DRIVEN=results/hemibrain/driven_types.json python scripts/hb_analyze.py --out results/hemibrain/analysis > /dev/null ;;
  vision)    FLYALIGN_VIS_DRA=1 FLYALIGN_XA_CLASSES=visual FLYALIGN_XA_RES=results/vision/rule1 FLYALIGN_SENSORY_SIGN=1 python scripts/vision_analyze.py > /dev/null ;;
  r2c_*)     st=${S#r2c_}; [ "$st" = central ] && export FLYALIGN_XA_DRIVEN=results/central/driven_types.json
             python scripts/r2c_analyze.py --study $st > /dev/null ;;
  *) echo "unknown stage $S"; exit 2 ;;
esac
echo "== $S done $(date +%T): $(ls $CAP | wc -l) capture files"
