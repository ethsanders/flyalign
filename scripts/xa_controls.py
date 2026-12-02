"""Controls for the two-animal result, exactly as frozen in docs/analysis_plan_controls.md.  Analysis only.
  FLYALIGN_MALE_SOURCE=official python scripts/xa_controls.py --res results/crossanimal_official --out results/controls
-> <out>/results.json   (nothing is printed before the file is written)"""
import argparse, json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from scipy import stats
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/crossanimal_official'); ap.add_argument('--out', default='results/controls')
a = ap.parse_args(); res = Path(a.res); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures)
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
sets = [(m['fold'], tuple(m['channels'])) for m in mixtures]                # distinct channel sets: the unit of every test
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); T = len(types)
lut = {t: i for i, t in enumerate(types)}; stim_cols = np.array(sorted(lut[c] for c in lib['channels']))
elig_t = np.ones(T, bool)
for b in B.values():
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t])

inst = {}
for bname, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); chan = b.sensory_channels(5)
    for si, sname in enumerate(X.SIDES):
        meta = json.load(open(res / f'meta_{bname}_{sname}.json')); assert [i['id'] for i in meta['items']] == [m['id'] for m in mixtures]
        M = sp.load_npz(res / f'counts_{bname}_{sname}.npz').tocsr().astype(float); o = frame_order(T, si); n = n_all[o]
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
        nom = np.zeros((nm, 2 * T)); ndrv = {c: int(len(chan[c][si])) for c in lib['channels']}      # frame column t = type t, stimulated side
        for mi, m in enumerate(mixtures):
            for c, r in zip(m['channels'], m['rates']): nom[mi, lut[c]] += r * ndrv[c] / max(n[lut[c]], 1)
        inst[(bname, sname)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, nom=nom, n_driven=ndrv, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))

pr = np.arange(T); idx = np.flatnonzero(elig_t); pr[idx] = np.random.default_rng(11).permutation(idx); perm_r = np.concatenate([pr, pr + T])
LADDER = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity'); LEARNED = LADDER + ('ridge_cf', 'kernel_ridge')
other = lambda k: (k[0], X.SIDES[1 - X.SIDES.index(k[1])])


def s_forward(nom, S, n, th, sl, gain, extra):
    """Stimulus-only forward model: stimulated groups held at gain * nominal rate, every other group = f(drive)."""
    fixed = nom > 0; R = gain * nom
    for _ in range(extra + 1):
        R = np.where(fixed, gain * nom, sl * np.maximum(tr_.drive(R, S, n) - th, 0))
    return R


def set_stat(d, mask):
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)): g.setdefault(sets[i], []).append(d[i])
    v = np.array([np.mean(x) for x in g.values()])
    if len(v) == 0: return dict(n_sets=0, median=None, n_better=0, n_worse=0, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v))
    return dict(n_sets=int(len(v)), median=round(med, 4), n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))


