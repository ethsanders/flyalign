"""Stimulation across animals (docs/analysis_plan_xstim.md), step 2 of 3: simulate the stimulated animal B of one
pair under one condition and one dose.  Same sensory stimuli and input spike trains as the unstimulated runs, plus
a constant addition to g in up to 20 (cell type, side) groups chosen per stimulus.
  python scripts/xs_run.py --pair 0                       # all five conditions at doses 0.25, 0.5, 1 and 2
  python scripts/xs_run.py --pair 0 --cond wiring --dose 1
conditions: wiring | places (wrong places) | target (wrong target) | permuted (wrong wiring) | oracle
-> results/xstim/<A>__<B>/frames_<cond>_d<dose>.npy  (stimuli, trials, units) rates in the frame of the analysis,
   and meta_<cond>_d<dose>.json with what was stimulated."""
import argparse, json, time, zlib
from pathlib import Path
import numpy as np, scipy.sparse as sp, torch
from flyalign import LIFParams, MultiStimulus
from flyalign.sim_torch import TorchLIF, events_to_tensors
import xa_common as X

CONDS = ('wiring', 'places', 'target', 'permuted', 'oracle')
ap = argparse.ArgumentParser(); ap.add_argument('--pair', type=int, required=True); ap.add_argument('--cond', default='all', help='one of ' + ', '.join(CONDS) + ', a comma-separated list, or all'); ap.add_argument('--dose', default='0.25,0.5,1,2', help='comma-separated doses')
ap.add_argument('--res', default='results/crossanimal_official'); ap.add_argument('--out', default='results/xstim'); ap.add_argument('--n-groups', type=int, default=20); ap.add_argument('--cap', type=float, default=10_000.0)
ap.add_argument('--batch', type=int, default=128); ap.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu'); ap.add_argument('--limit', type=int, default=0)
ap.add_argument('--seconds', type=float, default=0.5); ap.add_argument('--trials', type=int, default=2); ap.add_argument('--guard', type=int, default=2000); a = ap.parse_args()
keys = [(b, s) for b in X.BRAINS for s in X.SIDES]; src, tgt = [(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] == k2[1]][a.pair]
pair = f"{'_'.join(src)}__{'_'.join(tgt)}"; pr = np.load(Path(a.out) / f'prep_{pair}.npz'); out = Path(a.out) / pair; out.mkdir(parents=True, exist_ok=True)
lib = json.load(open(Path(a.res) / 'library.json')); mixtures = lib['mixtures']; assert [m['id'] for m in mixtures] == [str(i) for i in pr['ids']]
ok, fold, x, slope, nptr, nidx, units = pr['ok'], pr['fold'], pr['x'], pr['slope'], pr['nptr'], pr['nidx'], pr['units']; nU = len(units); T = int(pr['n_types'])
p = LIFParams(); nsteps = int(round(a.seconds / p.dt)); si = X.SIDES.index(tgt[1]); tag = '_'.join(tgt)
B = X.load('both', male_source='official'); brain = B[tgt[0]]; chan = brain.sensory_channels(5); del B

# ---- what to stimulate, per stimulus ---------------------------------------------------------------------------
want_w = x - pr['y_hat']                                                # wiring-chosen wanted change (also the source of the 'places' and 'target' controls)
partner = np.arange(len(mixtures))                                      # wrong target: a seeded cyclic shift within each fold
for f in np.unique(fold):
    mem = np.flatnonzero(ok & (fold == f)); mem = np.random.default_rng(np.random.SeedSequence([0x7A6, int(f)])).permutation(mem); partner[mem] = np.roll(mem, 1)
todo = [i for i in np.flatnonzero(ok)]
if a.limit: todo = todo[:a.limit]


