"""Nerve-cord study, analysis exactly as frozen in docs/analysis_plan_vnc.md.
  python scripts/vnc_analyze.py [--dry]  ->  results/vnc/results.json  (--dry: results/vnc/dry/results.json)
Pieces are those of the main study: units, frames, folds and learned maps of scripts/xa_controls.py and
scripts/rv_analyze.py; the reduction (S-forward) and its within/across/source-wiring variants and the linear baseline of
rv_analyze.py; wrong-wiring controls K1a/K1b of xa_controls.py; the change score (partial, given the source) of
xa_change.py; the channel-level test of rv_analyze.py (R3).
--dry: every target's responses are reassigned to other stimuli by one fixed permutation (as in xa_change.py), so no
real score exists; used only to check the code end to end."""
import argparse, json, time
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L
import vnc_common as V

ap = argparse.ArgumentParser(); ap.add_argument('--dry', action='store_true'); ap.add_argument('--res', default=str(V.RES))
a = ap.parse_args(); t0 = time.time(); RES = Path(a.res); OUT = RES / 'dry' if a.dry else RES; OUT.mkdir(parents=True, exist_ok=True)
lib = json.load(open(RES / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); ids = [m['id'] for m in mixtures]
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
sets = [(m['fold'], tuple(m['channels'])) for m in mixtures]; chans_of = [tuple(m['channels']) for m in mixtures]
B = V.load(); types = np.array(sorted((set(B['male'].cell_type) | set(B['banc'].cell_type)) - {''})); T = len(types); lut = {t: i for i, t in enumerate(types)}
elig_t = np.ones(T, bool)
for b in B.values():
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t])

inst = {}
for name, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); chan = V.channels(b, 5)
    for si, s in enumerate(V.SIDES):
        meta = json.load(open(RES / f'meta_{name}_{s}.json')); assert [i['id'] for i in meta['items']] == ids
        M = sp.load_npz(RES / f'counts_{name}_{s}.npz').tocsr().astype(float); o = frame_order(T, si); n = n_all[o]
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
        nom = np.zeros((nm, 2 * T)); ndrv = {c: int(len(chan[c][si])) for c in lib['channels']}
        for mi, m in enumerate(mixtures):
            for c, r in zip(m['channels'], m['rates']): nom[mi, lut[c]] += r * ndrv[c] / max(n[lut[c]], 1)
        inst[(name, s)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, nom=nom, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]),
                               spikes=int(sum(i['spikes'] for i in meta['items'])))
pr = np.arange(T); idx = np.flatnonzero(elig_t); pr[idx] = np.random.default_rng(11).permutation(idx); perm_r = np.concatenate([pr, pr + T])
LEARNED = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity', 'ridge_cf', 'kernel_ridge')
other = lambda k: (k[0], V.SIDES[1 - V.SIDES.index(k[1])])
QP = np.random.default_rng(0).permutation(nm)                     # --dry only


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


def resid(M, x):
    Mc = M - M.mean(1, keepdims=True); xc = x - x.mean(-1, keepdims=True); den = (xc * xc).sum(-1, keepdims=True)
    with np.errstate(invalid='ignore', divide='ignore'): beta = np.where(den > 0, (Mc * xc).sum(1, keepdims=True) / den, 0.0)
    return Mc - beta * xc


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


def set_stat(d, mask):
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)): g.setdefault(sets[i], []).append(d[i])
    v = np.array([np.mean(x) for x in g.values()])
    if len(v) == 0: return dict(n=0, median=None, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v))
    return dict(n=int(len(v)), median=round(med, 4), n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))


def target(I):
    return (I['F'][QP], I['ign'][QP]) if a.dry else (I['F'], I['ign'])


