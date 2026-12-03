#!/usr/bin/env bash
# docs/analysis_plan_modalities.md on the cluster: the two-connectome study on another set of sensory classes.
# Needs MOD_NAME (results folder results/modalities_<name>) and MOD_CLASSES (comma-separated FlyWire sensory classes)
# in the environment.  Argument 1 is the stage:
#   sim     : pilot of every candidate channel in both brains and sides, library by the pilot rule, mixtures (one GPU)
#   analyze : scripts/xa_analyze.py, then scripts/xa_controls.py on the new library, then the report (no GPU)
#   all     : sim, then analyze
set -uo pipefail
source "$VENV/bin/activate"
: "${MOD_NAME:?set MOD_NAME}" "${MOD_CLASSES:?set MOD_CLASSES}"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
export FLYALIGN_XA_CLASSES="$MOD_CLASSES" FLYALIGN_XA_RES="results/modalities_$MOD_NAME"
NEW=$FLYALIGN_XA_RES; G="python scripts/gpu_run.py --device cuda --batch 128 --male-source official"
sim() {
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader; mkdir -p $NEW
  [ -e $NEW/library.json ] && { echo "a library already exists in $NEW; not running the pilot again"; return 1; }
  for b in flywire male; do for s in left right; do $G --brain $b --side $s --stage pilot --out $NEW | tail -n 1 || { echo "PILOT FAILED ($b $s)"; return 1; }; done; done
  python scripts/xa_library.py || { echo "LIBRARY FAILED"; return 1; }
  for b in flywire male; do for s in left right; do $G --brain $b --side $s --stage mix --lib $NEW/library.json --out $NEW | tail -n 1 || { echo "MIX FAILED ($b $s)"; return 1; }; done; done
  echo "SIM DONE"
}
analyze() {
  export OMP_NUM_THREADS=16 MKL_NUM_THREADS=16 OPENBLAS_NUM_THREADS=16
  python scripts/xa_analyze.py --res $NEW > $NEW/analyze.log 2>&1 || { echo "ANALYZE FAILED"; tail -n 15 $NEW/analyze.log; return 1; }
  mkdir -p $NEW/controls
  python scripts/xa_controls.py --res $NEW --out $NEW/controls > $NEW/controls/analyze.log 2>&1 || { echo "CONTROLS FAILED"; tail -n 15 $NEW/controls/analyze.log; return 1; }
  tail -n 1 $NEW/controls/analyze.log
  python scripts/xa_controls_report.py --res $NEW/controls --out docs/modalities_${MOD_NAME}_results.md --plan docs/analysis_plan_modalities.md \
    --title "The two-connectome result on $MOD_CLASSES channels (FlyWire and male CNS)"
}
dose() {   # EXPLORATORY (docs/exploratory_olfactory_dose.md): single channels only, no library, no comparison between connectomes
  nvidia-smi --query-gpu=name,driver_version --format=csv,noheader; D=${NEW}_dose; mkdir -p $D
  for r in 50 25 12.5 6.25; do for b in flywire male; do for s in left right; do
    [ -e $D/r$r/pilot_${b}_$s.json ] || $G --brain $b --side $s --stage pilot --pilot-rate $r --out $D/r$r | tail -n 1 || { echo "DOSE PILOT FAILED ($r $b $s)"; return 1; }
  done; done; done
  python scripts/mod_pilot_look.py --dirs $NEW $D/r50 $D/r25 $D/r12.5 $D/r6.25 > $D/look.log 2>&1 || { echo "LOOK FAILED"; tail -n 15 $D/look.log; return 1; }
  echo "DOSE SCAN DONE"
  # the same 100 Hz pilot with the guard ten times higher: does the activity level off or keep growing?  Left side only.
  for b in flywire male; do $G --brain $b --side left --stage pilot --guard 20000 --out $D/r100_guard20000 | tail -n 1 || { echo "HIGH-GUARD PILOT FAILED ($b)"; return 1; }; done
  python scripts/mod_pilot_look.py --dirs $D/r100_guard20000 > $D/look_guard20000.log 2>&1 || { echo "LOOK (high guard) FAILED"; tail -n 15 $D/look_guard20000.log; return 1; }
  echo "DOSE DONE"
}
case "${1:-}" in
dose)    dose ;;
sim)     sim ;;
analyze) analyze ;;
all)     sim && analyze ;;
*) echo "usage: MOD_NAME=<name> MOD_CLASSES=<classes> job_modalities.sbatch sim | analyze | all"; exit 2 ;;
esac
