"""Analysis of the hemibrain study, exactly as frozen in docs/analysis_plan_hemibrain.md.  Analysis only.
  FLYALIGN_HB_DRIVEN=results/hemibrain/driven_types.json python scripts/hb_analyze.py --out results/hemibrain/analysis [--dry]
-> <out>/results.json   (nothing is printed before the file is written)
--dry: every target's responses are reassigned to other stimuli (one fixed permutation of the analysed stimuli); no real
score exists, so none of the change predictions may hold.
Building blocks are those of scripts/xa_controls.py, xa_change.py and rv_analyze.py (same transfer function, ladder,
learned maps, stimulus-only reduction, change score and channel-level test)."""
import argparse, json, time
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L
import hb_common as H

ap = argparse.ArgumentParser(); ap.add_argument('--res', default=str(H.RES)); ap.add_argument('--out', default=str(H.RES / 'analysis')); ap.add_argument('--dry', action='store_true')
ap.add_argument('--disjoint', action='store_true', help='with --dry: reassign each target only to a stimulus with no channel in common (post hoc diagnostic, see docs/hemibrain_results.md)')
a = ap.parse_args(); res = Path(a.res); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); t0 = time.time()
lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); ids = [m['id'] for m in mixtures]
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
sets = [(m['fold'], tuple(m['channels'])) for m in mixtures]; chans_of = [tuple(m['channels']) for m in mixtures]
B = H.load(); types = H.universe(B); T = len(types); lut = {t: i for i, t in enumerate(types)}
elig_t = H.unit_eligible(B, types); elig = np.concatenate([elig_t, np.zeros(T, bool)])          # stimulated side only

inst = {}
for name, side in H.INSTANCES:
    b = B[name]; si = H.SIDES.index(side); P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types)
    meta = json.load(open(res / f'meta_{name}_{side}.json')); assert [i['id'] for i in meta['items']] == ids
    M = sp.load_npz(res / f'counts_{name}_{side}.npz').tocsr().astype(float); o = frame_order(T, si); n = n_all[o]
    F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
    ndrv = {c: int(len(H.channel_neurons(b, name, side, c))) for c in lib['channels']}; nom = np.zeros((nm, 2 * T))
    for mi, m in enumerate(mixtures):
        for c, r in zip(m['channels'], m['rates']): nom[mi, lut[c]] += r * ndrv[c] / max(n[lut[c]], 1)
    inst[(name, side)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, nom=nom, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]),
                              n_driven=ndrv, w_scale=b.w_scale, spikes=int(M.sum()))
ok = ~np.any([v['ign'] for v in inst.values()], 0)                       # a stimulus that ignites any instance is left out of every pair
U = elig & np.any([(v['F'][ok] > 0).any((0, 1)) for v in inst.values()], 0)   # one unit set for every pair
if a.dry:
    q = np.arange(nm); oi = np.flatnonzero(ok); q[oi] = oi[np.random.default_rng(0).permutation(len(oi))]
    if a.disjoint:                                                       # random assignment among stimuli sharing no channel, by seeded retries
        rng = np.random.default_rng(1)
        for attempt in range(10000):
            free = list(oi); q2 = {}; okk = True
            for i in rng.permutation(oi):
                cand = [j for j in free if not set(chans_of[i]) & set(chans_of[j])]
                if not cand: okk = False; break
                j = cand[rng.integers(len(cand))]; q2[i] = j; free.remove(j)
            if okk: break
        assert okk; q[list(q2)] = list(q2.values())
pr = np.arange(T); idx = np.flatnonzero(elig_t); pr[idx] = np.random.default_rng(11).permutation(idx); perm_r = np.concatenate([pr, pr + T])
LEARNED = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity', 'ridge_cf', 'kernel_ridge')
FW = (('flywire', 'left'), ('flywire', 'right')); HB = ('hemibrain', 'right'); MA = ('male', 'right')


