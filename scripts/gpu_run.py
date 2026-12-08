"""PyTorch (GPU) version of xa_run.py: same stimuli, same outputs, many mixtures per batch.
  python scripts/gpu_run.py --brain male --side left --stage mix --device cuda --batch 64 --out results/crossanimal_gpu
With --check REF_DIR the spike counts are compared, instance by instance, with the files a NumPy run wrote there
(scripts/xa_run.py) and the script exits non-zero on any difference in a run that did not trip the ignition guard.
Seeds: instance inputs depend only on (mixture id, brain, side, trial), never on the batch they are run in."""
import argparse, json, sys, time, zlib
from pathlib import Path
import numpy as np, scipy.sparse as sp, torch
from flyalign import LIFParams, MultiStimulus
from flyalign.sim_torch import TorchLIF, events_to_tensors
from flyalign.provenance import environment
import xa_common as X

ap = argparse.ArgumentParser()
ap.add_argument('--brain', required=True, choices=X.BRAINS); ap.add_argument('--side', required=True, choices=X.SIDES)
ap.add_argument('--stage', required=True, choices=['pilot', 'mix']); ap.add_argument('--lib', default=str(X.RES / 'library.json'))
ap.add_argument('--out', default='results/crossanimal_gpu'); ap.add_argument('--seconds', type=float, default=0.5); ap.add_argument('--trials', type=int, default=2)
ap.add_argument('--guard', type=int, default=2000); ap.add_argument('--limit', type=int, default=0); ap.add_argument('--batch', type=int, default=32, help='instances per batch (mixtures x trials)')
ap.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu'); ap.add_argument('--delivery', default='integer', choices=['integer', 'float'])
ap.add_argument('--check', default=None, help='directory with NumPy reference outputs to compare against'); ap.add_argument('--threads', type=int, default=0)
ap.add_argument('--fw-data', default=X.FW_DATA); ap.add_argument('--fw-annot', default=X.FW_ANNOT); ap.add_argument('--male', default=X.MALE)
ap.add_argument('--male-source', default=None, choices=X.MALE_SOURCES, help='male connectome: prebuilt (default, superseded) or official flat files'); ap.add_argument('--male-raw', default=X.MALE_RAW)
ap.add_argument('--set', action='append', default=[], metavar='KEY=VALUE', help='override a neuron parameter of this brain (model-mismatch test), as in xa_run.py')
ap.add_argument('--w-mult', type=float, default=1.0, help='extra multiplier on this brain\'s recurrent synapse weight (model-mismatch test), as in xa_run.py')
ap.add_argument('--pilot-rate', type=float, default=100.0, help='rate (Hz) of the single-channel pilot stimuli; 100 in every frozen plan, any other value is exploratory')
a = ap.parse_args()
if a.threads: torch.set_num_threads(a.threads)
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); tag = f'{a.brain}_{a.side}'
p = LIFParams(**{k: float(v) for k, v in (kv.split('=') for kv in a.set)}); T = int(round(a.seconds / p.dt)); si = X.SIDES.index(a.side)
B = X.load('both', a.fw_data, a.fw_annot, a.male, male_source=a.male_source, male_raw=a.male_raw); brain = B[a.brain]; chan = brain.sensory_channels(5)
items = [dict(id=c, channels=[c], rates=[a.pilot_rate]) for c in X.candidate_channels(B['flywire'], B['male'])] if a.stage == 'pilot' else json.load(open(a.lib))['mixtures']
if a.limit: items = items[:a.limit]
del B
inst = []
for m in items:
    tg = np.concatenate([chan[c][si] for c in m['channels']]); rt = np.concatenate([np.full(len(chan[c][si]), r) for c, r in zip(m['channels'], m['rates'])])
    inst += [dict(targets=tg, rate_hz=rt, key=zlib.crc32(f"{m['id']}|{tag}|{t}".encode()), item=m['id']) for t in range(a.trials)]