def run(src, tgt):
    A, Bt, Ao = inst[src], inst[tgt], inst[other(src)]; FB, ignB = target(Bt); ok = ~(A['ign'] | ignB)
    XA = A['F'].mean(1); XB = FB.mean(1)
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (FB[ok] > 0).any((0, 1))); Xu = XA[:, U]; Ytr = FB[:, :, U]; Y = Ytr.mean(1); Atr = A['F'][:, :, U]
    ceilB = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); ceilA = tr_.corr_rows(Atr[:, 0], Atr[:, 1])
    DsA = tr_.drive(XA, A['S'], A['n'])[:, U]; DsB = tr_.drive(XB, Bt['S'], Bt['n'])[:, U]
    nu = int(U.sum()); sc = {}
    keys_B = ('r0_anatomical', 'W_diff', 'W_forward', 'S_forward', 'S_within_target', 'S_source_wiring_on_target', 'linear_0', 'linear_1', 'linear_2',
              'K1a_source_other_side', 'K1b_restricted_permutation', 'control_same_wiring') + LEARNED
    for k in keys_B + ('S_within_source',): sc[k] = np.full(nm, np.nan)
    CH = ('W_diff', 'other_wiring', 'S_change'); ch_sc = {k: np.zeros(nm) for k in CH}; cch = np.zeros(nm); done = np.zeros(nm, bool); fits = []
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
        if te.sum() == 0 or fit.sum() == 0: continue
        th, sl = tr_.fit_transfer(DsA[fit], Xu[fit]); gA = gain_of(A, XA, fit)
        thB, slB = tr_.fit_transfer(DsB[fit], XB[fit][:, U]); gB = gain_of(Bt, XB, fit)
        d, x = DsA[fit].ravel(), Xu[fit].ravel(); slL = float((x * d).sum() / max((d * d).sum(), 1e-30))
        fits.append(dict(fold=f, theta=th, slope=sl, gain=gA, theta_target=thB, slope_target=slB, gain_target=gB))
        lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]); own = s_forward(A['nom'][te], A['S'], A['n'], th, sl, gA, 2)[:, U]
        w = lambda S_t, n_t, kd='diff': tr_.wiring_predict(XA[te], U, A['S'], A['n'], S_t, n_t, th, sl, 2, kd)
        sf_t = s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gA, 2)[:, U]
        P = dict(r0_anatomical=Xu[te], **lad.predict(Xu[te]), W_diff=w(Bt['S'], Bt['n']), W_forward=w(Bt['S'], Bt['n'], 'forward'),
                 K1a_source_other_side=w(Ao['S'], Ao['n']), K1b_restricted_permutation=w(Bt['S'][perm_r][:, perm_r].tocsc(), Bt['n'][perm_r]), control_same_wiring=w(A['S'], A['n']),
                 S_forward=sf_t, S_within_target=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], thB, slB, gB, 2)[:, U], S_source_wiring_on_target=own, S_within_source=own,
                 **{f'linear_{k}': linear(Bt['nom'][te], Bt['S'], Bt['n'], slL, gA, k)[:, U] for k in (0, 1, 2)})
        for nmk in ('ridge_cf', 'kernel_ridge'):
            P[nmk] = L.select(L.LEARNERS[nmk], Xu[fit], Y[fit], Ytr[fit], fold[fit])[0].predict(Xu[te])
        for k, p_ in P.items(): sc[k][te] = tr_.primary(p_, Atr[te] if k == 'S_within_source' else Ytr[te])
        # change score (docs/analysis_plan_change.md): predictor sees source trial h; simulated change against source trial 1 - h
        for h in (0, 1):
            Xa = A['F'][te, h]; Xau = Xa[:, U]; Xb = A['F'][te, 1 - h][:, U]
            wc = lambda I: tr_.wiring_predict(Xa, U, A['S'], A['n'], I['S'], I['n'], th, sl, 2, 'diff') - Xau
            ch = dict(W_diff=wc(Bt), other_wiring=wc(Ao), S_change=sf_t - own)
            chr_ = {k: resid(v, Xau) for k, v in ch.items()}
            for k_ in (0, 1):
                Yr = resid(Ytr[te, k_], Xb)
                for k in CH: ch_sc[k][te] += tr_.corr_rows(chr_[k], Yr) / 4
            cch[te] += tr_.corr_rows(resid(Ytr[te, 0], Xau), resid(Ytr[te, 1], Xb)) / 2
        done |= te
    for v in list(ch_sc.values()) + [cch]: v[~done] = np.nan
    medB = lambda k: tr_.summarise(sc[k][ok], ceilB[ok])['median']
    best = max(LEARNED, key=lambda k: medB(k) if medB(k) is not None else -9); D = lambda x_, y_: sc[x_] - sc[y_]
    good = ok & np.isfinite(ceilB) & (ceilB > 0); loss = D('S_within_target', 'S_forward')
    cmp_ = {'V1: W_diff - r0': D('W_diff', 'r0_anatomical'), 'V2: W_diff - best learned': D('W_diff', best),
            'V4 (R1b): S_forward - S source wiring, on target': D('S_forward', 'S_source_wiring_on_target'),
            'V5a (K1a): W_diff - source other side': D('W_diff', 'K1a_source_other_side'), 'V5b (K1b): W_diff - restricted permutation': D('W_diff', 'K1b_restricted_permutation'),
            'V6 (C1): W_diff change score': ch_sc['W_diff'], 'V7 (C2): change score, target wiring - other wiring': ch_sc['W_diff'] - ch_sc['other_wiring'],
            'V8 (R2): S_forward - linear_2': D('S_forward', 'linear_2'),
            'W_diff - S_forward': D('W_diff', 'S_forward'), 'S_forward - r0': D('S_forward', 'r0_anatomical'), 'transfer loss: S_within_target - S_forward': loss,
            'S_change change score': ch_sc['S_change']}
    md = lambda v: None if not np.isfinite(v[ok]).any() else round(float(np.nanmedian(v[ok])), 4)
    out = dict(source='_'.join(src), target='_'.join(tgt), n_units=nu, n_stimuli=int(ok.sum()), n_excluded_ignition=int((~ok).sum()), best_learned=best,
               ceiling=dict(target=round(float(np.nanmedian(ceilB[ok])), 4), source=round(float(np.nanmedian(ceilA[ok])), 4)),
               medians={k: medB(k) for k in keys_B}, median_S_within_source=tr_.summarise(sc['S_within_source'][ok], ceilA[ok])['median'],
               change_medians={k: md(v) for k, v in ch_sc.items()}, change_ceiling=md(cch),
               V3_transfer_loss=dict(median=round(float(np.nanmedian(loss[good])), 4), holds=bool(np.nanmedian(loss[good]) < 0.03)),
               control_same_wiring_max_abs_diff_from_r0=round(float(np.nanmax(np.abs(D('control_same_wiring', 'r0_anatomical')[ok]))), 6),
               tests={k: dict(channel_level=chan_stat(v, ok), channel_sets=set_stat(v, ok)) for k, v in cmp_.items()}, fits=fits)
    t = out['tests']
    out['holds'] = dict(V1=t['V1: W_diff - r0']['channel_level']['holds'], V2=t['V2: W_diff - best learned']['channel_level']['holds'], V3=out['V3_transfer_loss']['holds'],
                        V4=t['V4 (R1b): S_forward - S source wiring, on target']['channel_level']['holds'],
                        V5=t['V5a (K1a): W_diff - source other side']['channel_level']['holds'] and t['V5b (K1b): W_diff - restricted permutation']['channel_level']['holds'],
                        V6=t['V6 (C1): W_diff change score']['channel_level']['holds'], V7=t['V7 (C2): change score, target wiring - other wiring']['channel_level']['holds'],
                        V8=t['V8 (R2): S_forward - linear_2']['channel_level']['holds'])
    return out


