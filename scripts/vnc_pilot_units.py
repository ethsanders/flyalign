"""Nerve-cord study, testability pilot: how many units (eligible (type, side) groups) the single-channel pilot activates,
per primary direction (active in source or target on at least one pilot stimulus), and per stimulus.  Reads only the
pilot spike counts; computes no translation.  -> results/vnc/pilot_units.json"""
import json
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
import vnc_common as V

B = V.load(); types = np.array(sorted((set(B['male'].cell_type) | set(B['banc'].cell_type)) - {''})); T = len(types)
elig_t = np.ones(T, bool)
for b in B.values():
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t]); act = {}
for name, b in B.items():
    P, n_all = b.group_matrix(types, 'all')
    for si, s in enumerate(V.SIDES):
        meta = json.load(open(V.RES / f'pilot_{name}_{s}.json')); M = sp.load_npz(V.RES / f'pilot_{name}_{s}.npz').tocsr().astype(float)
        G = np.asarray((M @ P).todense())[:, frame_order(T, si)].reshape(len(meta['items']), meta['trials'], 2 * T)
        act[(name, s)] = (G > 0).any(1) & elig
out = dict(n_eligible_types=int(elig_t.sum()), directions={})
for s in V.SIDES:
    for x, y in (('male', 'banc'), ('banc', 'male')):
        a, b = act[(x, s)], act[(y, s)]
        out['directions'][f'{x}_{s} -> {y}_{s}'] = dict(units_union=int((a | b).any(0).sum()), units_per_stimulus_median=float(np.median((a | b).sum(1))),
                                                         source_active_per_stimulus_median=float(np.median(a.sum(1))), target_active_per_stimulus_median=float(np.median(b.sum(1))))
json.dump(out, open(V.RES / 'pilot_units.json', 'w'), indent=1); print(json.dumps(out, indent=1))
