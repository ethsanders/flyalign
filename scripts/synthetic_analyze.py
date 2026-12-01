"""Synthetic individuals vs the original brain (docs/analysis_plan_wiring.md, part 2).
Cell-type response patterns to single-channel stimuli on the left side: original (results/twins) against
each synthetic individual (results/synthetic), for the stimuli of the hemisphere figure.
-> results/synthetic/synthetic_results.json"""
import json, itertools
from pathlib import Path
import numpy as np, scipy.sparse as sp, pandas as pd
from flyalign import Connectome
from flyalign.annotations import Annotations
D = '/home/claude/ref/Drosophila_brain_model'
con = Connectome.from_shiu_files(f'{D}/Completeness_783.csv', f'{D}/Connectivity_783.parquet')
ann = Annotations.load('/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv', con); t = ann.table
side = ann.side(); codes, names = ann.type_codes(); T = len(names)
readout = (t['super_class'] != 'sensory').values & (codes >= 0) & (side >= 0); idx = np.flatnonzero(readout)
Pm = sp.csr_matrix((np.ones(len(idx)), (idx, codes[idx] * 2 + side[idx])), shape=(con.n, 2 * T)); npg = np.maximum(np.asarray(Pm.sum(0)).ravel(), 1)
G = lambda M: np.asarray((M.astype(float) @ Pm).todense()) / npg
def corr(x, y):
    x = x - x.mean(); y = y - y.mean(); d = np.sqrt((x @ x) * (y @ y)); return float(x @ y / d) if d > 0 else float('nan')
tw = Path('results/twins'); tm = json.load(open(tw / 'twin_meta.json')); Mt = sp.load_npz(tw / 'twin_counts.npz').tocsr()
tr = json.load(open(tw / 'twin_results.json')); per = pd.DataFrame(tr['per_stimulus'])
fig = per[(per.type_n_active >= 20) & per.type_across.notna()]                     # the 30 stimuli of the hemisphere figure
orig = {}
for k, s in enumerate(tm['stimuli']):
    r = [j for j, i in enumerate(tm['instances']) if i['stim'] == k and i['side'] == 'left']
    orig[s['name']] = G(Mt[r])
out = dict(hemisphere_median_same_stimuli=round(float(fig.type_across.median()), 4), noise_ceiling_same_stimuli=round(float(fig.type_within.median()), 4), individuals={})
sy = Path('results/synthetic')
for mf in sorted(sy.glob('meta_*.json')):
    meta = json.load(open(mf)); tag = meta['tag']; M = sp.load_npz(sy / f'counts_{tag}.npz').tocsr()
    vals = {}; ign = sorted({i['name'] for i in meta['instances'] if i['ignited_at_step']})
    for nm in fig.name:
        if nm in ign: continue
        r = [j for j, i in enumerate(meta['instances']) if i['name'] == nm]; Fs = G(M[r]); Fo = orig[nm]
        act = (Fs > 0).any(0) | (Fo > 0).any(0)
        c = [corr(Fo[i, act], Fs[j, act]) for i, j in itertools.product(range(len(Fo)), range(len(Fs))) if i != j]   # different input rasters only
        vals[nm] = float(np.nanmean(c))
    v = np.array(list(vals.values())); v = v[np.isfinite(v)]
    out['individuals'][tag] = dict(provenance=meta['provenance'], n_stimuli=int(len(v)), ignited=ign, median=round(float(np.median(v)), 4),
                                   q25=round(float(np.quantile(v, .25)), 4), q75=round(float(np.quantile(v, .75)), 4), min=round(float(v.min()), 4))
json.dump(out, open(sy / 'synthetic_results.json', 'w'), indent=1); print(json.dumps(out, indent=1))
