"""Exploratory check (no new analysis of activity): for each stimulus channel of the main study, the share of the
channel's outgoing synapses that the sign rule makes inhibitory, in FlyWire and in the male CNS.   python scripts/channel_sign_check.py"""
import sys, json
import numpy as np
sys.path.insert(0, 'scripts'); import xa_common as X
B = X.load('both'); fw, ma = B['flywire'], B['male']
ch = X.candidate_channels(fw, ma); out = {}
for t in ch:
    row = {}
    for name, b in (('flywire', fw), ('male', ma)):
        m = (np.asarray(b.cell_type) == t) & b.sensory; C = b.con.counts.tocsr()
        sub = C[np.flatnonzero(m)]; d = sub.data
        row[name] = dict(neurons=int(m.sum()), inhibitory_share=round(float(np.abs(d[d < 0]).sum() / max(np.abs(d).sum(), 1)), 4))
    out[t] = row
json.dump(out, open('results/channel_sign_check.json', 'w'), indent=1)
for t, r in out.items(): print(f"{t:28s} FW inh {r['flywire']['inhibitory_share']:.3f}  male inh {r['male']['inhibitory_share']:.3f}")
