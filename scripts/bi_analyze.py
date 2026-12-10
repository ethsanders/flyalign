"""Analysis for docs/analysis_plan_baker_inhibition.md (frozen, commit 9a23f35).  CPU job on <cluster-login-host>
  python -I scripts/bi_analyze.py --baker                       -> results/baker_inhib/analysis.json
  python -I scripts/bi_analyze.py --pacheco --h5 F --neuropil D -> results/baker_inhib/pacheco_<condition>/results.json (scripts/pa_analyze.py, unchanged)"""
import sys, os, argparse, json, runpy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'src')); sys.path.insert(0, str(ROOT / 'scripts'))
import numpy as np, scipy.sparse as sp
from scipy import stats

ap = argparse.ArgumentParser(); ap.add_argument('--baker', action='store_true'); ap.add_argument('--pacheco', action='store_true'); ap.add_argument('--h5'); ap.add_argument('--neuropil'); a = ap.parse_args()
os.chdir(ROOT); OUT = Path('results/baker_inhib'); CONDS = ('baseline', 'hubs_remove', 'hubs_flip', 'control_remove'); MOD = ('hubs_remove', 'hubs_flip', 'control_remove')

if a.pacheco:
    argv0 = sys.argv
    for c in MOD:
        o = OUT / f'pacheco_{c}'; o.mkdir(parents=True, exist_ok=True)
        sys.argv = ['pa_analyze.py', '--h5', a.h5, '--neuropil', a.neuropil, '--sim', str(OUT / f'sim_{c}'), '--out', str(o)]
        runpy.run_path('scripts/pa_analyze.py', run_name='__main__'); print('pacheco done', c, flush=True)
    sys.argv = argv0

if a.baker:
    import xa_common as X
    from bd_common import stat, rk
    BK = json.load(open('results/baker/results.json')); MP = json.load(open('results/baker/mapping.json')); CT = json.load(open(OUT / 'controls.json'))
    tab = BK['table']; R = np.array([t['R'] for t in tab]); names = [t['cls'] for t in tab]; rho0 = BK['tests']['P1']['r']
    fw = X.load('flywire')['flywire']; C0 = fw.con.counts.tocsr(); ct = np.asarray(fw.cell_type, dtype=str); pos = {int(r): i for i, r in enumerate(np.asarray(fw.con.ids))}
    cls_ix = [np.array([pos[int(x)] for x in next(c for c in MP['classes'] if c['line'] == t['line'])['roots']]) for t in tab]
    HUBS = CT['hubs']; TYPES = dict(baseline=([], 'none'), hubs_remove=(HUBS, 'remove'), hubs_flip=(HUBS, 'flip'), control_remove=(CT['controls'], 'remove'))

    def modified(C, types, mode):
        C = C.copy(); C.sort_indices(); m = np.isin(ct, list(types)); sel = m[np.repeat(np.arange(C.shape[0]), np.diff(C.indptr))]
        if mode == 'remove': C.data[sel] = 0; C.eliminate_zeros()
        elif mode == 'flip': C.data[sel] = -C.data[sel]
        return C

    def perm_p(x, y, n=100_000, seed=0):
        rx, ry = rk(x), rk(y); rx = (rx - rx.mean()) / np.linalg.norm(rx - rx.mean()); ry = (ry - ry.mean()) / np.linalg.norm(ry - ry.mean()); r = float(rx @ ry)
        g = np.random.default_rng(seed); hits = 0; done = 0
        while done < n:
            m = min(10_000, n - done); P = np.argsort(g.random((m, len(ry))), 1); hits += int(((ry[P] @ rx) >= r - 1e-12).sum()); done += m
        return (1 + hits) / (1 + n)

    ref = sp.load_npz('results/pacheco/sim/counts_flywire.npz'); base = sp.load_npz(OUT / 'sim_baseline/counts_flywire.npz')
    gate = dict(shape_equal=ref.shape == base.shape, identical=bool(ref.shape == base.shape and (ref != base).nnz == 0), differing_entries=int((ref != base).nnz) if ref.shape == base.shape else None)
    res = dict(plan='docs/analysis_plan_baker_inhibition.md', gate=gate, rho0=rho0, first_order_hubs_remove=-0.0869, controls=CT['controls'], conditions={})
    for c in CONDS:
        meta = json.load(open(OUT / f'sim_{c}/meta_flywire.json')); M = sp.load_npz(OUT / f'sim_{c}/counts_flywire.npz'); Cm = modified(C0, *TYPES[c]); e = dict(change=meta['change'], by_rate={})
        for rt in meta['rates']:
            k0 = meta['rates'].index(rt) * meta['trials']; r = np.asarray(M[k0:k0 + meta['trials']].mean(0)).ravel() / meta['seconds']
            Im = np.asarray(Cm.T @ r).ravel(); Iu = np.asarray(C0.T @ r).ravel()
            I = np.array([Im[ix].mean() for ix in cls_ix]); Iu_ = np.array([Iu[ix].mean() for ix in cls_ix]); rate = np.array([r[ix].mean() for ix in cls_ix])
            rows = [x for x in meta['rows'] if x['rate'] == rt]
            e['by_rate'][str(rt)] = dict(guard_trips=int(sum(x['ignited_at_step'] is not None for x in rows)), spikes=[x['spikes'] for x in rows], active=[x['active'] for x in rows],
                                         rho=stat(I, R), p_one_sided_P1_style=perm_p(I, R), zero_input_classes=int((I == 0).sum()), rho_unmodified_connectome=stat(Iu_, R),
                                         rate_rho=stat(rate, R), classes_below_1Hz=int((rate < 1).sum()), per_class={names[i]: dict(I=float(I[i]), rate=float(rate[i])) for i in range(len(names))})
        res['conditions'][c] = e; print(c, {k: (v['guard_trips'], v['rho']['rho']) for k, v in e['by_rate'].items()}, flush=True)
    B80 = lambda c: res['conditions'][c]['by_rate']['80.0']
    trip = any(B80(c)['guard_trips'] > 0 for c in ('hubs_remove', 'control_remove'))
    def label(rho_h):
        dH = rho_h - rho0; dC = B80('control_remove')['rho']['rho'] - rho0
        if trip: return 'NOT DECIDABLE', dH, dC
        spec = dC < dH / 2
        if rho_h >= 0 and B80('control_remove')['rho']['rho'] < 0 and spec: return 'CONFIRMED', dH, dC
        if rho_h < 0 and dH >= 0.3 and spec: return 'PARTIAL', dH, dC
        if (dH >= 0.3 or rho_h >= 0) and not spec: return 'NON-SPECIFIC', dH, dC
        if dH < 0.3: return 'NOT CONFIRMED', dH, dC
        return 'NOT CONFIRMED', dH, dC                     # rho_h >= 0 with dH < 0.3 cannot occur (rho0 = -0.677); kept for completeness
    lp = label(B80('hubs_remove')['rho']['rho']); lf = label(B80('hubs_flip')['rho']['rho'])
    res['outcome_primary'] = dict(label=lp[0], d_H=round(lp[1], 4), d_C=round(lp[2], 4)); res['outcome_flip_variant'] = dict(label=lf[0], d_H=round(lf[1], 4), d_C=round(lf[2], 4))
    if B80('hubs_flip')['guard_trips'] > 0: res['outcome_flip_variant']['label'] = 'NOT DECIDABLE'
    json.dump(res, open(OUT / 'analysis.json', 'w'), indent=1); print('gate', gate, 'primary', res['outcome_primary'], 'flip', res['outcome_flip_variant'])
