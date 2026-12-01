"""Does correcting transmitter signs remove the brain-wide ignition?  Three variants of FlyWire v783:
as released, il3LN6 flipped to inhibitory (GitHub issue philshiu/Drosophila_brain_model#11), and all
neurons whose literature transmitter label contradicts the sign on file.  -> results/twins/sign_probe.json"""
import json, time
import numpy as np
from flyalign import Connectome, CompactLIF, LIFParams, MultiStimulus, SpikeRecord
from flyalign.annotations import Annotations
D = '/home/claude/ref/Drosophila_brain_model'
con = Connectome.from_shiu_files(f'{D}/Completeness_783.csv', f'{D}/Connectivity_783.parquet')
ann = Annotations.load('/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv', con)
t = ann.table; lib = {s['name']: s for s in ann.sensory_library(5)}; p = LIFParams(); T = 5000
s1 = np.zeros(con.n, dtype=np.int8); s1[(t['cell_type'] == 'il3LN6').values] = -1
variants = {'as_released': con, 'il3LN6_inhibitory': con.with_signs(s1, 'il3LN6 -> inhibitory'),
            'literature_signs': con.with_signs(ann.literature_sign(), 'known_nt, Shiu rule')}
probes = [('ORN_DL1', 'left'), ('ORN_DL1', 'right'), ('ORN_DM1', 'left'), ('ORN_DA1', 'right'), ('ORN_VA1v', 'left'), ('HRN_VP4', 'left'),
          ('TRN_VP1m', 'right'), ('LB3b', 'right'), ('LB3c', 'left'), ('LB3c', 'right'), ('BM_InOm', 'left'), ('JO-EV1', 'left')]
kc = (t['cell_class'] == 'Kenyon_Cell').values; sens = (t['super_class'] == 'sensory').values
out = dict(variants={k: v.provenance.get('n_neurons_flipped', 0) for k, v in variants.items()}, rows=[])
for name, c in variants.items():
    W = c.weights(p.w_syn)
    for stim, side in probes:
        ms = MultiStimulus([dict(targets=lib[stim][side], rate_hz=100, key=7)], T, p.dt, seed=3)
        sim = CompactLIF(W, p, n_batch=1, no_refractory_idx=ms.driven_per_instance); rec = SpikeRecord(1, con.n, p.dt); win = 0; ign = None
        for n, ev in enumerate(ms):
            b, i = sim.step(in_events=ev)
            if len(b): rec.add(n, b, i); win += len(b)
            if (n + 1) % 100 == 0:
                if win > 2000 + 2 * len(lib[stim][side]): ign = n + 1; break
                win = 0
        cnt = rec.counts()[0]
        out['rows'].append(dict(variant=name, stimulus=stim, side=side, ignited_at_step=ign, active_downstream=int((cnt[~sens] > 0).sum()),
                                kenyon_cells_active=int((cnt[kc] > 0).sum()), downstream_spikes=int(cnt[~sens].sum())))
        print(out['rows'][-1], flush=True)
json.dump(out, open('results/twins/sign_probe.json', 'w'), indent=1)
print(out['variants'])
