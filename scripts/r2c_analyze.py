"""Analysis-only controls repeated for the reduction (S-forward), exactly as frozen in
docs/analysis_plan_revision2_controls.md.  No simulation; reads existing spike counts only.

  FLYALIGN_MALE_SOURCE=official python scripts/r2c_analyze.py --study main       -> results/revision2_controls/part_main.json
  studies: main | replib | calib | mismatch | modelclass | central (needs FLYALIGN_XA_DRIVEN) | syndet (needs FLYALIGN_CODEX)
  python scripts/r2c_analyze.py --merge   -> results/revision2_controls/results.json (verdicts by the plan's rules)
  --dry : the target's responses are reassigned to other stimuli (one fixed permutation); no real score exists.
          Writes part_<study>_dry.json; used once, before freezing, to check that the code runs.

Loading, units, folds, eligibility, ignition exclusion, transfer-function fit, stimulus gain and the reduction
(`s_forward`) are those of scripts/xa_controls.py and scripts/rv_analyze.py; the shuffles of scripts/xa_shuffle.py; the
coarse corrections of scripts/xa_coarse.py; the change score of scripts/xa_change.py; the high-confidence types of
results/matching/mask.json (scripts/xa_matching.py); the Princeton builds of scripts/sd_analyze.py."""
import argparse, json, os, time
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
from flyalign import learners as L
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--study', default='main'); ap.add_argument('--merge', action='store_true'); ap.add_argument('--dry', action='store_true')
ap.add_argument('--only', default='', help='comma-separated subset of a study (e.g. calib multipliers m0.85_nominal); for testing')
a = ap.parse_args(); OUT = Path('results/revision2_controls'); OUT.mkdir(parents=True, exist_ok=True); T0 = time.time()
OFF = Path('results/crossanimal_official')
LADDER = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity'); LEARNED = LADDER + ('ridge_cf', 'kernel_ridge')
SEED_BOOT = 20261208


# ---------------------------------------------------------------- predictors (as in xa_controls.py / rv_analyze.py)
def s_forward(nom, S, n, th, sl, gain, extra):
    fixed = nom > 0; R = gain * nom
    for _ in range(extra + 1):
        R = np.where(fixed, gain * nom, sl * np.maximum(tr_.drive(R, S, n) - th, 0))
    return R


def resid(M, x):
    Mc = M - M.mean(1, keepdims=True); xc = x - x.mean(-1, keepdims=True); den = (xc * xc).sum(-1, keepdims=True)
    with np.errstate(invalid='ignore', divide='ignore'): beta = np.where(den > 0, (Mc * xc).sum(1, keepdims=True) / den, 0.0)
    return Mc - beta * xc


# ---------------------------------------------------------------- context: one library, one set of brains
class Ctx:
    def __init__(self, B, lib, ref_names, where, male_mult=None):
        """B: brains; ref_names: the two brains that define the type universe and eligibility; where: {brain: (folder, file tag)};
        male_mult: {brain: factor} applied to that brain's group wiring (informed reading of the calibration study)."""
        self.lib = lib; self.mixtures = lib['mixtures']; self.nm = len(self.mixtures); ids = [m['id'] for m in self.mixtures]
        self.fold = np.array([m['fold'] for m in self.mixtures]); self.kind = np.array([m['kind'] for m in self.mixtures]); self.nfold = len(lib['folds'])
        self.sets = [(m['fold'], tuple(m['channels'])) for m in self.mixtures]; self.chans_of = [tuple(m['channels']) for m in self.mixtures]
        self.single = np.array([m['kind'] == 'single' for m in self.mixtures])
        r1, r2 = B[ref_names[0]], B[ref_names[1]]
        types = np.array(sorted((set(r1.cell_type) | set(r2.cell_type)) - {''})); T = len(types); self.types, self.T = types, T; lut = {t: i for i, t in enumerate(types)}; self.lut = lut
        elig_t = np.ones(T, bool)
        for b in (r1, r2):
            n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
        self.elig_t = elig_t; self.elig = np.concatenate([elig_t, elig_t]); self.idx = np.flatnonzero(elig_t)
        self.stim_cols = np.array(sorted(lut[c] for c in lib['channels']))
        self.inst = {}
        for name, (folder, tag) in where.items():
            b = B[name]; P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); chan = b.sensory_channels(5)
            if male_mult and name in male_mult: S = S * male_mult[name]
            for si, s in enumerate(X.SIDES):
                meta = json.load(open(folder / f'meta_{tag}_{s}.json')); assert [i['id'] for i in meta['items']] == ids
                M = sp.load_npz(folder / f'counts_{tag}_{s}.npz').tocsr().astype(float); o = frame_order(T, si); n = n_all[o]
                F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(self.nm, meta['trials'], 2 * T)
                nom = np.zeros((self.nm, 2 * T)); ndrv = {c: int(len(chan[c][si])) for c in lib['channels']}
                for mi, m in enumerate(self.mixtures):
                    for c, r in zip(m['channels'], m['rates']): nom[mi, lut[c]] += r * ndrv[c] / max(n[lut[c]], 1)
                self.inst[(name, s)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, nom=nom, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
        pr = np.arange(T); pr[self.idx] = np.random.default_rng(11).permutation(self.idx); self.perm11 = np.concatenate([pr, pr + T])   # K1b, drawn as in xa_controls.py

    # ---- statistics
    def chan_stat(self, d, mask, nb=10000):
        """R3 of docs/analysis_plan_revision.md: channel score = mean of d over analysed stimuli containing the channel."""
        g = {}
        for i in np.flatnonzero(mask & np.isfinite(d)):
            for c in self.chans_of[i]: g.setdefault(c, []).append(d[i])
        v = np.array([np.mean(x) for x in g.values()])
        if len(v) < 3: return dict(n_channels=int(len(v)), median=None, ci95=None, n_better=0, n_worse=0, wilcoxon_p=1.0, holds=False)
        p = tr_.wilcoxon_p(v); med = float(np.median(v)); rng = np.random.default_rng(SEED_BOOT)
        bs = np.median(v[rng.integers(0, len(v), (nb, len(v)))], axis=1)
        return dict(n_channels=int(len(v)), median=round(med, 4), ci95=[round(float(q), 4) for q in np.quantile(bs, [0.025, 0.975])],
                    n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))

    def set_stat(self, d, mask):
        g = {}
        for i in np.flatnonzero(mask & np.isfinite(d)): g.setdefault(self.sets[i], []).append(d[i])
        v = np.array([np.mean(x) for x in g.values()])
        if len(v) == 0: return dict(n_sets=0, median=None, wilcoxon_p=1.0, holds=False)
        p = tr_.wilcoxon_p(v); med = float(np.median(v))
        return dict(n_sets=int(len(v)), median=round(med, 4), n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))

    def test(self, d, mask, sets_too=True):
        out = dict(channel_level=self.chan_stat(d, mask))
        if sets_too: out['channel_sets'] = self.set_stat(d, mask)
        return out