def s_forward(nom, S, n, th, sl, gain, extra):
    fixed = nom > 0; R = gain * nom
    for _ in range(extra + 1): R = np.where(fixed, gain * nom, sl * np.maximum(tr_.drive(R, S, n) - th, 0))
    return R


def gain_of(I, Xf, fit):
    mk = I['nom'][fit] > 0
    return float((Xf[fit][mk] * I['nom'][fit][mk]).sum() / max((I['nom'][fit][mk] ** 2).sum(), 1e-30))


def stat(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    if len(v) == 0: return dict(n=0, median=None, wilcoxon_p=1.0, holds=False, holds_negative=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v))
    return dict(n=int(len(v)), median=round(med, 4), n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p,
                holds=bool(med > 0 and p < 0.01), holds_negative=bool(med < 0 and p < 0.01))


def chan_stat(d, mask, seed=20261208, nb=10000):
    """Channel-level test of docs/analysis_plan_revision.md (R3): channel score = mean of d over the stimuli containing it."""
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)):
        for c in chans_of[i]: g.setdefault(c, []).append(d[i])
    v = np.array([np.mean(x) for x in g.values()]); s = stat(v); s['n_channels'] = s.pop('n')
    if len(v) >= 3: s['ci95'] = [round(float(x), 4) for x in np.quantile(np.median(v[np.random.default_rng(seed).integers(0, len(v), (nb, len(v)))], 1), [0.025, 0.975])]
    return s


def set_stat(d, mask):
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)): g.setdefault(sets[i], []).append(d[i])
    s = stat([np.mean(x) for x in g.values()]); s['n_sets'] = s.pop('n'); return s


def single_stat(d, mask):
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)):
        if mixtures[i]['kind'] == 'single': g.setdefault(mixtures[i]['channels'][0], []).append(d[i])
    s = stat([np.mean(x) for x in g.values()]); s['n_channels'] = s.pop('n'); return s


def test(d):
    c = chan_stat(d, ok); return dict(channel_level=c, channel_sets=set_stat(d, ok), single_channels=single_stat(d, ok), holds=c['holds'], holds_negative=c['holds_negative'])


def resid(M, x):
    Mc = M - M.mean(1, keepdims=True); xc = x - x.mean(-1, keepdims=True); den = (xc * xc).sum(-1, keepdims=True)
    with np.errstate(invalid='ignore', divide='ignore'): beta = np.where(den > 0, (Mc * xc).sum(1, keepdims=True) / den, 0.0)
    return Mc - beta * xc


def third(src, tgt):
    """Wiring of an animal outside the pair (the wrong-animal control): male for FlyWire-hemibrain pairs, hemibrain for
    FlyWire-male pairs, FlyWire right for hemibrain-male pairs; none for FlyWire-FlyWire."""
    names = {src[0], tgt[0]}
    if names == {'flywire', 'hemibrain'}: return MA
    if names == {'flywire', 'male'}: return HB
    if names == {'hemibrain', 'male'}: return FW[1]
    return None


def other_fw(src, tgt):
    """The other FlyWire hemisphere: the source's other side when FlyWire is the source, the target's when it is the target."""
    k = src if src[0] == 'flywire' else tgt if tgt[0] == 'flywire' else None
    return None if k is None else ('flywire', 'right' if k[1] == 'left' else 'left')


