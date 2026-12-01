"""EXPLORATORY (not in docs/analysis_plan_official_rerun.md; written after its result was seen).  The rerun found no
stimulus with a changed spike count.  A null like that needs a reason that can be checked: here, whether the neurons
at either end of the 763 corrected connections take part in these stimuli at all.  For every male run on the official
brain it counts, among the presynaptic neurons of the corrected connections, how many fire and how many spikes they
emit, and the same for the postsynaptic neurons; and how many corrected connections have a presynaptic neuron that fires.
-> results/crossanimal_official/corrected_connections_activity.json"""
import json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import Brain
import xa_common as X

ma = Brain.malecns_official(X.MALE_RAW); pos = {int(i): k for k, i in enumerate(ma.con.ids)}
d = np.loadtxt('results/malecns_official/diff_connections.csv', delimiter=',', skiprows=1, dtype=np.int64)
pre = np.array([pos[int(i)] for i in d[:, 0]]); post = np.array([pos[int(i)] for i in d[:, 1]]); upre, upost = np.unique(pre), np.unique(post)
out = dict(note='exploratory, see module docstring', connections=int(len(d)), presynaptic_neurons=int(len(upre)), postsynaptic_neurons=int(len(upost)),
           presynaptic_superclass=dict(zip(*map(lambda a: a.tolist(), np.unique(ma.info['superclass'][upre], return_counts=True)))),
           postsynaptic_superclass=dict(zip(*map(lambda a: a.tolist(), np.unique(ma.info['superclass'][upost], return_counts=True)))), runs={})
NEW = Path('results/crossanimal_official')
for name, folder, stem in (('pilot', NEW, 'pilot'), ('main study', NEW, 'counts'), ('mismatch A', Path(f'{NEW}_mismatch_A'), 'counts'), ('mismatch B', Path(f'{NEW}_mismatch_B'), 'counts')):
    for s in X.SIDES:
        M = sp.load_npz(folder / f'{stem}_male_{s}.npz').tocsc(); tot = np.asarray(M.sum(0)).ravel()      # spikes per neuron over all stimuli and trials, ignited ones included
        out['runs'][f'{name}, male {s}'] = dict(presynaptic_neurons_that_fire=int((tot[upre] > 0).sum()), their_spikes=int(tot[upre].sum()),
                                              connections_with_a_firing_presynaptic_neuron=int((tot[pre] > 0).sum()),
                                              postsynaptic_neurons_that_fire=int((tot[upost] > 0).sum()), their_spikes_post=int(tot[upost].sum()), all_spikes=int(tot.sum()))
json.dump(out, open(NEW / 'corrected_connections_activity.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
