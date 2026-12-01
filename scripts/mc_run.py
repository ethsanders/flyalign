"""Model-class test (docs/analysis_plan_modelclass.md): one (brain, side) instance of the two-animal study under another
neuron model.  Same stimuli, same input spike trains, same output files as scripts/gpu_run.py, so xa_library.py and
xa_analyze.py read the folder unchanged.

  --model lif        the Shiu et al. model through flyalign.sim_models.TorchNet (must reproduce gpu_run.py; use --check)
  --model het        current-based LIF, threshold gap and membrane time constant drawn per cell type, the same draw
                     for a cell type in both animals
  --model het_indep  the same, drawn independently in each animal
  --model cond       conductance-based synapses with reversal potentials
  --model rate       firing-rate network (expected spike counts are stored, as float64)

  python scripts/mc_run.py --model cond --brain male --side left --stage mix --out results/modelclass_cond
The male brain is the one built from the official files."""
import argparse, json, sys, time, zlib
from pathlib import Path
import numpy as np, scipy.sparse as sp, torch
from flyalign import LIFParams, MultiStimulus
from flyalign.sim_torch import events_to_tensors
from flyalign.sim_models import TorchNet, TorchRate
from flyalign.provenance import environment
import xa_common as X

MODELS = ('lif', 'het', 'het_indep', 'cond', 'rate')


