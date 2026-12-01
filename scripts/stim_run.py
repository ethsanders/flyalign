"""Open-loop stimulation rung (docs/analysis_plan_stim.md).  Twin B (right stimulation) receives constant
additive drive on g in up to 20 cell-type groups, chosen per mixture.  One condition per process:
  python scripts/stim_run.py --cond wiring|shuffled|oracle
-> results/stim/counts_<cond>.npz, meta_<cond>.json"""
import argparse, json, time, zlib
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign import Connectome, CompactLIF, LIFParams, MultiStimulus, SpikeRecord
from flyalign.annotations import Annotations

ap = argparse.ArgumentParser()
ap.add_argument('--cond', required=True, choices=['wiring', 'shuffled', 'oracle'])
ap.add_argument('--data', default='/home/claude/ref/Drosophila_brain_model')
ap.add_argument('--annot', default='/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv')
ap.add_argument('--mix', default='results/mixtures')
ap.add_argument('--out', default='results/stim')
ap.add_argument('--n-groups', type=int, default=20)
ap.add_argument('--cap', type=float, default=10_000.0)
ap.add_argument('--limit', type=int, default=0)
ap.add_argument('--dose', type=float, default=1.0, help='EXPLORATORY: multiplies the computed drive (not in the frozen plan)')
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
p = LIFParams(); trials = 2; T = 5000
con = Connectome.from_shiu_files(f'{a.data}/Completeness_783.csv', f'{a.data}/Connectivity_783.parquet')
ann = Annotations.load(a.annot, con); t = ann.table; lib = {s['name']: s for s in ann.sensory_library(5)}
side = ann.side(); codes, names = ann.type_codes(); Tn = len(names)
readout = (t['super_class'] != 'sensory').values & (codes >= 0) & (side >= 0)
order = np.argsort(codes * 2 + side, kind='stable'); key_sorted = (codes * 2 + side)[order]
def neurons_of(unit):                       # unit index in twin B's frame [right types | left types]
    tcode, s = unit % Tn, (1 if unit < Tn else 0); k = tcode * 2 + s
    lo, hi = np.searchsorted(key_sorted, [k, k + 1]); idx = order[lo:hi]
    return idx[readout[idx]]
pr = np.load(Path(a.mix) / 'wiring_predictions_L_to_R.npz'); units = pr['units']; slope = float(pr['slope'])
mixl = {m['id']: m for m in json.load(open(Path(a.mix) / 'library.json'))['mixtures']}
ids = [str(i) for i in pr['mixture_ids']]
if a.limit: ids = ids[:a.limit]
W = con.weights(p.w_syn); train_units = np.flatnonzero(pr['train_active'])
rows, cols, vals, inst = [], [], [], []; t0 = time.time()
for mi, mid in enumerate(ids):
    x = pr['x'][mi]; want = x - (pr['y'][mi] if a.cond == 'oracle' else pr['y_hat'][mi])
    top = np.argsort(-np.abs(want))[:a.n_groups]; top = top[np.abs(want[top]) > 0]
    drive = a.dose * np.clip(want[top] / slope, -a.cap, a.cap)                    # extra synaptic events per second, per neuron
    if a.cond == 'shuffled':
        rng = np.random.default_rng(np.random.SeedSequence([0x57D, zlib.crc32(mid.encode())]))
        top = rng.choice(train_units, size=len(top), replace=False)
    idx, val = [], []
    for u, d in zip(top, drive):
        nn = neurons_of(int(units[u])); idx.append(nn); val.append(np.full(len(nn), d * p.w_syn * p.dt))
    idx = np.concatenate(idx) if idx else np.empty(0, np.int64); val = np.concatenate(val) if val else np.empty(0)
    stim = (idx, np.tile(val, (trials, 1))) if len(idx) else None
    m = mixl[mid]
    tg = np.concatenate([lib[c]['right'] for c in m['channels']]); rt = np.concatenate([np.full(len(lib[c]['right']), r) for c, r in zip(m['channels'], m['rates'])])
    chunk = [dict(targets=tg, rate_hz=rt, key=zlib.crc32(f"{mid}|right|{k}".encode())) for k in range(trials)]     # same rasters as mixture_run
    ms = MultiStimulus(chunk, T, p.dt, seed=0); sim = CompactLIF(W, p, n_batch=trials, no_refractory_idx=ms.driven_per_instance)
    rec = SpikeRecord(trials, con.n, p.dt); win = np.zeros(trials, dtype=np.int64); ignited = None
    for n, ev in enumerate(ms):
        b_idx, n_idx = sim.step(in_events=ev, stim_g=stim)
        if len(b_idx): rec.add(n, b_idx, n_idx); win += np.bincount(b_idx, minlength=trials)
        if (n + 1) % 100 == 0:
            if (win > 2000 + 2 * len(tg)).any(): ignited = n + 1; break
            win[:] = 0
    c = sp.coo_matrix(rec.counts()); rows.append(c.row + mi * trials); cols.append(c.col); vals.append(c.data)
    inst.append(dict(mixture=mid, n_groups=int(len(top)), n_neurons=int(len(idx)), abs_drive_mV_per_s=round(float(np.abs(val).sum() / p.dt * 1e3), 3),
                     net_drive_mV_per_s=round(float(val.sum() / p.dt * 1e3), 3), ignited_at_step=ignited))
    if (mi + 1) % 15 == 0 or ignited: print(a.cond, mi + 1, len(ids), round(time.time() - t0), 's', inst[-1], flush=True)
M = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(ids) * trials, con.n), dtype=np.int32)
tag = a.cond if a.dose == 1.0 else f'{a.cond}_dose{a.dose:g}'
sp.save_npz(out / f'counts_{tag}.npz', M)
json.dump(dict(cond=a.cond, dose=a.dose, trials=trials, seconds=T * p.dt, n_groups=a.n_groups, cap=a.cap, slope=slope, wall_s=round(time.time() - t0, 1), instances=inst), open(out / f'meta_{tag}.json', 'w'), indent=1)
print(a.cond, 'done', round(time.time() - t0), 's')