rows = []; ign = np.full(len(inst), -1); t0 = time.time(); sim_s = 0.0
for lo in range(0, len(inst), a.batch):
    chunk = inst[lo:lo + a.batch]; ms = MultiStimulus(chunk, T, p.dt, seed=0)
    sim = TorchLIF(brain.con.counts, p.w_syn * a.w_mult * brain.w_scale, p, n_batch=len(chunk), no_refractory_idx=ms.driven_per_instance, device=a.device, delivery=a.delivery)
    ev = events_to_tensors(ms, T, a.device); guard = torch.tensor([a.guard + 2 * len(c['targets']) for c in chunk], device=a.device)
    t1 = time.time(); o = sim.run(T, ev, guard=guard)
    if a.device.startswith('cuda'): torch.cuda.synchronize()
    sim_s += time.time() - t1
    rows.append(sp.csr_matrix(o['counts'].cpu().numpy())); ign[lo:lo + len(chunk)] = o['ignited_at_step'].cpu().numpy()
    print(f'{lo + len(chunk)}/{len(inst)} instances, {time.time() - t0:.0f} s wall, {sim_s:.0f} s in the step loop', flush=True)
    del sim, ev, o
M = sp.vstack(rows).tocsr().astype(np.int32)
# the guard of the NumPy runner stops all trials of a mixture together; report ignition per mixture the same way
ign_item = {m['id']: (None if (ign[k * a.trials:(k + 1) * a.trials] < 0).all() else int(ign[k * a.trials:(k + 1) * a.trials][ign[k * a.trials:(k + 1) * a.trials] > 0].min())) for k, m in enumerate(items)}
name = 'pilot' if a.stage == 'pilot' else 'counts'
sp.save_npz(out / f'{name}_{tag}.npz', M)
meta = dict(brain=a.brain, side=a.side, stage=a.stage, seconds=a.seconds, trials=a.trials, guard=a.guard, params=p.to_dict(), w_mult=a.w_mult, w_scale=brain.w_scale, pilot_rate=a.pilot_rate if a.stage == 'pilot' else None,
            calibration=brain.info.get('calibration'), male_source=brain.info.get('male_source'), sensory_sign=brain.info.get('sensory_sign'), backend='torch', device=a.device,
            device_name=torch.cuda.get_device_name(0) if a.device.startswith('cuda') else 'cpu', delivery=a.delivery, batch=a.batch, torch=torch.__version__,
            connectome=brain.con.provenance, env=environment(), wall_s=round(time.time() - t0, 1), step_loop_s=round(sim_s, 1), instances_per_s=round(len(inst) / max(sim_s, 1e-9), 3),
            items=[dict(id=m['id'], n_driven=int(len(inst[k * a.trials]['targets'])), ignited_at_step=ign_item[m['id']], spikes=int(M[k * a.trials:(k + 1) * a.trials].sum())) for k, m in enumerate(items)])
json.dump(meta, open(out / f"{'pilot' if a.stage == 'pilot' else 'meta'}_{tag}.json", 'w'), indent=1)
print(f"done: {len(inst)} instances, {meta['instances_per_s']} instances/s in the step loop on {meta['device_name']}")
if a.check:
    ref = Path(a.check); R = sp.load_npz(ref / f'{name}_{tag}.npz').tocsr(); rm = json.load(open(ref / f"{'pilot' if a.stage == 'pilot' else 'meta'}_{tag}.json"))
    rid = {i['id']: (k, i['ignited_at_step']) for k, i in enumerate(rm['items'])}; bad = []; n_cmp = 0
    for k, m in enumerate(items):
        kr, ig = rid[m['id']]
        if ig is not None or ign_item[m['id']] is not None:
            if (ig is None) != (ign_item[m['id']] is None): bad.append((m['id'], 'ignition differs'))
            continue
        n_cmp += 1
        if (M[k * a.trials:(k + 1) * a.trials] != R[kr * a.trials:(kr + 1) * a.trials]).nnz: bad.append((m['id'], 'spike counts differ'))
    print(f'CHECK against {ref}: {n_cmp} mixtures compared, {len(bad)} differ', bad[:10])
    json.dump(dict(reference=str(ref), compared=n_cmp, differing=bad), open(out / f'check_{name}_{tag}.json', 'w'), indent=1)
    sys.exit(1 if bad else 0)
