"""Stream A2 addendum, docs/analysis_plan_revision2_null.md (frozen): a stimulus-permutation null for the channel-level test.

  python scripts/r2n_null.py --pair brain [--nperm 1000]   ->  results/revision2_stats/null_brain.json
  python scripts/r2n_null.py --pair vnc   [--nperm 1000]   ->  results/revision2_stats/null_vnc.json

Predictors, units, folds and fits are those of scripts/rv_analyze.py and scripts/xa_change.py (brain) and
scripts/vnc_analyze.py (nerve cord); nothing is refitted under the null.  Within each test fold the target's responses
(both trials) are reassigned to the fold's analysed stimuli by a uniform random permutation; every per-stimulus score is
recomputed, and the channel median of each comparison (per-channel mean over all analysed stimuli containing the channel,
median over channels) is recorded."""
import argparse, json, time
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L

ap = argparse.ArgumentParser(); ap.add_argument('--pair', choices=('brain', 'vnc'), required=True); ap.add_argument('--nperm', type=int, default=1000)
ap.add_argument('--seed', type=int, default=None)
ap.add_argument('--null', choices=('fold', 'disjoint'), default='fold')
a = ap.parse_args(); a.seed = a.seed if a.seed is not None else (20261209 if a.null == 'fold' else 20261210); t0 = time.time(); OUT = Path('results/revision2_stats'); OUT.mkdir(parents=True, exist_ok=True)
if a.pair == 'brain':
    import xa_common as X
    RES = X.RES; SIDES = X.SIDES; B = X.load('both'); names = ('flywire', 'male'); chan_of = lambda b: b.sensory_channels(5)
    REF = json.load(open('results/revision/results.json'))['directions']; REFC = json.load(open('results/change/results.json'))['across_primary']
    prim = [((names[0], s), (names[1], s)) for s in SIDES] + [((names[1], s), (names[0], s)) for s in SIDES]
else:
    import vnc_common as V
    RES = V.RES; SIDES = V.SIDES; B = V.load(); names = ('male', 'banc'); chan_of = lambda b: V.channels(b, 5)
    REF = json.load(open(RES / 'results.json'))['directions']; REFC = None
    prim = [(('male', s), ('banc', s)) for s in SIDES] + [(('banc', s), ('male', s)) for s in SIDES]
