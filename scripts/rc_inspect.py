"""Exploratory, wiring and annotations only (no simulation): FlyWire v630 against v783 as a reconstruction-only pair.
How many v630 neurons keep their ID (and so a cell type), how the channels of the official library fare, and how much
the group wiring differs.   python scripts/rc_inspect.py  ->  results/recon/inspect.json"""
import json
from pathlib import Path
import numpy as np
from flyalign.brains import Brain
import xa_common as X

out = Path('results/recon'); out.mkdir(parents=True, exist_ok=True)
lib = json.load(open('results/crossanimal_official/library.json'))
a = Brain.flywire(X.FW_DATA, X.FW_ANNOT, version='630'); b = Brain.flywire(X.FW_DATA, X.FW_ANNOT)
ia, ib = set(a.con.ids.tolist()), set(b.con.ids.tolist()); sh = ia & ib
cta, ctb = np.asarray(a.cell_type, dtype=str), np.asarray(b.cell_type, dtype=str)
ca, cb = a.sensory_channels(5), b.sensory_channels(5)
res = dict(note='exploratory; wiring and annotations only', neurons=dict(v630=a.n, v783=b.n, shared_ids=len(sh)),
           typed=dict(v630=int((cta != '').sum()), v783=int((ctb != '').sum())), sensory=dict(v630=int(np.asarray(a.sensory, bool).sum()), v783=int(np.asarray(b.sensory, bool).sum())),
           synapses=dict(v630=int(abs(a.con.counts).sum()), v783=int(abs(b.con.counts).sum())), connections=dict(v630=int(a.con.counts.nnz), v783=int(b.con.counts.nnz)),
           channels={c: dict(v630=None if c not in ca else [int(len(ca[c][0])), int(len(ca[c][1]))], v783=[int(len(cb[c][0])), int(len(cb[c][1]))]) for c in lib['channels']})
res['channels_missing_in_v630'] = [c for c in lib['channels'] if c not in ca]
# group wiring on the types typed in both: how alike are the two matrices
types = np.array(sorted((set(cta) | set(ctb)) - {''})); Sa, na = a.group_wiring(types); Sb, nb = b.group_wiring(types)
d = (Sa - Sb); res['group_wiring'] = dict(types=len(types), groups_with_neurons=dict(v630=int((na > 0).sum()), v783=int((nb > 0).sum())),
                                           sum_abs=dict(v630=float(abs(Sa).sum()), v783=float(abs(Sb).sum()), difference=float(abs(d).sum())),
                                           relative_difference=round(float(abs(d).sum() / abs(Sb).sum()), 4))
# same-ID neurons: are their mutual connections identical?
pa = {int(i): k for k, i in enumerate(a.con.ids)}; pb = {int(i): k for k, i in enumerate(b.con.ids)}; s = np.array(sorted(sh))
A = a.con.counts.tocsr()[[pa[i] for i in s]][:, [pa[i] for i in s]]; Bm = b.con.counts.tocsr()[[pb[i] for i in s]][:, [pb[i] for i in s]]
res['between_shared_id_neurons'] = dict(synapses=dict(v630=int(abs(A).sum()), v783=int(abs(Bm).sum())), sum_abs_difference=int(abs(A - Bm).sum()), connections_differing=int((A != Bm).nnz))
json.dump(res, open(out / 'inspect.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'channels'}, indent=1)); print({c: v for c, v in res['channels'].items()})
