"""Stream A2 (docs/analysis_plan_revision2_stats.md): the per-stimulus scores that no earlier script wrote out.
Analysis only, on existing simulations.  Writes per-stimulus vectors; the statistics are computed by scripts/r2s_analyze.py.

  python scripts/r2s_explicit.py --part main            # FlyWire / male CNS (results/crossanimal_official): every predictor of
                                                         # results/revision, plus scores with hop-1 units excluded (part 4)
  python scripts/r2s_explicit.py --part banc --pair i   # results/threeanimal2, sensory grouping by channel: R1 quantities (part 3)
  python scripts/r2s_explicit.py --part xstim           # results/xstim: the per-stimulus vectors of its tests, with library indices
-> results/revision2_stats/explicit_<part>[_<pair>].npz

The predictors, folds, units and fits are those of scripts/rv_analyze.py (main) and scripts/x3_analyze.py (BANC)."""
import argparse, json, os
from pathlib import Path
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import shortest_path
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L

ap = argparse.ArgumentParser(); ap.add_argument('--part', choices=('main', 'banc', 'xstim'), required=True); ap.add_argument('--pair', type=int, default=0)
a = ap.parse_args(); OUT = Path('results/revision2_stats'); OUT.mkdir(parents=True, exist_ok=True)

if a.part == 'xstim':                                     # scripts/xs_analyze.py unchanged; its compare() is wrapped to keep stimulus indices
    import sys, glob
    import xs_analyze as XS
    _cmp = XS.compare; REC = []
    def compare(a_, b_):
        f = sys._getframe(1).f_locals; idx = f['idx'][f['usable']]; e = _cmp(a_, b_)
        REC.append(dict(pair=f['pair'], outcome=f['oname'], cond=str(f.get('c')), idx=idx.tolist(), d=(a_ - b_).tolist(), p=e['wilcoxon_p'], median=e['median_difference']))
        return e
    XS.compare = compare
    out = [XS.analyse(fp) for fp in sorted(glob.glob(str(XS.OUT / 'prep_*.npz')))]
    json.dump(dict(library='results/crossanimal_official/library.json', tests=REC), open(OUT / 'explicit_xstim.json', 'w'))
    print('wrote', OUT / 'explicit_xstim.json', len(REC)); raise SystemExit
if a.part == 'main':
    import xa_common as X
    RES = Path(os.environ.get('FLYALIGN_XA_RES', 'results/crossanimal_official')); SIDES = X.SIDES
    B = X.load('both'); names = ('flywire', 'male')
    chan_of = lambda b: b.sensory_channels(5)
else:
    import x3_common as C3
    RES = C3.RES; SIDES = C3.SIDES; na, nb = C3.PAIRS[a.pair]; names = (na, nb)
    B3 = C3.load3((na, nb)); B = {na: B3[na], nb: B3[nb]}
    CH = {k: C3.channels(b, 5) for k, b in B.items()}
    for b in B.values():                                   # sensory grouping by channel, as in results/threeanimal2_sensory
        ct0 = np.asarray(b.cell_type, dtype=str); sens = np.asarray(b.sensory, bool)
        b.cell_type = np.array([C3.channel_name(t) if s and t else t for t, s in zip(ct0, sens)], dtype=object).astype(str)
    chan_of = lambda b: CH[[k for k, v in B.items() if v is b][0]]

