"""Matching-error test (docs/analysis_plan_matching.md).  Analysis only.
Is the gain of the wiring correction over no correction carried by cell types whose match between the two connectomes
is doubtful?  Each cell type is graded from wiring alone (neuron counts per side; the pattern of its inputs in the
two connectomes, as in scripts/xa_sideflip.py); the main study's predictions are then scored on the units of
high-confidence types only, and on the rest.
  FLYALIGN_MALE_SOURCE=official python scripts/xa_matching.py --res results/crossanimal_official --out results/matching [--mask-only]
-> <out>/results.json (or <out>/mask.json with --mask-only, which reads no activity)"""
import argparse, json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/crossanimal_official'); ap.add_argument('--out', default='results/matching')
ap.add_argument('--mask-only', action='store_true'); a = ap.parse_args(); res = Path(a.res); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
B = X.load('both'); fw, ma = B['flywire'], B['male']
types = np.array(sorted((set(fw.cell_type) | set(ma.cell_type)) - {''})); T = len(types); lut = {t: i for i, t in enumerate(types)}

# ---- the eligible types of the main study (as in xa_controls.py)
elig_t = np.ones(T, bool)
for b in B.values():
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)

# ---- match confidence per type, from wiring only (fixed in the plan)
W = {}; N = {}
for k, b in (('flywire', fw), ('male', ma)):
    S, n = b.group_wiring(types); W[k] = abs(S).tocsc(); N[k] = n.reshape(T, 2)
def io(k, t, s):
    col = np.asarray(W[k][:, t * 2 + s].todense()).ravel() / max(N[k][t, s], 1); return np.concatenate([col[s::2], col[1 - s::2]])
def corr(x, y):
    x = np.log1p(x); y = np.log1p(y)
    return np.nan if x.std() == 0 or y.std() == 0 else float(np.corrcoef(x, y)[0, 1])
r_same = np.full(T, np.nan); r_swap = np.full(T, np.nan); judged = np.zeros(T, bool)
sw = lambda v: np.concatenate([v[T:], v[:T]])
for t in np.flatnonzero(elig_t):
    f = [io('flywire', t, s) for s in (0, 1)]; m = [io('male', t, s) for s in (0, 1)]
    if min(x.sum() for x in f + m) < 20: continue
    r_same[t] = np.nanmean([corr(f[s], m[s]) for s in (0, 1)]); r_swap[t] = np.nanmean([corr(f[s], sw(m[s])) for s in (0, 1)]); judged[t] = True
ratio = N['flywire'] / np.maximum(N['male'], 1)
count_ok = ((ratio >= 0.8) & (ratio <= 1.25)).all(1)
cut = float(np.nanmedian(r_same[judged]))
hc_t = judged & count_ok & (r_same >= cut) & ~(r_swap > r_same + 0.1)
mask = dict(n_types_eligible=int(elig_t.sum()), n_types_judged=int(judged.sum()), r_same_median_cut=round(cut, 4),
            n_count_ok=int((elig_t & count_ok).sum()), n_high_confidence=int(hc_t.sum()), n_ambiguous_side=int((judged & (r_swap > r_same + 0.1)).sum()),
            high_confidence_neurons=dict(flywire=int(N['flywire'][hc_t].sum()), male=int(N['male'][hc_t].sum())),
            eligible_neurons=dict(flywire=int(N['flywire'][elig_t].sum()), male=int(N['male'][elig_t].sum())))
json.dump(dict(mask, high_confidence_types=types[hc_t].tolist()), open(out / 'mask.json', 'w'), indent=1)
print('MASK', mask)
if a.mask_only: raise SystemExit(0)

# ---- activity, units and predictions as in xa_controls.py (main study's library, folds and fitting)
lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures)
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
sets = [(m['fold'], tuple(m['channels'])) for m in mixtures]
elig = np.concatenate([elig_t, elig_t]); hc = np.concatenate([hc_t, hc_t])
inst = {}
for bname, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types)
    for si, sname in enumerate(X.SIDES):
        meta = json.load(open(res / f'meta_{bname}_{sname}.json')); assert [i['id'] for i in meta['items']] == [m['id'] for m in mixtures]
        M = sp.load_npz(res / f'counts_{bname}_{sname}.npz').tocsr().astype(float); o = frame_order(T, si)
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
        inst[(bname, sname)] = dict(F=F, S=S[o][:, o].tocsc(), n=n_all[o], ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
LEARNED = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity', 'ridge_cf', 'kernel_ridge'); KEYS = ('r0_anatomical', 'W_diff') + LEARNED


def set_stat(d, ok):
    g = {}
    for i in np.flatnonzero(ok & np.isfinite(d)): g.setdefault(sets[i], []).append(d[i])
    v = np.array([np.mean(x) for x in g.values()])
    if len(v) == 0: return dict(n_sets=0, median=None, n_better=0, n_worse=0, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v))
    return dict(n_sets=int(len(v)), median=round(med, 4), n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))


