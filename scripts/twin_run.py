"""Mirror-twin experiment, simulation part.

Every bilateral sensory cell type is a stimulus.  It is delivered once to the left-side neurons of
that type and once to the right-side neurons (independent whole-brain runs), n_trials times each with
independent Poisson input.  Output: spike counts per (stimulus, side, trial) for every neuron.
"""
import argparse, json, time, zlib
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign import Connectome, CompactLIF, LIFParams, MultiStimulus, SpikeRecord
from flyalign.annotations import Annotations
from flyalign.provenance import environment

ap = argparse.ArgumentParser()
ap.add_argument('--data', default='/home/claude/ref/Drosophila_brain_model')
ap.add_argument('--annot', default='/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv')
ap.add_argument('--out', default='results/twins')
ap.add_argument('--rate', type=float, default=100.0)
ap.add_argument('--seconds', type=float, default=1.0)
ap.add_argument('--trials', type=int, default=2)
ap.add_argument('--guard', type=int, default=2000, help='spikes per 10 ms in one trial that count as ignition')
ap.add_argument('--min-per-side', type=int, default=5)
ap.add_argument('--seed', type=int, default=0)
ap.add_argument('--limit', type=int, default=0)
ap.add_argument('--signs', default='file', choices=['file', 'il3LN6', 'literature'], help='transmitter-sign variant of the connectome')
ap.add_argument('--pilot', default=None, help='pilot.json; stimuli that ignite brain-wide activity on either side are skipped')
ap.add_argument('--ignition-threshold', type=int, default=2000, help='active neurons in the pilot above which a stimulus counts as ignited')
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
p = LIFParams(); T = int(round(a.seconds / p.dt))
con = Connectome.from_shiu_files(f'{a.data}/Completeness_783.csv', f'{a.data}/Connectivity_783.parquet')
ann = Annotations.load(a.annot, con)
if a.signs == 'il3LN6':
    sg = np.zeros(con.n, dtype=np.int8); sg[(ann.table['cell_type'] == 'il3LN6').values] = -1; con = con.with_signs(sg, 'il3LN6 -> inhibitory')
elif a.signs == 'literature':
    con = con.with_signs(ann.literature_sign(), 'known_nt, Shiu rule')
lib = ann.sensory_library(a.min_per_side)
if a.limit: lib = lib[:a.limit]
skipped = []
if a.pilot:
    pil = {r['name']: r for r in json.load(open(a.pilot))}
    skipped = [s['name'] for s in lib if max(pil[s['name']]['active_left'], pil[s['name']]['active_right']) > a.ignition_threshold]
    lib = [s for s in lib if s['name'] not in skipped]
W = con.weights(p.w_syn)
inst = []
for k, s in enumerate(lib):
    for side in ('left', 'right'):
        for t in range(a.trials):
            inst.append(dict(stim=k, name=s['name'], side=side, trial=t, targets=s[side], rate_hz=a.rate,
                             key=zlib.crc32(f"{s['name']}|{side}|{t}".encode())))
print(len(lib), 'stimuli,', len(inst), 'instances', flush=True)
rows, cols, vals = [], [], []; t0 = time.time(); tracked = []
# One run per (stimulus, side) holding its trials, so an expensive stimulus only slows itself.
# Ignition guard: if any trial emits more than `guard` spikes within 10 ms (beyond its driven neurons),
# the run is stopped and all its trials are flagged; ignited runs are excluded from the twin analysis.
GUARD_WIN = 100
for lo in range(0, len(inst), a.trials):
    chunk = inst[lo:lo + a.trials]
    ms = MultiStimulus(chunk, T, p.dt, seed=a.seed)
    sim = CompactLIF(W, p, n_batch=len(chunk), no_refractory_idx=ms.driven_per_instance)
    rec = SpikeRecord(len(chunk), con.n, p.dt)
    win = np.zeros(len(chunk), dtype=np.int64); limit = a.guard + len(chunk[0]['targets']) * 2; ignited_at = None
    for n, ev in enumerate(ms):
        b_idx, n_idx = sim.step(in_events=ev)
        if len(b_idx):
            rec.add(n, b_idx, n_idx); win += np.bincount(b_idx, minlength=len(chunk))
        if (n + 1) % GUARD_WIN == 0:
            if (win > limit).any():
                ignited_at = n + 1; break
            win[:] = 0
    c = sp.coo_matrix(rec.counts())
    rows.append(c.row + lo); cols.append(c.col); vals.append(c.data); tracked.append(int(sim.n_tracked))
    for i in chunk:
        i['ignited_at_step'] = ignited_at
    print(f"{lo + len(chunk)}/{len(inst)} {chunk[0]['name']} {chunk[0]['side']}: {time.time() - t0:.0f} s, tracked {sim.n_tracked}, spikes {int(c.data.sum())}"
          + (f', IGNITED at step {ignited_at}' if ignited_at else ''), flush=True)
M = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(inst), con.n), dtype=np.int32)
sp.save_npz(out / 'twin_counts.npz', M)
meta = dict(skipped_ignition=skipped, rate_hz=a.rate, seconds=a.seconds, trials=a.trials, seed=a.seed, min_per_side=a.min_per_side, params=p.to_dict(),
            connectome=con.provenance, env=environment(), wall_s=round(time.time() - t0, 1), n_tracked=tracked,
            stimuli=[dict(name=s['name'], cell_class=s['cell_class'], n_left=int(len(s['left'])), n_right=int(len(s['right']))) for s in lib],
            instances=[{k: v for k, v in i.items() if k not in ('targets',)} for i in inst])
json.dump(meta, open(out / 'twin_meta.json', 'w'), indent=1)
print('done', meta['wall_s'], 's')
