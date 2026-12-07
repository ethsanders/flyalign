"""EXPLORATORY diagnostic (no frozen plan): which cell types carry opposite left/right labels in FlyWire and the male CNS?
For a type t with neurons on both sides in both connectomes, its input is split into ipsilateral and contralateral
parts by presynaptic type (inputs from types present in both).  Same labelling: male (t, L) matches FlyWire (t, L)
with ipsi and contra as they are; swapped labelling: it matches with ipsi and contra exchanged.
  python scripts/xa_sideflip.py -> results/sideflip/results.json"""
import json
from pathlib import Path
import numpy as np
import xa_common as X

import sys
OTHER = sys.argv[1] if len(sys.argv) > 1 else 'male'                    # 'male' or 'banc' (exploratory: does BANC share the issue?)
if OTHER == 'banc':
    import x3_common as C3
    B = C3.load3(('flywire', 'banc'), rule='none'); fw, ma = B['flywire'], B['banc']; out = Path('results/sideflip_banc')
else:
    B = X.load('both'); fw, ma = B['flywire'], B['male']; out = Path('results/sideflip' + ('' if X.SIDE_RULE == 'soma' else '_' + X.SIDE_RULE))
out.mkdir(parents=True, exist_ok=True)
types = np.array(sorted((set(fw.cell_type) & set(ma.cell_type)) - {''})); T = len(types)
W = {}; N = {}
for k, b in (('flywire', fw), ('male', ma)):
    S, n = b.group_wiring(types); S = abs(S).tocsc(); W[k] = S; N[k] = n.reshape(T, 2)
both = (N['flywire'] > 0).all(1) & (N['male'] > 0).all(1)


def io(k, t, s):
    """ipsi and contra input (2T,) per neuron to (t, side s): [input from (p, s) for p] + [input from (p, 1-s) for p]."""
    col = np.asarray(W[k][:, t * 2 + s].todense()).ravel() / max(N[k][t, s], 1); ip = col[s::2]; co = col[1 - s::2]
    return np.concatenate([ip, co])


def corr(a, b):
    a = np.log1p(a); b = np.log1p(b)
    if a.std() == 0 or b.std() == 0: return np.nan
    return float(np.corrcoef(a, b)[0, 1])


rows = []
for t in np.flatnonzero(both):
    f = [io('flywire', t, s) for s in (0, 1)]; m = [io('male', t, s) for s in (0, 1)]
    if min(x.sum() for x in f + m) < 20: continue                     # too little input to judge
    same = np.nanmean([corr(f[s], m[s]) for s in (0, 1)])
    sw = lambda v: np.concatenate([v[T:], v[:T]])
    swap = np.nanmean([corr(f[s], sw(m[s])) for s in (0, 1)])         # ipsi and contra exchanged in the male
    rows.append(dict(type=str(types[t]), n_fw=N['flywire'][t].tolist(), n_male=N['male'][t].tolist(), r_same=round(float(same), 3), r_swapped=round(float(swap), 3)))
flip = [r for r in rows if r['r_swapped'] > r['r_same'] + 0.1]
def pref(L):
    d = {p: sum(r['type'].startswith(p) for r in L) for p in ('AN', 'DN', 'SA', 'IN')}; d['other'] = len(L) - sum(d.values()); return d
res = dict(exploratory=True, n_types_judged=len(rows), n_flipped=len(flip), flipped_prefixes=pref(flip), judged_prefixes=pref(rows),
           flipped=sorted(flip, key=lambda r: r['r_same'] - r['r_swapped']), margin_rule='r_swapped > r_same + 0.1')
json.dump(res, open(out / 'results.json', 'w'), indent=1)
print('other', OTHER, '| side rule', X.SIDE_RULE, '| relabelled', ma.info.get('side_relabelled'))
print('judged', len(rows), '| flipped', len(flip), '| prefixes flipped', res['flipped_prefixes'], '| judged', res['judged_prefixes'])
print('neurons in flipped types (fw, male):', sum(sum(r['n_fw']) for r in flip), sum(sum(r['n_male']) for r in flip))
for r in res['flipped'][:40]: print(' ', r)
d = np.array([r['r_same'] - r['r_swapped'] for r in rows]); print('r_same - r_swapped quantiles', np.round(np.nanquantile(d, [0, .01, .05, .25, .5]), 3))
print('SIDEFLIP DONE')
