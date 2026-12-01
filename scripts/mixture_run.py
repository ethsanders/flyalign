"""Mixture stimuli for the correction ladder (docs/analysis_plan.md).  Simulates one side per process
so the two sides can run in parallel:  python scripts/mixture_run.py --side left  (and --side right).
Output: results/mixtures/library.json, counts_<side>.npz, meta_<side>.json"""
import argparse, json, time, zlib
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign import Connectome, CompactLIF, LIFParams, MultiStimulus, SpikeRecord
from flyalign.annotations import Annotations
from flyalign.provenance import environment

ap = argparse.ArgumentParser()
ap.add_argument('--side', required=True, choices=['left', 'right'])
ap.add_argument('--data', default='/home/claude/ref/Drosophila_brain_model')
ap.add_argument('--annot', default='/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv')
ap.add_argument('--twins', default='results/twins')
ap.add_argument('--out', default='results/mixtures')
ap.add_argument('--seconds', type=float, default=0.5)
ap.add_argument('--trials', type=int, default=2)
ap.add_argument('--guard', type=int, default=2000)
ap.add_argument('--lib-seed', type=int, default=20261201)
ap.add_argument('--limit', type=int, default=0)
ap.add_argument('--signs', default='file', choices=['file', 'literature'], help='transmitter-sign variant of the connectome')
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
p = LIFParams(); T = int(round(a.seconds / p.dt))
con = Connectome.from_shiu_files(f'{a.data}/Completeness_783.csv', f'{a.data}/Connectivity_783.parquet')
ann = Annotations.load(a.annot, con)
if a.signs == 'literature':
    con = con.with_signs(ann.literature_sign(), 'known_nt, Shiu rule')
lib = {s['name']: s for s in ann.sensory_library(5)}

# ---- the library is a pure function of the seed and of the single-channel twin run ----------------
tm = json.load(open(Path(a.twins) / 'twin_meta.json'))
ign = {i['name'] for i in tm['instances'] if i.get('ignited_at_step')}
channels = sorted(s['name'] for s in tm['stimuli'] if s['cell_class'] in ('gustatory', 'mechanosensory') and s['name'] not in ign)
rng = np.random.default_rng(a.lib_seed)
held = sorted(rng.choice(channels, size=10, replace=False).tolist()); known = [c for c in channels if c not in held]
def draw(pool, ks, n, tag):
    ms = []
    for m in range(n):
        k = int(rng.choice(ks)); ch = sorted(rng.choice(pool, size=k, replace=False).tolist())
        ms.append(dict(id=f'{tag}{m:03d}', set=tag, channels=ch, rates=[round(float(r), 1) for r in rng.uniform(20, 100, size=k)]))
    return ms
mixtures = draw(known, [2, 3, 4, 5], 240, 'train') + draw(known, [2, 3, 4, 5], 60, 'testA') + draw(held, [1, 2, 3], 60, 'testB')
library = dict(seed=a.lib_seed, channels=channels, held_out=held, known=known, mixtures=mixtures)
lp = out / 'library.json'
if lp.exists():
    assert json.load(open(lp)) == library, 'library on disk differs from the one this seed generates'
else:
    json.dump(library, open(lp, 'w'), indent=1)
if a.limit: mixtures = mixtures[:a.limit]

W = con.weights(p.w_syn)
rows, cols, vals, inst = [], [], [], []; t0 = time.time()
for mi, m in enumerate(mixtures):
    tg = np.concatenate([lib[c][a.side] for c in m['channels']])
    rt = np.concatenate([np.full(len(lib[c][a.side]), r) for c, r in zip(m['channels'], m['rates'])])
    chunk = [dict(targets=tg, rate_hz=rt, key=zlib.crc32(f"{m['id']}|{a.side}|{t}".encode())) for t in range(a.trials)]
    ms = MultiStimulus(chunk, T, p.dt, seed=0)
    sim = CompactLIF(W, p, n_batch=a.trials, no_refractory_idx=ms.driven_per_instance)
    rec = SpikeRecord(a.trials, con.n, p.dt); win = np.zeros(a.trials, dtype=np.int64); limit = a.guard + 2 * len(tg); ignited = None
    for n, ev in enumerate(ms):
        b_idx, n_idx = sim.step(in_events=ev)
        if len(b_idx):
            rec.add(n, b_idx, n_idx); win += np.bincount(b_idx, minlength=a.trials)
        if (n + 1) % 100 == 0:
            if (win > limit).any():
                ignited = n + 1; break
            win[:] = 0
    c = sp.coo_matrix(rec.counts()); lo = mi * a.trials
    rows.append(c.row + lo); cols.append(c.col); vals.append(c.data)
    for t in range(a.trials):
        inst.append(dict(mixture=m['id'], set=m['set'], side=a.side, trial=t, n_driven=int(len(tg)), ignited_at_step=ignited))
    if (mi + 1) % 20 == 0 or ignited:
        print(f"{mi + 1}/{len(mixtures)} {m['id']} {a.side}: {time.time() - t0:.0f} s, tracked {sim.n_tracked}, spikes {int(c.data.sum())}" + (f', IGNITED at step {ignited}' if ignited else ''), flush=True)
M = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(inst), con.n), dtype=np.int32)
sp.save_npz(out / f'counts_{a.side}.npz', M)
json.dump(dict(signs=a.signs, side=a.side, seconds=a.seconds, trials=a.trials, guard=a.guard, params=p.to_dict(), connectome=con.provenance,
               env=environment(), wall_s=round(time.time() - t0, 1), instances=inst), open(out / f'meta_{a.side}.json', 'w'), indent=1)
print('done', round(time.time() - t0, 1), 's')
