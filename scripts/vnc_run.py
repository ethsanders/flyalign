"""Nerve-cord study (docs/analysis_plan_vnc.md): simulate one (animal, side) instance.
  --stage pilot : every candidate channel alone at 100 Hz        -> pilot_<animal>_<side>.npz/.json
  --stage mix   : the mixture library (<out>/library.json)       -> counts_<animal>_<side>.npz, meta_<animal>_<side>.json
Same simulator, ignition guard, seed rule and file formats as scripts/x3_run.py and scripts/gpu_run.py; brains,
calibration and channels as in scripts/vnc_common.py."""
import argparse, json, time, zlib
from pathlib import Path
import numpy as np, scipy.sparse as sp, torch
from flyalign import LIFParams, MultiStimulus
from flyalign.sim_torch import TorchLIF, events_to_tensors
from flyalign.provenance import environment
import vnc_common as V

ap = argparse.ArgumentParser()
ap.add_argument('--brain', required=True, choices=V.ANIMALS); ap.add_argument('--side', required=True, choices=V.SIDES); ap.add_argument('--stage', required=True, choices=['pilot', 'mix'])
ap.add_argument('--out', default=str(V.RES)); ap.add_argument('--lib', default=None); ap.add_argument('--seconds', type=float, default=0.5); ap.add_argument('--trials', type=int, default=2)
ap.add_argument('--guard', type=int, default=2000); ap.add_argument('--limit', type=int, default=0); ap.add_argument('--batch', type=int, default=128)
ap.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu'); a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); tag = f'{a.brain}_{a.side}'
p = LIFParams(); T = int(round(a.seconds / p.dt)); si = V.SIDES.index(a.side)
B = V.load(); brain = B[a.brain]; chan = V.channels(brain, 5)
items = [dict(id=c, channels=[c], rates=[100.0]) for c in V.candidate_channels(B)] if a.stage == 'pilot' else json.load(open(a.lib or out / 'library.json'))['mixtures']
if a.limit: items = items[:a.limit]
del B
inst = []
for m in items:
    tg = np.concatenate([chan[c][si] for c in m['channels']]); rt = np.concatenate([np.full(len(chan[c][si]), r) for c, r in zip(m['channels'], m['rates'])])
    inst += [dict(targets=tg, rate_hz=rt, key=zlib.crc32(f"{m['id']}|{tag}|{t}".encode())) for t in range(a.trials)]
rows = []; ign = np.full(len(inst), -1); t0 = time.time(); sim_s = 0.0
for lo in range(0, len(inst), a.batch):
    chunk = inst[lo:lo + a.batch]; ms = MultiStimulus(chunk, T, p.dt, seed=0)
    sim = TorchLIF(brain.con.counts, p.w_syn * brain.w_scale, p, n_batch=len(chunk), no_refractory_idx=ms.driven_per_instance, device=a.device)
    ev = events_to_tensors(ms, T, a.device); guard = torch.tensor([a.guard + 2 * len(c['targets']) for c in chunk], device=a.device)
    t1 = time.time(); o = sim.run(T, ev, guard=guard)
    if a.device.startswith('cuda'): torch.cuda.synchronize()
    sim_s += time.time() - t1
    rows.append(sp.csr_matrix(o['counts'].cpu().numpy())); ign[lo:lo + len(chunk)] = o['ignited_at_step'].cpu().numpy()
    print(f'{lo + len(chunk)}/{len(inst)} instances, {time.time() - t0:.0f} s', flush=True)
    del sim, ev, o
M = sp.vstack(rows).tocsr().astype(np.int32); tr = a.trials; per = lambda k: ign[k * tr:(k + 1) * tr]
ign_item = {m['id']: (None if (per(k) < 0).all() else int(per(k)[per(k) > 0].min())) for k, m in enumerate(items)}
name, mname = ('pilot', 'pilot') if a.stage == 'pilot' else ('counts', 'meta')
sp.save_npz(out / f'{name}_{tag}.npz', M)
meta = dict(brain=a.brain, side=a.side, stage=a.stage, seconds=a.seconds, trials=a.trials, guard=a.guard, params=p.to_dict(), w_scale=brain.w_scale, calibration=brain.info.get('calibration'),
            counts_in_model=dict(connections=int(brain.con.counts.nnz), sum_abs=int(abs(brain.con.counts).sum())),
            backend='torch', device=a.device, device_name=torch.cuda.get_device_name(0) if a.device.startswith('cuda') else 'cpu', batch=a.batch, torch=torch.__version__,
            connectome=brain.con.provenance, env=environment(), wall_s=round(time.time() - t0, 1), step_loop_s=round(sim_s, 1),
            items=[dict(id=m['id'], n_driven=int(len(inst[k * tr]['targets'])), ignited_at_step=ign_item[m['id']], spikes=int(M[k * tr:(k + 1) * tr].sum()),
                        active=int((np.asarray(M[k * tr:(k + 1) * tr].sum(0)).ravel() > 0).sum())) for k, m in enumerate(items)])
json.dump(meta, open(out / f'{mname}_{tag}.json', 'w'), indent=1)
print(f"done: {tag} {a.stage}: {len(inst)} instances, {sum(v is not None for v in ign_item.values())} of {len(items)} tripped the guard, {int(M.sum())} spikes, w_scale {brain.w_scale:.4f}, {time.time() - t0:.0f} s")
