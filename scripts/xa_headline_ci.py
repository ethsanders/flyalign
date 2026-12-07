"""DESCRIPTIVE addition (no new prediction): 95 % bootstrap intervals for the headline differences of the controls study,
over the unit of its planned test (distinct channel sets) and over single channels where those exist.  Recomputes the
per-stimulus scores exactly as scripts/xa_controls.py does (no correction, W-diff, and per direction the best learned
map that xa_controls.py selected), checks that the medians over channel sets reproduce results/controls/results.json
to the fourth decimal, and only then writes intervals.
  FLYALIGN_MALE_SOURCE=official python scripts/xa_headline_ci.py -> results/headline_ci/results.json"""
import json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L
import xa_common as X

res = Path('results/crossanimal_official'); out = Path('results/headline_ci'); out.mkdir(parents=True, exist_ok=True)
CTRL = {(r['source'], r['target']): r for r in json.load(open('results/controls/results.json'))['across_primary']}
lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures)
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
sets = [(m['fold'], tuple(m['channels'])) for m in mixtures]
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); T = len(types)
elig_t = np.ones(T, bool)
for b in B.values():
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t]); inst = {}
for bname, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types)
    for si, sname in enumerate(X.SIDES):
        meta = json.load(open(res / f'meta_{bname}_{sname}.json')); M = sp.load_npz(res / f'counts_{bname}_{sname}.npz').tocsr().astype(float); o = frame_order(T, si)
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
        inst[(bname, sname)] = dict(F=F, S=S[o][:, o].tocsc(), n=n_all[o], ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
rng = np.random.default_rng(20261207)


def boot(v, n=10000):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    if len(v) < 3: return None
    m = np.median(v[rng.integers(0, len(v), (n, len(v)))], 1)
    return [round(float(np.quantile(m, 0.025)), 4), round(float(np.quantile(m, 0.975)), 4)]


def grouped(d, ok, key):
    g = {}
    for i in np.flatnonzero(ok & np.isfinite(d)):
        k = key(i)
        if k is not None: g.setdefault(k, []).append(d[i])
    return np.array([np.mean(x) for x in g.values()])


R = []
for (sb, ss), (tb, ts) in [(('flywire', 'left'), ('male', 'left')), (('flywire', 'right'), ('male', 'right')), (('male', 'left'), ('flywire', 'left')), (('male', 'right'), ('flywire', 'right'))]:
    A, Bt = inst[(sb, ss)], inst[(tb, ts)]; ok = ~(A['ign'] | Bt['ign']); Xf = A['F'].mean(1); Yall = Bt['F']
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Yall[ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = Yall[:, :, U]; Y = Ytr.mean(1); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]
    c = CTRL[(f'{sb}_{ss}', f'{tb}_{ts}')]; best = c['comparisons']['K0_W_diff_vs_best_learned']['best_learned']
    sc = {k: np.full(nm, np.nan) for k in ('r0_anatomical', 'W_diff', best)}
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
        th, sl = tr_.fit_transfer(Ds[fit], Xu[fit])
        preds = dict(r0_anatomical=Xu[te], W_diff=tr_.wiring_predict(Xf[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'))
        if best in ('ridge_cf', 'kernel_ridge'): preds[best] = L.select(L.LEARNERS[best], Xu[fit], Y[fit], Ytr[fit], fold[fit])[0].predict(Xu[te])
        else: preds[best] = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]).predict(Xu[te])[best]
        for k, p_ in preds.items(): sc[k][te] = tr_.primary(p_, Ytr[te])
    r = dict(source=f'{sb}_{ss}', target=f'{tb}_{ts}', best_learned=best)
    for name, other in (('W_diff_minus_no_correction', 'r0_anatomical'), ('W_diff_minus_best_learned', best)):
        d = sc['W_diff'] - sc[other]; v = grouped(d, ok, lambda i: sets[i])
        want = c['comparisons']['K0_W_diff_vs_r0' if other == 'r0_anatomical' else 'K0_W_diff_vs_best_learned']['median']
        e = dict(channel_sets=dict(n=int(len(v)), median=round(float(np.median(v)), 4), ci95=boot(v)), reproduces_controls=bool(round(float(np.median(v)), 4) == want), controls_median=want)
        vc = grouped(d, ok, lambda i: mixtures[i]['channels'][0] if mixtures[i]['kind'] == 'single' else None)
        e['single_channels'] = dict(n=int(len(vc)), median=round(float(np.median(vc)), 4) if len(vc) else None, ci95=boot(vc))
        r[name] = e
    R.append(r); print(r, flush=True)
ok_all = all(r[k]['reproduces_controls'] for r in R for k in ('W_diff_minus_no_correction', 'W_diff_minus_best_learned'))
json.dump(dict(note='descriptive; bootstrap of the median, 10,000 resamples, seed 20261207', reproduces_controls=ok_all, directions=R), open(out / 'results.json', 'w'), indent=1)
print('REPRODUCES CONTROLS:', ok_all); print('HEADLINE CI DONE')
