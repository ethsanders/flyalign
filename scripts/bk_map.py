"""Cell-type mapping for docs/analysis_plan_baker.md: recorded split-GAL4 line -> Baker et al. cell class -> FlyWire
v783 neurons -> FlyWire cell types -> male CNS neurons.  Uses only the paper's supplement (Table S2 text, Table S3
workbook), the FlyWire v783 annotations (Schlegel et al. 2024) and the line key / fly count of the recorded file.
No response value is read.
  python -I scripts/bk_map.py --s2 s1.txt --s3 mmc2.xlsx --mat psn.mat --annot TSV --out results/baker
-> <out>/mapping.json, <out>/mapping_neurons.csv

Rule (frozen in the plan):
 1. Line -> class: Table S2; the class is the first name given (before ' /' or ' ['), e.g. 'B1 [S7,S12] / aPN1' -> B1.
 2. Class -> reconstructions: Table S3 rows named <class>_<side><k>, or <class>-<subtype>_... (B1-1..B1-u, WED-VLP-1/2).
 3. Reconstruction -> v783 root: the Table S3 'contact analysis' root (v274) if it is a v783 root, else the
    'synaptic connectivity' root (v11) if it is, else the unique annotated v783 soma within 2 um of the Table S3
    coordinate (which is a soma position: checked on the reconstructions whose root survived), and only if the
    second-nearest soma is at least 4 um away and the root is not already taken.  Otherwise unmapped.
 4. Verification against FlyWire annotations: the v783 cell_type and super_class of every mapped neuron are listed;
    the soma rule is scored against the surviving roots (it must agree on at least 95 % of them, else it is not used)."""
import argparse, json, re
from pathlib import Path
import numpy as np, pandas as pd, openpyxl, scipy.io as sio
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser(); ap.add_argument('--s2', required=True); ap.add_argument('--s3', required=True); ap.add_argument('--mat', required=True)
ap.add_argument('--annot', required=True); ap.add_argument('--out', default='results/baker'); a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

# 1. Table S2 (text extracted from the supplement PDF): 'SSnnnnn <name ...>' possibly wrapped onto the next line
txt = open(a.s2, encoding='utf-8').read(); s2 = {}
for m in re.finditer(r'^(SS\d{5})\s+(.+)$', txt, re.M):
    s2[m.group(1)] = re.split(r'\s+/|/\s+|/$|\s*\[', m.group(2).strip())[0].strip()
d = sio.loadmat(a.mat, squeeze_me=True); key = [str(x) for x in np.atleast_1d(d['splitGAL4_lineKey'])]
ids = np.asarray(d['meanResponses_celltypeID']).ravel().astype(int); flies = {key[i - 1]: int((ids == i).sum()) for i in range(1, len(key) + 1)}

# 2-3. Table S3 and v783 roots
ws = openpyxl.load_workbook(a.s3, read_only=True, data_only=True).worksheets[0]; rows = list(ws.iter_rows(values_only=True))[1:]
s3 = pd.DataFrame([dict(name=str(r[0]).strip(), xyz=[int(v) for v in re.findall(r'-?\d+', str(r[1]))], r11=str(r[2]).strip(), r274=str(r[3]).strip()) for r in rows if r[0]])
t = pd.read_csv(a.annot, sep='\t', dtype=str, low_memory=False); nm = np.array([4, 4, 40.0])
som = t[['soma_x', 'soma_y', 'soma_z']].apply(pd.to_numeric, errors='coerce').values * nm; ok = np.isfinite(som).all(1); okr = np.flatnonzero(ok); tree = cKDTree(som[ok])
v783 = set(t['root_id']); row_of = pd.Series(np.arange(len(t)), index=t['root_id'])


def soma_match(xyz):
    p = np.array(xyz, float) * nm; dd, jj = tree.query(p, k=2)
    return (t['root_id'].iat[okr[jj[0]]], float(dd[0]) / 1000, float(dd[1]) / 1000)


val = []                                                                       # soma rule against surviving roots
for _, r in s3.iterrows():
    sv = r.r274 if r.r274 in v783 else (r.r11 if r.r11 in v783 else None)
    if sv is not None and len(r.xyz) == 3:
        rt, d1, d2 = soma_match(r.xyz)
        if d1 <= 2 and d2 >= 4: val.append(rt == sv)
soma_ok = len(val) > 0 and np.mean(val) >= 0.95
taken = set(); recs = []
for stage in ('root', 'soma'):
    for i, r in s3.iterrows():
        if stage == 'root':
            rt = r.r274 if r.r274 in v783 else (r.r11 if r.r11 in v783 else None); how = 'root_v274' if r.r274 in v783 else ('root_v11' if rt else None)
            if rt: taken.add(rt); recs.append(dict(i=i, root=rt, how=how))
        elif not any(x['i'] == i for x in recs):
            rt, d1, d2 = soma_match(r.xyz) if len(r.xyz) == 3 else (None, np.inf, 0)
            if soma_ok and d1 <= 2 and d2 >= 4 and rt not in taken: taken.add(rt); recs.append(dict(i=i, root=rt, how='soma', soma_um=round(d1, 2)))
            else: recs.append(dict(i=i, root=None, how='unmapped'))
recs = {x['i']: x for x in recs}
s3['root783'] = [recs[i]['root'] for i in s3.index]; s3['how'] = [recs[i]['how'] for i in s3.index]
for c in ('cell_type', 'hemibrain_type', 'super_class', 'side'):
    s3[c] = [t[c].iat[row_of[r]] if isinstance(r, str) else None for r in s3['root783']]

# class membership
def members(cls):
    k = s3['name'].str.match(re.escape(cls) + r'(-[^_]+)?_[LR]\d*$')
    return s3[k]

classes = []
for ln in key:
    c = s2.get(ln); mem = members(c) if c else s3.iloc[:0]
    mm = mem[mem.root783.notna()]
    fts = sorted(set(mm['cell_type'].dropna()) - {''}); n_type = int(t['cell_type'].isin(fts).sum())
    classes.append(dict(line=ln, cls=c, flies=flies[ln], reconstructions=int(len(mem)), mapped=int(len(mm)), by=mm['how'].value_counts().to_dict(),
                        flywire_neurons_of_these_types=n_type, type_purity=None if not n_type else round(int(mm['cell_type'].isin(fts).sum()) / n_type, 3),
                        flywire_cell_types=mm['cell_type'].fillna('').value_counts().to_dict(), super_class=mm['super_class'].fillna('').value_counts().to_dict(),
                        roots=sorted(mm['root783'].tolist())))
res = dict(note='metadata and anatomy only; no response value was read', soma_rule_validation=dict(n=len(val), agree=int(np.sum(val)), used=bool(soma_ok)),
           s3_reconstructions=int(len(s3)), s3_mapped=int(s3.root783.notna().sum()), s3_by=s3['how'].value_counts().to_dict(), table_s2_lines=len(s2), classes=classes)
json.dump(res, open(out / 'mapping.json', 'w'), indent=1)
s3.drop(columns=['xyz']).to_csv(out / 'mapping_neurons.csv', index=False, lineterminator='\n')
print(json.dumps({k: v for k, v in res.items() if k != 'classes'}))
for c in classes: print(c['line'], c['cls'], 'flies', c['flies'], 'rec', c['reconstructions'], 'mapped', c['mapped'], 'types', len(c['flywire_cell_types']), 'type-set', c['flywire_neurons_of_these_types'], 'purity', c['type_purity'], c['super_class'])
