#!/usr/bin/env bash
# docs/analysis_plan_sidefix.md, rule 2: every analysis built on the male side labels, rerun with
# FLYALIGN_MALE_SIDE_RULE=wiring_matched, in a copy of the repository (~/flyalign_sf) so that the published results stay
# in place for comparison.  Same simulations (copied), analysis only.  Submit from inside ~/flyalign_sf:
#   sbatch -p general --nodelist=$CPU_NODE -c 16 --mem=96G -t 600 -o logs/sfall-%j.out cluster/job_sidefix_all.sh
set -u
cd "${SLURM_SUBMIT_DIR:-.}"; set -a; source cluster/site.env; set +a; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
export FLYALIGN_MALE_SIDE_RULE=wiring_matched CPU_NODE=nvidia-l40s GPU_REQUEST=gpu:l40s:1
case "$(pwd)" in *flyalign_sf*) ;; *) echo "refusing to run outside ~/flyalign_sf"; exit 2 ;; esac
ONLY="${1:-}"
st() { if [ -n "$ONLY" ] && ! echo " $ONLY " | grep -q " $1 "; then return; fi; echo "== $1 $(date +%T)"; shift; "$@" > logs/sf_stage.log 2>&1; r=$?; tail -n 4 logs/sf_stage.log | cut -c1-300; [ $r = 0 ] && echo "   ok" || echo "   FAILED ($r)"; cp logs/sf_stage.log "logs/sf_$(date +%s).log"; }
O=results/crossanimal_official
export OMP_NUM_THREADS=16 MKL_NUM_THREADS=16 OPENBLAS_NUM_THREADS=16
st main       python scripts/xa_analyze.py --res $O
st mismatchA  python scripts/xa_analyze.py --res ${O}_mismatch_A
st mismatchB  python scripts/xa_analyze.py --res ${O}_mismatch_B
st controls   bash cluster/job_controls.sh
st baselines  bash cluster/job_baselines.sbatch analyze
st baselinesR bash cluster/job_baselines.sbatch report
st learners   bash cluster/job_learners.sbatch analyze
st learnersR  bash cluster/job_learners.sbatch report
st modelclass bash cluster/job_modelclass.sbatch analyze
st modelclassR bash cluster/job_modelclass.sbatch report
st replib     bash cluster/job_replib.sbatch analyze
st calib      bash cluster/job_calib.sbatch analyze
st calibR     bash cluster/job_calib.sbatch report
st syndet     bash cluster/job_syndet.sbatch analyze
st change     bash cluster/job_change.sbatch analyze
st shuffle    bash cluster/job_shuffle.sbatch analyze
st coarse     bash cluster/job_coarse.sbatch analyze
st coarseR    python scripts/xa_coarse_report.py
st sexpred    bash cluster/job_sexpred.sbatch analyze
st sexpredR   python scripts/xa_sexpred_report.py
echo "SIDEFIX ALL DONE"