def run_pair(src, tgt):
    A, Bt, Ao, Bo = inst[src], inst[tgt], inst[other(src)], inst[other(tgt)]; ok = ~(A['ign'] | Bt['ign']); Xf = A['F'].mean(1); Yall = Bt['F']
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Yall[ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = Yall[:, :, U]; Y = Ytr.mean(1)
    ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]
    direct = np.zeros(2 * T, bool)
    for I in (A, Bt): direct |= np.asarray((I['S'].tocsr()[stim_cols] != 0).sum(0)).ravel() > 0
    um2 = ~direct[U]; k4 = bool(um2.sum() >= 200)
    sc = None; sc2 = None; gains = []
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
        lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]); th, sl = tr_.fit_transfer(Ds[fit], Xu[fit])
        w = lambda S_t, n_t, kindp='diff': tr_.wiring_predict(Xf[te], U, A['S'], A['n'], S_t, n_t, th, sl, 2, kindp)
        mk = A['nom'][fit] > 0; gain = float((Xf[fit][mk] * A['nom'][fit][mk]).sum() / max((A['nom'][fit][mk] ** 2).sum(), 1e-30)); gains.append(round(gain, 4))
        sf_t = s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gain, 2)[:, U]; sf_s = s_forward(A['nom'][te], A['S'], A['n'], th, sl, gain, 2)[:, U]
        preds = dict(r0_anatomical=Xu[te], **lad.predict(Xu[te]), W_diff=w(Bt['S'], Bt['n']), W_forward=w(Bt['S'], Bt['n'], 'forward'),
                     K1a_source_other_side=w(Ao['S'], Ao['n']), K1b_restricted_permutation=w(Bt['S'][perm_r][:, perm_r].tocsc(), Bt['n'][perm_r]),
                     K1c_target_other_side=w(Bo['S'], Bo['n']), K2_forward_source_wiring=w(A['S'], A['n'], 'forward'),
                     S_forward=sf_t, S_forward_source=sf_s, S_forward_11=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gain, 10)[:, U],
                     S_diff=np.maximum(Xu[te] + sf_t - sf_s, 0))
        for name in ('ridge_cf', 'kernel_ridge'):
            preds[name] = L.select(L.LEARNERS[name], Xu[fit], Y[fit], Ytr[fit], fold[fit])[0].predict(Xu[te])
        if sc is None:
            sc = {k: np.full(nm, np.nan) for k in preds}; sc2 = {k: np.full(nm, np.nan) for k in ('r0_anatomical', 'W_diff') + LEARNED}
        for k, p_ in preds.items(): sc[k][te] = tr_.primary(p_, Ytr[te])
        if k4:
            for k in sc2: sc2[k][te] = tr_.primary(preds[k][:, um2], Ytr[te][:, :, um2])
    med = lambda v, c=ceil: tr_.summarise(v[ok], c[ok])['median']
    best = max(LEARNED, key=lambda k: med(sc[k]) if med(sc[k]) is not None else -9); D = lambda x, y: sc[x] - sc[y]
    comp = dict(K0_W_diff_vs_r0=set_stat(D('W_diff', 'r0_anatomical'), ok), K0_W_diff_vs_best_learned=dict(best_learned=best, **set_stat(D('W_diff', best), ok)),
                K1a_true_vs_source_other_side=set_stat(D('W_diff', 'K1a_source_other_side'), ok), K1b_true_vs_restricted_permutation=set_stat(D('W_diff', 'K1b_restricted_permutation'), ok),
                K1c_true_vs_target_other_side=set_stat(D('W_diff', 'K1c_target_other_side'), ok), K2_forward_target_vs_source_wiring=set_stat(D('W_forward', 'K2_forward_source_wiring'), ok),
                K3_W_diff_vs_S_forward=set_stat(D('W_diff', 'S_forward'), ok), K3_W_forward_vs_S_forward=set_stat(D('W_forward', 'S_forward'), ok),
                K3_W_diff_vs_S_forward_11=set_stat(D('W_diff', 'S_forward_11'), ok), K3_W_diff_vs_S_diff=set_stat(D('W_diff', 'S_diff'), ok),
                K3_S_forward_target_vs_source=set_stat(D('S_forward', 'S_forward_source'), ok), K3_S_forward_vs_r0=set_stat(D('S_forward', 'r0_anatomical'), ok))
    k4res = dict(testable=k4, n_units=int(um2.sum()))
    if k4:
        ceil2 = tr_.corr_rows(Ytr[:, 0][:, um2], Ytr[:, 1][:, um2]); m2 = lambda k: tr_.summarise(sc2[k][ok], ceil2[ok])['median']
        best2 = max(LEARNED, key=lambda k: m2(k) if m2(k) is not None else -9)
        k4res.update(medians={k: m2(k) for k in sc2}, W_diff_vs_r0=set_stat(sc2['W_diff'] - sc2['r0_anatomical'], ok),
                     W_diff_vs_best_learned=dict(best_learned=best2, **set_stat(sc2['W_diff'] - sc2[best2], ok)))
    # K5: unequal numbers of stimulated neurons
    ratio = {c: A['n_driven'][c] / Bt['n_driven'][c] for c in lib['channels']}; d0 = D('W_diff', 'r0_anatomical'); chan = {}
    for i, m in enumerate(mixtures):
        if m['kind'] == 'single' and ok[i] and np.isfinite(d0[i]): chan.setdefault(m['channels'][0], []).append(d0[i])
    cs = sorted(chan); cg = np.array([np.mean(chan[c]) for c in cs]); lr = np.array([abs(np.log(ratio[c])) for c in cs])
    rho = stats.spearmanr(cg, lr) if len(cs) > 3 else None
    matched = np.array([all(0.8 <= ratio[c] <= 1.25 for c in m['channels']) for m in mixtures])
    k5 = dict(n_channels=len(cs), channels_within_0p8_1p25=int(sum(0.8 <= ratio[c] <= 1.25 for c in lib['channels'])), n_channels_library=len(lib['channels']),
              spearman_gain_vs_abs_log_ratio=None if rho is None else round(float(rho.statistic), 4), spearman_p=None if rho is None else float(rho.pvalue),
              ratio_source_over_target={c: round(ratio[c], 3) for c in lib['channels']}, matched_stimuli=int((ok & matched).sum()), W_diff_vs_r0_matched=set_stat(d0, ok & matched))
    return dict(source='_'.join(src), target='_'.join(tgt), n_units=int(U.sum()), n_mixtures_analysed=int(ok.sum()), n_channel_sets=len({sets[i] for i in np.flatnonzero(ok)}),
                stimulus_gain_per_fold=gains, medians={k: med(v) for k, v in sc.items()}, comparisons=comp, K4_units_without_direct_input=k4res, K5_stimulated_counts=k5)

keys = list(inst); pairs = [(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] == k2[1]]
result = dict(plan='docs/analysis_plan_controls.md', simulations=str(res).replace('\\', '/'), n_types_universe=T, n_types_eligible=int(elig_t.sum()), across_primary=[run_pair(*p) for p in pairs])
ref = {(r['source'], r['target']): r for r in json.load(open(res / 'results.json'))['across_primary']}; rep = []
for r in result['across_primary']:
    o = ref[(r['source'], r['target'])]['new_channels']
    rep.append(dict(direction=f"{r['source']} -> {r['target']}", r0=[r['medians']['r0_anatomical'], o['r0_anatomical']['median']], W_diff=[r['medians']['W_diff'], o['W_diff']['median']],
                    W_forward=[r['medians']['W_forward'], o['W_forward']['median']]))
result['reproduction'] = dict(rows=rep, holds=bool(all(abs(x[k][0] - x[k][1]) < 1e-4 for x in rep for k in ('r0', 'W_diff', 'W_forward'))))
json.dump(result, open(out / 'results.json', 'w'), indent=1)
print('written', out / 'results.json', '| reproduces the official analysis:', result['reproduction']['holds'])