def run_pair(src, tgt):
    A, Bt = inst[src], inst[tgt]; ok = ~(A['ign'] | Bt['ign']); Xf = A['F'].mean(1); Yall = Bt['F']
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Yall[ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = Yall[:, :, U]; Y = Ytr.mean(1)
    Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]; subsets = dict(all=np.ones(U.sum(), bool), high=hc[U], rest=~hc[U])
    sc = {s: {k: np.full(nm, np.nan) for k in KEYS} for s in subsets}
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
        lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]); th, sl = tr_.fit_transfer(Ds[fit], Xu[fit])
        preds = dict(r0_anatomical=Xu[te], **lad.predict(Xu[te]), W_diff=tr_.wiring_predict(Xf[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'))
        for name in ('ridge_cf', 'kernel_ridge'):
            preds[name] = L.select(L.LEARNERS[name], Xu[fit], Y[fit], Ytr[fit], fold[fit])[0].predict(Xu[te])
        for s, um in subsets.items():
            if um.sum() < 200: continue
            for k in KEYS: sc[s][k][te] = tr_.primary(preds[k][:, um], Ytr[te][:, :, um])
    r = dict(source=src[0] + '_' + src[1], target=tgt[0] + '_' + tgt[1], n_mixtures_analysed=int(ok.sum()))
    for s, um in subsets.items():
        e = dict(n_units=int(um.sum()), testable=bool(um.sum() >= 200))
        if e['testable']:
            ceil = tr_.corr_rows(Ytr[:, 0][:, um], Ytr[:, 1][:, um]); med = lambda k: tr_.summarise(sc[s][k][ok], ceil[ok])['median']
            best = max(LEARNED, key=lambda k: med(k) if med(k) is not None else -9)
            e.update(ceiling=round(float(np.nanmedian(ceil[ok])), 4), medians={k: med(k) for k in KEYS}, best_learned=best,
                     W_diff_vs_r0=set_stat(sc[s]['W_diff'] - sc[s]['r0_anatomical'], ok), W_diff_vs_best_learned=set_stat(sc[s]['W_diff'] - sc[s][best], ok))
        r[s] = e
    if r['all']['testable'] and r['high']['testable']:
        g_all, g_hi = r['all']['W_diff_vs_r0']['median'], r['high']['W_diff_vs_r0']['median']
        r['gain_ratio_high_over_all'] = None if not g_all else round(g_hi / g_all, 4)
    return r


PAIRS = [(('flywire', 'left'), ('male', 'left')), (('flywire', 'right'), ('male', 'right')), (('male', 'left'), ('flywire', 'left')), (('male', 'right'), ('flywire', 'right'))]
R = [run_pair(s, t) for s, t in PAIRS]
hi = [r['high'] for r in R]
verdict = dict(MT1=all(h['testable'] and h['W_diff_vs_r0']['holds'] for h in hi), MT2=all(h['testable'] and h['W_diff_vs_best_learned']['holds'] for h in hi),
               MT3=all(r.get('gain_ratio_high_over_all') is not None and r['gain_ratio_high_over_all'] >= 0.5 for r in R))
json.dump(dict(plan='docs/analysis_plan_matching.md', side_rule=X.SIDE_RULE, mask=mask, directions=R, verdict=verdict), open(out / 'results.json', 'w'), indent=1)
for r in R: print(r['source'], '->', r['target'], {s: (r[s]['n_units'], r[s].get('medians', {}).get('r0_anatomical'), r[s].get('medians', {}).get('W_diff'), r[s].get('W_diff_vs_r0', {}).get('median')) for s in ('all', 'high', 'rest')}, 'ratio', r.get('gain_ratio_high_over_all'))
print('VERDICT', verdict); print('MATCHING DONE')
