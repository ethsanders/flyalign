"""Learned maps with widened hyper-parameter grids and clipped predictions (docs/analysis_plan_learners.md; audit finding 7).
Analysis only, on results/crossanimal_official and results/crossanimal_ext.  One primary direction per process:
  FLYALIGN_MALE_SOURCE=official python scripts/xa_learners.py --pair 0        # 0-3
-> results/learners/pair_<source>__<target>.json
Units, test stimuli, fitting sets, r0, the ladder and W-diff are computed as in scripts/xa_baselines.py; with the frozen
grids and without clipping the script must reproduce results/baselines and results/controls (checked in the output).
--dry: code test that shows no result of the plan (one fold, three learners, the target stimuli shuffled; the only thing
computed on unshuffled data is which setting the frozen grid selects, which results/baselines already records)."""
import argparse, json, time
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign.params import LIFParams
from flyalign import translate as tr_
from flyalign import learners as L
from flyalign import learners_ext as LX
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--pair', type=int, required=True, choices=range(4))
ap.add_argument('--res', default='results/crossanimal_official'); ap.add_argument('--ext', default='results/crossanimal_ext'); ap.add_argument('--out', default=None)
ap.add_argument('--base', default='results/baselines'); ap.add_argument('--controls', default='results/controls')
ap.add_argument('--sizes', default='1,4'); ap.add_argument('--tol', type=float, default=1e-3); ap.add_argument('--max-ext', type=int, default=6)
ap.add_argument('--dry', action='store_true'); a = ap.parse_args()
res, ext, base, ctl = Path(a.res), Path(a.ext), Path(a.base), Path(a.controls)
out = Path(a.out or ('results/learners_dry' if a.dry else 'results/learners')); out.mkdir(parents=True, exist_ok=True); t0 = time.time()
L.MLP.device = 'cpu'; RMAX = 1.0 / LIFParams().t_rfc                         # no unit contains a stimulated neuron, so no group rate can exceed 1 / refractory period
ACT = ('gain_cf', 'ridge_cf', 'reduced_rank', 'kernel_ridge', 'mlp_robust'); HYB = 'wired_ridge'
LADDER = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity', 'r3_clipped'); VARIANTS = ('frozen', 'frozen_clipped', 'ext')
names = ('gain_cf', 'ridge_cf', 'kernel_ridge') if a.dry else ACT + (HYB,)
sizes = [1.0] if a.dry else [float(s) for s in a.sizes.split(',')]; max_ext = min(a.max_ext, 2) if a.dry else a.max_ext
activity_only = lambda k: k in LADDER or k.split('__')[0] in ACT

# ---- data: exactly as scripts/xa_baselines.py ---------------------------------------------------------------------------
lib, xlib = json.load(open(res / 'library.json')), json.load(open(ext / 'library.json')); assert lib['folds'] == xlib['folds']
mix = lib['mixtures'] + xlib['mixtures']; n0, nm = len(lib['mixtures']), len(mix); nfold = len(lib['folds'])
fold = np.array([m['fold'] for m in mix]); kind = np.array([m['kind'] for m in mix]); is_ext = np.arange(nm) >= n0
sets = [(m['fold'], tuple(m['channels'])) for m in mix]                     # distinct channel sets: the unit of every test
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); T = len(types)
elig_t = np.ones(T, bool)
for b in B.values():
    na = b.group_matrix(types, 'all')[1].reshape(T, 2); nr = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (nr > 0).all(1) & (na == nr).all(1)
elig = np.concatenate([elig_t, elig_t])
keys = [(b, s) for b in X.BRAINS for s in X.SIDES]
src, tgt = [(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] == k2[1]][a.pair]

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
U = elig & ((A['F'][ok & orig] > 0).any((0, 1)) | (Yall[ok & orig] > 0).any((0, 1))); units = np.flatnonzero(U)
Xu = Xf[:, U]; Ytr = Yall[:, :, U]; Y = Ytr.mean(1); ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]
rng = np.random.default_rng(0); order = np.concatenate([rng.permutation(np.flatnonzero(orig)), rng.permutation(np.flatnonzero(is_ext))])   # main-library stimuli first
test_mask = ok & orig; folds_run = [0] if a.dry else list(range(nfold))
sname, tname = '_'.join(src), '_'.join(tgt)
ref_b = json.load(open(base / f'pair_{sname}__{tname}.json'))                  # the frozen run of docs/analysis_plan_baselines.md

