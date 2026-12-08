"""Analysis for docs/analysis_plan_revision.md (R1 to R4), exactly as frozen there.
  FLYALIGN_MALE_SOURCE=official python scripts/rv_analyze.py  ->  results/revision/results.json
Nothing is printed before the validity check has been computed; if it fails, only the check is written."""
import json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import shortest_path
from scipy.stats import spearmanr
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L
import xa_common as X

RES = X.RES; OUT = Path('results/revision'); OUT.mkdir(parents=True, exist_ok=True)
lib = json.load(open(RES / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); ids = [m['id'] for m in mixtures]
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
sets = [(m['fold'], tuple(m['channels'])) for m in mixtures]; chans_of = [tuple(m['channels']) for m in mixtures]
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); T = len(types); lut = {t: i for i, t in enumerate(types)}
elig_t = np.ones(T, bool)
for b in B.values():
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t])

inst = {}
for name, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); chan = b.sensory_channels(5)
    for si, s in enumerate(X.SIDES):
        meta = json.load(open(RES / f'meta_{name}_{s}.json')); assert [i['id'] for i in meta['items']] == ids
        M = sp.load_npz(RES / f'counts_{name}_{s}.npz').tocsr().astype(float); o = frame_order(T, si); n = n_all[o]
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
        nom = np.zeros((nm, 2 * T)); ndrv = {c: int(len(chan[c][si])) for c in lib['channels']}
        for mi, m in enumerate(mixtures):
            for c, r in zip(m['channels'], m['rates']): nom[mi, lut[c]] += r * ndrv[c] / max(n[lut[c]], 1)
        inst[(name, s)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, nom=nom, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
LEARNED = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity', 'ridge_cf', 'kernel_ridge')


def s_forward(nom, S, n, th, sl, gain, extra):
    fixed = nom > 0; R = gain * nom
    for _ in range(extra + 1):
        R = np.where(fixed, gain * nom, sl * np.maximum(tr_.drive(R, S, n) - th, 0))
    return R


def linear(nom, S, n, sl, gain, extra):
    fixed = nom > 0; R = gain * nom
    for _ in range(extra + 1):
        R = np.where(fixed, gain * nom, sl * tr_.drive(R, S, n))
    return R


def gain_of(I, Xf, fit):
    mk = I['nom'][fit] > 0
    return float((Xf[fit][mk] * I['nom'][fit][mk]).sum() / max((I['nom'][fit][mk] ** 2).sum(), 1e-30))


def set_stat(d, mask):
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)): g.setdefault(sets[i], []).append(d[i])
    v = np.array([np.mean(x) for x in g.values()])
    if len(v) == 0: return dict(n=0, median=None, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v))
    return dict(n=int(len(v)), median=round(med, 4), n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))


def chan_stat(d, mask, seed=20261208, nb=10000):
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)):
        for c in chans_of[i]: g.setdefault(c, []).append(d[i])
    v = np.array([np.mean(x) for x in g.values()])
    if len(v) < 3: return dict(n_channels=int(len(v)), median=None, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v)); rng = np.random.default_rng(seed)
    bs = np.median(v[rng.integers(0, len(v), (nb, len(v)))], axis=1)
    return dict(n_channels=int(len(v)), median=round(med, 4), ci95=[round(float(q), 4) for q in np.quantile(bs, [0.025, 0.975])],
                n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))


def distances(S, n, src, strong_cut):
    """Hop distance (groups) from the groups in `src`, under any-edge and strong-edge adjacency."""
    out = {}
    A = S.tocoo(); w = np.abs(A.data) / np.maximum(n[A.col], 1)
    for key, keep in (('any', A.data != 0), ('strong', w >= strong_cut)):
        adj = sp.csr_matrix((np.ones(keep.sum()), (A.row[keep], A.col[keep])), shape=S.shape)
        d = shortest_path(adj, unweighted=True, directed=True, indices=src); out[key] = d.min(0) if d.ndim == 2 else d
    return out


