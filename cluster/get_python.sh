#!/usr/bin/env bash
# Site addition (university cluster, 2026-12-01).  The RHEL 9 nodes ship only Python 3.9; the project needs >= 3.10 and
# the reference results were made with 3.13.  This installs a standalone CPython 3.13 under $SCRATCH with uv.
# Run on the compute node that owns $SCRATCH (bash cluster/submit.sh bootstrap does), not on the login node.
# Safe to re-run.
set -euo pipefail
cd "$(dirname "$0")/.."; source cluster/site.env
mkdir -p "$SCRATCH"
if [ ! -x "$SCRATCH/.uvboot/bin/uv" ]; then
  python3 -m venv "$SCRATCH/.uvboot"
  "$SCRATCH/.uvboot/bin/pip" install -q --no-cache-dir uv
fi
# everything uv writes stays under $SCRATCH; nothing goes into ~/.local
export UV_PYTHON_INSTALL_DIR="$SCRATCH/python" UV_CACHE_DIR="$SCRATCH/uv-cache" UV_PYTHON_BIN_DIR="$SCRATCH/bin" UV_PYTHON_INSTALL_BIN=0
"$SCRATCH/.uvboot/bin/uv" --version
"$SCRATCH/.uvboot/bin/uv" python install 3.13
P="$(ls "$SCRATCH"/python/cpython-3.13*/bin/python3.13 | tail -n 1)"
echo "python for the venv: $P ($("$P" --version))"
