"""Stronger learned baselines and a learning curve for the two-animal study, as frozen in docs/analysis_plan_baselines.md.
One directed pair per process:
  python scripts/xa_baselines.py --pair 0        # 0-3: the primary pairs, with the learning curve; 4-7: within-animal pairs, current size only
-> results/baselines/pair_<source>__<target>.json
Units, test stimuli, the noise ceiling, r0, r3 and W-diff are computed as in scripts/xa_analyze.py; at the current
training size they must reproduce results/crossanimal_official/results.json (checked in the output)."""
import argparse, json, time
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--pair', type=int, required=True)
ap.add_argument('--res', default='results/crossanimal_official'); ap.add_argument('--ext', default='results/crossanimal_ext'); ap.add_argument('--out', default='results/baselines')
ap.add_argument('--sizes', default='0.25,0.5,1,2,4'); a = ap.parse_args()
res, ext, out = Path(a.res), Path(a.ext), Path(a.out); out.mkdir(parents=True, exist_ok=True); t0 = time.time()
lib, xlib = json.load(open(res / 'library.json')), json.load(open(ext / 'library.json')); assert lib['folds'] == xlib['folds']
mix = lib['mixtures'] + xlib['mixtures']; n0, nm = len(lib['mixtures']), len(mix); nfold = len(lib['folds'])
fold = np.array([m['fold'] for m in mix]); kind = np.array([m['kind'] for m in mix]); is_ext = np.arange(nm) >= n0
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); T = len(types)
elig_t = np.ones(T, bool)
for b in B.values():
    na = b.group_matrix(types, 'all')[1].reshape(T, 2); nr = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (nr > 0).all(1) & (na == nr).all(1)
elig = np.concatenate([elig_t, elig_t])
keys = [(b, s) for b in X.BRAINS for s in X.SIDES]
primary_pairs = [(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] == k2[1]]; within = [(k1, k2) for k1 in keys for k2 in keys if k1[0] == k2[0] and k1 != k2]
src, tgt = (primary_pairs + within)[a.pair]; curve = a.pair < 4; sizes = [float(s) for s in a.sizes.split(',')] if curve else [1.0]

def instance(bname, sname):
    b = B[bname]; si = X.SIDES.index(sname); P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); o = frame_order(T, si); Fs, ign = [], []
    for folder, items in ((res, lib['mixtures']), (ext, xlib['mixtures'])):
        meta = json.load(open(folder / f'meta_{bname}_{sname}.json')); assert [i['id'] for i in meta['items']] == [m['id'] for m in items]
        M = sp.load_npz(folder / f'counts_{bname}_{sname}.npz').tocsr().astype(float)
        Fs.append((np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(len(items), meta['trials'], 2 * T))
        ign += [i['ignited_at_step'] is not None for i in meta['items']]
    return dict(F=np.concatenate(Fs), S=S[o][:, o].tocsc(), n=n_all[o], ign=np.array(ign))
A, Bt = instance(*src), instance(*tgt); del B
ok = ~(A['ign'] | Bt['ign']); orig = ~is_ext
Xf = A['F'].mean(1); Yall = Bt['F']
U = elig & ((A['F'][ok & orig] > 0).any((0, 1)) | (Yall[ok & orig] > 0).any((0, 1))); units = np.flatnonzero(U)       # units as in the main analysis: from the main library only
Xu = Xf[:, U]; Ytr = Yall[:, :, U]; Y = Ytr.mean(1); ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]
rng = np.random.default_rng(0); order = np.concatenate([rng.permutation(np.flatnonzero(orig)), rng.permutation(np.flatnonzero(is_ext))])   # main-library stimuli first

def fit_set(f, size):
    """Fitting stimuli for test fold f at a multiple of the current training-set size: main-library stimuli first."""
    pool = [i for i in order if ok[i] and fold[i] != f and kind[i] != 'reserved']; n1 = sum(1 for i in pool if orig[i])
    n = min(int(round(n1 * size)), len(pool))          # the whole pool if stimuli that trip the guard leave fewer
    return np.sort(np.array(pool[:n])), n1             # ascending order, so that at x1 this is the fitting set of the main analysis, row for row