other = lambda k: (k[0], X.SIDES[1 - X.SIDES.index(k[1])])


# ---------------------------------------------------------------- one direction
def direction(C, src, tgt, full=False, change=False, extra_wirings=None, subsets=None):
    """full: shuffles and coarse corrections (main study).  change: change scores (main and central).
    extra_wirings: {name: function(C, A, Bt) -> (S, n, nom)} evaluated as extra S-forward controls.
    subsets: {name: bool mask over the 2T frame} of units for restricted scoring (matching)."""
    A, Bt, Ao, Bo = C.inst[src], C.inst[tgt], C.inst[other(src)], C.inst[other(tgt)]; nm, T = C.nm, C.T
    FB, ignB = Bt['F'], Bt['ign']
    if a.dry: q = np.random.default_rng(0).permutation(nm); FB, ignB = FB[q], ignB[q]
    ok = ~(A['ign'] | ignB); Xf = A['F'].mean(1)
    U = C.elig & ((A['F'][ok] > 0).any((0, 1)) | (FB[ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = FB[:, :, U]; Y = Ytr.mean(1); nu = int(U.sum())
    ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]
    direct = np.zeros(2 * T, bool)
    for I in (A, Bt): direct |= np.asarray((I['S'].tocsr()[C.stim_cols] != 0).sum(0)).ravel() > 0
    um2 = ~direct[U]; k4 = bool(um2.sum() >= 200)
    sub = {k: m[U] for k, m in (subsets or {}).items()}
    # wirings given to the reduction: (S, n, nominal input) -- the input is that of the instance whose wiring is used
    W = dict(S_forward=(Bt['S'], Bt['n'], Bt['nom']), S_source_wiring=(A['S'], A['n'], A['nom']), K1a_source_other_side=(Ao['S'], Ao['n'], Ao['nom']),
             K1b_restricted_permutation=(Bt['S'][C.perm11][:, C.perm11].tocsc(), Bt['n'][C.perm11], Bt['nom']), K1c_target_other_side=(Bo['S'], Bo['n'], Bo['nom']))
    if full:
        for lev, seed, pr in SHUF:
            p2 = np.concatenate([pr, pr + T]); W[f'shuffle_{lev}_{seed}'] = (Bt['S'][p2][:, p2].tocsc(), Bt['n'][p2], Bt['nom'])
        cw, ratios = coarse(A['S'], A['n'], Bt['S'], Bt['n'])
        for k, (S_, n_) in cw.items(): W[f'coarse_{k}'] = (S_, n_, A['nom'])
    for k, f_ in (extra_wirings or {}).items(): W[k] = f_(C, src, tgt)
    keys = ('r0_anatomical', 'W_diff') + LEARNED + tuple(W)
    sc = {k: np.full(nm, np.nan) for k in keys}; sc2 = {k: np.full(nm, np.nan) for k in ('r0_anatomical', 'S_forward', 'W_diff') + LEARNED}
    scs = {s: {k: np.full(nm, np.nan) for k in ('r0_anatomical', 'S_forward', 'W_diff') + LEARNED} for s in sub}
    CHG = ('S_minus_source', 'S_minus_source_other_wiring', 'S_change', 'S_change_other_wiring')
    chg = {k: np.zeros(nm) for k in CHG}; rank = {k: np.zeros(nm) for k in ('S_minus_source', 'S_change')}; done = np.zeros(nm, bool); gains = []
    for f in range(C.nfold):
        te = ok & (C.fold == f); fit = ok & (C.fold != f) & (C.kind != 'reserved')
        if te.sum() == 0 or fit.sum() == 0: continue
        lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]); th, sl = tr_.fit_transfer(Ds[fit], Xu[fit])
        mk = A['nom'][fit] > 0; gain = float((Xf[fit][mk] * A['nom'][fit][mk]).sum() / max((A['nom'][fit][mk] ** 2).sum(), 1e-30)); gains.append(round(gain, 4))
        P = dict(r0_anatomical=Xu[te], **lad.predict(Xu[te]), W_diff=tr_.wiring_predict(Xf[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'))
        for name in ('ridge_cf', 'kernel_ridge'):
            P[name] = L.select(L.LEARNERS[name], Xu[fit], Y[fit], Ytr[fit], C.fold[fit])[0].predict(Xu[te])
        for k, (S_, n_, nom_) in W.items(): P[k] = s_forward(nom_[te], S_, n_, th, sl, gain, 2)[:, U]
        for k, p_ in P.items(): sc[k][te] = tr_.primary(p_, Ytr[te])
        if k4:
            for k in sc2: sc2[k][te] = tr_.primary(P[k][:, um2], Ytr[te][:, :, um2])
        for s, um in sub.items():
            if um.sum() >= 200:
                for k in scs[s]: scs[s][k][te] = tr_.primary(P[k][:, um], Ytr[te][:, :, um])
        if change:                                         # docs/analysis_plan_change.md, for the reduction
            ti = np.flatnonzero(te); diffset = np.array([[C.sets[i] != C.sets[j] for j in ti] for i in ti])
            sf_t = P['S_forward']; sf_s = P['S_source_wiring']; sf_o = P['K1a_source_other_side']
            for h in (0, 1):
                Xau = A['F'][te, h][:, U]; Xb = A['F'][te, 1 - h][:, U]
                ch = dict(S_minus_source=sf_t - Xau, S_minus_source_other_wiring=sf_o - Xau, S_change=sf_t - sf_s, S_change_other_wiring=sf_o - sf_s)
                chr_ = {k: resid(v, Xau) for k, v in ch.items()}
                # A predicted change that is only a multiple of the source trial (e.g. the reduction predicts nothing on the
                # units) has no residual; its score is undefined, as in xa_change.py.  There the residual cancels exactly;
                # here it is made explicit, so that rounding noise is never scored.
                for k, v in ch.items():
                    nv = np.linalg.norm(v - v.mean(1, keepdims=True), axis=1); nr = np.linalg.norm(chr_[k], axis=1)
                    chr_[k][nr <= 1e-9 * np.maximum(nv, 1e-300)] = np.nan
                for k_ in (0, 1):
                    Yk = FB[te, k_][:, U]; Yr = resid(Yk, Xb)
                    for k in CHG: chg[k][te] += tr_.corr_rows(chr_[k], Yr) / 4
                    for k in rank:
                        for i in range(len(ti)):
                            c = tr_.corr_rows(np.repeat(chr_[k][i:i + 1], len(ti), 0), resid(Yk, Xb[i])); c[~diffset[i]] = np.nan
                            fin = np.isfinite(c); own = tr_.corr_rows(chr_[k][i:i + 1], Yr[i:i + 1])[0]
                            rank[k][ti[i]] += ((own > c[fin]).mean() + 0.5 * (own == c[fin]).mean() - 0.5 if fin.any() and np.isfinite(own) else np.nan) / 4
        done |= te
    med = lambda v, c=ceil: tr_.summarise(v[ok], c[ok])['median']
    best = max(LEARNED, key=lambda k: med(sc[k]) if med(sc[k]) is not None else -9); D = lambda x, y: sc[x] - sc[y]
    tests = {'S_forward - r0': C.test(D('S_forward', 'r0_anatomical'), ok), 'S_forward - best learned': C.test(D('S_forward', best), ok)}
    for k in ('S_source_wiring', 'K1a_source_other_side', 'K1b_restricted_permutation', 'K1c_target_other_side') + tuple((extra_wirings or {}).keys()):
        tests[f'S_forward - {k}'] = C.test(D('S_forward', k), ok)
        tests[f'{k} - r0'] = C.test(D(k, 'r0_anatomical'), ok)
    out = dict(source='_'.join(src), target='_'.join(tgt), n_units=nu, n_stimuli=int(ok.sum()), n_channel_sets=len({C.sets[i] for i in np.flatnonzero(ok)}),
               stimulus_gain_per_fold=gains, best_learned=best, ceiling=round(float(np.nanmedian(ceil[ok])), 4),
               medians={k: med(v) for k, v in sc.items() if not k.startswith('shuffle_')}, tests=tests)
    # fold rule of MC1 / M1 (reported): median per-stimulus S_forward - r0 positive in at least 4 of 5 folds
    d0 = D('S_forward', 'r0_anatomical'); out['S_forward_minus_r0_by_fold'] = [None if not np.isfinite(d0[ok & (C.fold == f)]).any() else round(float(np.nanmedian(d0[ok & (C.fold == f)])), 4) for f in range(C.nfold)]
    k4r = dict(testable=k4, n_units=int(um2.sum()))
    if k4:
        ceil2 = tr_.corr_rows(Ytr[:, 0][:, um2], Ytr[:, 1][:, um2]); m2 = lambda k: tr_.summarise(sc2[k][ok], ceil2[ok])['median']
        best2 = max(LEARNED, key=lambda k: m2(k) if m2(k) is not None else -9)
        k4r.update(medians={k: m2(k) for k in sc2}, best_learned=best2, tests={'S_forward - r0': C.test(sc2['S_forward'] - sc2['r0_anatomical'], ok), 'S_forward - best learned': C.test(sc2['S_forward'] - sc2[best2], ok)})
    out['K4_units_without_direct_input'] = k4r
    if sub:
        out['subsets'] = {}
        for s, um in sub.items():
            e = dict(n_units=int(um.sum()), testable=bool(um.sum() >= 200))
            if e['testable']:
                cs_ = tr_.corr_rows(Ytr[:, 0][:, um], Ytr[:, 1][:, um]); ms = lambda k: tr_.summarise(scs[s][k][ok], cs_[ok])['median']
                bs_ = max(LEARNED, key=lambda k: ms(k) if ms(k) is not None else -9)
                e.update(medians={k: ms(k) for k in scs[s]}, best_learned=bs_, tests={'S_forward - r0': C.test(scs[s]['S_forward'] - scs[s]['r0_anatomical'], ok),
                                                                                      'S_forward - best learned': C.test(scs[s]['S_forward'] - scs[s][bs_], ok)})
            out['subsets'][s] = e
    if full:
        true_r0 = C.chan_stat(D('S_forward', 'r0_anatomical'), ok)['median']; rows = []
        for lev, seed, pr in SHUF:
            k = f'shuffle_{lev}_{seed}'
            rows.append(dict(level=lev, seed=seed, share_of_eligible_types_moved=round(float((pr[C.idx] != C.idx).mean()), 4), median=med(sc[k]),
                             true_minus_shuffled=C.chan_stat(D('S_forward', k), ok), shuffled_minus_r0=C.chan_stat(D(k, 'r0_anatomical'), ok)))
        out['shuffles'] = rows; out['S_forward_minus_r0_channel_median'] = true_r0
        out['coarse'] = {}
        for k in ('input_total', 'class_size_block'):
            g = C.chan_stat(D(f'coarse_{k}', 'r0_anatomical'), ok)['median']
            out['coarse'][k] = dict(median=med(sc[f'coarse_{k}']), true_minus_coarse=C.test(D('S_forward', f'coarse_{k}'), ok), coarse_minus_r0=C.test(D(f'coarse_{k}', 'r0_anatomical'), ok),
                                    fraction_of_true_gain_kept=round(g / true_r0, 4) if true_r0 and g is not None else None, ratio_quantiles_5_50_95=[round(x, 4) for x in ratios[k]])
    if change:
        for v in list(chg.values()) + list(rank.values()): v[~done] = np.nan
        cm = lambda v: None if not np.isfinite(v[ok]).any() else round(float(np.nanmedian(v[ok])), 4)
        out['change'] = dict(medians={k: cm(v) for k, v in chg.items()}, specificity_medians={k: cm(v) for k, v in rank.items()},
                             tests={'C1 S_minus_source above zero': C.test(chg['S_minus_source'], ok), 'C2 S_minus_source - other wiring': C.test(chg['S_minus_source'] - chg['S_minus_source_other_wiring'], ok),
                                    'C3 S_minus_source specificity': C.test(rank['S_minus_source'], ok),
                                    'C1 S_change above zero': C.test(chg['S_change'], ok), 'C2 S_change - other wiring': C.test(chg['S_change'] - chg['S_change_other_wiring'], ok),
                                    'C3 S_change specificity': C.test(rank['S_change'], ok)})
    return out


def four(C, fw='flywire', ma='male', **kw):
    return [direction(C, (x, s), (y, s), **kw) for s in X.SIDES for x, y in ((fw, ma), (ma, fw))]


# ---------------------------------------------------------------- shuffles (xa_shuffle.py) and coarse corrections (xa_coarse.py)
SHUF = []; coarse = None
def setup_shuffle_coarse(C, fw):
    global SHUF, coarse
    types, T, idx = C.types, C.T, C.idx
    cc = np.asarray(fw.info['cell_class']); ct = np.asarray(fw.cell_type); cls_of, n_fw = {}, {}
    for t in types[idx]:
        m = ct == t; n_fw[t] = int(m.sum()); v, c = np.unique(cc[m], return_counts=True); cls_of[t] = str(v[np.argmax(c)]) if len(v) else ''
    size_bin = lambda k: 0 if k <= 2 else 1 if k <= 6 else 2 if k <= 20 else 3
    def groups(key):
        g = {}
        for i in idx: g.setdefault(key(types[i]), []).append(i)
        return [np.array(v) for _, v in sorted(g.items(), key=lambda kv: str(kv[0]))]
    G = dict(A=[idx], B=groups(lambda t: cls_of[t]), C=groups(lambda t: (cls_of[t], size_bin(n_fw[t]))))
    def perm_of(rng, gs):
        pr = np.arange(T)
        for g in gs:
            if len(g) > 1: pr[g] = rng.permutation(g)
        return pr
    def perm_partial(rng, frac):
        sub = np.sort(rng.choice(idx, size=int(round(frac * len(idx))), replace=False)); pr = np.arange(T); pr[sub] = rng.permutation(sub); return pr
    SHUF = []
    for lev in 'ABC':
        for s in range(1, 21): SHUF.append((lev, s, perm_of(np.random.default_rng([ord(lev), s]), G[lev])))
    for frac in (0.1, 0.25, 0.5):
        for s in range(1, 11): SHUF.append((f'D{frac:g}', s, perm_partial(np.random.default_rng([68, int(frac * 100), s]), frac)))
    # strata of xa_coarse.py
    def stratum(t):
        m = ct == t; v, c = np.unique(cc[m], return_counts=True); return (str(v[np.argmax(c)]) if len(v) else '(not in FlyWire)', size_bin(int(m.sum())))
    keys = [stratum(t) for t in types]; lut = {k: i for i, k in enumerate(sorted(set(keys), key=str))}; st_t = np.array([lut[k] for k in keys]); K = len(lut)
    st = np.concatenate([st_t, st_t + K])
    def coarse_(Ss, ns, St, nt):
        As, At = abs(Ss).tocsc(), abs(St).tocsc(); cs = np.asarray(As.sum(0)).ravel() / np.maximum(ns, 1); ctg = np.asarray(At.sum(0)).ravel() / np.maximum(nt, 1)
        r1 = np.where(cs > 0, ctg / np.maximum(cs, 1e-30), 1.0); out = dict(input_total=((Ss @ sp.diags(r1)).tocsc(), ns))
        I = sp.csr_matrix((np.ones(2 * T), (np.arange(2 * T), st)), shape=(2 * T, 2 * K)); bs = np.asarray((I.T @ As @ I).todense()); bt = np.asarray((I.T @ At @ I).todense())
        Ns = np.bincount(st, weights=ns, minlength=2 * K); Nt = np.bincount(st, weights=nt, minlength=2 * K)
        with np.errstate(invalid='ignore', divide='ignore'): r2 = np.where(bs > 0, (bt / np.maximum(Nt, 1)) / (bs / np.maximum(Ns, 1)), 1.0)
        Cc = Ss.tocoo(copy=True); Cc.data = Cc.data * r2[st[Cc.row], st[Cc.col]]; out['class_size_block'] = (Cc.tocsc(), ns)
        return out, dict(input_total=[float(np.quantile(r1[cs > 0], q)) for q in (0.05, 0.5, 0.95)], class_size_block=[float(np.quantile(r2[bs > 0], q)) for q in (0.05, 0.5, 0.95)])
    coarse = coarse_
    return dict(strata_B=len(G['B']), strata_C=len(G['C']), coarse_strata=K)


# ---------------------------------------------------------------- reproduction helpers
def repro_rows(rows, ref, keys, name_map=lambda s: s):
    out = []
    for r in rows:
        o = ref[(name_map(r['source']), name_map(r['target']))]
        out.append(dict(direction=f"{r['source']} -> {r['target']}", **{k: [r['medians'][k], o[k]] for k in keys}))
    return dict(rows=out, holds=bool(all(x[k][1] is not None and abs(x[k][0] - x[k][1]) < 1e-4 for x in out for k in keys)))


ctl_ref = lambda p: {(r['source'], r['target']): r['medians'] for r in json.load(open(p))['across_primary']}
an_ref = lambda p: {(r['source'], r['target']): {k: v['median'] for k, v in r['new_channels'].items() if isinstance(v, dict) and 'median' in v} for r in json.load(open(p))['across_primary']}
KEYS4 = ('r0_anatomical', 'W_diff', 'S_forward', 'S_source_wiring')


def ctl_keys(ref):
    """controls results name S-forward with source wiring 'S_forward_source'."""
    return {k: dict(v, S_source_wiring=v.get('S_forward_source')) for k, v in ref.items()}


# ---------------------------------------------------------------- studies
def study_main():
    B = X.load('both'); C = Ctx(B, json.load(open(OFF / 'library.json')), ('flywire', 'male'), dict(flywire=(OFF, 'flywire'), male=(OFF, 'male')))
    info = setup_shuffle_coarse(C, B['flywire'])
    hc_types = set(json.load(open('results/matching/mask.json'))['high_confidence_types']); hc_t = np.isin(C.types, list(hc_types)); hc = np.concatenate([hc_t, hc_t])
    rows = four(C, full=True, change=True, subsets=dict(all=np.ones(2 * C.T, bool), high=hc, rest=~hc))
    res = dict(rows=rows, n_eligible_types=int(len(C.idx)), n_high_confidence_types=int(hc_t.sum()), **info)
    if not a.dry:
        res['reproduction'] = repro_rows(rows, ctl_keys(ctl_ref('results/controls/results.json')), KEYS4)
        rv = {(r['source'], r['target']): r['medians'] for r in json.load(open('results/revision/results.json'))['directions']}
        res['reproduction_revision'] = repro_rows(rows, {k: dict(S_source_wiring=v['S_source_wiring_on_target'], S_forward=v['S_forward']) for k, v in rv.items()}, ('S_forward', 'S_source_wiring'))
        mt = {(r['source'], r['target']): r['high']['medians'] for r in json.load(open('results/matching/results.json'))['directions']}
        hm = [dict(source=r['source'], target=r['target'], medians=r['subsets']['high']['medians']) for r in rows]
        res['reproduction_matching'] = repro_rows(hm, mt, ('r0_anatomical', 'W_diff'))
        res['reproduction_change'] = change_repro(rows, 'results/change/results.json')
    return res


def change_repro(rows, path):
    """The change scores of the reduction equal those of xa_change.py ('S_forward' there is the reduction minus the source trial)."""
    ref = {(r['source'], r['target']): r['change_medians'] for r in json.load(open(path))['across_primary']}
    hm = [dict(source=r['source'], target=r['target'], medians=r['change']['medians']) for r in rows]
    return repro_rows(hm, {k: dict(S_minus_source=v['S_forward'], S_change=v['S_change']) for k, v in ref.items()}, ('S_minus_source', 'S_change'))


def study_list(names, make):
    """make(name) -> (Ctx, reference dict or None, name_map)."""
    out = {}
    for nmz in names:
        if a.only and nmz not in a.only.split(','): continue
        C, ref, keys = make(nmz); rows = four(C); e = dict(rows=rows)
        if not a.dry and ref is not None: e['reproduction'] = repro_rows(rows, ref, keys)
        out[nmz] = e; print(nmz, 'done', round(time.time() - T0), 's', flush=True)
    return out


def study_replib():
    B = X.load('both'); base = Path('results/replib')
    def make(s):
        d = base / s; return Ctx(B, json.load(open(d / 'library.json')), ('flywire', 'male'), dict(flywire=(d, 'flywire'), male=(d, 'male'))), ctl_keys(ctl_ref(d / 'controls/results.json')), KEYS4
    return study_list(sorted(p.name for p in base.iterdir() if p.is_dir() and p.name.startswith('s')), make)


def study_calib():
    B = X.load('both'); base = Path('results/calib'); lib = json.load(open(OFF / 'library.json'))
    mults = ('0.5', '0.7', '0.85', '1.2', '1.4', '2.0')
    def make(s):
        m, reading = s[1:].split('_'); d = base / s
        C = Ctx(B, lib, ('flywire', 'male'), dict(flywire=(OFF, 'flywire'), male=(base / f'sim_m{m}', 'male')), male_mult=dict(male=float(m)) if reading == 'informed' else None)
        if (d / 'controls/results.json').exists(): return C, ctl_keys(ctl_ref(d / 'controls/results.json')), KEYS4
        # multiplier 2.0: the original controls analysis never ran (xa_analyze.py stopped while printing, after writing its
        # results; results/calib/m2.0_*/FAILED), so the check is against xa_analyze.py's new-channel medians of r0 and W-diff
        return C, an_ref(d / 'results.json'), ('r0_anatomical', 'W_diff')
    return study_list([f'm{m}_{r}' for r in ('nominal', 'informed') for m in mults], make)


def study_mismatch():
    B = X.load('both')
    def make(v):
        d = Path(f'results/crossanimal_official_mismatch_{v}'); return Ctx(B, json.load(open(d / 'library.json')), ('flywire', 'male'), dict(flywire=(d, 'flywire'), male=(d, 'male'))), an_ref(d / 'results.json'), ('r0_anatomical', 'W_diff')
    return study_list(['A', 'B'], make)


def study_modelclass():
    B = X.load('both')
    def make(c):
        d = Path(f'results/modelclass_{c}'); return Ctx(B, json.load(open(d / 'library.json')), ('flywire', 'male'), dict(flywire=(d, 'flywire'), male=(d, 'male'))), an_ref(d / 'results.json'), ('r0_anatomical', 'W_diff')
    return study_list(['het', 'het_indep', 'cond', 'rate'], make)


def study_central():
    assert X.DRIVEN, 'FLYALIGN_XA_DRIVEN must name results/central/driven_types.json'
    B = X.load('both'); d = Path('results/central'); C = Ctx(B, json.load(open(d / 'library.json')), ('flywire', 'male'), dict(flywire=(d, 'flywire'), male=(d, 'male')))
    rows = four(C, change=True); res = dict(rows=rows)
    if not a.dry:
        res['reproduction'] = repro_rows(rows, ctl_keys(ctl_ref(d / 'controls/results.json')), KEYS4)
        res['reproduction_change'] = change_repro(rows, d / 'change/results.json')
    return res


def study_syndet():
    import sd_common as SD
    B = SD.load(['fwB', 'fwP', 'fwP1', 'maleB', 'maleP']); lib = json.load(open(OFF / 'library.json')); R = SD.RES
    C = Ctx(B, lib, ('fwB', 'maleB'), dict(fwB=(OFF, 'flywire'), maleB=(OFF, 'male'), fwP=(R, 'fwP'), fwP1=(R, 'fwP1'), maleP=(R, 'maleP')))
    res = dict(buhmann=four(C, 'fwB', 'maleB'), primary=four(C, 'fwP', 'maleB'), secondary=four(C, 'fwP1', 'maleP'))
    if not a.dry:
        sd = json.load(open(R / 'results.json')); ref = lambda rows: {(r['source'], r['target']): r['medians'] for r in rows}
        res['reproduction'] = dict(buhmann=repro_rows(res['buhmann'], ref(sd['D4_buhmann']), ('r0_anatomical', 'W_diff', 'S_forward')),
                                   primary=repro_rows(res['primary'], ref(sd['primary']['D4']), ('r0_anatomical', 'W_diff', 'S_forward')),
                                   secondary=repro_rows(res['secondary'], ref(sd['secondary']['D4']), ('r0_anatomical', 'W_diff', 'S_forward')))
    return res


STUDIES = dict(main=study_main, replib=study_replib, calib=study_calib, mismatch=study_mismatch, modelclass=study_modelclass, central=study_central, syndet=study_syndet)


# ---------------------------------------------------------------- verdicts (docs/analysis_plan_revision2_controls.md)
def merge():
    sfx = '_dry' if a.dry else ''
    P = {s: json.load(open(OUT / f'part_{s}{sfx}.json')) for s in STUDIES}
    H = lambda r, k: r['tests'][k]['channel_level']['holds']
    allr = lambda rows, *ks: bool(all(H(r, k) for r in rows for k in ks))
    V = {}; m = P['main']['result']; rows = m['rows']
    ce_ = P['central']['result']
    checks = {} if a.dry else dict(main=m['reproduction']['holds'] and m['reproduction_revision']['holds'] and m['reproduction_matching']['holds'] and m['reproduction_change']['holds'],
                  **{f'{s}:{k}': e['reproduction']['holds'] for s in ('replib', 'calib', 'mismatch', 'modelclass') for k, e in P[s]['result'].items()},
                  central=ce_['reproduction']['holds'] and ce_['reproduction_change']['holds'], **{f'syndet:{k}': v['holds'] for k, v in P['syndet']['result']['reproduction'].items()})
    V['checks_all_pass'] = bool(all(checks.values()))
    # Cause of the one failed check, found before the central results were read (debug run on <cluster-login-host>, direction
    # FlyWire left -> male left): xa_change.py scores two single-channel stimuli (f0s001, f1s055) on which the reduction's
    # predicted change has no residual given the source trial; its score there is rounding noise (5e-14 and -0.274).
    # Here those stimuli are undefined (12 -> 14 undefined of 203).  Inputs and every other stimulus agree exactly.
    notes = {} if a.dry else dict(central='change-score check: differs from results/central/change only by stimuli whose predicted change has no '
                                         'residual given the source; xa_change.py scores rounding noise there, this script leaves them undefined '
                                         '(verified per stimulus for FlyWire left -> male left: 2 stimuli, f0s001 and f1s055). Level checks pass.')
    V['check_notes'] = notes
    V['Q0_S_forward_beats_r0_and_best_learned'] = allr(rows, 'S_forward - r0', 'S_forward - best learned')
    V['QK1_target_wiring_beats_K1a_and_K1b'] = allr(rows, 'S_forward - K1a_source_other_side', 'S_forward - K1b_restricted_permutation')
    sh = lambda r, lev: [x for x in r['shuffles'] if x['level'] == lev]
    V['QH1_true_beats_every_shuffle_A_B_C'] = bool(all(x['true_minus_shuffled']['holds'] for r in rows for lev in 'ABC' for x in sh(r, lev)))
    h2 = []
    for r in rows:
        g = float(np.median([x['shuffled_minus_r0']['median'] for x in sh(r, 'C')])); gt = r['S_forward_minus_r0_channel_median']; h2.append(dict(direction=f"{r['source']} -> {r['target']}", median_gain_over_seeds=round(g, 4), true_gain=gt, fraction=round(g / gt, 4) if gt else None))
    V['QH2_level_C_keeps_less_than_half'] = bool(all(x['fraction'] is not None and x['fraction'] < 0.5 for x in h2)); V['QH2_detail'] = h2
    V['QG1_full_beats_each_coarse'] = bool(all(r['coarse'][k]['true_minus_coarse']['channel_level']['holds'] for r in rows for k in r['coarse']))
    V['QG2_each_coarse_keeps_less_than_half'] = bool(all(r['coarse'][k]['fraction_of_true_gain_kept'] is not None and r['coarse'][k]['fraction_of_true_gain_kept'] < 0.5 for r in rows for k in r['coarse']))
    hi = [r['subsets']['high'] for r in rows]
    V['QMT1_high_confidence_beats_r0'] = bool(all(h['testable'] and h['tests']['S_forward - r0']['channel_level']['holds'] for h in hi))
    V['QMT2_high_confidence_beats_best_learned'] = bool(all(h['testable'] and h['tests']['S_forward - best learned']['channel_level']['holds'] for h in hi))
    mt3 = []
    for r in rows:
        ga, gh = r['subsets']['all']['tests']['S_forward - r0']['channel_level']['median'], r['subsets']['high']['tests']['S_forward - r0']['channel_level']['median']; mt3.append(round(gh / ga, 4) if ga else None)
    V['QMT3_high_confidence_keeps_half'] = bool(all(x is not None and x >= 0.5 for x in mt3)); V['QMT3_ratios'] = mt3
    for var in ('S_minus_source', 'S_change'):
        for c, key in (('C1', f'C1 {var} above zero'), ('C2', f'C2 {var} - other wiring'), ('C3', f'C3 {var} specificity')):
            V[f'Q{c}_{var}'] = bool(all(r['change']['tests'][key]['channel_level']['holds'] for r in rows))
    k4 = [r['K4_units_without_direct_input'] for r in rows]
    V['QK4_testable'] = bool(all(x['testable'] for x in k4)); V['QK4_beats_r0_and_best_learned'] = bool(V['QK4_testable'] and all(x['tests'][k]['channel_level']['holds'] for x in k4 for k in ('S_forward - r0', 'S_forward - best learned')))
    # robustness
    mc = P['modelclass']['result']; V['QMC1_per_class'] = {c: allr(e['rows'], 'S_forward - r0') for c, e in mc.items()}; V['QMC2_per_class'] = {c: allr(e['rows'], 'S_forward - best learned') for c, e in mc.items()}
    V['QMC1_fold_rule_per_class'] = {c: bool(all(sum((d or 0) > 0 for d in r['S_forward_minus_r0_by_fold']) >= 4 for r in e['rows'])) for c, e in mc.items()}
    mm = P['mismatch']['result']; V['QM1_per_variant'] = {v: allr(e['rows'], 'S_forward - r0') for v, e in mm.items()}
    main_sf = {(r['source'], r['target']): r['medians']['S_forward'] for r in rows}
    V['QM2_lower_than_matched_directions'] = {v: int(sum(r['medians']['S_forward'] < main_sf[(r['source'], r['target'])] for r in e['rows'])) for v, e in mm.items()}
    rl = P['replib']['result']; V['QN1_per_library'] = {s: allr(e['rows'], 'S_forward - r0', 'S_forward - best learned') for s, e in rl.items()}
    V['QN2_per_library'] = {s: allr(e['rows'], 'S_forward - K1a_source_other_side', 'S_forward - K1b_restricted_permutation') for s, e in rl.items()}
    cb = P['calib']['result']; testable = json.load(open('results/calib/summary.json'))
    tm = lambda s: bool(all(r['n_stimuli'] >= 90 for r in cb[s]['rows']))
    V['calib_testable'] = {s: tm(s) for s in cb}
    c1 = [f'm{m}_informed' for m in ('0.7', '0.85', '1.2', '1.4') if tm(f'm{m}_informed')]
    V['QCal1_informed'] = bool(len(c1) >= 3 and all(allr(cb[s]['rows'], 'S_forward - r0') for s in c1)); V['QCal1_testable'] = c1
    c2 = [f'm{m}_nominal' for m in ('0.85', '1.2')]
    V['QCal2_nominal'] = bool(all(tm(s) for s in c2) and all(allr(cb[s]['rows'], 'S_forward - r0') for s in c2))
    V['calib_original_testable_C1'] = testable.get('C1_testable_multipliers'); V['calib_original_testable_C2'] = testable.get('C2_testable_multipliers')
    ce = P['central']['result']['rows']
    V['QZ0_central'] = allr(ce, 'S_forward - r0', 'S_forward - best learned'); V['QZ1_central'] = allr(ce, 'S_forward - K1a_source_other_side', 'S_forward - K1b_restricted_permutation')
    for var in ('S_minus_source', 'S_change'):
        V[f'QZ2_central_{var}'] = bool(all(r['change']['tests'][k]['channel_level']['holds'] for r in ce for k in (f'C1 {var} above zero', f'C2 {var} - other wiring', f'C3 {var} specificity')))
    sd = P['syndet']['result']; tst = lambda rows: all(r['n_stimuli'] >= 90 for r in rows)
    V['QD4_primary'] = bool(tst(sd['primary']) and allr(sd['primary'], 'S_forward - r0', 'S_forward - best learned'))
    V['QD4_secondary'] = bool(tst(sd['secondary']) and allr(sd['secondary'], 'S_forward - r0', 'S_forward - best learned'))
    res = dict(plan='docs/analysis_plan_revision2_controls.md', side_rule=X.SIDE_RULE, checks=checks, verdicts=V,
               wall_s={s: P[s]['wall_s'] for s in P}, studies={s: P[s]['result'] for s in P})
    json.dump(res, open(OUT / f'results{sfx}.json', 'w'), indent=1)
    print('written', OUT / f'results{sfx}.json', '| checks pass:', V['checks_all_pass'])


if a.merge:
    merge()
else:
    r = STUDIES[a.study]()
    tag = f"part_{a.study}{'_dry' if a.dry else ''}{'_only' if a.only else ''}.json"
    json.dump(dict(study=a.study, dry=bool(a.dry), result=r, wall_s=round(time.time() - T0, 1)), open(OUT / tag, 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    print('written', OUT / tag, '| wall', round(time.time() - T0), 's')
