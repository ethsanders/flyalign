"""Metric check for the two-animal study, as frozen in docs/analysis_plan_metrics.md.  One directed pair per process:
  python scripts/xa_metrics.py --pair 0        # 0-3 primary, 4-7 within-animal
-> results/metrics/pair_<source>__<target>.json
Predictions are made once per test fold (as in scripts/xa_analyze.py and scripts/xa_baselines.py at the current
training size) and scored under every metric of the plan."""
import argparse, json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from scipy import stats
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--pair', type=int, required=True); ap.add_argument('--res', default='results/crossanimal_official'); ap.add_argument('--out', default='results/metrics'); a = ap.parse_args()
res, out = Path(a.res), Path(a.out); out.mkdir(parents=True, exist_ok=True)
lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); nfold = len(lib['folds'])
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures])
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); T = len(types)
elig_t = np.ones(T, bool)
for b in B.values():
    na = b.group_matrix(types, 'all')[1].reshape(T, 2); nr = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (nr > 0).all(1) & (na == nr).all(1)
elig = np.concatenate([elig_t, elig_t]); keys = [(b, s) for b in X.BRAINS for s in X.SIDES]
pairs = [(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] == k2[1]] + [(k1, k2) for k1 in keys for k2 in keys if k1[0] == k2[0] and k1 != k2]; src, tgt = pairs[a.pair]

def instance(bname, sname):
    b = B[bname]; si = X.SIDES.index(sname); P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); o = frame_order(T, si)
    meta = json.load(open(res / f'meta_{bname}_{sname}.json')); M = sp.load_npz(res / f'counts_{bname}_{sname}.npz').tocsr().astype(float)
    F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
    return dict(F=F, S=S[o][:, o].tocsc(), n=n_all[o], ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
A, Bt = instance(*src), instance(*tgt); del B
ok = ~(A['ign'] | Bt['ign']); Xf = A['F'].mean(1); Yall = Bt['F']
U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Yall[ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = Yall[:, :, U]; Y = Ytr.mean(1); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]; nU = int(U.sum())

# ---- predictions, once ------------------------------------------------------------------------------------------
PRED = ('r0_anatomical', 'r3_ridge_identity', 'ridge_cf', 'kernel_ridge', 'W_diff'); LEARNED = PRED[1:4]
pred = {k: np.full((nm, nU), np.nan) for k in PRED}
for f in range(nfold):
    te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved'); g = fold[fit]
    pred['r0_anatomical'][te] = Xu[te]; pred['r3_ridge_identity'][te] = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]).predict(Xu[te])['r3_ridge_identity']
    th, sl = tr_.fit_transfer(Ds[fit], Xu[fit]); pred['W_diff'][te] = tr_.wiring_predict(Xf[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl)
    for name in ('ridge_cf', 'kernel_ridge'): pred[name][te] = L.select(L.LEARNERS[name], Xu[fit], Y[fit], Ytr[fit], g)[0].predict(Xu[te])

# ---- metrics: function (prediction (n, U), target trial (n, U), target trial mean (n, U)) -> score per stimulus ------
def rank_rows(M_): return stats.rankdata(M_, axis=1)
def without_loudest(k):
    def f(Pm, Yt, Ym):
        o = np.argsort(-Ym, axis=1, kind='stable')[:, k:]; r = np.arange(len(Ym))[:, None]
        return tr_.corr_rows(Pm[r, o], Yt[r, o])
    return f
def log_error(Pm, Yt, Ym):
    e = np.abs(np.log1p(np.maximum(Pm, 0)) - np.log1p(Yt)); act = (Pm > 0) | (Yt > 0); e = np.where(act, e, np.nan)
    with np.errstate(all='ignore'): return np.nanmedian(e, axis=1)
def log_error_target_active(Pm, Yt, Ym):
    # POST HOC (not in the plan): M4 takes its units from 'active in the prediction or in the target'.  The learned maps give a
    # small non-zero value to almost every unit, so their median is taken over some 2,000 units that are silent in the target
    # and scored as nearly perfect, while r0 and W-diff are scored on the few hundred units that respond.  Here the units
    # are the same for every predictor: those active in the target animal's trial mean.
    e = np.where(Ym > 0, np.abs(np.log1p(np.maximum(Pm, 0)) - np.log1p(Yt)), np.nan)
    with np.errstate(all='ignore'): return np.nanmedian(e, axis=1)
METRICS = dict(M0_pearson_rate=(lambda Pm, Yt, Ym: tr_.corr_rows(Pm, Yt), +1), M1_pearson_log_rate=(lambda Pm, Yt, Ym: tr_.corr_rows(np.log1p(np.maximum(Pm, 0)), np.log1p(Yt)), +1),
               M2_spearman=(lambda Pm, Yt, Ym: tr_.corr_rows(rank_rows(Pm), rank_rows(Yt)), +1), M3a_pearson_without_20_loudest=(without_loudest(20), +1),
               M3b_pearson_without_100_loudest=(without_loudest(100), +1), M4_median_abs_log_error=(log_error, -1), X1_posthoc_log_error_on_target_active_units=(log_error_target_active, -1))
te_all = np.flatnonzero(ok); result = dict(plan='docs/analysis_plan_metrics.md', source='_'.join(src), target='_'.join(tgt), n_units=nU, n_stimuli=int(len(te_all)), metrics={})
for mname, (fn, sign) in METRICS.items():
    with np.errstate(invalid='ignore'):
        sc = {k: np.nanmean(np.stack([fn(pred[k][te_all], Ytr[te_all, t], Y[te_all]) for t in range(Ytr.shape[1])]), 0) for k in PRED}
        ceil = fn(Ytr[te_all, 0], Ytr[te_all, 1], Y[te_all])
    def cmp_(a_, b_):                                              # positive median difference = a_ better than b_ under this metric
        d = sign * (a_ - b_); g = np.isfinite(d)
        return dict(n=int(g.sum()), median_difference=round(float(np.median(d[g])), 4), wilcoxon_p=tr_.wilcoxon_p(d), n_better=int((d[g] > 1e-12).sum()), n_worse=int((d[g] < -1e-12).sum()))
    med = {k: round(float(np.nanmedian(v)), 4) for k, v in sc.items()}; best = (max if sign > 0 else min)(LEARNED, key=lambda k: med[k])
    result['metrics'][mname] = dict(higher_is_better=sign > 0, medians=med, n_defined={k: int(np.isfinite(v).sum()) for k, v in sc.items()}, median_units_predicted_nonzero={k: int(np.median((pred[k][te_all] > 0).sum(1))) for k in PRED}, median_units_active_in_target=int(np.median((Y[te_all] > 0).sum(1))), ceiling=round(float(np.nanmedian(ceil)), 4),
                                    W_diff_vs_r0=cmp_(sc['W_diff'], sc['r0_anatomical']), best_learned=best, W_diff_vs_best_learned=cmp_(sc['W_diff'], sc[best]),
                                    learned_vs_r0={k: cmp_(sc[k], sc['r0_anatomical']) for k in LEARNED})
json.dump(result, open(out / f"pair_{result['source']}__{result['target']}.json", 'w'), indent=1)
for k, v in result['metrics'].items(): print(result['source'], '->', result['target'], k, v['medians'], '| W vs r0', v['W_diff_vs_r0']['median_difference'], '%.1e' % v['W_diff_vs_r0']['wilcoxon_p'], '| vs', v['best_learned'], v['W_diff_vs_best_learned']['median_difference'], '%.1e' % v['W_diff_vs_best_learned']['wilcoxon_p'])
