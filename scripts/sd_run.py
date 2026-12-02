"""Simulation for docs/analysis_plan_syndet.md: one variant and side on the official stimulus library, on the GPU.
  python scripts/sd_run.py --variant fwP|fwP1|maleP --side left|right
  ->  results/syndet/counts_<variant>_<side>.npz, meta_<variant>_<side>.json
Same simulator, guard, seeding rule and file format as scripts/rc_run.py."""
import argparse, json, time, zlib
from pathlib import Path
import numpy as np, scipy.sparse as sp, torch
from flyalign import LIFParams, MultiStimulus
from flyalign.sim_torch import TorchLIF, events_to_tensors
from flyalign.provenance import environment
import sd_common as SD

ap = argparse.ArgumentParser(); ap.add_argument('--variant', required=True, choices=SD.VARIANTS); ap.add_argument('--side', required=True, choices=SD.SIDES)
ap.add_argument('--lib', default='results/crossanimal_official/library.json'); ap.add_argument('--out', default=str(SD.RES)); ap.add_argument('--seconds', type=float, default=0.5)
ap.add_argument('--trials', type=int, default=2); ap.add_argument('--guard', type=int, default=2000); ap.add_argument('--batch', type=int, default=128)
ap.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu'); a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); tag = f'{a.variant}_{a.side}'; p = LIFParams(); T = int(round(a.seconds / p.dt)); si = SD.SIDES.index(a.side)
brain = SD.load([a.variant])[a.variant]; chan = brain.sensory_channels(5); items = json.load(open(a.lib))['mixtures']
inst = []
for m in items:
    tg = np.concatenate([chan[c][si] for c in m['channels']]); rt = np.concatenate([np.full(len(chan[c][si]), r) for c, r in zip(m['channels'], m['rates'])])
    inst += [dict(targets=tg, rate_hz=rt, key=zlib.crc32(f"{m['id']}|{tag}|{t}".encode())) for t in range(a.trials)]
rows = []; ign = np.full(len(inst), -1); t0 = time.time()
for lo in range(0, len(inst), a.batch):
    chunk = inst[lo:lo + a.batch]; ms = MultiStimulus(chunk, T, p.dt, seed=0)
    sim = TorchLIF(brain.con.counts, p.w_syn * brain.w_scale, p, n_batch=len(chunk), no_refractory_idx=ms.driven_per_instance, device=a.device)
    ev = events_to_tensors(ms, T, a.device); guard = torch.tensor([a.guard + 2 * len(c['targets']) for c in chunk], device=a.device)
    o = sim.run(T, ev, guard=guard); rows.append(sp.csr_matrix(o['counts'].cpu().numpy())); ign[lo:lo + len(chunk)] = o['ignited_at_step'].cpu().numpy(); del sim, ev, o
M = sp.vstack(rows).tocsr().astype(np.int32); tr = a.trials; per = lambda k: ign[k * tr:(k + 1) * tr]
ign_item = {m['id']: (None if (per(k) < 0).all() else int(per(k)[per(k) > 0].min())) for k, m in enumerate(items)}
sp.save_npz(out / f'counts_{tag}.npz', M)
json.dump(dict(brain=a.variant, side=a.side, seconds=a.seconds, trials=a.trials, guard=a.guard, params=p.to_dict(), w_scale=brain.w_scale, calibration=brain.info.get('calibration'),
               counts_in_model=dict(connections=int(brain.con.counts.nnz), sum_abs=int(abs(brain.con.counts).sum())), connectome=brain.con.provenance, env=environment(),
               device=a.device, wall_s=round(time.time() - t0, 1),
               items=[dict(id=m['id'], n_driven=int(len(inst[k * tr]['targets'])), ignited_at_step=ign_item[m['id']], spikes=int(M[k * tr:(k + 1) * tr].sum())) for k, m in enumerate(items)]),
          open(out / f'meta_{tag}.json', 'w'), indent=1)
print(f"done: {tag}: {len(items)} mixtures, {sum(v is not None for v in ign_item.values())} tripped the guard, {int(M.sum())} spikes, w_scale {brain.w_scale:.4f}, {time.time() - t0:.0f} s")
