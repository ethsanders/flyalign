"""VNC study (stream C), testability pilot, annotations only (no simulation, no activity): what the male CNS v1.0 and
BANC v888 annotation tables offer for a nerve-cord build.  Prints columns, value counts of the columns that define
region, class and type.  Exploratory; writes results/vnc/inspect_columns.json."""
import json, os
from pathlib import Path
import pandas as pd, pyarrow.feather as feather
MR = Path(os.environ['FLYALIGN_MALE_RAW']); BR = Path(os.environ['FLYALIGN_BANC_RAW']); out = Path('results/vnc'); out.mkdir(parents=True, exist_ok=True)
ma = feather.read_table(MR / 'body-annotations-male-cns-v1.0-minconf-0.5.feather').to_pandas()
bm = feather.read_table(BR / 'banc_888_meta.feather').to_pandas()
R = dict(male_columns=list(ma.columns), banc_columns=list(bm.columns))
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 300)
print('MALE columns', list(ma.columns)); print('BANC columns', list(bm.columns))
for c in ('superclass', 'class', 'somaNeuromere', 'rootSide', 'somaSide', 'status', 'subclass', 'modality', 'origin', 'entryNerve', 'exitNerve'):
    if c in ma.columns:
        v = ma[c].fillna('<NA>').astype(str).value_counts(); print('\nMALE', c, len(v)); print(v.head(60).to_string()); R[f'male_{c}'] = v.head(200).to_dict()
for c in ('super_class', 'cell_class', 'cell_sub_class', 'region', 'side', 'nerve', 'neuromere', 'flow', 'origin'):
    if c in bm.columns:
        v = bm[c].fillna('<NA>').astype(str).value_counts(); print('\nBANC', c, len(v)); print(v.head(60).to_string()); R[f'banc_{c}'] = v.head(200).to_dict()
json.dump(R, open(out / 'inspect_columns.json', 'w'), indent=1, default=str)
