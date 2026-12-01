#!/usr/bin/env bash
# Site addition (2026-12-01): the data are on node-local scratch, so the comparison of the male brain used so far
# with the official files runs as a job on that node (no GPU needed).  Prints the columns of the official files
# first, so that a wrong column name in malecns_from_official.py can be seen in the same log.
set -uo pipefail
source "$VENV/bin/activate"
python - <<'PY'
import os, glob, pyarrow.feather as feather
for f in sorted(glob.glob(os.path.join(os.environ['DATA'], 'malecns_raw', '*.feather'))):
    t = feather.read_table(f, memory_map=True)
    print(os.path.basename(f), '|', t.num_rows, 'rows'); print('   columns:', ', '.join(f'{c.name}:{c.type}' for c in t.schema))
PY
python cluster/malecns_from_official.py --raw "$DATA/malecns_raw" --prebuilt "$DATA/malecns_prebuilt" --detail results/malecns_official
echo "malecns_from_official.py exit code: $?"
