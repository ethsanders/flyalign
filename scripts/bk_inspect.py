"""Metadata inspection for the Baker et al. 2022 test (docs/analysis_plan_baker.md), run BEFORE the plan is frozen.
  python -I scripts/bk_inspect.py --mat DIR --s3 FILE.xlsx --annot TSV --out results/baker/structure.json
Reads ONLY: variable names, shapes and dtypes; the cell-type ID per fly and the line key (labels); the stimulus
on/off vector and imaging rate; Table S3 of the paper (anatomy: names and FlyWire root IDs); FlyWire annotation
labels.  It never reads, summarises or prints a response value (the meanResponses_* arrays are only shaped).
The downloaded files are untrusted data: read in place with scipy/openpyxl, nothing in them is executed."""
import argparse, json, re
from pathlib import Path
import numpy as np, scipy.io as sio

ap = argparse.ArgumentParser(); ap.add_argument('--mat', required=True); ap.add_argument('--s3', required=True); ap.add_argument('--annot', required=True)
ap.add_argument('--out', default='results/baker/structure.json'); a = ap.parse_args()


def strs(v):
    """Flatten a MATLAB char/cell array into a list of python strings."""
    v = np.asarray(v, dtype=object).ravel(); out = []
    for x in v:
        if isinstance(x, str): out.append(x)
        elif isinstance(x, np.ndarray) and x.dtype.kind in 'US': out.append(''.join(np.asarray(x).ravel().tolist()) if x.dtype.kind == 'U' and x.size > 1 and all(len(c) == 1 for c in x.ravel()) else ' '.join(map(str, x.ravel())))
        elif isinstance(x, np.ndarray) and x.dtype == object: out.extend(strs(x))
        else: out.append(str(x))
    return out


res = dict(note='metadata only; no response value was read'); mats = {}
for f in sorted(Path(a.mat).glob('*.mat')):
    d = sio.loadmat(f, squeeze_me=False); info = {}
    for k, v in d.items():
        if k.startswith('__'): continue
        e = dict(type=type(v).__name__, shape=list(np.shape(v)), dtype=str(getattr(v, 'dtype', '')))
        if k.startswith('meanResponses') and 'celltypeID' not in k:
            info[k] = e; continue                                   # response arrays: shape only
        if 'celltypeID' in k:
            ids, cnt = np.unique(np.asarray(v).ravel(), return_counts=True); e['flies_per_id'] = {str(int(i)): int(c) for i, c in zip(ids, cnt)}
        elif k == 'stimON':
            s = np.asarray(v).ravel(); e['n_on'] = int((s > 0).sum()); e['first_on'] = int(np.argmax(s > 0)); e['last_on'] = int(len(s) - 1 - np.argmax(s[::-1] > 0))
        elif k == 'Fs_Hz':
            e['value'] = float(np.asarray(v).ravel()[0])
        elif 'lineKey' in k:
            e['raw_repr'] = repr(v)[:4000]
        info[k] = e
    mats[f.name] = info
res['mat'] = mats

# ---- Table S3 (anatomy, from the publisher's supplement) --------------------------------------------------------
import openpyxl
wb = openpyxl.load_workbook(a.s3, read_only=True, data_only=True); s3 = {}
for ws in wb.worksheets:
    rows = [[None if c is None else str(c) for c in r] for r in ws.iter_rows(values_only=True)]
    s3[ws.title] = dict(n_rows=len(rows), rows=rows)
res['table_s3'] = s3

# ---- FlyWire v783 annotation labels (Schlegel et al. 2024 supplemental file 1) -----------------------------------
import pandas as pd
t = pd.read_csv(a.annot, sep='\t', dtype=str, low_memory=False); res['annot_columns'] = list(t.columns)
pat = re.compile(r'(_pr\d|^A2|^B1|^B2|WED-?VLP|^WV)', re.I); hit = {}
for c in [c for c in t.columns if 'type' in c.lower() or 'name' in c.lower()]:
    vc = t[c].dropna(); vc = vc[vc.str.contains(pat)].value_counts(); hit[c] = {k: int(v) for k, v in vc.items()}
res['annot_matching_labels'] = hit
Path(a.out).parent.mkdir(parents=True, exist_ok=True); json.dump(res, open(a.out, 'w'), indent=1); print('written', a.out)