def run(src, tgt):
    A, Bt = inst[src], inst[tgt]; ok = ~(A['ign'] | Bt['ign'])
    XA = A['F'].mean(1); XB = Bt['F'].mean(1)
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Bt['F'][ok] > 0).any((0, 1))); Xu = XA[:, U]; Ytr = Bt['F'][:, :, U]; Y = Ytr.mean(1); Atr = A['F'][:, :, U]
    ceilB = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); ceilA = tr_.corr_rows(Atr[:, 0], Atr[:, 1])
    DsA = tr_.drive(XA, A['S'], A['n'])[:, U]; DsB = tr_.drive(XB, Bt['S'], Bt['n'])[:, U]
    nu = int(U.sum()); pred = {}; sc = {}
    keys_B = ('r0_anatomical', 'W_diff', 'W_forward', 'S_forward', 'S_within_target', 'S_source_wiring_on_target', 'linear_0', 'linear_1', 'linear_2') + LEARNED
    for k in keys_B + ('S_within_source',): pred[k] = np.full((nm, nu), np.nan); sc[k] = np.full(nm, np.nan)
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
        if te.sum() == 0 or fit.sum() == 0: continue
        th, sl = tr_.fit_transfer(DsA[fit], Xu[fit]); gA = gain_of(A, XA, fit)
        thB, slB = tr_.fit_transfer(DsB[fit], XB[fit][:, U]); gB = gain_of(Bt, XB, fit)
        d, x = DsA[fit].ravel(), Xu[fit].ravel(); slL = float((x * d).sum() / max((d * d).sum(), 1e-30))
        lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]); own = s_forward(A['nom'][te], A['S'], A['n'], th, sl, gA, 2)[:, U]
        P = dict(r0_anatomical=Xu[te], **lad.predict(Xu[te]),
                 W_diff=tr_.wiring_predict(XA[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'),
                 W_forward=tr_.wiring_predict(XA[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'forward'),
                 S_forward=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gA, 2)[:, U],
                 S_within_target=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], thB, slB, gB, 2)[:, U],
                 S_source_wiring_on_target=own, S_within_source=own,
                 **{f'linear_{k}': linear(Bt['nom'][te], Bt['S'], Bt['n'], slL, gA, k)[:, U] for k in (0, 1, 2)})
        for name in ('ridge_cf', 'kernel_ridge'):
            P[name] = L.select(L.LEARNERS[name], Xu[fit], Y[fit], Ytr[fit], fold[fit])[0].predict(Xu[te])
        for k, p_ in P.items():
            pred[k][te] = p_; sc[k][te] = tr_.primary(p_, Atr[te] if k == 'S_within_source' else Ytr[te])
    medB = lambda k: tr_.summarise(sc[k][ok], ceilB[ok])['median']
    best = max(LEARNED, key=lambda k: medB(k) if medB(k) is not None else -9); D = lambda x, y: sc[x] - sc[y]
    good = ok & np.isfinite(ceilB) & (ceilB > 0)
    loss = D('S_within_target', 'S_forward')
    cmp_ = {'W_diff - r0': D('W_diff', 'r0_anatomical'), 'W_diff - best learned': D('W_diff', best), 'W_diff - S_forward': D('W_diff', 'S_forward'),
            'R1b: S_forward (target wiring) - S (source wiring), on target': D('S_forward', 'S_source_wiring_on_target'),
            'R2: S_forward - linear_2': D('S_forward', 'linear_2'), 'transfer loss: S_within_target - S_forward': loss}
    out = dict(source='_'.join(src), target='_'.join(tgt), n_units=nu, n_stimuli=int(ok.sum()), best_learned=best,
               ceiling=dict(target=round(float(np.nanmedian(ceilB[ok])), 4), source=round(float(np.nanmedian(ceilA[ok])), 4)),
               medians={k: medB(k) for k in keys_B}, median_S_within_source=tr_.summarise(sc['S_within_source'][ok], ceilA[ok])['median'],
               R1a=dict(transfer_loss_median=round(float(np.nanmedian(loss[good])), 4), holds=bool(np.nanmedian(loss[good]) < 0.03)),
               tests={k: dict(channel_level=chan_stat(v, ok), channel_sets=set_stat(v, ok)) for k, v in cmp_.items()})
    out['R1b_holds'] = out['tests']['R1b: S_forward (target wiring) - S (source wiring), on target']['channel_level']['holds']
    out['R2_holds'] = out['tests']['R2: S_forward - linear_2']['channel_level']['holds']
    # ---- R4 ----
    Sb = Bt['S'].tocoo(); wv = np.abs(Sb.data[Sb.data != 0]) / np.maximum(Bt['n'][Sb.col[Sb.data != 0]], 1); cut = float(np.median(wv))
    cache = {}; bins = {'any': {}, 'strong': {}}; per_unit = {k: dict(sign=[], prec=[]) for k in ('W_diff', 'S_forward')}; sp_all = {k: [] for k in ('r0_anatomical', 'W_diff')}; sp_nz = {k: [] for k in sp_all}; tied = []
    idxU = np.flatnonzero(U)
    for i in np.flatnonzero(ok & np.isfinite(sc['W_diff'])):
        srcs = tuple(np.flatnonzero(Bt['nom'][i] > 0))
        if srcs not in cache: cache[srcs] = {k: v[idxU] for k, v in distances(Bt['S'], Bt['n'], list(srcs), cut).items()}
        act = (XA[i, U] > 0) | (Y[i] > 0)
        for key, dist in cache[srcs].items():
            for lab, m in (('1', dist == 1), ('2', dist == 2), ('3', dist == 3), ('>=4', (dist >= 4) & np.isfinite(dist))):
                if (m & act).sum() < 10: continue
                e = bins[key].setdefault(lab, dict(stimuli=0, active=[], r0_anatomical=[], W_diff=[], S_forward=[])); e['stimuli'] += 1; e['active'].append(int((m & act).sum()))
                for k in ('r0_anatomical', 'W_diff', 'S_forward'): e[k].append(float(tr_.primary(pred[k][i:i + 1][:, m], Ytr[i:i + 1][:, :, m])[0]))
        chg = Y[i] - Xu[i]; big = np.abs(chg) >= 5
        for k in per_unit:
            pc = pred[k][i] - Xu[i]
            if big.sum(): per_unit[k]['sign'].append(float((np.sign(pc[big]) == np.sign(chg[big])).mean()))
            per_unit[k]['prec'].append(len(set(np.argsort(-np.abs(pc))[:20]) & set(np.argsort(-np.abs(chg))[:20])) / 20)
        nz = (pred['W_diff'][i] != 0) | (Y[i] != 0) | (Xu[i] != 0)
        for k in sp_all:
            sp_all[k].append(float(spearmanr(pred[k][i], Y[i])[0])); sp_nz[k].append(float(spearmanr(pred[k][i][nz], Y[i][nz])[0]))
        tied.append(float(((pred['W_diff'][i] == 0) & (Y[i] == 0)).mean()))
    md = lambda v: round(float(np.nanmedian(v)), 4) if len(v) else None
    out['R4'] = dict(strong_edge_cut=round(cut, 5),
                     distance={key: {lab: dict(stimuli=e['stimuli'], active_units_median=md(e['active']), **{k: md(e[k]) for k in ('r0_anatomical', 'W_diff', 'S_forward')}) for lab, e in v.items()} for key, v in bins.items()},
                     per_unit={k: dict(sign_agreement_median=md(v['sign']), precision_at_20_median=md(v['prec']), chance_precision=round(20 / nu, 4)) for k, v in per_unit.items()},
                     spearman=dict(all_units={k: md(v) for k, v in sp_all.items()}, nonzero_units={k: md(v) for k, v in sp_nz.items()}, fraction_tied_at_zero_W_diff=md(tied)))
    return out