def run(cond, dose):
    plan = {}
    for i in todo:
        want = dict(wiring=want_w[i], places=want_w[i], target=want_w[partner[i]], permuted=x[i] - pr['y_hat_perm'][i], oracle=x[i] - pr['y'][i])[cond]
        top = np.argsort(-np.abs(want), kind='stable')[:a.n_groups]; top = top[np.abs(want[top]) > 0]
        drive = dose * np.clip(want[top] / slope[i], -a.cap, a.cap)                               # extra reference-synapse events per second, per neuron
        if cond == 'places':
            rng = np.random.default_rng(np.random.SeedSequence([0x57D, zlib.crc32(mixtures[i]['id'].encode())]))
            top = rng.choice(np.flatnonzero(pr['train_active'][fold[i]]), size=len(top), replace=False)
        plan[i] = (top, drive)

    inst = []
    for i in todo:
        m = mixtures[i]; tg = np.concatenate([chan[c][si] for c in m['channels']]); rt = np.concatenate([np.full(len(chan[c][si]), r) for c, r in zip(m['channels'], m['rates'])])
        inst += [dict(targets=tg, rate_hz=rt, key=zlib.crc32(f"{m['id']}|{tag}|{t}".encode()), mix=i) for t in range(a.trials)]        # same input spike trains as the unstimulated runs
    rows = []; ign = np.full(len(inst), -1); t0 = time.time()
    for lo in range(0, len(inst), a.batch):
        chunk = inst[lo:lo + a.batch]; ms = MultiStimulus(chunk, nsteps, p.dt, seed=0)
        sim = TorchLIF(brain.con.counts, p.w_syn * brain.w_scale, p, n_batch=len(chunk), no_refractory_idx=ms.driven_per_instance, device=a.device)
        per = []
        for c in chunk:
            top, drive = plan[c['mix']]
            idx = np.concatenate([nidx[nptr[u]:nptr[u + 1]] for u in top]) if len(top) else np.empty(0, np.int64)
            val = np.concatenate([np.full(nptr[u + 1] - nptr[u], d * p.w_syn * p.dt) for u, d in zip(top, drive)]) if len(top) else np.empty(0)
            per.append((idx, val))
        union = np.unique(np.concatenate([i_ for i_, _ in per])) if any(len(i_) for i_, _ in per) else np.empty(0, np.int64)
        ctrl = None
        if len(union):
            V = np.zeros((len(chunk), len(union)))
            for b_, (i_, v_) in enumerate(per): V[b_, np.searchsorted(union, i_)] = v_
            sg = (torch.from_numpy(union).to(a.device), torch.from_numpy(V).to(a.device)); ctrl = lambda s, n: dict(stim_g=sg)
        ev = events_to_tensors(ms, nsteps, a.device); guard = torch.tensor([a.guard + 2 * len(c['targets']) for c in chunk], device=a.device)
        o = sim.run(nsteps, ev, guard=guard, controller=ctrl)
        rows.append(sp.csr_matrix(o['counts'].cpu().numpy())); ign[lo:lo + len(chunk)] = o['ignited_at_step'].cpu().numpy()
        print(f'{pair} {cond} dose {dose:g}: {lo + len(chunk)}/{len(inst)} instances, {time.time() - t0:.0f} s', flush=True)
        del sim, ev, o
    M = sp.vstack(rows).tocsr().astype(float)
    # rates per analysed unit, in the frame of the analysis (unit index -> type, position), from the neuron lists of the preparation step
    G = sp.csr_matrix((np.ones(len(nidx)), (nidx, np.repeat(np.arange(nU), np.diff(nptr)))), shape=(brain.n, nU)); n_unit = np.maximum(np.diff(nptr), 1)
    F = (np.asarray((M @ G).todense()) / n_unit / a.seconds).reshape(len(todo), a.trials, nU)
    tagc = f'{cond}_d{dose:g}'; np.save(out / f'frames_{tagc}.npy', F.astype(np.float32))
    tr = a.trials; per_ign = lambda k: ign[k * tr:(k + 1) * tr]
    json.dump(dict(pair=pair, cond=cond, dose=dose, n_groups=a.n_groups, cap=a.cap, seconds=a.seconds, trials=a.trials, device=a.device, torch=torch.__version__, wall_s=round(time.time() - t0, 1),
                   items=[dict(index=int(i), id=mixtures[i]['id'], stim_units=[int(u) for u in plan[i][0]], n_neurons=int(sum(nptr[u + 1] - nptr[u] for u in plan[i][0])),
                               abs_drive_mV_per_s=round(float(sum(abs(d) * (nptr[u + 1] - nptr[u]) for u, d in zip(*plan[i])) * p.w_syn * 1e3), 3),
                               ignited_at_step=None if (per_ign(k) < 0).all() else int(per_ign(k)[per_ign(k) > 0].min())) for k, i in enumerate(todo)]),
              open(out / f'meta_{tagc}.json', 'w'), indent=1)
    print(f'done {pair} {tagc}: {len(inst)} instances, {sum(1 for k in range(len(todo)) if (per_ign(k) > 0).any())} stimuli tripped the guard, {time.time() - t0:.0f} s')



conds = CONDS if a.cond == 'all' else tuple(a.cond.split(','))
assert all(c in CONDS for c in conds), conds
for cond in conds:
    for dose in (float(d) for d in a.dose.split(',')):
        run(cond, dose)
