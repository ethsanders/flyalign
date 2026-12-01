"""0.2 s pilot of every bilateral sensory stimulus (left and right separately): spikes, active neurons,
touched neurons and wall time.  Used to group stimuli by cost and to flag runaway regimes."""
import json, time, sys
import numpy as np
from flyalign import Connectome, CompactLIF, LIFParams, MultiStimulus, SpikeRecord
from flyalign.annotations import Annotations
D = '/home/claude/ref/Drosophila_brain_model'
con = Connectome.from_shiu_files(f'{D}/Completeness_783.csv', f'{D}/Connectivity_783.parquet')
ann = Annotations.load('/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv', con)
lib = ann.sensory_library(5); p = LIFParams(); W = con.weights(p.w_syn); T = 2000
rows = []
for k, s in enumerate(lib):
    ms = MultiStimulus([dict(targets=s['left'], rate_hz=100, key=1), dict(targets=s['right'], rate_hz=100, key=2)], T, p.dt)
    sim = CompactLIF(W, p, n_batch=2, no_refractory_idx=ms.driven_per_instance); rec = SpikeRecord(2, con.n, p.dt)
    t0 = time.time(); sim.run(T, ms, rec); c = rec.counts()
    rows.append(dict(k=k, name=s['name'], cell_class=s['cell_class'], n_left=int(len(s['left'])), n_right=int(len(s['right'])),
                     wall_s=round(time.time() - t0, 2), tracked=int(sim.n_tracked), spikes_left=int(c[0].sum()), spikes_right=int(c[1].sum()),
                     active_left=int((c[0] > 0).sum()), active_right=int((c[1] > 0).sum())))
    print(rows[-1], flush=True)
json.dump(rows, open('results/twins/pilot.json', 'w'), indent=1)
