#!/usr/bin/env bash
set -euo pipefail
source "$VENV/bin/activate"; nvidia-smi
A="--fw-data $DATA/Drosophila_brain_model --fw-annot $DATA/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv --male $DATA/malecns_prebuilt"
for b in flywire male; do for B in 16 64 256; do
  python scripts/gpu_run.py $A --brain $b --side left --stage mix --limit $((B / 2)) --batch $B --device cuda --out results/benchmark_gpu/${b}_B$B
done; done
python - <<'PY'
import json, glob
rows = [{k: m[k] for k in ('brain', 'batch', 'device_name', 'delivery', 'step_loop_s', 'instances_per_s')} for m in (json.load(open(f)) for f in sorted(glob.glob('results/benchmark_gpu/*/meta_*.json')))]
json.dump(rows, open('results/benchmark_gpu.json', 'w'), indent=1); print(json.dumps(rows, indent=1))
PY
