#!/usr/bin/env bash
# Reproducibility check (docs/repro_results.md): rerun one committed analysis (no simulation) on this cluster, in a throwaway
# copy of the working tree, so no committed result file is rewritten.  The rerun's result file is copied to
# results/repro/<cluster>/<tag>.json with the environment record results/repro/<cluster>/<tag>.env.json.
#   <cluster-login-host>: sbatch -p general --nodelist=nvidia-l40s -c 8 --mem=48G -t 60 -o logs/repro-%j.out scripts/repro_run.sh <cluster> <tag> <study> [VAR=value ...]
#   RG:            bash -lc 'sbatch -p rg-nextgen-hpc --exclude=... -c 8 --mem=48G -t 60 -o logs/repro-%j.out scripts/repro_run.sh <cluster> <tag> <study> [VAR=value ...]'
# study: vision | vision_dry | vnc | vnc_dry | hb | hb_dry | hb_dry_disjoint.  Extra VAR=value pairs are exported (e.g. FLYALIGN_VIS_DRA=1, REPRO_THREADS=1).
# A data path is overridden by passing the FLYALIGN_ variable itself (e.g. FLYALIGN_HB_RAW=...); REPRO_HB_RAW works only when set in the environment.
set -u
cd "${SLURM_SUBMIT_DIR:-.}"; REPO=$PWD; CL=${1:?cluster}; TAG=${2:?tag}; ST=${3:?study}; shift 3
set -a; source cluster/site.env; set +a; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model" FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official FLYALIGN_BANC_RAW="$DATA/banc_raw" FLYALIGN_HB_RAW="${REPRO_HB_RAW:-$DATA/hemibrain_raw}"
for kv in "$@"; do export "$kv"; done
T=${REPRO_THREADS:-8}; export OMP_NUM_THREADS=$T MKL_NUM_THREADS=$T OPENBLAS_NUM_THREADS=$T
RUN=$(mktemp -d "${REPRO_TMP:-${SCRATCH:-/tmp}}/repro_${TAG}_XXXX"); mkdir -p "$RUN/results"
cp -r src scripts "$RUN/"; cp -r results/sideflip "$RUN/results/"
case $ST in vision*) cp -r results/vision "$RUN/results/" ;; vnc*) cp -r results/vnc "$RUN/results/" ;; hb*) cp -r results/hemibrain "$RUN/results/" ;; esac
cd "$RUN"; export PYTHONPATH="$RUN/src:$RUN/scripts"; D=$REPO/results/repro/$CL; mkdir -p "$D"
PY=python; [ -n "${REPRO_FIT_PROFILE:-}" ] && PY="python scripts/repro_fitcheck.py" && export REPRO_FIT_PROFILE=$D/$TAG.fit.json   # part 3: fit profile (and REPRO_FIT_RANK)
echo "== $CL $TAG $ST on $(hostname) $(date +%T) threads=$T extra: $*"
case $ST in
  vision)          FLYALIGN_XA_CLASSES=visual FLYALIGN_XA_RES=results/vision/rule1 FLYALIGN_SENSORY_SIGN=1 $PY scripts/vision_analyze.py && R=results/vision/results.json ;;
  vision_dry)      FLYALIGN_XA_CLASSES=visual FLYALIGN_XA_RES=results/vision/rule1 FLYALIGN_SENSORY_SIGN=1 $PY scripts/vision_analyze.py --dry && R=results/vision/dry_results.json ;;
  vnc)             $PY scripts/vnc_analyze.py && R=results/vnc/results.json ;;
  vnc_dry)         $PY scripts/vnc_analyze.py --dry && R=results/vnc/dry/results.json ;;
  hb)              FLYALIGN_HB_DRIVEN=results/hemibrain/driven_types.json $PY scripts/hb_analyze.py --out results/hemibrain/analysis && R=results/hemibrain/analysis/results.json ;;
  hb_dry)          FLYALIGN_HB_DRIVEN=results/hemibrain/driven_types.json $PY scripts/hb_analyze.py --dry --out results/hemibrain/analysis_dry && R=results/hemibrain/analysis_dry/results.json ;;
  hb_dry_disjoint) FLYALIGN_HB_DRIVEN=results/hemibrain/driven_types.json $PY scripts/hb_analyze.py --dry --disjoint --out results/hemibrain/analysis_dry_disjoint && R=results/hemibrain/analysis_dry_disjoint/results.json ;;
  *) echo "unknown study $ST"; exit 2 ;;
esac || { echo "FAILED $TAG"; exit 1; }
cp "$R" "$D/$TAG.json"; python scripts/repro_env.py --out "$D/$TAG.env.json" > /dev/null
cd "$REPO"; rm -rf "$RUN"; echo "== done $TAG $(date +%T)"
