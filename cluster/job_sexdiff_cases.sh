#!/bin/bash
# Case checks of female-versus-male differences against recordings (docs/analysis_plan_sexdiff_cases.md).  CPU only.
# Run from the repository root (a worktree of the branch) on a node that sees the data:
#   bash cluster/job_sexdiff_cases.sh match|all      (RG: sbatch -p rg-nextgen-hpc -w flubber6 -c 2 --mem=64G -t 60 ...)
set -u
source cluster/site.env; source "$VENV/bin/activate"
export FLYALIGN_FW_DATA=$DATA/Drosophila_brain_model FLYALIGN_FW_ANNOT=$DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv
export FLYALIGN_MALE=$DATA/malecns_prebuilt FLYALIGN_MALE_RAW=$DATA/malecns_raw FLYALIGN_MALE_SOURCE=official
export PYTHONPATH="$PWD/src:${PYTHONPATH:-}"
python scripts/sexdiff_cases.py --stage "${1:?usage: job_sexdiff_cases.sh match|all}" || { echo "SEXDIFF_CASES FAILED"; exit 1; }