def fit_set(f, size):
    """Fitting stimuli for test fold f at a multiple of the current training-set size (scripts/xa_baselines.py)."""
    pool = [i for i in order if ok[i] and fold[i] != f and kind[i] != 'reserved']; n1 = sum(1 for i in pool if orig[i])
    return np.sort(np.array(pool[:min(int(round(n1 * size)), len(pool))])), n1

def set_stat(d, mask):
    """scripts/xa_controls.py: differences averaged within each distinct (fold, channels) set, signed-rank test over sets."""
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)): g.setdefault(sets[i], []).append(d[i])
    v = np.array([np.mean(x) for x in g.values()])
    if len(v) == 0: return dict(n_sets=0, median=None, n_better=0, n_worse=0, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v))
    return dict(n_sets=int(len(v)), median=round(med, 4), n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))

dry_note = None
if a.dry:
    # the one thing computed on unshuffled data: the setting the frozen grid selects (fold 0, current size), already on record
    fit, _ = fit_set(0, 1.0); stored = ref_b['hyper']['x1'][0]; chk = {}
    for nme in ('ridge_cf', 'kernel_ridge'):
        h0 = LX.select_ext(nme, Xu[fit], Y[fit], Ytr[fit], fold[fit], RMAX, max_ext=0)['record']['frozen']; chk[nme] = dict(here=h0, stored=stored[nme], equal=h0 == stored[nme])
    print('DRY: frozen-grid selections against results/baselines:', json.dumps(chk), flush=True)
    perm = np.random.default_rng(12345).permutation(nm); Ytr = Ytr[perm]; Y = Ytr.mean(1); ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1])
    dry_note = dict(targets_shuffled=True, frozen_selection_check=chk, folds=folds_run, learners=list(names), max_ext=max_ext)

