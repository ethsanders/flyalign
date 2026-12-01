"""EXPLORATORY (not in docs/analysis_plan.md; written after the ladder results were seen).
Stimulus-lookup baseline: predict twin B's response to a mixture without using twin A at all, as the
rate-weighted sum of B's own single-channel responses (from results/twins, 100 Hz, 1 s).  If this does
as well as the fitted maps, those maps need not contain anything beyond 'which channels are on'.
Also: the same superposition built from twin A's single-channel responses (= anatomical matching of a
linear-superposition response).  -> results/mixtures/exploratory_lookup.json"""
import json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign import Connectome
from flyalign.annotations import Annotations
D = '/home/claude/ref/Drosophila_brain_model'
con = Connectome.from_shiu_files(f'{D}/Completeness_783.csv', f'{D}/Connectivity_783.parquet')
ann = Annotations.load('/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv', con); t = ann.table
side = ann.side(); codes, names = ann.type_codes(); T = len(names)
readout = (t['super_class'] != 'sensory').values & (codes >= 0) & (side >= 0); idx = np.flatnonzero(readout)
Pm = sp.csr_matrix((np.ones(len(idx)), (idx, codes[idx] * 2 + side[idx])), shape=(con.n, 2 * T)); npg = np.maximum(np.asarray(Pm.sum(0)).ravel(), 1)
def frame(M, left, sec):
    G = np.asarray((M @ Pm).todense()) / npg / sec; GL, GR = G[:, 0::2], G[:, 1::2]
    return np.concatenate([GL, GR], 1) if left else np.concatenate([GR, GL], 1)
# single-channel dictionaries
tw = Path('results/twins'); tm = json.load(open(tw / 'twin_meta.json')); Mt = sp.load_npz(tw / 'twin_counts.npz').tocsr().astype(float)
dic = {'left': {}, 'right': {}}
for sd in ('left', 'right'):
    for k, s in enumerate(tm['stimuli']):
        r = [j for j, i in enumerate(tm['instances']) if i['stim'] == k and i['side'] == sd]
        dic[sd][s['name']] = frame(Mt[r], sd == 'left', tm['seconds']).mean(0)
# mixtures
mx = Path('results/mixtures'); lib = json.load(open(mx / 'library.json')); mixtures = lib['mixtures']
meta = json.load(open(mx / 'meta_right.json')); ntr, sec = meta['trials'], meta['seconds']
FB = frame(sp.load_npz(mx / 'counts_right.npz').tocsr().astype(float), False, sec).reshape(len(mixtures), ntr, -1)
FA = frame(sp.load_npz(mx / 'counts_left.npz').tocsr().astype(float), True, sec).reshape(len(mixtures), ntr, -1)
def corr(x, y):
    x = x - x.mean(); y = y - y.mean(); d = np.sqrt((x @ x) * (y @ y)); return x @ y / d if d > 0 else np.nan
out = {}
for st in ('testA', 'testB'):
    rows = dict(lookup_from_B_dictionary=[], lookup_from_A_dictionary=[], anatomical_from_A_response=[], ceiling=[])
    for m, mix in enumerate(mixtures):
        if mix['set'] != st: continue
        pb = sum(r / 100.0 * dic['right'][c] for c, r in zip(mix['channels'], mix['rates']))
        pa = sum(r / 100.0 * dic['left'][c] for c, r in zip(mix['channels'], mix['rates']))
        U = (FB[m] > 0).any(0) | (FA[m] > 0).any(0) | (pb > 0) | (pa > 0)
        rows['lookup_from_B_dictionary'].append(np.mean([corr(pb[U], FB[m, k][U]) for k in range(ntr)]))
        rows['lookup_from_A_dictionary'].append(np.mean([corr(pa[U], FB[m, k][U]) for k in range(ntr)]))
        rows['anatomical_from_A_response'].append(np.mean([corr(FA[m].mean(0)[U], FB[m, k][U]) for k in range(ntr)]))
        rows['ceiling'].append(corr(FB[m, 0][U], FB[m, 1][U]))
    out[st] = {k: dict(median=round(float(np.nanmedian(v)), 4), n=int(np.isfinite(v).sum())) for k, v in rows.items()}
json.dump(out, open(mx / 'exploratory_lookup.json', 'w'), indent=1); print(json.dumps(out, indent=1))
