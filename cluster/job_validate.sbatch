#!/usr/bin/env bash
set -uo pipefail
source "$VENV/bin/activate"; nvidia-smi; ok=1
A="--fw-data $DATA/Drosophila_brain_model --fw-annot $DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv --male $DATA/malecns_prebuilt"
echo "== 1. unit tests on the GPU"; FLYALIGN_DEVICE=cuda python -m pytest tests/test_sim_torch.py -q || ok=0
echo "== 2. whole-brain spike counts against the NumPy reference (pilot, all four instances)"
for b in flywire male; do for s in left right; do
  python scripts/gpu_run.py $A --brain $b --side $s --stage pilot --device cuda --batch 52 --out results/validate_gpu/run1 --check results/crossanimal || ok=0
done; done
echo "== 3. run-to-run reproducibility"
python scripts/gpu_run.py $A --brain male --side left --stage pilot --device cuda --batch 52 --out results/validate_gpu/run2 || ok=0
python - <<'PY' || ok=0
import scipy.sparse as sp, sys
a = sp.load_npz('results/validate_gpu/run1/pilot_male_left.npz'); b = sp.load_npz('results/validate_gpu/run2/pilot_male_left.npz')
d = (a != b).nnz; print('entries differing between two GPU runs:', d); sys.exit(1 if d else 0)
PY
[ $ok = 1 ] && echo "VALIDATION PASSED" || echo "VALIDATION FAILED"