lib = json.load(open(RES / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); ids = [m['id'] for m in mixtures]
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
chans = sorted({c for m in mixtures for c in m['channels']}); CM = np.zeros((nm, len(chans)))
for i, m in enumerate(mixtures):
    for c in m['channels']: CM[i, chans.index(c)] = 1.0
SINGLE = np.array([m['kind'] == 'single' for m in mixtures])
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
LEARNED = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity', 'ridge_cf', 'kernel_ridge')
other = lambda k: (k[0], SIDES[1 - SIDES.index(k[1])])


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


def unit(M):
    """Rows centred and scaled to unit norm; rows of zero variance become NaN (correlation undefined, as in corr_rows)."""
    Mc = M - M.mean(1, keepdims=True); nr = np.sqrt((Mc ** 2).sum(1, keepdims=True))
    with np.errstate(invalid='ignore', divide='ignore'): return np.where(nr > 0, Mc / nr, np.nan)


def chan_median(D, mask, single=False):
    v = mask & np.isfinite(D); C = CM * SINGLE[:, None] if single else CM
    s = C.T @ np.where(v, D, 0.0); n = C.T @ v.astype(float); g = n > 0
    x = s[g] / n[g]; return (float(np.median(x)) if len(x) else np.nan), x


LEVEL = ('r0_anatomical', 'W_diff', 'S_forward', 'S_within_target', 'S_source_wiring_on_target', 'linear_2')


def run(src, tgt, rng):
    A, Bt, Ao = inst[src], inst[tgt], inst[other(src)]; ok = ~(A['ign'] | Bt['ign'])
    XA = A['F'].mean(1); XB = Bt['F'].mean(1)
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Bt['F'][ok] > 0).any((0, 1))); Xu = XA[:, U]; Ytr = Bt['F'][:, :, U]; Y = Ytr.mean(1)
    ceilB = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); DsA = tr_.drive(XA, A['S'], A['n'])[:, U]; DsB = tr_.drive(XB, Bt['S'], Bt['n'])[:, U]
    nu = int(U.sum()); keys = LEVEL + LEARNED; pred = {k: np.full((nm, nu), np.nan) for k in keys}; sc = {k: np.full(nm, np.nan) for k in keys}
    chr_ = {(k, h): np.full((nm, nu), np.nan) for k in ('W_diff', 'other_wiring') for h in (0, 1)}; Xb = {h: A['F'][:, 1 - h][:, U] for h in (0, 1)}
    ch_sc = {k: np.zeros(nm) for k in ('W_diff', 'other_wiring')}; done = np.zeros(nm, bool)
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved')
        if te.sum() == 0 or fit.sum() == 0: continue
        th, sl = tr_.fit_transfer(DsA[fit], Xu[fit]); gA = gain_of(A, XA, fit)
        thB, slB = tr_.fit_transfer(DsB[fit], XB[fit][:, U]); gB = gain_of(Bt, XB, fit)
        d, x = DsA[fit].ravel(), Xu[fit].ravel(); slL = float((x * d).sum() / max((d * d).sum(), 1e-30))
        lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit])
        sf_t = s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gA, 2)[:, U]
        P = dict(r0_anatomical=Xu[te], **lad.predict(Xu[te]), W_diff=tr_.wiring_predict(XA[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'),
                 S_forward=sf_t, S_within_target=s_forward(Bt['nom'][te], Bt['S'], Bt['n'], thB, slB, gB, 2)[:, U],
                 S_source_wiring_on_target=s_forward(A['nom'][te], A['S'], A['n'], th, sl, gA, 2)[:, U], linear_2=linear(Bt['nom'][te], Bt['S'], Bt['n'], slL, gA, 2)[:, U])
        for k in ('ridge_cf', 'kernel_ridge'):
            P[k] = L.select(L.LEARNERS[k], Xu[fit], Y[fit], Ytr[fit], fold[fit])[0].predict(Xu[te])
        for k in keys: pred[k][te] = P[k]; sc[k][te] = tr_.primary(P[k], Ytr[te])
        for h in (0, 1):
            Xa = A['F'][te, h]; Xau = Xa[:, U]
            wc = lambda I: tr_.wiring_predict(Xa, U, A['S'], A['n'], I['S'], I['n'], th, sl, 2, 'diff') - Xau
            for k, I in (('W_diff', Bt), ('other_wiring', Ao)):
                c = resid(wc(I), Xau); chr_[(k, h)][te] = c
                for k_ in (0, 1): ch_sc[k][te] += tr_.corr_rows(c, resid(Ytr[te, k_], Xb[h][te])) / 4
        done |= te
    for v in ch_sc.values(): v[~done] = np.nan
    medB = lambda k: tr_.summarise(sc[k][ok], ceilB[ok])['median']
    best = max(LEARNED, key=lambda k: medB(k) if medB(k) is not None else -9)
    used = LEVEL + (best,); Pn = {k: unit(np.nan_to_num(pred[k])) for k in used}; Yn = [unit(Ytr[:, t]) for t in (0, 1)]
    Cn = {kh: unit(np.nan_to_num(v)) for kh, v in chr_.items()}
    an = ok & done

    def scores(q):
        """All per-stimulus scores with the target of stimulus q[i] scored against the prediction for stimulus i."""
        s = {}
        for k in used:
            with np.errstate(invalid='ignore'): s[k] = np.nanmean(np.stack([(Pn[k] * Yn[t][q]).sum(1) for t in (0, 1)]), 0)
        cs = {k: np.zeros(nm) for k in ('W_diff', 'other_wiring')}
        for h in (0, 1):
            for k_ in (0, 1):
                Yr = unit(resid(Ytr[q, k_], Xb[h]))
                for k in cs: cs[k] += (Cn[(k, h)] * Yr).sum(1) / 4
        D = {'R1b: reduction (target wiring) - reduction (source wiring)': s['S_forward'] - s['S_source_wiring_on_target'],
             'W_diff - r0': s['W_diff'] - s['r0_anatomical'], 'W_diff - best learned': s['W_diff'] - s[best],
             'reduction - linear_2': s['S_forward'] - s['linear_2'], 'transfer loss: within target - reduction': s['S_within_target'] - s['S_forward'],
             'C2: change score, target wiring - source other side': cs['W_diff'] - cs['other_wiring'],
             'secondary: reduction - r0': s['S_forward'] - s['r0_anatomical']}
        return D, s, cs
    ident = np.arange(nm); Dr, s_id, cs_id = scores(ident)
    # validity 2: the permutation machinery with the identity reproduces the directly computed scores
    dev = max([float(np.nanmax(np.abs(s_id[k][an] - sc[k][an]))) for k in used] + [float(np.nanmax(np.abs(cs_id[k][an] - ch_sc[k][an]))) for k in cs_id])
    real = {k: chan_median(v, an) for k, v in Dr.items()}
    null = {k: np.empty(a.nperm) for k in Dr}
    sets_ = [set(m['channels']) for m in mixtures]; aidx = np.flatnonzero(an); cand = {}; n_fallback = 0
    for i in aidx:                                          # channel-disjoint candidates: same fold first, else any fold
        c = [j for j in aidx if fold[j] == fold[i] and not (sets_[i] & sets_[j])]
        if not c: c = [j for j in aidx if not (sets_[i] & sets_[j])]; n_fallback += 1
        cand[i] = np.array(c, int)
    for p in range(a.nperm):
        q = ident.copy()
        if a.null == 'fold':
            for f in range(nfold):
                idx = np.flatnonzero(an & (fold == f)); q[idx] = idx[rng.permutation(len(idx))]
        else:
            for i in aidx: q[i] = cand[i][rng.integers(len(cand[i]))]
        Dp = scores(q)[0]
        for k, v in Dp.items(): null[k][p] = chan_median(v, an)[0]
    tag = f"{'_'.join(src)}__{'_'.join(tgt)}"; ref = next(r for r in REF if r['source'] == '_'.join(src) and r['target'] == '_'.join(tgt))
    refkey = {'R1b: reduction (target wiring) - reduction (source wiring)': ('R1b: S_forward (target wiring) - S (source wiring), on target', 'V4 (R1b): S_forward - S source wiring, on target'),
              'W_diff - r0': ('W_diff - r0', 'V1: W_diff - r0'), 'W_diff - best learned': ('W_diff - best learned', 'V2: W_diff - best learned'),
              'reduction - linear_2': ('R2: S_forward - linear_2', 'V8 (R2): S_forward - linear_2'),
              'transfer loss: within target - reduction': ('transfer loss: S_within_target - S_forward', 'transfer loss: S_within_target - S_forward'),
              'C2: change score, target wiring - source other side': (None, 'V7 (C2): change score, target wiring - other wiring'),
              'secondary: reduction - r0': (None, 'S_forward - r0')}
    out = {}
    for k in Dr:
        m, v = real[k]; nl = null[k]; pw = tr_.wilcoxon_p(v)
        rk = refkey[k][0 if a.pair == 'brain' else 1]; rmed = ref['tests'][rk]['channel_level']['median'] if rk and rk in ref['tests'] else None
        if a.pair == 'brain' and k.startswith('C2'):
            rc = next(r for r in REFC if r['source'] == '_'.join(src) and r['target'] == '_'.join(tgt)); rmed_single = rc['tests']['C2_W_diff_vs_other_wiring']['channels']['median']
            here_single = round(chan_median(Dr[k], an, single=True)[0], 4); repro = dict(reference_single_channel=rmed_single, here_single_channel=here_single, holds=bool(abs(here_single - rmed_single) < 1e-4))
        else:
            repro = dict(reference=rmed, here=round(m, 4), holds=None if rmed is None else bool(abs(round(m, 4) - rmed) < 1e-4))
        p99, p95 = float(np.quantile(nl, 0.99)), float(np.quantile(nl, 0.95))
        out[k] = dict(real_median=round(m, 4), n_channels=int(len(v)), n_better=int((v > 1e-12).sum()), wilcoxon_p=pw, null_median=round(float(np.median(nl)), 4),
                      null_p95=round(p95, 4), null_p99=round(p99, 4), null_max=round(float(nl.max()), 4), null_min=round(float(nl.min()), 4),
                      permutation_p=round((1 + int((nl >= m).sum())) / (1 + a.nperm), 5), above_null_p99=bool(m > p99),
                      holds_original_rule=bool(m > 0 and pw < 0.01), holds_null_rule=None if k.startswith('transfer') else bool(m > 0 and pw < 0.01 and m > p99),
                      reproduction=repro)
    return dict(direction=tag, null=a.null, n_cross_fold_fallback=n_fallback if a.null == 'disjoint' else None, n_units=nu, n_stimuli_analysed=int(an.sum()), best_learned=best, identity_max_abs_deviation=dev, comparisons=out)


rows = []
for i, (src, tgt) in enumerate(prim):
    rows.append(run(src, tgt, np.random.default_rng([a.seed, i]))); print(rows[-1]['direction'], {k: (v['real_median'], v['null_p99'], v['holds_null_rule']) for k, v in rows[-1]['comparisons'].items()}, flush=True)
ks = list(rows[0]['comparisons'])
verdict = {k: (None if k.startswith('transfer') else bool(all(r['comparisons'][k]['holds_null_rule'] for r in rows))) for k in ks}
fn = OUT / (f'null_{a.pair}.json' if a.null == 'fold' else f'null_{a.pair}_disjoint.json')
json.dump(dict(plan='docs/analysis_plan_revision2_null.md', pair=a.pair, null=a.null, verdict_rule_uses='fold (within-fold permutation)', res=str(RES), n_permutations=a.nperm, seed=a.seed, n_channels=len(chans),
               directions=rows, verdict_null_rule=verdict, held_original_rule={k: bool(all(r['comparisons'][k]['holds_original_rule'] for r in rows)) for k in ks},
               validity=dict(identity_ok=bool(all(r['identity_max_abs_deviation'] < 1e-9 for r in rows)),
                             reproduction_ok=bool(all(c['reproduction']['holds'] is not False for r in rows for c in r['comparisons'].values()))),
               wall_s=round(time.time() - t0, 1)), open(fn, 'w'), indent=1)
print('wrote', fn, verdict)
