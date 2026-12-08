"""Analysis for docs/analysis_plan_vision.md (V1 to V8 and the descriptive quantities), exactly as frozen there.
  FLYALIGN_XA_RES=results/vision/rule1 FLYALIGN_SENSORY_SIGN=1 python scripts/vision_analyze.py  ->  results/vision/results.json
Loading, units, frames, transfer function, W-diff, the reduction (S-forward), the linear version, the learned maps,
the wiring controls and the change score are those of scripts/rv_analyze.py, scripts/xa_controls.py and
scripts/xa_change.py.  Folds are single channels (one fold per channel); the cross-channel block is descriptive."""
import argparse, json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L
import xa_common as X

_ap = argparse.ArgumentParser(); _ap.add_argument('--dry', action='store_true', help='target responses reassigned to other stimuli (code check; no real score exists)'); DRY = _ap.parse_args().dry
RES = X.RES; OUT = Path('results/vision'); OUT.mkdir(parents=True, exist_ok=True)
lib = json.load(open(RES / 'library.json')); assert lib['testable']; mixtures = lib['mixtures']; nm = len(mixtures); ids = [m['id'] for m in mixtures]
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
chans_of = [tuple(m['channels']) for m in mixtures]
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
        inst[(name, s)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, nom=nom, n_driven=ndrv, sign=meta.get('sensory_sign'),
                               ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
LEARNED = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity', 'ridge_cf', 'kernel_ridge')
pr = np.arange(T); idx = np.flatnonzero(elig_t); pr[idx] = np.random.default_rng(11).permutation(idx); perm_r = np.concatenate([pr, pr + T])
other = lambda k: (k[0], X.SIDES[1 - X.SIDES.index(k[1])])


def s_forward(nom, S, n, th, sl, gain, extra):
    fixed = nom > 0; R = gain * nom
    for _ in range(extra + 1): R = np.where(fixed, gain * nom, sl * np.maximum(tr_.drive(R, S, n) - th, 0))
    return R


def linear(nom, S, n, sl, gain, extra):
    fixed = nom > 0; R = gain * nom
    for _ in range(extra + 1): R = np.where(fixed, gain * nom, sl * tr_.drive(R, S, n))
    return R


def gain_of(I, Xf, fit):
    mk = I['nom'][fit] > 0
    return float((Xf[fit][mk] * I['nom'][fit][mk]).sum() / max((I['nom'][fit][mk] ** 2).sum(), 1e-30))


def resid(M, x):
    Mc = M - M.mean(1, keepdims=True); xc = x - x.mean(-1, keepdims=True); den = (xc * xc).sum(-1, keepdims=True)
    with np.errstate(invalid='ignore', divide='ignore'): beta = np.where(den > 0, (Mc * xc).sum(1, keepdims=True) / den, 0.0)
    return Mc - beta * xc


def chan_test(d, mask):
    """Plan, Tests: per-channel mean of the per-stimulus difference over the held-out stimuli of that channel; holds when
    every analysed channel's mean is positive and every library channel is analysed.  Stimulus-level Wilcoxon: descriptive."""
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)):
        for c in chans_of[i]: g.setdefault(c, []).append(d[i])
    per = {c: round(float(np.mean(v)), 4) for c, v in sorted(g.items())}; v = np.array(list(per.values())); dd = d[mask & np.isfinite(d)]
    return dict(per_channel=per, n_channels=len(per), median_channel=round(float(np.median(v)), 4) if len(v) else None,
                n_better=int((v > 0).sum()), n_worse=int((v < 0).sum()), stimuli=int(len(dd)), stimulus_median=round(float(np.median(dd)), 4) if len(dd) else None,
                stimulus_wilcoxon_p_descriptive=tr_.wilcoxon_p(dd) if len(dd) > 1 else None,
                holds=bool(len(per) == len(lib['channels']) and len(v) and (v > 0).all()))


