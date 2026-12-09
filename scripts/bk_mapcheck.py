"""Pre-plan check of how Baker et al. Table S3 reconstructions map to FlyWire v783 (no recording is read).
  python -I scripts/bk_mapcheck.py --s3 mmc2.xlsx --annot TSV --out results/baker/mapcheck.json
For each reconstruction: is its Table S3 root ID (either column) a v783 root?  How far is its Table S3 coordinate
from that root's annotated soma and position point?  Nearest v783 soma to the coordinate, and its distance."""
import argparse, json, re
from pathlib import Path
import numpy as np, pandas as pd, openpyxl
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser(); ap.add_argument('--s3', required=True); ap.add_argument('--annot', required=True); ap.add_argument('--out', required=True); a = ap.parse_args()
ws = openpyxl.load_workbook(a.s3, read_only=True, data_only=True).worksheets[0]; rows = list(ws.iter_rows(values_only=True))[1:]
s3 = pd.DataFrame([dict(name=str(r[0]).strip(), xyz=[int(v) for v in re.findall(r'-?\d+', str(r[1]))], root_syn=str(r[2]).strip(), root_con=str(r[3]).strip()) for r in rows if r[0]])
s3['cls'] = s3['name'].str.replace(r'_[LR]\d*$', '', regex=True)
t = pd.read_csv(a.annot, sep='\t', dtype=str, low_memory=False)
for c in ('pos_x', 'pos_y', 'pos_z', 'soma_x', 'soma_y', 'soma_z'): t[c] = pd.to_numeric(t[c], errors='coerce')
nm = np.array([4, 4, 40.0])                                                    # FlyWire voxel size, nm
idx = pd.Series(np.arange(len(t)), index=t['root_id'])
som = t[['soma_x', 'soma_y', 'soma_z']].values * nm; ok = np.isfinite(som).all(1); tree = cKDTree(som[ok]); okr = np.flatnonzero(ok)
pos = t[['pos_x', 'pos_y', 'pos_z']].values * nm; okp = np.isfinite(pos).all(1); treep = cKDTree(pos[okp]); okpr = np.flatnonzero(okp)
out = []
for _, r in s3.iterrows():
    p = np.array(r.xyz, float) * nm if len(r.xyz) == 3 else np.full(3, np.nan)
    e = dict(name=r['name'], cls=r['cls'], root_syn_in_783=r.root_syn in idx.index, root_con_in_783=r.root_con in idx.index)
    for k in ('root_syn', 'root_con'):
        if r[k] in idx.index:
            i = idx[r[k]]; e[f'{k}_soma_dist_um'] = None if not ok[i] else round(float(np.linalg.norm(som[i] - p)) / 1000, 2); e[f'{k}_pos_dist_um'] = None if not okp[i] else round(float(np.linalg.norm(pos[i] - p)) / 1000, 2)
    if np.isfinite(p).all():
        d, j = tree.query(p); e['nearest_soma_root'] = t['root_id'].iat[okr[j]]; e['nearest_soma_um'] = round(float(d) / 1000, 2)
        d2, j2 = tree.query(p, k=2); e['second_soma_um'] = round(float(d2[1]) / 1000, 2)
        d, j = treep.query(p); e['nearest_pos_root'] = t['root_id'].iat[okpr[j]]; e['nearest_pos_um'] = round(float(d) / 1000, 2)
    out.append(e)
o = pd.DataFrame(out)
summ = dict(n=len(o), classes=int(o['cls'].nunique()), root_syn_in_783=int(o.root_syn_in_783.sum()), root_con_in_783=int(o.root_con_in_783.sum()),
            either_in_783=int((o.root_syn_in_783 | o.root_con_in_783).sum()),
            matched_soma_dist_um_quantiles=o['root_syn_soma_dist_um'].dropna().quantile([.1, .5, .9]).round(2).tolist() if 'root_syn_soma_dist_um' in o else None,
            matched_pos_dist_um_quantiles=o['root_syn_pos_dist_um'].dropna().quantile([.1, .5, .9]).round(2).tolist() if 'root_syn_pos_dist_um' in o else None,
            matched_nearest_soma_is_same_root=int(((o.nearest_soma_root == s3.root_syn) & o.root_syn_in_783).sum()),
            nearest_soma_um_quantiles=o['nearest_soma_um'].quantile([.1, .5, .9]).round(2).tolist(), per_class=o.groupby('cls').size().to_dict())
Path(a.out).parent.mkdir(parents=True, exist_ok=True); json.dump(dict(summary=summ, rows=out), open(a.out, 'w'), indent=1); print(json.dumps(summ, indent=0))
