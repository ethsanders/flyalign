#!/usr/bin/env bash
# docs/analysis_plan_revision2_controls.md on <cluster-login-host> (CPU only; the data live on nvidia-l40s).
#   sbatch -p general --nodelist=nvidia-l40s -c 8 --mem=64G -t 2:00:00 -J r2c_<study> -o logs/r2c-%x-%j.out cluster/job_r2c.sh <study> [--dry] [--only ...]
#   studies: main replib calib mismatch modelclass central syndet;  then: bash cluster/job_r2c.sh --merge (login node is fine: json only)
set -uo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"
set -a; source cluster/site.env; set +a; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA="$DATA/Drosophila_brain_model"
export FLYALIGN_FW_ANNOT="$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv"
export FLYALIGN_MALE="$DATA/malecns_prebuilt" FLYALIGN_MALE_RAW="$DATA/malecns_raw" FLYALIGN_MALE_SOURCE=official
export FLYALIGN_CODEX="$DATA/codex_fafb_783" OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
if [ "${1:-}" = --merge ]; then python scripts/r2c_analyze.py --merge; exit; fi
study=$1; shift
[ "$study" = central ] && export FLYALIGN_XA_DRIVEN=results/central/driven_types.json
python scripts/r2c_analyze.py --study "$study" "$@" && echo "R2C DONE $study"
