#!/usr/bin/env bash
# One-time setup: environment and data.  Safe to re-run.
# Where $VENV and $DATA are node-local (see site.env) it must run on that node:  bash cluster/submit.sh bootstrap
set -euo pipefail
cd "$(dirname "$0")/.."; source cluster/site.env; ROOT="$PWD"
PY="${PYTHON:-python3}"
"$PY" -c 'import sys; sys.exit(sys.version_info < (3, 10))' || { echo "need Python >= 3.10, got '$("$PY" --version 2>&1)'; see cluster/get_python.sh"; exit 1; }
"$PY" -m venv "$VENV"; source "$VENV/bin/activate"
pip install -q --upgrade pip
# numpy, scipy, pandas, pyarrow and pytest are held to the versions the reference results were made with
pip install -q torch numpy scipy pandas pyarrow pytest -c requirements-lock.txt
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
# the paths in checksums.sha256 start with data/, so check from the directory that holds $DATA
(cd "$DATA/.." && sha256sum -c "$ROOT/cluster/checksums.sha256")
python - <<'PY'
import sys, torch, numpy, scipy, pandas, pyarrow
print('python', sys.version.split()[0], '| torch', torch.__version__, '| cuda build', torch.version.cuda, '| cuda available on this node:', torch.cuda.is_available())
print('numpy', numpy.__version__, '| scipy', scipy.__version__, '| pandas', pandas.__version__, '| pyarrow', pyarrow.__version__)
PY
echo "bootstrap finished.  Next: bash cluster/submit.sh validate"