lib = json.load(open(RES / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); ids = [m['id'] for m in mixtures]
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
types = np.array(sorted((set(B[names[0]].cell_type) | set(B[names[1]].cell_type)) - {''})); T = len(types); lut = {t: i for i, t in enumerate(types)}
elig_t = np.ones(T, bool)
for b in B.values():
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t])
inst = {}
for name in names:
    b = B[name]; P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); chan = chan_of(b)
    for si, s in enumerate(SIDES):
        meta = json.load(open(RES / f'meta_{name}_{s}.json')); assert [i['id'] for i in meta['items']] == ids
        M = sp.load_npz(RES / f'counts_{name}_{s}.npz').tocsr().astype(float); o = frame_order(T, si); n = n_all[o]
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
        nom = np.zeros((nm, 2 * T)); ndrv = {c: int(len(chan[c][si])) for c in lib['channels']}
        for mi, m in enumerate(mixtures):
            for c, r in zip(m['channels'], m['rates']): nom[mi, lut[c]] += r * ndrv[c] / max(n[lut[c]], 1)
        inst[(name, s)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, nom=nom, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
LADDER = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity'); LEARNED = LADDER + ('ridge_cf', 'kernel_ridge')


def s_forward(nom, S, n, th, sl, gain, extra):
    fixed = nom > 0; R = gain * nom
    for _ in range(extra + 1):
        R = np.where(fixed, gain * nom, sl * np.maximum(tr_.drive(R, S, n) - th, 0))
    return R


def gain_of(I, Xf, fit):
    mk = I['nom'][fit] > 0
    return float((Xf[fit][mk] * I['nom'][fit][mk]).sum() / max((I['nom'][fit][mk] ** 2).sum(), 1e-30))


def hops(S, srcs):
    A = S.tocoo(); keep = A.data != 0
    adj = sp.csr_matrix((np.ones(keep.sum()), (A.row[keep], A.col[keep])), shape=S.shape)
    d = shortest_path(adj, unweighted=True, directed=True, indices=list(srcs)); return d.min(0) if d.ndim == 2 else d


def run(src, tgt):
    A, Bt = inst[src], inst[tgt]; ok = ~(A['ign'] | Bt['ign'])
    XA = A['F'].mean(1); XB = Bt['F'].mean(1)
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Bt['F'][ok] > 0).any((0, 1))); Xu = XA[:, U]; Ytr = Bt['F'][:, :, U]; Atr = A['F'][:, :, U]
    DsA = tr_.drive(XA, A['S'], A['n'])[:, U]; DsB = tr_.drive(XB, Bt['S'], Bt['n'])[:, U]; nu = int(U.sum())
    keys = ('r0_anatomical', 'W_diff', 'S_forward', 'S_within_target', 'S_source_wiring_on_target') + LEARNED
    pred = {k: np.full((nm, nu), np.nan) for k in keys}; sc = {k: np.full(nm, np.nan) for k in keys + ('S_within_source',)}
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
        if te.sum() == 0 or fit.sum() == 0: continue
        th, sl = tr_.fit_transfer(DsA[fit], Xu[fit]); gA = gain_of(A, XA, fit)
        thB, slB = tr_.fit_transfer(DsB[fit], XB[fit][:, U]); gB = gain_of(Bt, XB, fit)
        lad = tr_.Ladder.fit_cv(Xu[fit], XB[fit][:, U], Ytr[fit]); own = s_forward(A['nom'][te], A['S'], A['n'], th, sl, gA, 2)[:, U]
        P = dict(r0_anatomical=Xu[te], **lad.predict(Xu[te]),
                 W_diff=tr_.wiring_predict(XA[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'),
                 S_forward=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gA, 2)[:, U],
                 S_within_target=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], thB, slB, gB, 2)[:, U], S_source_wiring_on_target=own)
        for name in ('ridge_cf', 'kernel_ridge'):
            P[name] = L.select(L.LEARNERS[name], Xu[fit], XB[fit][:, U], Ytr[fit], fold[fit])[0].predict(Xu[te])
        for k, p_ in P.items(): pred[k][te] = p_; sc[k][te] = tr_.primary(p_, Ytr[te])
        sc['S_within_source'][te] = tr_.primary(own, Atr[te])
    out = {f'score/{k}': v for k, v in sc.items()}
    out['ok'] = ok; out['ceiling_target'] = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); out['ceiling_source'] = tr_.corr_rows(Atr[:, 0], Atr[:, 1])
    if a.part == 'main':                                   # part 4: hop-1 units excluded
        Y = Ytr.mean(1); idxU = np.flatnonzero(U); cache = {}
        h = dict(ge2=np.full((3, nm), np.nan), ge2_finite=np.full((3, nm), np.nan), n_ge2=np.zeros(nm), n_active_ge2=np.zeros(nm), n_active_ge4=np.zeros(nm),
                 n_ge4=np.zeros(nm), n_active=np.zeros(nm), share_ss_hop1=np.full(nm, np.nan), share_cov_hop1_S=np.full(nm, np.nan), share_cov_hop1_W=np.full(nm, np.nan))
        for i in np.flatnonzero(ok & np.isfinite(sc['W_diff'])):
            srcs = tuple(np.flatnonzero(Bt['nom'][i] > 0))
            if srcs not in cache: cache[srcs] = hops(Bt['S'], srcs)[idxU]
            dist = cache[srcs]; act = (XA[i, U] > 0) | (Y[i] > 0); h['n_active'][i] = act.sum()
            m2 = dist >= 2; m2f = m2 & np.isfinite(dist); m1 = dist == 1
            h['n_ge2'][i] = m2.sum(); h['n_active_ge2'][i] = (m2 & act).sum(); h['n_ge4'][i] = ((dist >= 4) & np.isfinite(dist)).sum(); h['n_active_ge4'][i] = ((dist >= 4) & np.isfinite(dist) & act).sum()
            if (m2 & act).sum() >= 10:
                for j, k in enumerate(('r0_anatomical', 'W_diff', 'S_forward')):
                    h['ge2'][j, i] = tr_.primary(pred[k][i:i + 1][:, m2], Ytr[i:i + 1][:, :, m2])[0]
            if (m2f & act).sum() >= 10:
                for j, k in enumerate(('r0_anatomical', 'W_diff', 'S_forward')):
                    h['ge2_finite'][j, i] = tr_.primary(pred[k][i:i + 1][:, m2f], Ytr[i:i + 1][:, :, m2f])[0]
            yc = Y[i] - Y[i].mean(); tot = (yc ** 2).sum()
            if tot > 0: h['share_ss_hop1'][i] = (yc[m1] ** 2).sum() / tot
            for k, key in (('S_forward', 'share_cov_hop1_S'), ('W_diff', 'share_cov_hop1_W')):
                pc = pred[k][i] - pred[k][i].mean(); cv = (pc * yc).sum()
                if cv != 0: h[key][i] = (pc[m1] * yc[m1]).sum() / cv
        out.update({f'hop/{k}': v for k, v in h.items()})
    return out, nu


pairs = [(a_, b_) for s in SIDES for a_, b_ in (((names[0], s), (names[1], s)), ((names[1], s), (names[0], s)))]
arrays = {}; info = []
for src, tgt in pairs:
    o, nu = run(src, tgt); tag = f"{'_'.join(src)}__{'_'.join(tgt)}"; info.append(dict(source='_'.join(src), target='_'.join(tgt), n_units=nu))
    arrays.update({f'{tag}/{k}': v for k, v in o.items()})
fn = OUT / (f'explicit_main.npz' if a.part == 'main' else f'explicit_banc_{a.pair}.npz')
np.savez_compressed(fn, info=np.array(json.dumps(dict(part=a.part, res=str(RES), pairs=info, channels=lib['channels'], mixtures=mixtures, learned=LEARNED))), **arrays)
print('wrote', fn, info)