def run(src, tgt, full=True):
    A, Bt = inst[src], inst[tgt]; FB = Bt['F'][q] if a.dry else Bt['F']
    XA = A['F'].mean(1); Xu = XA[:, U]; Ytr = FB[:, :, U]; Y = Ytr.mean(1); Atr = A['F'][:, :, U]; XB = FB.mean(1)
    ceilB = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); ceilA = tr_.corr_rows(Atr[:, 0], Atr[:, 1])
    DsA = tr_.drive(XA, A['S'], A['n'])[:, U]; DsB = tr_.drive(XB, Bt['S'], Bt['n'])[:, U]
    W3 = third(src, tgt); Wo = other_fw(src, tgt)
    wrong = dict(W_diff_permuted=(Bt['S'][perm_r][:, perm_r].tocsc(), Bt['n'][perm_r]))
    if W3: wrong['W_diff_third_animal'] = (inst[W3]['S'], inst[W3]['n'])
    if Wo and Wo not in (src, tgt): wrong['W_diff_other_flywire_side'] = (inst[Wo]['S'], inst[Wo]['n'])
    sc = {}; chg = {k: np.full(nm, np.nan) for k in ('W_diff', 'W_diff_0pass', 'raw_drive', 'S_change', 'r3_ridge_identity', *wrong)}
    rank = np.full(nm, np.nan); cch = np.full(nm, np.nan); hyp = []
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved'); ti = np.flatnonzero(te)
        if not len(ti) or not fit.any(): continue
        th, sl = tr_.fit_transfer(DsA[fit], Xu[fit]); gA = gain_of(A, XA, fit)
        w = lambda S_t, n_t, extra=2, k='diff', Xs=None: tr_.wiring_predict(XA[te] if Xs is None else Xs, U, A['S'], A['n'], S_t, n_t, th, sl, extra, k)
        P = dict(r0_anatomical=Xu[te], W_diff=w(Bt['S'], Bt['n']))
        if full:
            thB, slB = tr_.fit_transfer(DsB[fit], XB[fit][:, U]); gB = gain_of(Bt, XB, fit); lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit])
            own = s_forward(A['nom'][te], A['S'], A['n'], th, sl, gA, 2)[:, U]
            P.update(**lad.predict(Xu[te]), W_diff_0pass=w(Bt['S'], Bt['n'], 0), W_forward=w(Bt['S'], Bt['n'], 2, 'forward'),
                     **{k: w(*v) for k, v in wrong.items()},
                     S_forward=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gA, 2)[:, U], S_within_target=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], thB, slB, gB, 2)[:, U],
                     S_source_wiring_on_target=own, S_within_source=own)
            for nme in ('ridge_cf', 'kernel_ridge'): P[nme] = L.select(L.LEARNERS[nme], Xu[fit], Y[fit], Ytr[fit], fold[fit])[0].predict(Xu[te])
            hyp.append(dict(theta=round(th, 4), slope=round(sl, 4), gain=round(gA, 4), **lad.hyper))
        for k, p_ in P.items():
            sc.setdefault(k, np.full(nm, np.nan))[te] = tr_.primary(p_, Atr[te] if k == 'S_within_source' else Ytr[te])
        if not full: continue
        # ---- change score (docs/analysis_plan_change.md): partial correlation given the source, one source trial each way ----
        sf_t = s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gA, 2)[:, U]; sf_s = s_forward(A['nom'][te], A['S'], A['n'], th, sl, gA, 2)[:, U]
        diffset = np.array([[sets[i] != sets[j] for j in ti] for i in ti]); acc = {k: np.zeros(len(ti)) for k in chg}; rk = np.zeros(len(ti)); cc = np.zeros(len(ti))
        for h in (0, 1):
            Xa = A['F'][te, h]; Xau = Xa[:, U]; Xb = A['F'][te, 1 - h][:, U]; dsrc = tr_.drive(Xa, A['S'], A['n'])
            ch = dict(W_diff=w(Bt['S'], Bt['n'], Xs=Xa) - Xau, W_diff_0pass=w(Bt['S'], Bt['n'], 0, Xs=Xa) - Xau, raw_drive=(tr_.drive(Xa, Bt['S'], Bt['n']) - dsrc)[:, U],
                      S_change=sf_t - sf_s, r3_ridge_identity=lad.predict(Xau)['r3_ridge_identity'] - Xau, **{k: w(*v, Xs=Xa) - Xau for k, v in wrong.items()})
            chr_ = {k: resid(v, Xau) for k, v in ch.items()}
            for k_ in (0, 1):
                Yk = Ytr[te, k_]; Yr = resid(Yk, Xb)
                for k in ch: acc[k] += tr_.corr_rows(chr_[k], Yr) / 4
                for i in range(len(ti)):
                    c = tr_.corr_rows(np.repeat(chr_['W_diff'][i:i + 1], len(ti), 0), resid(Yk, Xb[i])); c[~diffset[i]] = np.nan; fin = np.isfinite(c)
                    own_ = tr_.corr_rows(chr_['W_diff'][i:i + 1], Yr[i:i + 1])[0]
                    rk[i] += ((own_ > c[fin]).mean() + 0.5 * (own_ == c[fin]).mean() - 0.5 if fin.any() and np.isfinite(own_) else np.nan) / 4
            cc += tr_.corr_rows(resid(Ytr[te, 0], Xau), resid(Ytr[te, 1], Xb)) / 2
        for k in chg: chg[k][ti] = acc[k]
        rank[ti] = rk; cch[ti] = cc
    med = lambda k, c=ceilB: tr_.summarise(sc[k][ok], c[ok])['median']
    o = dict(source='_'.join(src), target='_'.join(tgt), n_units=int(U.sum()), n_stimuli=int(ok.sum()), n_channel_sets=len({sets[i] for i in np.flatnonzero(ok)}),
             ceiling=round(float(np.nanmedian(ceilB[ok])), 4), n_defined_W_diff=int(np.isfinite(sc['W_diff'][ok]).sum()), medians={k: med(k) for k in sc if k != 'S_within_source'},
             scores=dict(r0_anatomical=sc['r0_anatomical'].tolist(), W_diff=sc['W_diff'].tolist()))
    if not full: return o
    o['medians']['S_within_source'] = med('S_within_source', ceilA)
    best = max(LEARNED, key=lambda k: o['medians'][k] if o['medians'][k] is not None else -9); D = lambda x, y: sc[x] - sc[y]
    good = ok & np.isfinite(ceilB) & (ceilB > 0); loss = D('S_within_target', 'S_forward')
    o.update(best_learned=best, fits_per_fold=hyp, wrong_wiring=sorted(wrong), third_animal=None if W3 is None else '_'.join(W3), other_flywire_side=None if Wo is None else '_'.join(Wo),
             n_driven={c: [A['n_driven'][c], Bt['n_driven'][c]] for c in lib['channels']},
             R1a=dict(transfer_loss_median=round(float(np.nanmedian(loss[good])), 4), holds=bool(np.nanmedian(loss[good]) < 0.03)),
             change=dict(medians={k: (round(float(np.nanmedian(v[ok])), 4) if np.isfinite(v[ok]).any() else None) for k, v in chg.items()},
                         ceiling=round(float(np.nanmedian(cch[ok])), 4), specificity_rank_median=round(float(np.nanmedian(rank[ok])), 4) if np.isfinite(rank[ok]).any() else None,
                         n_undefined=int((~np.isfinite(chg['W_diff'][ok])).sum())))
    t = {'Z0a: W_diff - r0': D('W_diff', 'r0_anatomical'), 'Z0b: W_diff - best learned': D('W_diff', best),
         'Z1a: W_diff - W_diff with restricted permutation': D('W_diff', 'W_diff_permuted'),
         'R1b: S_forward (target wiring) - S (source wiring), on target': D('S_forward', 'S_source_wiring_on_target'),
         'transfer loss: S_within_target - S_forward': loss, 'W_diff - S_forward': D('W_diff', 'S_forward'), 'W_forward - S_forward': D('W_forward', 'S_forward'),
         'C1: W_diff change score': chg['W_diff'], 'C2a: change, target wiring - restricted permutation': chg['W_diff'] - chg['W_diff_permuted'],
         'C3: specificity rank': rank, 'change: W_diff - raw drive difference': chg['W_diff'] - chg['raw_drive'], 'change: W_diff - S_change': chg['W_diff'] - chg['S_change']}
    if W3:
        t['Z1b: W_diff - W_diff with third animal wiring'] = D('W_diff', 'W_diff_third_animal'); t['C2b: change, target wiring - third animal'] = chg['W_diff'] - chg['W_diff_third_animal']
    if 'W_diff_other_flywire_side' in wrong:
        t['W_diff - W_diff with other FlyWire side'] = D('W_diff', 'W_diff_other_flywire_side'); t['change: target wiring - other FlyWire side'] = chg['W_diff'] - chg['W_diff_other_flywire_side']
    o['tests'] = {k: test(v) for k, v in t.items()}
    return o