rows = [run(a, b) for s in X.SIDES for a, b in ((('flywire', s), ('male', s)), (('male', s), ('flywire', s)))]
ctl = {(r['source'], r['target']): r['medians'] for r in json.load(open('results/controls/results.json'))['across_primary']}
rep = [dict(direction=f"{r['source']} -> {r['target']}", **{k: [r['medians'][k], ctl[(r['source'], r['target'])][k]] for k in ('r0_anatomical', 'W_diff', 'W_forward', 'S_forward')}) for r in rows]
reproduces = bool(all(abs(x[k][0] - x[k][1]) < 1e-4 for x in rep for k in ('r0_anatomical', 'W_diff', 'W_forward', 'S_forward')))
result = dict(plan='docs/analysis_plan_revision.md', side_rule=X.SIDE_RULE, res=str(RES), check=dict(rows=rep, reproduces_controls=reproduces))
if reproduces:
    result.update(directions=rows, verdict=dict(R1a=all(r['R1a']['holds'] for r in rows), R1b=all(r['R1b_holds'] for r in rows), R2=all(r['R2_holds'] for r in rows)))
json.dump(result, open(OUT / 'results.json', 'w'), indent=1)
print('written results/revision/results.json | reproduces controls:', reproduces, '| verdict:', result.get('verdict'))
