"""Candidate central channels by the rule frozen in docs/analysis_plan_central.md.  Annotations and wiring only; no activity.
    FLYALIGN_MALE_SOURCE=official python scripts/xa_central_pick.py --out results/central/driven_types.json"""
import argparse, json, os
from pathlib import Path
import numpy as np
assert not os.environ.get('FLYALIGN_XA_DRIVEN'), 'the pick must run without FLYALIGN_XA_DRIVEN'
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results/central/driven_types.json'); ap.add_argument('--n', type=int, default=40); ap.add_argument('--seed', type=int, default=20261204); a = ap.parse_args()
B = X.load('both'); per = {}
for name, b in B.items():
    out = np.asarray(b.con.counts.sum(1)).ravel(); d = {}
    for t in np.unique(b.cell_type):
        if t == '' or 'unclear' in t: continue
        m = b.cell_type == t
        if (m & b.sensory).any() or (b.side[m] < 0).any(): continue                       # no sensory neuron and no neuron without a side
        l, r = m & (b.side == 0), m & (b.side == 1)
        if l.sum() >= 5 and r.sum() >= 5 and (out[m] > 0).all(): d[str(t)] = (int(l.sum()), int(r.sum()))   # every neuron net excitatory
    per[name] = d
elig = sorted(set(per['flywire']) & set(per['male'])); rng = np.random.default_rng(a.seed)
pick = sorted(rng.choice(elig, size=min(a.n, len(elig)), replace=False).tolist()); cc = np.asarray(B['flywire'].info['cell_class']); ct = B['flywire'].cell_type
def cls(t):
    v, c = np.unique(cc[ct == t], return_counts=True); return str(v[np.argmax(c)])
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
json.dump(dict(rule='docs/analysis_plan_central.md', seed=a.seed, n_eligible=len(elig), types=pick, neurons={t: dict(flywire=per['flywire'][t], male=per['male'][t], flywire_class=cls(t)) for t in pick}), open(a.out, 'w'), indent=1)
print(len(elig), 'eligible central types;', len(pick), 'drawn'); print({t: (per['flywire'][t], per['male'][t], cls(t)) for t in pick})