def evaluate(fit, te):
    """Scores (per test stimulus) of every predictor fitted on `fit`, and the record of every hyper-parameter search."""
    g = fold[fit]; P = dict(r0_anatomical=Xu[te]); sel = {}
    lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]); P.update(lad.predict(Xu[te])); P['r3_clipped'] = LX.clip(P['r3_ridge_identity'], RMAX); sel['ladder'] = lad.hyper
    th, sl = tr_.fit_transfer(Ds[fit], Xu[fit]); P['W_diff'] = tr_.wiring_predict(Xf[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl)
    for nme in names:
        wired = nme == HYB; kw = dict(xfull=Xf[te]) if wired else {}
        r = LX.select_ext(nme, Xu[fit], Y[fit], Ytr[fit], g, RMAX, extra=dict(Xfull=Xf[fit], S_tgt=Bt['S'], units=units) if wired else None, tol=a.tol, max_ext=max_ext)
        p0 = r['model_frozen'].predict(Xu[te], **kw); P[nme + '__frozen'] = p0; P[nme + '__frozen_clipped'] = LX.clip(p0, RMAX)
        P[nme + '__ext'] = LX.clip(r['model'].predict(Xu[te], **kw), RMAX); sel[nme] = r['record']
    return {k: tr_.primary(p, Ytr[te]) for k, p in P.items()}, sel

def tables(sc, mask):
    r0, W = sc['r0_anatomical'], sc['W_diff']; n_r0 = int((mask & np.isfinite(r0)).sum())
    stim = {k: tr_.summarise(v[mask], ceil[mask], None if k == 'r0_anatomical' else r0[mask]) for k, v in sc.items()}
    n_def = {k: int((mask & np.isfinite(v)).sum()) for k, v in sc.items()}
    vs_r0 = {k: set_stat(v - r0, mask) for k, v in sc.items() if k != 'r0_anatomical'}; w_minus = {k: set_stat(W - v, mask) for k, v in sc.items() if k != 'W_diff'}
    cand = [k for k in sc if activity_only(k) and stim[k]['median'] is not None and n_def[k] >= 0.9 * n_r0]         # the plan's rule for a defined score
    best = max(cand, key=lambda k: stim[k]['median']) if cand else None; gW = vs_r0['W_diff']['median']
    frac = {k: None if vs_r0[k]['median'] is None or not gW or gW <= 0 else round(vs_r0[k]['median'] / gW, 4) for k in cand}
    return dict(n_test_stimuli=int(mask.sum()), n_channel_sets=len({sets[i] for i in np.flatnonzero(mask)}), n_defined=n_def, stimulus_level=stim,
                gain_over_r0=vs_r0, W_diff_minus=w_minus, candidates=cand, excluded_undefined=[k for k in sc if activity_only(k) and k not in cand],
                best_learned=None if best is None else dict(name=best, test_median=stim[best]['median'], **w_minus[best]), gain_as_fraction_of_W_diff_gain=frac)

result = dict(plan='docs/analysis_plan_learners.md', dry=bool(a.dry), dry_note=dry_note, source=sname, target=tname, n_units=int(U.sum()), r_max_hz=round(RMAX, 3), tol=a.tol,
              max_ext=max_ext, learners=list(names), sizes={})
for size in sizes:
    key = f'x{size:g}'; sc = None; nfit = []; sels = []
    for f in folds_run:
        te = test_mask & (fold == f); fit, n1 = fit_set(f, size); nfit.append(int(len(fit))); s_, sel = evaluate(fit, te); sels.append(sel)
        if sc is None: sc = {k: np.full(nm, np.nan) for k in s_}
        for k, v in s_.items(): sc[k][te] = v
        print(f'{sname}->{tname} {key} fold {f}: fitted on {len(fit)} ({n1} at x1), {time.time() - t0:.0f} s; ' + '; '.join(f"{n_}: {sel[n_]['selected']} {sel[n_]['status']}" for n_ in names), flush=True)
    result['sizes'][key] = dict(n_fit=nfit, selection=sels, **tables(sc, test_mask & np.isin(fold, folds_run)))

if not a.dry:
    # with the frozen grids and without clipping this must be the earlier analyses, to four decimals
    here = lambda key, k: result['sizes'][key]['stimulus_level'][k]['median']; same = lambda x, y: x is not None and y is not None and abs(x - y) < 1e-4
    OLD = dict(r0_anatomical='r0_anatomical', r3_ridge_identity='r3_ridge_identity', W_diff='W_diff', ridge_cf__frozen='ridge_cf', reduced_rank__frozen='reduced_rank',
               kernel_ridge__frozen='kernel_ridge', wired_ridge__frozen='wired_ridge')
    rb = [dict(size=key, predictor=old, here=here(key, new), stored=ref_b['new_channels'][key][old]['median']) for key in result['sizes'] if key in ref_b['new_channels'] for new, old in OLD.items()]
    mlp = [dict(size=key, here=here(key, 'mlp_robust__frozen'), stored=ref_b['new_channels'][key]['mlp_robust']['median']) for key in result['sizes'] if key in ref_b['new_channels'] and 'mlp_robust' in ref_b['new_channels'][key]]
    hs = [dict(size=key, fold=f, learner=n_, here=result['sizes'][key]['selection'][f][n_]['frozen'], stored=ref_b['hyper'][key][f][n_]) for key in result['sizes'] if key in ref_b['hyper']
          for f in range(nfold) for n_ in ('ridge_cf', 'reduced_rank', 'kernel_ridge', 'wired_ridge')]
    rc = []
    if 'x1' in result['sizes']:
        refc = next(r for r in json.load(open(ctl / 'results.json'))['across_primary'] if (r['source'], r['target']) == (sname, tname))
        rc = [dict(predictor=old, here=here('x1', new), stored=refc['medians'][old]) for new, old in (('r0_anatomical', 'r0_anatomical'), ('r1_global_gain', 'r1_global_gain'), ('r2_gain_per_unit', 'r2_gain_per_unit'),
              ('r3_ridge_identity', 'r3_ridge_identity'), ('ridge_cf__frozen', 'ridge_cf'), ('kernel_ridge__frozen', 'kernel_ridge'), ('W_diff', 'W_diff'))]
    result['reproduction'] = dict(baselines=rb, controls=rc, mlp_robust_cpu_against_stored_gpu=mlp, frozen_selections_equal=sum(h['here'] == h['stored'] for h in hs), frozen_selections_compared=len(hs),
                                  frozen_selections_differing=[h for h in hs if h['here'] != h['stored']], holds=bool(rb and all(same(x['here'], x['stored']) for x in rb + rc)))
result['wall_s'] = round(time.time() - t0)
json.dump(result, open(out / f'pair_{sname}__{tname}.json', 'w'), indent=1)
print('written', (out / f'pair_{sname}__{tname}.json').as_posix(), '| dry' if a.dry else f"| reproduces the earlier analyses: {result['reproduction']['holds']}", f'| {result["wall_s"]} s')
