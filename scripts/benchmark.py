"""Wall-clock benchmark of the flyalign simulators: 1 s of model time, 21 sugar GRNs at 150 Hz."""
import argparse, json, time
import numpy as np
from flyalign import Connectome, BatchedLIF, CompactLIF, LIFParams, Stimulus, Channel, SpikeRecord
from flyalign.populations import POPULATIONS
from flyalign.provenance import environment

ap = argparse.ArgumentParser()
ap.add_argument('--data', default='/home/claude/ref/Drosophila_brain_model')
ap.add_argument('--out', default='results/phase0/benchmark.json')
a = ap.parse_args()
p = LIFParams(); T = 10_000
t0 = time.perf_counter()
con = Connectome.from_shiu_files(f'{a.data}/2023_03_23_completeness_630_final.csv', f'{a.data}/2023_03_23_connectivity_630_final.parquet')
W = con.weights(p.w_syn)
t_load = time.perf_counter() - t0
tg = con.index_of(POPULATIONS['sugar'])
rows = []

def bench(label, cls, B, weights, dtype=np.float64, shared=False):
    stim = Stimulus([Channel('sugar', tg, 150.0)], T, p.dt, seed=1, shared=shared, n_batch=B)
    sim = cls(weights, p, n_batch=None if isinstance(weights, list) else B, no_refractory_idx=tg, dtype=dtype)
    rec = SpikeRecord(B, con.n, p.dt)
    t0 = time.perf_counter(); sim.run(T, stim, rec); w = time.perf_counter() - t0
    rows.append(dict(config=label, instances=B, wall_s=round(w, 2), s_per_instance=round(w / B, 3),
                     n_spikes=int(len(rec.arrays()[0])), n_tracked=int(sim.n_tracked)))
    print(rows[-1], flush=True)

bench('dense, float64', BatchedLIF, 1, W)
bench('active-set, float64', CompactLIF, 1, W)
bench('active-set, float64', CompactLIF, 8, W)
bench('active-set, float64', CompactLIF, 30, W)
bench('active-set, float32', CompactLIF, 30, con.weights(p.w_syn, np.float32), dtype=np.float32)
t0 = time.perf_counter(); Wi = [con.individual(seed=k, p_drop=0.05, w_syn=p.w_syn) for k in range(8)]; t_ind = time.perf_counter() - t0
bench('active-set, float64, 8 individual connectomes, shared raster', CompactLIF, 8, Wi, shared=True)
json.dump(dict(load_connectome_s=round(t_load, 2), build_8_individuals_s=round(t_ind, 2), runs=rows, env=environment()), open(a.out, 'w'), indent=1)
print('load', round(t_load, 2), 'individuals', round(t_ind, 2))