def het_parameters(brain, label, p, sigma, seed, per_animal):
    """Per-neuron threshold and membrane time constant: every named cell type gets two log-normal factors (median 1,
    log-sd sigma), one for the distance from rest to threshold and one for the time constant.  The factor depends
    only on (cell type name, quantity, seed) and, if per_animal, the animal; untyped neurons keep the defaults."""
    def factor(t, what):
        key = f'{t}|{what}|{seed}' + (f'|{label}' if per_animal else '')
        return float(np.exp(sigma * np.random.default_rng(zlib.crc32(key.encode())).standard_normal()))
    types = sorted(set(brain.cell_type) - {''}); lut = {t: i for i, t in enumerate(types)}
    code = np.array([lut.get(t, -1) for t in brain.cell_type])
    fg = np.append([factor(t, 'gap') for t in types], 1.0); ft = np.append([factor(t, 't_mbr') for t in types], 1.0)   # index -1 = untyped
    return p.v_0 + (p.v_th - p.v_0) * fg[code], p.t_mbr * ft[code], dict(sigma=sigma, seed=seed, per_animal=per_animal, n_types=len(types),
                                                                        gap_factor_quartiles=[round(float(q), 4) for q in np.quantile(fg[:-1], [.25, .5, .75])])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True, choices=MODELS)
    ap.add_argument('--brain', required=True, choices=X.BRAINS); ap.add_argument('--side', required=True, choices=X.SIDES)
    ap.add_argument('--stage', required=True, choices=['pilot', 'mix']); ap.add_argument('--out', required=True); ap.add_argument('--lib', default=None, help='default: <out>/library.json')
    ap.add_argument('--seconds', type=float, default=0.5); ap.add_argument('--trials', type=int, default=2); ap.add_argument('--guard', type=int, default=2000)
    ap.add_argument('--limit', type=int, default=0); ap.add_argument('--batch', type=int, default=128); ap.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu')
    ap.add_argument('--het-sigma', type=float, default=0.25); ap.add_argument('--het-seed', type=int, default=20261201)
    ap.add_argument('--e-exc', type=float, default=0.0); ap.add_argument('--e-inh', type=float, default=-0.080)
    ap.add_argument('--male-source', default='official', choices=X.MALE_SOURCES)
    ap.add_argument('--check', default=None, help='directory with reference outputs of the same stage to compare spike counts against')
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); tag = f'{a.brain}_{a.side}'
    p = LIFParams(); T = int(round(a.seconds / p.dt)); si = X.SIDES.index(a.side)
    B = X.load('both', male_source=a.male_source); brain = B[a.brain]; chan = brain.sensory_channels(5)
    items = [dict(id=c, channels=[c], rates=[100.0]) for c in X.candidate_channels(B['flywire'], B['male'])] if a.stage == 'pilot' else json.load(open(a.lib or out / 'library.json'))['mixtures']
    if a.limit: items = items[:a.limit]
    del B
    kw, model_info = {}, dict(model=a.model)
    if a.model in ('het', 'het_indep'):
        vth, tm, info = het_parameters(brain, a.brain, p, a.het_sigma, a.het_seed, a.model == 'het_indep'); kw = dict(v_th=vth, t_mbr=tm); model_info.update(info)
    if a.model == 'cond':
        kw = dict(model='cond', e_exc=a.e_exc, e_inh=a.e_inh); model_info.update(e_exc=a.e_exc, e_inh=a.e_inh)
    inst = []
    for m in items:
        tg = np.concatenate([chan[c][si] for c in m['channels']]); rt = np.concatenate([np.full(len(chan[c][si]), r) for c, r in zip(m['channels'], m['rates'])])
        inst += [dict(targets=tg, rate_hz=rt, key=zlib.crc32(f"{m['id']}|{tag}|{t}".encode()), item=m['id']) for t in range(a.trials)]
    rows = []; ign = np.full(len(inst), -1); t0 = time.time(); sim_s = 0.0; w = p.w_syn * brain.w_scale
    for lo in range(0, len(inst), a.batch):
        chunk = inst[lo:lo + a.batch]; ms = MultiStimulus(chunk, T, p.dt, seed=0)
        ev = events_to_tensors(ms, T, a.device); guard = torch.tensor([a.guard + 2 * len(c['targets']) for c in chunk], device=a.device)
        if a.model == 'rate':
            sim = TorchRate(brain.con.counts, w, p, n_batch=len(chunk), driven_per_instance=ms.driven_per_instance, device=a.device); model_info.update(clock_step_s=sim.dt, delay_steps=sim.delay)
        else:
            sim = TorchNet(brain.con.counts, w, p, n_batch=len(chunk), no_refractory_idx=ms.driven_per_instance, device=a.device, **kw)
        t1 = time.time(); o = sim.run(T, ev, guard=guard)
        if a.device.startswith('cuda'): torch.cuda.synchronize()
        sim_s += time.time() - t1
        rows.append(sp.csr_matrix(o['counts'].cpu().numpy())); ign[lo:lo + len(chunk)] = o['ignited_at_step'].cpu().numpy()
        print(f'{lo + len(chunk)}/{len(inst)} instances, {time.time() - t0:.0f} s wall, {sim_s:.0f} s in the step loop', flush=True)
        del sim, ev, o
    M = sp.vstack(rows).tocsr(); M = M.astype(np.float64) if a.model == 'rate' else M.astype(np.int32)
    tr = a.trials; per = lambda k: ign[k * tr:(k + 1) * tr]
    ign_item = {m['id']: (None if (per(k) < 0).all() else int(per(k)[per(k) > 0].min())) for k, m in enumerate(items)}
    name = 'pilot' if a.stage == 'pilot' else 'counts'; mname = 'pilot' if a.stage == 'pilot' else 'meta'
    sp.save_npz(out / f'{name}_{tag}.npz', M)
    meta = dict(brain=a.brain, side=a.side, stage=a.stage, seconds=a.seconds, trials=a.trials, guard=a.guard, params=p.to_dict(), model=model_info, w_scale=brain.w_scale,
                calibration=brain.info.get('calibration'), male_source=brain.info.get('male_source'), backend='torch', device=a.device,
                device_name=torch.cuda.get_device_name(0) if a.device.startswith('cuda') else 'cpu', batch=a.batch, torch=torch.__version__,
                connectome=brain.con.provenance, env=environment(), wall_s=round(time.time() - t0, 1), step_loop_s=round(sim_s, 1), instances_per_s=round(len(inst) / max(sim_s, 1e-9), 3),
                items=[dict(id=m['id'], n_driven=int(len(inst[k * tr]['targets'])), ignited_at_step=ign_item[m['id']], spikes=float(M[k * tr:(k + 1) * tr].sum()),
                            active=int((np.asarray(M[k * tr:(k + 1) * tr].sum(0)).ravel() > 0).sum())) for k, m in enumerate(items)])
    json.dump(meta, open(out / f'{mname}_{tag}.json', 'w'), indent=1)
    print(f"done: {a.model} {tag} {a.stage}: {len(inst)} instances, {meta['instances_per_s']} instances/s, {sum(v is not None for v in ign_item.values())} of {len(items)} tripped the guard, "
          f"{sum(i['spikes'] for i in meta['items']):.0f} spikes")
    if a.check:
        ref = Path(a.check); R = sp.load_npz(ref / f'{name}_{tag}.npz').tocsr(); rm = json.load(open(ref / f'{mname}_{tag}.json'))
        rid = {i['id']: (k, i['ignited_at_step']) for k, i in enumerate(rm['items'])}; bad = []; n_cmp = 0
        for k, m in enumerate(items):
            kr, ig = rid[m['id']]
            if ig is not None or ign_item[m['id']] is not None:
                if (ig is None) != (ign_item[m['id']] is None): bad.append((m['id'], 'ignition differs'))
                continue
            n_cmp += 1
            if (M[k * tr:(k + 1) * tr] != R[kr * tr:(kr + 1) * tr]).nnz: bad.append((m['id'], 'spike counts differ'))
        print(f'CHECK against {ref}: {n_cmp} mixtures compared, {len(bad)} differ', bad[:10])
        json.dump(dict(reference=str(ref), compared=n_cmp, differing=bad), open(out / f'check_{name}_{tag}.json', 'w'), indent=1)
        sys.exit(1 if bad else 0)
