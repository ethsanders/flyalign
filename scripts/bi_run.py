"""docs/analysis_plan_baker_inhibition.md (frozen, commit 9a23f35).
  python -I scripts/bi_run.py --pick-controls                 -> results/baker_inhib/controls.json   (CPU; no recording used)
  python -I scripts/bi_run.py --sim [--device cuda]           -> results/baker_inhib/sim_<condition>/counts_<brain>.npz, meta_<brain>.json, driven_<brain>.npy
The simulation is scripts/pa_run.py with one change: before the simulator is built, the outgoing synapses (rows of the
signed count matrix) of every neuron whose cell_type is in the condition's list are set to zero (remove) or multiplied
by -1 (flip).  Same rates, trials, duration, guard and input seeds as the scored run results/pacheco/sim."""
import sys, os, argparse, json, time, zlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'src')); sys.path.insert(0, str(ROOT / 'scripts'))
import numpy as np, pandas as pd, scipy.sparse as sp

HUBS = ['CB3911', 'AN_multi_33', 'CB3882']; OUT = ROOT / 'results/baker_inhib'
ap = argparse.ArgumentParser(); ap.add_argument('--pick-controls', action='store_true'); ap.add_argument('--sim', action='store_true'); ap.add_argument('--device', default=None)
ap.add_argument('--seconds', type=float, default=0.5); ap.add_argument('--trials', type=int, default=4); ap.add_argument('--guard', type=int, default=2000); a = ap.parse_args()
os.chdir(ROOT); OUT.mkdir(parents=True, exist_ok=True)


def modified(counts, ctype, types, mode):
    """Copy of the signed count matrix with the rows of neurons of `types` removed (mode 'remove') or sign-flipped ('flip')."""
    C = counts.tocsr().copy(); C.sort_indices(); m = np.isin(np.asarray(ctype, dtype=str), list(types)); rows = np.repeat(np.arange(C.shape[0]), np.diff(C.indptr))
    sel = m[rows]; info = dict(neurons=int(m.sum()), synapses_changed=int(np.abs(C.data[sel]).sum()), connections_changed=int(sel.sum()),
                               per_type={t: int((np.asarray(ctype, dtype=str) == t).sum()) for t in types})
    if mode == 'remove': C.data[sel] = 0; C.eliminate_zeros()
    elif mode == 'flip': C.data[sel] = -C.data[sel]
    elif mode != 'none': raise ValueError(mode)
    return C, info


if a.pick_controls:
    import xa_common as X
    fw = X.load('flywire')['flywire']; N = fw.n; C = fw.con.counts.tocsr(); ids = np.asarray(fw.con.ids).astype(np.int64)
    ann = pd.read_csv(X.FW_ANNOT, sep='\t', dtype=str, low_memory=False).drop_duplicates('root_id'); ann['rid'] = ann['root_id'].astype(np.int64); ann = ann.set_index('rid').reindex(ids)
    ct = ann['cell_type'].fillna('').to_numpy(str); nt = ann['top_nt'].fillna('').to_numpy(str)
    meta = json.load(open('results/pacheco/sim/meta_flywire.json')); k0 = meta['rates'].index(80.0) * meta['trials']
    r = np.asarray(sp.load_npz('results/pacheco/sim/counts_flywire.npz')[k0:k0 + meta['trials']].mean(0)).ravel() / meta['seconds']
    pos = {int(x): i for i, x in enumerate(ids)}; MP = json.load(open('results/baker/mapping.json')); BK = json.load(open('results/baker/results.json'))
    lines = {t['line'] for t in BK['table']}; mapped = np.array(sorted({pos[int(x)] for c in MP['classes'] if c['line'] in lines for x in c['roots']}))
    onto = np.asarray(abs(C[:, mapped]).sum(1)).ravel() > 0; outsyn = np.asarray(abs(C).sum(1)).ravel()
    driven = np.load('results/pacheco/sim/driven_flywire.npy'); AT = (abs(C) >= 5).astype(np.int32).T.tocsr(); dist = np.full(N, 6); cur = np.zeros(N, bool); cur[driven] = True; dist[cur] = 0; seen = cur.copy()
    for h in range(1, 6):
        nxt = (np.asarray(AT @ cur.astype(np.int32)).ravel() > 0) & ~seen
        if not nxt.any(): break
        dist[nxt] = h; seen |= nxt; cur = nxt
    df = pd.DataFrame(dict(t=ct, nt=nt, onto=onto, out=outsyn, rate=r, hop=dist)); df = df[df.t != '']
    g = df.groupby('t').agg(n=('nt', 'size'), gaba=('nt', lambda s: (s == 'gaba').mean()), onto=('onto', 'any'), out=('out', 'sum'), rate=('rate', 'mean'), hop_min=('hop', 'min'), hop_mean=('hop', 'mean'))
    desc = lambda t: dict(type=t, neurons=int(g.loc[t, 'n']), out_synapses=int(g.loc[t, 'out']), gaba_share=round(float(g.loc[t, 'gaba']), 3), mean_rate_hz=round(float(g.loc[t, 'rate']), 3),
                          synapse_onto_baker_neurons=bool(g.loc[t, 'onto']), hop_min=int(g.loc[t, 'hop_min']), hop_mean=round(float(g.loc[t, 'hop_mean']), 2))
    elig = g[(g.gaba > 0.5) & (~g.onto) & (g.rate > 0) & (~g.index.isin(HUBS))]; taken = []; pairs = []
    for h in HUBS:
        cand = elig[~elig.index.isin(taken)].copy()
        if cand.empty: pairs.append(dict(hub=desc(h), control=None)); continue          # the rule runs out of eligible types: no control for this hub
        cand['d'] = (cand['out'] - g.loc[h, 'out']).abs(); c = cand.sort_values(['d']).reset_index()
        c = c[c['d'] == c['d'].iloc[0]].sort_values('t'); pick = c['t'].iloc[0]; taken.append(pick); pairs.append(dict(hub=desc(h), control=desc(pick)))
    counts_ = dict(types=int(len(g)), gaba_majority=int((g.gaba > 0.5).sum()), active=int((g.rate > 0).sum()), gaba_and_active=int(((g.gaba > 0.5) & (g.rate > 0)).sum()),
                   gaba_active_not_onto_baker=int(((g.gaba > 0.5) & (g.rate > 0) & ~g.onto).sum()))
    res = dict(plan='docs/analysis_plan_baker_inhibition.md', rule='GABAergic majority (top_nt), no synapse onto the 293 mapped Baker neurons, active (mean rate > 0) in the scored 80 Hz run, not a hub; nearest total outgoing synapse count, without replacement, ties alphabetical',
               eligible_types=int(len(elig)), eligibility_counts=counts_, eligible=[desc(t) for t in elig.index], mapped_neurons=int(len(mapped)), hubs=HUBS, controls=taken, pairs=pairs)
    json.dump(res, open(OUT / 'controls.json', 'w'), indent=1); print(json.dumps(res, indent=1))