PRIMARY = [(f, HB) for f in FW] + [(HB, f) for f in FW]
MALEP = [(f, MA) for f in FW] + [(MA, f) for f in FW]
DESCR = [(FW[0], FW[1]), (FW[1], FW[0]), (HB, MA), (MA, HB)]
prim = [run(*p) for p in PRIMARY]; malep = [run(*p) for p in MALEP]; descr = [run(*p, full=not a.dry) for p in DESCR]
# ---- comparison of interest: r0 of the FlyWire-hemibrain pair minus r0 of the FlyWire-male pair, same units, stimuli, channels ----
cmp_ = []
for r_h, r_m in zip(prim, malep):
    d = np.array(r_h['scores']['r0_anatomical']) - np.array(r_m['scores']['r0_anatomical']); dw = np.array(r_h['scores']['W_diff']) - np.array(r_m['scores']['W_diff'])
    cmp_.append(dict(hemibrain_pair=f"{r_h['source']} -> {r_h['target']}", male_pair=f"{r_m['source']} -> {r_m['target']}",
                     r0_hemibrain=r_h['medians']['r0_anatomical'], r0_male=r_m['medians']['r0_anatomical'], CMP=test(d), W_diff_hemibrain=r_h['medians']['W_diff'], W_diff_male=r_m['medians']['W_diff'], W_diff_difference=test(dw)))
