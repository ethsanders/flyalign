"""Spike-for-spike comparison of flyalign.BatchedLIF against a deterministic Brian2 run of the
reference model (produced by scripts/ref_det.py) that was driven by the identical input raster."""
import argparse, json, time, numpy as np, pandas as pd
from flyalign import Connectome, BatchedLIF, CompactLIF, LIFParams, Stimulus, SpikeRecord

ap = argparse.ArgumentParser()
ap.add_argument('--ref', required=True, help='parquet written by ref_det.py')
ap.add_argument('--data', default='/home/claude/ref/Drosophila_brain_model')
ap.add_argument('--targets', default='sugar')
ap.add_argument('--dtype', default='float64')
ap.add_argument('--batch', type=int, default=1)
ap.add_argument('--out', default=None)
ap.add_argument('--compact', action='store_true')
a = ap.parse_args()

from flyalign.populations import POPULATIONS
t0 = time.time()
con = Connectome.from_shiu_files(f'{a.data}/2023_03_23_completeness_630_final.csv', f'{a.data}/2023_03_23_connectivity_630_final.parquet')
p = LIFParams()
dtype = np.dtype(a.dtype).type
tg = con.index_of(POPULATIONS[a.targets])
raster = np.load(a.ref + '.raster.npy')
sim = (CompactLIF if a.compact else BatchedLIF)(con.weights(p.w_syn, dtype), p, n_batch=a.batch, no_refractory_idx=tg, dtype=dtype)
t_build = time.time() - t0
rec = SpikeRecord(a.batch, con.n, p.dt)
t0 = time.time()
sim.run(raster.shape[0], Stimulus.from_raster(tg, raster, n_batch=a.batch), rec)
t_sim = time.time() - t0
s, b, i = rec.arrays()
ref = pd.read_parquet(a.ref)
R = set(zip(ref.step.values.tolist(), ref.idx.values.tolist()))
res = {'class': type(sim).__name__, 'n_tracked': int(sim.n_tracked), 'dtype': a.dtype, 'batch': a.batch, 'build_s': round(t_build, 2), 'sim_s': round(t_sim, 2), 'n_ref': len(R)}
for k in range(a.batch):
    m = b == k
    F = set(zip(s[m].tolist(), i[m].tolist()))
    res[f'b{k}'] = {'n': len(F), 'both': len(F & R), 'only_ref': len(R - F), 'only_fast': len(F - R)}
cr = np.bincount(ref.idx.values, minlength=con.n); cf = rec.counts()[0]
act = (cr > 0) | (cf > 0)
res['rate_pearson_active'] = float(np.corrcoef(cr[act], cf[act])[0, 1]); res['max_abs_count_diff'] = int(np.abs(cr - cf).max())
print(json.dumps(res, indent=1))
if a.out: json.dump(res, open(a.out, 'w'), indent=1)
