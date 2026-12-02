"""Simulation for docs/analysis_plan_pacheco.md: Johnston's-organ zones A and B driven on both sides, on the GPU.
  python scripts/pa_run.py --brain flywire|male   ->  <out>/counts_<brain>.npz (rows: rate x trial), meta_<brain>.json
Same simulator, guard and seeding rule as scripts/x3_run.py."""
import argparse, json, time, zlib
from pathlib import Path
import numpy as np, scipy.sparse as sp, torch
from flyalign import LIFParams, MultiStimulus
from flyalign.sim_torch import TorchLIF, events_to_tensors
from flyalign.provenance import environment
import x3_common as C3

ap = argparse.ArgumentParser(); ap.add_argument('--brain', required=True, choices=('flywire', 'male')); ap.add_argument('--out', default='results/pacheco/sim')
ap.add_argument('--seconds', type=float, default=0.5); ap.add_argument('--trials', type=int, default=4); ap.add_argument('--guard', type=int, default=2000)
ap.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu'); a = ap.parse_args()
RATES = (20.0, 40.0, 80.0); ZONES = ('JO-A', 'JO-B')
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); p = LIFParams(); T = int(round(a.seconds / p.dt))
brain = C3.load3(('flywire', 'male'), rule='none')[a.brain]; chan = C3.channels(brain, 5)
tg = np.concatenate([chan[z][s] for z in ZONES for s in (0, 1)]); per_zone = {z: [int(len(chan[z][0])), int(len(chan[z][1]))] for z in ZONES}
inst = [dict(targets=tg, rate_hz=np.full(len(tg), r), key=zlib.crc32(f'pacheco|{r}|{a.brain}|{t}'.encode())) for r in RATES for t in range(a.trials)]
ms = MultiStimulus(inst, T, p.dt, seed=0); t0 = time.time()
sim = TorchLIF(brain.con.counts, p.w_syn * brain.w_scale, p, n_batch=len(inst), no_refractory_idx=ms.driven_per_instance, device=a.device)
ev = events_to_tensors(ms, T, a.device); guard = torch.tensor([a.guard + 2 * len(tg)] * len(inst), device=a.device)
o = sim.run(T, ev, guard=guard); M = sp.csr_matrix(o['counts'].cpu().numpy()).astype(np.int32); ign = o['ignited_at_step'].cpu().numpy()
sp.save_npz(out / f'counts_{a.brain}.npz', M); np.save(out / f'driven_{a.brain}.npy', tg)
json.dump(dict(brain=a.brain, rates=list(RATES), trials=a.trials, seconds=a.seconds, guard=a.guard, zones=list(ZONES), driven_per_zone_left_right=per_zone, n_driven=int(len(tg)),
               w_scale=brain.w_scale, calibration=brain.info.get('calibration'), regime=brain.info.get('regime'), params=p.to_dict(), connectome=brain.con.provenance, env=environment(),
               device=a.device, wall_s=round(time.time() - t0, 1),
               rows=[dict(rate=r, trial=t, ignited_at_step=(None if ign[k] < 0 else int(ign[k])), spikes=int(M[k].sum()), active=int((M[k] > 0).sum()))
                     for k, (r, t) in enumerate((r, t) for r in RATES for t in range(a.trials))]), open(out / f'meta_{a.brain}.json', 'w'), indent=1)
print(f"done: {a.brain}: {len(tg)} driven neurons; trials tripping the guard per rate: " + ', '.join(f"{r:g} Hz {int(sum(ign[i * a.trials:(i + 1) * a.trials] >= 0))}" for i, r in enumerate(RATES)))