V = lambda rows, k: bool(all(r['tests'][k]['holds'] for r in rows))
nch = len(lib['channels']); testable = bool(nch >= 10 and all(r['n_defined_W_diff'] >= 0.5 * r['n_stimuli'] for r in prim))
verdict = dict(testable=testable, n_channels=nch,
               Z0a=V(prim, 'Z0a: W_diff - r0'), Z0b=V(prim, 'Z0b: W_diff - best learned'), Z1a=V(prim, 'Z1a: W_diff - W_diff with restricted permutation'),
               Z1b=V(prim, 'Z1b: W_diff - W_diff with third animal wiring'), R1a=bool(all(r['R1a']['holds'] for r in prim)),
               R1b=V(prim, 'R1b: S_forward (target wiring) - S (source wiring), on target'), C1=V(prim, 'C1: W_diff change score'),
               C2a=V(prim, 'C2a: change, target wiring - restricted permutation'), C2b=V(prim, 'C2b: change, target wiring - third animal'), C3=V(prim, 'C3: specificity rank'),
               CMP='hemibrain pair more similar' if all(c['CMP']['holds'] for c in cmp_) else 'hemibrain pair less similar' if all(c['CMP']['holds_negative'] for c in cmp_) else 'neither shown')
for r in prim + malep + descr: r.pop('scores')
result = dict(plan='docs/analysis_plan_hemibrain.md', dry=bool(a.dry), dry_disjoint=bool(a.dry and a.disjoint), verdict=verdict, n_types_universe=T, n_units_eligible=int(elig_t.sum()), n_units=int(U.sum()),
              n_stimuli=nm, n_analysed=int(ok.sum()), excluded_ignition={'_'.join(k): int(v['ign'].sum()) for k, v in inst.items()},
              instances={'_'.join(k): dict(w_scale=v['w_scale'], spikes=v['spikes']) for k, v in inst.items()},
              calibration=dict(hemibrain=B['hemibrain'].info['calibration'], male=B['male'].info['calibration']),
              primary=prim, male_pairs=malep, descriptive_pairs=descr, comparison=cmp_, wall_s=round(time.time() - t0, 1))
json.dump(result, open(out / 'results.json', 'w'), indent=1)
print('written', out / 'results.json', '| dry' if a.dry else '', '|', verdict)
