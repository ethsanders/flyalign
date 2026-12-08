"""Hemibrain study simulations on the GPU (docs/analysis_plan_hemibrain.md); scripts/gpu_run.py with the three-brain loader.
  FLYALIGN_HB_DRIVEN=results/hemibrain/driven_types.json python scripts/hb_run.py --brain hemibrain --side right --stage pilot|mix
-> <out>/pilot_<brain>_<side>.npz/.json or counts_<brain>_<side>.npz, meta_<brain>_<side>.json
Same simulator, guard, seeding rule (crc32 of mixture id, instance tag and trial) and file format as gpu_run.py."""
import argparse, json, time, zlib
from pathlib import Path
import numpy as np, scipy.sparse as sp, torch
from flyalign import LIFParams, MultiStimulus
from flyalign.sim_torch import TorchLIF, events_to_tensors
from flyalign.provenance import environment
import hb_common as H

ap = argparse.ArgumentParser()
ap.add_argument('--brain', required=True, choices=('flywire', 'hemibrain', 'male')); ap.add_argument('--side', required=True, choices=H.SIDES)
ap.add_argument('--stage', required=True, choices=['pilot', 'mix']); ap.add_argument('--lib', default=str(H.RES / 'library.json')); ap.add_argument('--out', default=str(H.RES))
ap.add_argument('--seconds', type=float, default=0.5); ap.add_argument('--trials', type=int, default=2); ap.add_argument('--guard', type=int, default=2000)
ap.add_argument('--batch', type=int, default=64); ap.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu'); ap.add_argument('--limit', type=int, default=0)
a = ap.parse_args()
assert H.DRIVEN, 'FLYALIGN_HB_DRIVEN must name the driven types'
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); tag = f'{a.brain}_{a.side}'; p = LIFParams(); T = int(round(a.seconds / p.dt))
B = H.load(); brain = B[a.brain]; del B
items = [dict(id=c, channels=[c], rates=[100.0]) for c in json.load(open(H.DRIVEN))['types']] if a.stage == 'pilot' else json.load(open(a.lib))['mixtures']
if a.limit: items = items[:a.limit]
chan = {c: H.channel_neurons(brain, a.brain, a.side, c) for c in sorted({c for m in items for c in m['channels']})}
assert all(len(v) >= 5 for v in chan.values()), {c: len(v) for c, v in chan.items() if len(v) < 5}
inst = []
for m in items:
    tg = np.concatenate([chan[c] for c in m['channels']]); rt = np.concatenate([np.full(len(chan[c]), r) for c, r in zip(m['channels'], m['rates'])])
    inst += [dict(targets=tg, rate_hz=rt, key=zlib.crc32(f"{m['id']}|{tag}|{t}".encode())) for t in range(a.trials)]
rows = []; ign = np.full(len(inst), -1); t0 = time.time(); sim_s = 0.0
for lo in range(0, len(inst), a.batch):
    chunk = inst[lo:lo + a.batch]; ms = MultiStimulus(chunk, T, p.dt, seed=0)
    sim = TorchLIF(brain.con.counts, p.w_syn * brain.w_scale, p, n_batch=len(chunk), no_refractory_idx=ms.driven_per_instance, device=a.device)
    ev = events_to_tensors(ms, T, a.device); guard = torch.tensor([a.guard + 2 * len(c['targets']) for c in chunk], device=a.device)
    t1 = time.time(); o = sim.run(T, ev, guard=guard)
    if a.device.startswith('cuda'): torch.cuda.synchronize()
    sim_s += time.time() - t1
    rows.append(sp.csr_matrix(o['counts'].cpu().numpy())); ign[lo:lo + len(chunk)] = o['ignited_at_step'].cpu().numpy(); del sim, ev, o
    print(f'{lo + len(chunk)}/{len(inst)} instances, {time.time() - t0:.0f} s', flush=True)
M = sp.vstack(rows).tocsr().astype(np.int32); tr = a.trials; per = lambda k: ign[k * tr:(k + 1) * tr]
ign_item = {m['id']: (None if (per(k) < 0).all() else int(per(k)[per(k) > 0].min())) for k, m in enumerate(items)}
name = 'pilot' if a.stage == 'pilot' else 'counts'; sp.save_npz(out / f'{name}_{tag}.npz', M)
meta = dict(brain=a.brain, side=a.side, stage=a.stage, seconds=a.seconds, trials=a.trials, guard=a.guard, params=p.to_dict(), w_scale=brain.w_scale, calibration=brain.info.get('calibration'),
            connectome=brain.con.provenance, driven_central_neurons=brain.info.get('driven_central_neurons'), env=environment(), device=a.device,
            device_name=torch.cuda.get_device_name(0) if a.device.startswith('cuda') else 'cpu', wall_s=round(time.time() - t0, 1), step_loop_s=round(sim_s, 1),
            items=[dict(id=m['id'], n_driven=int(len(inst[k * tr]['targets'])), ignited_at_step=ign_item[m['id']], spikes=int(M[k * tr:(k + 1) * tr].sum())) for k, m in enumerate(items)])
json.dump(meta, open(out / f"{'pilot' if a.stage == 'pilot' else 'meta'}_{tag}.json", 'w'), indent=1)
print(f"done: {tag} {a.stage}: {len(items)} items, {sum(v is not None for v in ign_item.values())} tripped the guard, {int(M.sum())} spikes, w_scale {brain.w_scale:.4f}, {time.time() - t0:.0f} s on {meta['device_name']}")