if a.sim:
    import torch
    from flyalign import LIFParams, MultiStimulus
    from flyalign.sim_torch import TorchLIF, events_to_tensors
    from flyalign.provenance import environment
    import x3_common as C3
    dev = a.device or ('cuda' if torch.cuda.is_available() else 'cpu'); ctrl = json.load(open(OUT / 'controls.json'))['controls']
    CONDS = [('baseline', [], 'none', ('flywire',)), ('hubs_remove', HUBS, 'remove', ('flywire', 'male')), ('hubs_flip', HUBS, 'flip', ('flywire', 'male')), ('control_remove', ctrl, 'remove', ('flywire', 'male'))]
    RATES = (20.0, 40.0, 80.0); ZONES = ('JO-A', 'JO-B'); p = LIFParams(); T = int(round(a.seconds / p.dt))
    B = C3.load3(('flywire', 'male'), rule='none'); summary = []
    for cond, types, mode, brains in CONDS:
        out = OUT / f'sim_{cond}'; out.mkdir(parents=True, exist_ok=True)
        for bn in brains:
            brain = B[bn]; chan = C3.channels(brain, 5); Cm, info = modified(brain.con.counts, brain.cell_type, types, mode)
            tg = np.concatenate([chan[z][s] for z in ZONES for s in (0, 1)]); per_zone = {z: [int(len(chan[z][0])), int(len(chan[z][1]))] for z in ZONES}
            inst = [dict(targets=tg, rate_hz=np.full(len(tg), r), key=zlib.crc32(f'pacheco|{r}|{bn}|{t}'.encode())) for r in RATES for t in range(a.trials)]
            ms = MultiStimulus(inst, T, p.dt, seed=0); t0 = time.time()
            sim = TorchLIF(Cm, p.w_syn * brain.w_scale, p, n_batch=len(inst), no_refractory_idx=ms.driven_per_instance, device=dev)
            ev = events_to_tensors(ms, T, dev); guard = torch.tensor([a.guard + 2 * len(tg)] * len(inst), device=dev)
            o = sim.run(T, ev, guard=guard); M = sp.csr_matrix(o['counts'].cpu().numpy()).astype(np.int32); ign = o['ignited_at_step'].cpu().numpy()
            sp.save_npz(out / f'counts_{bn}.npz', M); np.save(out / f'driven_{bn}.npy', tg)
            meta = dict(brain=bn, condition=cond, change=dict(types=list(types), mode=mode, **info), rates=list(RATES), trials=a.trials, seconds=a.seconds, guard=a.guard, zones=list(ZONES),
                        driven_per_zone_left_right=per_zone, n_driven=int(len(tg)), w_scale=brain.w_scale, calibration=brain.info.get('calibration'), regime=brain.info.get('regime'), params=p.to_dict(),
                        connectome=brain.con.provenance, env=environment(), device=dev, gpu=(torch.cuda.get_device_name(0) if dev == 'cuda' else None), wall_s=round(time.time() - t0, 1),
                        rows=[dict(rate=r, trial=t, ignited_at_step=(None if ign[k] < 0 else int(ign[k])), spikes=int(M[k].sum()), active=int((M[k] > 0).sum()))
                              for k, (r, t) in enumerate((r, t) for r in RATES for t in range(a.trials))])
            json.dump(meta, open(out / f'meta_{bn}.json', 'w'), indent=1); del sim, ev
            if dev == 'cuda': torch.cuda.empty_cache()
            line = f"{cond} {bn}: changed {info['neurons']} neurons ({info['per_type']}); guard trips per rate: " + ', '.join(f"{r:g} Hz {int(sum(ign[i * a.trials:(i + 1) * a.trials] >= 0))}" for i, r in enumerate(RATES)) + f"; {meta['wall_s']} s"
            print(line, flush=True); summary.append(line)
    print('ALL DONE')
