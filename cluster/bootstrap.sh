#!/usr/bin/env bash
# One-time setup on the cluster login node: environment and data.  Safe to re-run.
set -euo pipefail
cd "$(dirname "$0")/.."; source cluster/site.env
python3 -m venv "$VENV"; source "$VENV/bin/activate"
pip install -q --upgrade pip
pip install -q torch numpy scipy pandas pyarrow pytest
pip install -q -e . --no-deps
mkdir -p "$DATA"/{malecns_raw,malecns_prebuilt} logs
[ -d "$DATA/Drosophila_brain_model" ] || git clone --depth 1 https://github.com/philshiu/Drosophila_brain_model "$DATA/Drosophila_brain_model"
[ -d "$DATA/flywire_annotations" ]   || git clone --depth 1 https://github.com/flyconnectome/flywire_annotations "$DATA/flywire_annotations"
B=https://github.com/joshuabradley012/brainfly/releases/download/brain-v2
for f in brain.npz weights.npz; do [ -f "$DATA/malecns_prebuilt/$f" ] || curl -L --fail -o "$DATA/malecns_prebuilt/$f" "$B/$f"; done
F=https://storage.googleapis.com/flyem-male-cns/v1.0/connectome-data/flat-connectome
for f in body-annotations-male-cns-v1.0-minconf-0.5.feather body-neurotransmitters-male-cns-v1.0.feather connectome-weights-male-cns-v1.0-minconf-0.5.feather; do
  [ -f "$DATA/malecns_raw/$f" ] || curl -L --fail -C - -o "$DATA/malecns_raw/$f" "$F/$f"
done
sha256sum -c cluster/checksums.sha256
python - <<'PY'
import torch; print('torch', torch.__version__, '| cuda available on this node:', torch.cuda.is_available())
PY
echo "bootstrap finished.  Next: edit cluster/site.env, then  bash cluster/submit.sh validate"