def run(src, tgt):
    A, Bt, Ao = inst[src], inst[tgt], inst[other(src)]
    if DRY: q = np.random.default_rng(0).permutation(nm); Bt = dict(Bt, F=Bt['F'][q], ign=Bt['ign'][q])
    ok = ~(A['ign'] | Bt['ign']); prim = ok & (fold >= 0)
    XA = A['F'].mean(1); XB = Bt['F'].mean(1)
    U = elig & ((A['F'][prim] > 0).any((0, 1)) | (Bt['F'][prim] > 0).any((0, 1))); Xu = XA[:, U]; Ytr = Bt['F'][:, :, U]; Y = Ytr.mean(1); Atr = A['F'][:, :, U]
    ceilB = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); ceilA = tr_.corr_rows(Atr[:, 0], Atr[:, 1])
    DsA = tr_.drive(XA, A['S'], A['n'])[:, U]; DsB = tr_.drive(XB, Bt['S'], Bt['n'])[:, U]; nu = int(U.sum())
    keys = ('r0_anatomical', 'W_diff', 'S_forward', 'S_within_target', 'S_source_wiring_on_target', 'linear_2', 'K1a_source_other_side', 'K1b_restricted_permutation') + LEARNED
    sc = {k: np.full(nm, np.nan) for k in keys + ('S_within_source',)}; chg = {k: np.full(nm, np.nan) for k in ('W_diff', 'other_wiring')}; cch = np.full(nm, np.nan); fits = []

    def fit_on(fit):
        th, sl = tr_.fit_transfer(DsA[fit], Xu[fit]); thB, slB = tr_.fit_transfer(DsB[fit], XB[fit][:, U]); gA, gB = gain_of(A, XA, fit), gain_of(Bt, XB, fit)
        d, x = DsA[fit].ravel(), Xu[fit].ravel(); slL = float((x * d).sum() / max((d * d).sum(), 1e-30))
        return th, sl, thB, slB, gA, gB, slL

    for f in range(nfold):
        te = prim & (fold == f); fit = prim & (fold != f) & (kind != 'reserved')
        if te.sum() == 0 or fit.sum() == 0: continue
        th, sl, thB, slB, gA, gB, slL = fit_on(fit); fits.append(dict(fold=f, channel=lib['folds'][f], theta=th, slope=sl, gain=gA, theta_target=thB, slope_target=slB, gain_target=gB))
        lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]); own = s_forward(A['nom'][te], A['S'], A['n'], th, sl, gA, 2)[:, U]
        w = lambda Xs, I, S_=None, n_=None: tr_.wiring_predict(Xs, U, A['S'], A['n'], I['S'] if S_ is None else S_, I['n'] if n_ is None else n_, th, sl, 2, 'diff')
        P = dict(r0_anatomical=Xu[te], **lad.predict(Xu[te]), W_diff=w(XA[te], Bt),
                 S_forward=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gA, 2)[:, U],
                 S_within_target=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], thB, slB, gB, 2)[:, U],
                 S_source_wiring_on_target=own, S_within_source=own, linear_2=linear(Bt['nom'][te], Bt['S'], Bt['n'], slL, gA, 2)[:, U],
                 K1a_source_other_side=w(XA[te], Ao), K1b_restricted_permutation=w(XA[te], Bt, Bt['S'][perm_r][:, perm_r].tocsc(), Bt['n'][perm_r]))
        for nme in ('ridge_cf', 'kernel_ridge'): P[nme] = L.select(L.LEARNERS[nme], Xu[fit], Y[fit], Ytr[fit], fold[fit])[0].predict(Xu[te])
        for k, p_ in P.items(): sc[k][te] = tr_.primary(p_, Atr[te] if k == 'S_within_source' else Ytr[te])
        # change score (docs/analysis_plan_change.md): partial correlation given the source, four trial combinations
        ti = np.flatnonzero(te); cs = {k: np.zeros(len(ti)) for k in chg}; cc = np.zeros(len(ti))
        for h in (0, 1):
            Xa = A['F'][te, h]; Xau = Xa[:, U]; Xb = A['F'][te, 1 - h][:, U]
            pc = dict(W_diff=resid(w(Xa, Bt) - Xau, Xau), other_wiring=resid(w(Xa, Ao) - Xau, Xau))
            for k_ in (0, 1):
                Yr = resid(Ytr[te, k_], Xb)
                for k in chg: cs[k] += tr_.corr_rows(pc[k], Yr) / 4
            cc += tr_.corr_rows(resid(Ytr[te, 0], Xau), resid(Ytr[te, 1], Xb)) / 2
        for k in chg: chg[k][ti] = cs[k]
        cch[ti] = cc
    med = lambda k: tr_.summarise(sc[k][prim], ceilB[prim])['median']
    best = max(LEARNED, key=lambda k: med(k) if med(k) is not None else -9); D = lambda x, y: sc[x] - sc[y]
    good = prim & np.isfinite(ceilB) & (ceilB > 0); loss = D('S_within_target', 'S_forward')
    tests = {'V2: S_forward - S_source_wiring_on_target': D('S_forward', 'S_source_wiring_on_target'), 'V3: W_diff - r0': D('W_diff', 'r0_anatomical'),
             'V4: W_diff - best learned': D('W_diff', best), 'V5: W_diff - K1a source other side': D('W_diff', 'K1a_source_other_side'),
             'V6: change score of W_diff': chg['W_diff'], 'V7: change W_diff - change other wiring': chg['W_diff'] - chg['other_wiring'],
             'V8: S_forward - linear_2': D('S_forward', 'linear_2'),
             'descriptive: W_diff - K1b restricted permutation': D('W_diff', 'K1b_restricted_permutation'), 'descriptive: W_diff - S_forward': D('W_diff', 'S_forward'),
             'descriptive: transfer loss (S_within_target - S_forward)': loss}
    out = dict(source='_'.join(src), target='_'.join(tgt), n_units=nu, n_stimuli_primary=int(prim.sum()), n_excluded_ignition=int((~ok & (fold >= 0)).sum()), best_learned=best,
               ceiling=dict(target=round(float(np.nanmedian(ceilB[prim])), 4), source=round(float(np.nanmedian(ceilA[prim])), 4)),
               medians={k: med(k) for k in keys}, n_undefined={k: int((~np.isfinite(sc[k][prim])).sum()) for k in keys},  # added after the dry run (reporting only)
               median_S_within_source=tr_.summarise(sc['S_within_source'][prim], ceilA[prim])['median'],
               change=dict(W_diff=round(float(np.nanmedian(chg['W_diff'][prim])), 4), other_wiring=round(float(np.nanmedian(chg['other_wiring'][prim])), 4), ceiling=round(float(np.nanmedian(cch[prim])), 4)),
               V1=dict(transfer_loss_median=round(float(np.nanmedian(loss[good])), 4), holds=bool(np.nanmedian(loss[good]) < 0.03)),
               tests={k: chan_test(v, prim) for k, v in tests.items()}, fits=fits)
    # cross-channel block (descriptive): fitted on every non-reserved primary stimulus, all channels known
    xc = ok & (kind == 'cross')
    if xc.any():
        fit = prim & (kind != 'reserved'); th, sl, thB, slB, gA, gB, slL = fit_on(fit)
        Pc = dict(r0_anatomical=Xu[xc], W_diff=tr_.wiring_predict(XA[xc], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'),
                  S_forward=s_forward(Bt['nom'][xc], Bt['S'], Bt['n'], th, sl, gA, 2)[:, U], S_within_target=s_forward(Bt['nom'][xc], Bt['S'], Bt['n'], thB, slB, gB, 2)[:, U])
        out['cross_block'] = dict(stimuli=int(xc.sum()), excluded_ignition=int((~ok & (kind == 'cross')).sum()), ceiling=round(float(np.nanmedian(ceilB[xc])), 4),
                                  medians={k: round(float(np.nanmedian(tr_.primary(p_, Ytr[xc]))), 4) for k, p_ in Pc.items()})
    out['holds'] = dict(V1=out['V1']['holds'], **{k.split(':')[0]: v['holds'] for k, v in out['tests'].items() if k.startswith('V')})
    return out


rows = [run(a, b) for s in X.SIDES for a, b in ((('flywire', s), ('male', s)), (('male', s), ('flywire', s)))]
verdict = {k: all(r['holds'][k] for r in rows) for k in rows[0]['holds']}
result = dict(plan='docs/analysis_plan_vision.md', dry=DRY, res=str(RES).replace('\\', '/'), side_rule=X.SIDE_RULE, sensory_sign={k[0] + '_' + k[1]: v['sign'] for k, v in inst.items()},
              channels=lib['channels'], n_types_eligible=int(elig_t.sum()), directions=rows, verdict=verdict,
              n_directions_holding={k: sum(r['holds'][k] for r in rows) for k in rows[0]['holds']})
fn = OUT / ('dry_results.json' if DRY else 'results.json'); json.dump(result, open(fn, 'w'), indent=1, default=float)
print('written', fn, '| dry' if DRY else '| verdict:', {} if DRY else verdict)
