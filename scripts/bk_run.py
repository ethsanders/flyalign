"""Simulation for S1 of docs/analysis_plan_baker.md: FlyWire, Johnston's-organ zone A alone and zone B alone, both sides,
80 Hz, 4 trials of 0.5 s, the usual guard.  Same simulator, loading, guard and seeding pattern as scripts/pa_run.py.
  python scripts/bk_run.py [--brain flywire] [--out results/baker/sim]  ->  <out>/counts_<brain>_zones.npz (rows: zone x trial), meta"""
import argparse, json, time, zlib
from pathlib import Path
import numpy as np, scipy.sparse as sp, torch
from flyalign import LIFParams, MultiStimulus
from flyalign.sim_torch import TorchLIF, events_to_tensors
from flyalign.provenance import environment
import x3_common as C3

ap = argparse.ArgumentParser(); ap.add_argument('--brain', default='flywire', choices=('flywire', 'male')); ap.add_argument('--out', default='results/baker/sim')
ap.add_argument('--rate', type=float, default=80.0); ap.add_argument('--seconds', type=float, default=0.5); ap.add_argument('--trials', type=int, default=4); ap.add_argument('--guard', type=int, default=2000)
ap.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu'); a = ap.parse_args()
ZONES = ('JO-A', 'JO-B'); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); p = LIFParams(); T = int(round(a.seconds / p.dt))
brain = C3.load3(('flywire', 'male'), rule='none')[a.brain]; chan = C3.channels(brain, 5)
tg = {z: np.concatenate([chan[z][s] for s in (0, 1)]) for z in ZONES}
inst = [dict(targets=tg[z], rate_hz=np.full(len(tg[z]), a.rate), key=zlib.crc32(f'baker|{z}|{a.rate}|{a.brain}|{t}'.encode())) for z in ZONES for t in range(a.trials)]
ms = MultiStimulus(inst, T, p.dt, seed=0); t0 = time.time()
sim = TorchLIF(brain.con.counts, p.w_syn * brain.w_scale, p, n_batch=len(inst), no_refractory_idx=ms.driven_per_instance, device=a.device)
ev = events_to_tensors(ms, T, a.device); guard = torch.tensor([a.guard + 2 * len(i['targets']) for i in inst], device=a.device)
o = sim.run(T, ev, guard=guard); M = sp.csr_matrix(o['counts'].cpu().numpy()).astype(np.int32); ign = o['ignited_at_step'].cpu().numpy()
sp.save_npz(out / f'counts_{a.brain}_zones.npz', M)
json.dump(dict(brain=a.brain, zones=list(ZONES), rate=a.rate, trials=a.trials, seconds=a.seconds, guard=a.guard, n_driven={z: int(len(tg[z])) for z in ZONES},
               w_scale=brain.w_scale, params=p.to_dict(), connectome=brain.con.provenance, env=environment(), device=a.device, wall_s=round(time.time() - t0, 1),
               rows=[dict(zone=z, trial=t, ignited_at_step=(None if ign[k] < 0 else int(ign[k])), spikes=int(M[k].sum()), active=int((M[k] > 0).sum()))
                     for k, (z, t) in enumerate((z, t) for z in ZONES for t in range(a.trials))]), open(out / f'meta_{a.brain}_zones.json', 'w'), indent=1)
print('done:', a.brain, {z: len(tg[z]) for z in ZONES}, 'guard trips:', int((ign >= 0).sum()))