def evaluate(fit, te):
    """Scores (per test stimulus) of every predictor fitted on `fit`."""
    g = fold[fit]; sc, hyp = {}, {}
    sc['r0_anatomical'] = tr_.primary(Xu[te], Ytr[te])
    lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]); sc['r3_ridge_identity'] = tr_.primary(lad.predict(Xu[te])['r3_ridge_identity'], Ytr[te]); hyp['r3_ridge_identity'] = lad.hyper
    th, sl = tr_.fit_transfer(Ds[fit], Xu[fit]); sc['W_diff'] = tr_.primary(tr_.wiring_predict(Xf[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl), Ytr[te])
    for name, cls in L.LEARNERS.items():
        if name == 'wired_ridge':
            m, h = L.select(cls, Xu[fit], Y[fit], Ytr[fit], g, dict(Xfull=Xf[fit], S_tgt=Bt['S'], units=units)); p = m.predict(Xu[te], xfull=Xf[te])
        else:
            m, h = L.select(cls, Xu[fit], Y[fit], Ytr[fit], g); p = m.predict(Xu[te])
        sc[name] = tr_.primary(p, Ytr[te]); hyp[name] = h
    return sc, hyp

def table(sc, mask):
    rows = {k: tr_.summarise(v[mask], ceil[mask], None if k == 'r0_anatomical' else sc['r0_anatomical'][mask]) for k, v in sc.items()}
    for k in sc:
        if k not in ('r0_anatomical', 'W_diff'):
            d = (sc['W_diff'] - sc[k])[mask]; g = np.isfinite(d)
            rows[k]['W_diff_minus_this'] = dict(median=round(float(np.median(d[g])), 4), wilcoxon_p=tr_.wilcoxon_p(d), n_better=int((d[g] > 1e-12).sum()), n_worse=int((d[g] < -1e-12).sum()))
    return rows

result = dict(plan='docs/analysis_plan_baselines.md', source='_'.join(src), target='_'.join(tgt), n_units=int(U.sum()), learning_curve=curve, new_channels={}, n_fit={}, hyper={})
test_mask = ok & orig
for size in sizes:
    sc = None; nfit = []; hyps = []
    for f in range(nfold):
        te = test_mask & (fold == f); fit, n1 = fit_set(f, size); nfit.append(len(fit))
        s_, h_ = evaluate(fit, te); hyps.append(h_)
        if sc is None: sc = {k: np.full(nm, np.nan) for k in s_}
        for k, v in s_.items(): sc[k][te] = v
        print(f'{src}->{tgt} size x{size} fold {f}: fitted on {len(fit)} ({n1} at x1), {time.time() - t0:.0f} s', flush=True)
    key = f'x{size:g}'; result['new_channels'][key] = table(sc, test_mask); result['n_fit'][key] = nfit; result['hyper'][key] = hyps
# known channels at the current size: fit on all non-reserved main-library stimuli, test on the reserved ones
te = test_mask & (kind == 'reserved'); fit = np.flatnonzero(test_mask & (kind != 'reserved')); s_, h_ = evaluate(fit, te)
sk = {k: np.full(nm, np.nan) for k in s_}
for k, v in s_.items(): sk[k][te] = v
result['known_channels'] = table(sk, te); result['hyper']['known'] = h_
# the current-size numbers must be those of the main analysis
ref = next(p for sec in ('across_primary', 'within_animal') for p in json.load(open(res / 'results.json'))[sec] if (p['source'], p['target']) == (result['source'], result['target']))
result['reproduces_main_analysis'] = {k: dict(here=result['new_channels']['x1'][k]['median'], main=ref['new_channels'][k]['median']) for k in ('r0_anatomical', 'r3_ridge_identity', 'W_diff')}
result['wall_s'] = round(time.time() - t0)
json.dump(result, open(out / f"pair_{result['source']}__{result['target']}.json", 'w'), indent=1)
print(json.dumps(result['reproduces_main_analysis'])); print({k: {n: v['median'] for n, v in t.items()} for k, t in result['new_channels'].items()})