def r0_only(src, tgt):
    A, Bt = inst[src], inst[tgt]; FB, ignB = target(Bt); ok = ~(A['ign'] | ignB)
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (FB[ok] > 0).any((0, 1))); Ytr = FB[:, :, U]
    s = tr_.primary(A['F'].mean(1)[:, U], Ytr); ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1])
    return dict(source='_'.join(src), target='_'.join(tgt), n_units=int(U.sum()), r0=tr_.summarise(s[ok], ceil[ok])['median'], ceiling=round(float(np.nanmedian(ceil[ok])), 4))


prim = [(('male', s), ('banc', s)) for s in V.SIDES] + [(('banc', s), ('male', s)) for s in V.SIDES]
untestable = {f'{k[0]}_{k[1]}': int(v['ign'].sum()) for k, v in inst.items() if v['ign'].sum() > 0.25 * nm}
rows = [run(*p) for p in prim]
few_units = [f"{r['source']} -> {r['target']}" for r in rows if r['n_units'] < 500]
testable = not untestable and not few_units
verdict = {k: bool(all(r['holds'][k] for r in rows)) for k in rows[0]['holds']}
result = dict(plan='docs/analysis_plan_vnc.md', dry=bool(a.dry), testable=testable, untestable_instances=untestable, directions_below_500_units=few_units,
              n_types_universe=T, n_types_eligible=int(elig_t.sum()), n_channels=len(lib['channels']), n_stimuli=nm,
              w_scale={k: b.w_scale for k, b in B.items()}, calibration={k: b.info.get('calibration') for k, b in B.items()},
              instances={'_'.join(k): dict(n_ignited=int(v['ign'].sum()), total_spikes=v['spikes']) for k, v in inst.items()},
              directions=rows, verdict=verdict if testable else None,
              within_animal=[r0_only(k, other(k)) for k in inst], across_opposite_sides_r0=[r0_only((x, s), (y, V.SIDES[1 - i])) for x, y in (('male', 'banc'), ('banc', 'male')) for i, s in enumerate(V.SIDES)],
              wall_s=round(time.time() - t0, 1))
json.dump(result, open(OUT / 'results.json', 'w'), indent=1)
print('written', OUT / 'results.json', '| dry' if a.dry else '', '| testable', testable, '| verdict', result['verdict'])
for r in rows:
    print(r['source'], '->', r['target'], r['n_units'], {k: r['medians'][k] for k in ('r0_anatomical', 'W_diff', 'S_forward', 'S_within_target', 'S_source_wiring_on_target', r['best_learned'])}, r['holds'])
