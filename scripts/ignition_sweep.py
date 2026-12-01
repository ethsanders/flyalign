"""Does the olfactory system have a graded regime below ignition?  Drive rate sweep for a sample of
ORN types on each side (0.5 s, one trial).  -> results/twins/ignition_sweep.json"""
import json, time
import numpy as np
from flyalign import Connectome, CompactLIF, LIFParams, MultiStimulus, SpikeRecord
from flyalign.annotations import Annotations
D = '/home/claude/ref/Drosophila_brain_model'
con = Connectome.from_shiu_files(f'{D}/Completeness_783.csv', f'{D}/Connectivity_783.parquet')
ann = Annotations.load('/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv', con)
lib = {s['name']: s for s in ann.sensory_library(5)}; p = LIFParams(); W = con.weights(p.w_syn); T = 5000
t = ann.table; sens = (t['super_class'] == 'sensory').values
names = ['ORN_DL1', 'ORN_DA1', 'ORN_DM1', 'ORN_VA1v', 'ORN_DA2', 'ORN_DM5', 'ORN_VM2', 'ORN_V', 'HRN_VP4', 'ORN_DC1']
rates = [5, 10, 20, 30, 50, 70, 100]
out = []
for nm in names:
    for side in ('left', 'right'):
        for r in rates:
            ms = MultiStimulus([dict(targets=lib[nm][side], rate_hz=r, key=r)], T, p.dt, seed=1)
            sim = CompactLIF(W, p, n_batch=1, no_refractory_idx=ms.driven_per_instance); rec = SpikeRecord(1, con.n, p.dt)
            win = 0; ign = None
            for n, ev in enumerate(ms):
                b, i = sim.step(in_events=ev)
                if len(b): rec.add(n, b, i); win += len(b)
                if (n + 1) % 100 == 0:
                    if win > 2000 + 2 * len(lib[nm][side]): ign = n + 1; break
                    win = 0
            c = rec.counts()[0]
            out.append(dict(name=nm, side=side, rate_hz=r, n_inputs=int(len(lib[nm][side])), ignited_at_step=ign,
                            downstream_spikes=int(c[~sens].sum()), active_downstream=int((c[~sens] > 0).sum())))
            print(out[-1], flush=True)
            if ign: break            # higher rates ignite too; skip them
json.dump(out, open('results/twins/ignition_sweep.json', 'w'), indent=1)
