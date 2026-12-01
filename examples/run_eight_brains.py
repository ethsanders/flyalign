"""Phase 1 preview: eight synthetic 'individuals' receive the *identical* time-varying sensory raster.

Individuals differ only in their wiring: every synapse of the FlyWire v630 connectome is lost
independently with probability p_drop.  (With an identical connectome and an identical input
raster the model is fully deterministic, so all brains would produce the same spikes.)
"""
import argparse, json, time
from pathlib import Path
import numpy as np
from flyalign import Connectome, CompactLIF, LIFParams, Stimulus, Channel, SpikeRecord
from flyalign.populations import POPULATIONS, MN9_L
from flyalign.provenance import environment

ap = argparse.ArgumentParser()
ap.add_argument('--data', default='/home/claude/ref/Drosophila_brain_model')
ap.add_argument('--out', default='results/phase1_preview')
ap.add_argument('--brains', type=int, default=8)
ap.add_argument('--p-drop', type=float, default=0.05)
ap.add_argument('--seconds', type=float, default=2.0)
ap.add_argument('--seed', type=int, default=0)
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
p = LIFParams(); T = int(round(a.seconds / p.dt)); t = np.arange(T) * p.dt
con = Connectome.from_shiu_files(f'{a.data}/2023_03_23_completeness_630_final.csv', f'{a.data}/2023_03_23_connectivity_630_final.parquet')

# time-varying drive: slow sugar modulation, bitter pulses, a water ramp
sugar = 100 + 80 * np.sin(2 * np.pi * 1.5 * t)
bitter = np.where((t % 1.0 > 0.6) & (t % 1.0 < 0.8), 120.0, 0.0)
water = 150 * t / t[-1]
chans = [Channel('sugar', con.index_of(POPULATIONS['sugar']), sugar),
         Channel('bitter', con.index_of(POPULATIONS['bitter']), bitter),
         Channel('water', con.index_of(POPULATIONS['water']), water)]
stim = Stimulus(chans, T, p.dt, seed=a.seed, shared=True, n_batch=a.brains)
W = [con.individual(seed=k, p_drop=a.p_drop, w_syn=p.w_syn) for k in range(a.brains)]
sim = CompactLIF(W, p, no_refractory_idx=stim.driven_neurons)
rec = SpikeRecord(a.brains, con.n, p.dt, meta=dict(seed=a.seed, p_drop=a.p_drop, individual_seeds=list(range(a.brains)),
                  params=p.to_dict(), connectome=con.provenance, env=environment()))
t0 = time.time(); sim.run(T, stim, rec); wall = time.time() - t0
meta = rec.save(out / 'eight_brains.npz')

cnt = rec.counts()
resp = np.flatnonzero((cnt.sum(0) >= 5 * a.brains) & ~np.isin(np.arange(con.n), stim.driven_neurons))   # non-input neurons
X = rec.binned(500, T, resp).astype(float)                                  # 50 ms bins, (B, bins, units)
flat = X.reshape(a.brains, -1)
C = np.corrcoef(flat); off = C[~np.eye(a.brains, dtype=bool)]
mn9 = con.index_of([MN9_L])[0]
summary = dict(wall_s=round(wall, 1), brains=a.brains, seconds=a.seconds, p_drop=a.p_drop, n_spikes=meta['n_spikes'],
               sha256=meta['sha256'], n_tracked=int(sim.n_tracked), n_responsive_non_input=int(len(resp)),
               mn9_hz_per_brain=[round(float(x) / a.seconds, 1) for x in cnt[:, mn9]],
               pairwise_corr_50ms_population=dict(mean=round(float(off.mean()), 4), min=round(float(off.min()), 4), max=round(float(off.max()), 4)))
json.dump(summary, open(out / 'summary.json', 'w'), indent=1)
print(json.dumps(summary, indent=1))
