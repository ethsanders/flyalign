"""Phase 0 simulations with the flyalign backend.  Writes one checksummed spike file per condition
to <out>/raw/.  Every condition is 30 independent 1 s trials, as in Shiu et al."""
import argparse, json, time, zlib
from pathlib import Path
import numpy as np
from flyalign import Connectome, CompactLIF, LIFParams, Stimulus, Channel, SpikeRecord
from flyalign.populations import POPULATIONS
from flyalign.provenance import environment

ap = argparse.ArgumentParser()
ap.add_argument('--data', default='/home/claude/ref/Drosophila_brain_model')
ap.add_argument('--out', default='results/phase0')
ap.add_argument('--trials', type=int, default=30)
ap.add_argument('--only', default=None)
a = ap.parse_args()
raw = Path(a.out) / 'raw'; raw.mkdir(parents=True, exist_ok=True)
p = LIFParams(); T = int(round(1.0 / p.dt))
con = Connectome.from_shiu_files(f'{a.data}/2023_03_23_completeness_630_final.csv', f'{a.data}/2023_03_23_connectivity_630_final.parquet')

SIL = [720575940617937543, 720575940621754367, 720575940622695448]   # ids silenced in the shipped example results
conds = {}
for f in range(10, 201, 10):
    conds[f'sugar_{f}Hz'] = dict(rates={'sugar': f})                 # Fig. 1D sweep
for f in range(0, 201, 20):
    conds[f'sugar_200Hz_bitter_{f}Hz'] = dict(rates={'sugar': 200, 'bitter': f})   # Fig. 3A, sugar = 200 Hz column
for s in SIL:
    conds[f'sugar_100Hz_silence_{s}'] = dict(rates={'sugar': 100}, silence=[s])

conds['sugar_100Hz_rep'] = dict(rates={'sugar': 100}, trials=60)   # pre-specified replication, see docs/phase0_report.md

log = []
for name, c in conds.items():
    if a.only and a.only not in name: continue
    path = raw / f'{name}.npz'
    if path.exists(): continue
    cc = con.silenced(con.index_of(c['silence'])) if c.get('silence') else con
    chans = [Channel(k, con.index_of(POPULATIONS[k]), float(r)) for k, r in c['rates'].items() if r > 0]
    n_tr = c.get('trials', a.trials)
    seed = zlib.crc32(name.encode())
    stim = Stimulus(chans, T, p.dt, seed=seed, shared=False, n_batch=n_tr)
    sim = CompactLIF(cc.weights(p.w_syn), p, n_batch=n_tr, no_refractory_idx=stim.driven_neurons)
    rec = SpikeRecord(n_tr, con.n, p.dt, meta=dict(name=name, seed=seed, cond=c, params=p.to_dict(), connectome=con.provenance, env=environment()))
    t0 = time.time(); sim.run(T, stim, rec); wall = time.time() - t0
    meta = rec.save(path)
    log.append(dict(name=name, wall_s=round(wall, 1), n_spikes=meta['n_spikes'], n_tracked=sim.n_tracked, sha256=meta['sha256']))
    print(log[-1], flush=True)
