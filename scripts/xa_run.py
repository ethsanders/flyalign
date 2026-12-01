"""Simulate one (brain, side) instance of the cross-animal study.  docs/analysis_plan_crossanimal.md
  --stage pilot : every candidate channel alone at 100 Hz (decides which channels ignite)  -> pilot_<brain>_<side>.json/.npz
  --stage mix   : the mixture library (results/crossanimal/library.json)                   -> counts_<brain>_<side>.npz, meta_...json
Resumable: mixtures already present in the partial file are skipped."""
import argparse, json, time, zlib, pickle
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign import CompactLIF, LIFParams, MultiStimulus, SpikeRecord
from flyalign.provenance import environment
import xa_common as X

ap = argparse.ArgumentParser()
ap.add_argument('--brain', required=True, choices=X.BRAINS); ap.add_argument('--side', required=True, choices=X.SIDES)
ap.add_argument('--stage', required=True, choices=['pilot', 'mix'])
ap.add_argument('--out', default=str(X.RES)); ap.add_argument('--seconds', type=float, default=0.5); ap.add_argument('--trials', type=int, default=2)
ap.add_argument('--guard', type=int, default=2000); ap.add_argument('--limit', type=int, default=0)
ap.add_argument('--set', action='append', default=[], metavar='KEY=VALUE', help='override a neuron parameter of this brain (model-mismatch test), e.g. --set v_th=-0.04325')
ap.add_argument('--w-mult', type=float, default=1.0, help='extra multiplier on this brain\'s recurrent synapse weight (model-mismatch test)')
ap.add_argument('--no-calibration', action='store_true', help='male brain with w_scale = 1 (sensitivity analysis)')
ap.add_argument('--male-source', default=None, choices=X.MALE_SOURCES, help='male connectome: prebuilt (default, superseded) or official flat files')
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); tag = f'{a.brain}_{a.side}' + ('_uncal' if a.no_calibration else '')
p = LIFParams(**{k: float(v) for k, v in (kv.split('=') for kv in a.set)}); T = int(round(a.seconds / p.dt)); si = X.SIDES.index(a.side)
B = X.load('both', calibrate=not a.no_calibration, male_source=a.male_source); brain = B[a.brain]
chan = brain.sensory_channels(5)
if a.stage == 'pilot':
    items = [dict(id=c, channels=[c], rates=[100.0]) for c in X.candidate_channels(B['flywire'], B['male'])]
else:
    items = json.load(open(out / 'library.json'))['mixtures']
if a.limit: items = items[:a.limit]
del B
W = brain.weights(p.w_syn * a.w_mult)
part = out / f'partial_{a.stage}_{tag}.pkl'
done = pickle.load(open(part, 'rb')) if part.exists() else {}
t0 = time.time()
for mi, m in enumerate(items):
    if m['id'] in done: continue
    tg = np.concatenate([chan[c][si] for c in m['channels']])
    rt = np.concatenate([np.full(len(chan[c][si]), r) for c, r in zip(m['channels'], m['rates'])])
    ms = MultiStimulus([dict(targets=tg, rate_hz=rt, key=zlib.crc32(f"{m['id']}|{tag}|{t}".encode())) for t in range(a.trials)], T, p.dt, seed=0)
    sim = CompactLIF(W, p, n_batch=a.trials, no_refractory_idx=ms.driven_per_instance)
    rec = SpikeRecord(a.trials, brain.n, p.dt); win = np.zeros(a.trials, dtype=np.int64); limit = a.guard + 2 * len(tg); ignited = None
    for n, ev in enumerate(ms):
        b_idx, n_idx = sim.step(in_events=ev)
        if len(b_idx):
            rec.add(n, b_idx, n_idx); win += np.bincount(b_idx, minlength=a.trials)
        if (n + 1) % 100 == 0:
            if (win > limit).any():
                ignited = n + 1; break
            win[:] = 0
    c = sp.csr_matrix(rec.counts())
    done[m['id']] = dict(counts=c, n_driven=int(len(tg)), ignited_at_step=ignited, tracked=int(sim.n_tracked), spikes=int(c.sum()),
                         active=int((np.asarray(c.sum(0)).ravel() > 0).sum()))
    if (mi + 1) % 10 == 0 or mi + 1 == len(items):
        pickle.dump(done, open(part, 'wb'))
    print(f"{mi + 1}/{len(items)} {m['id']} {tag}: {time.time() - t0:.0f} s, tracked {sim.n_tracked}, spikes {int(c.sum())}, active {done[m['id']]['active']}" + (f', IGNITED at step {ignited}' if ignited else ''), flush=True)
pickle.dump(done, open(part, 'wb'))
M = sp.vstack([done[m['id']]['counts'] for m in items]).tocsr().astype(np.int32)
name = 'pilot' if a.stage == 'pilot' else 'counts'
sp.save_npz(out / f'{name}_{tag}.npz', M)
json.dump(dict(brain=a.brain, side=a.side, stage=a.stage, seconds=a.seconds, trials=a.trials, guard=a.guard, params=p.to_dict(), w_mult=a.w_mult, w_scale=brain.w_scale,
               calibration=brain.info.get('calibration'), connectome=brain.con.provenance, env=environment(),
               items=[dict(id=m['id'], **{k: done[m['id']][k] for k in ('n_driven', 'ignited_at_step', 'tracked', 'spikes', 'active')}) for m in items]),
          open(out / f"{'pilot' if a.stage == 'pilot' else 'meta'}_{tag}.json", 'w'), indent=1)
print('done', round(time.time() - t0, 1), 's')
