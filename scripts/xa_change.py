"""Predicted change against simulated change (target minus source), exactly as frozen in docs/analysis_plan_change.md.
Analysis only.  The loading, the units, the fits and the predictors are those of scripts/xa_controls.py.
  FLYALIGN_MALE_SOURCE=official python scripts/xa_change.py --res results/crossanimal_official --out results/change [--dry]
-> <out>/results.json   (nothing is printed before the file is written)"""
import argparse, json, time
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/crossanimal_official'); ap.add_argument('--out', default='results/change')
ap.add_argument('--repro', default='results/controls/results.json', help='controls results to reproduce; empty to skip (another library)')
ap.add_argument('--dry', action='store_true', help='reassign the target responses to other stimuli: no real score exists')
a = ap.parse_args(); res = Path(a.res); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); t0 = time.time()
lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures)
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
sets = [(m['fold'], tuple(m['channels'])) for m in mixtures]
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); T = len(types)
lut = {t: i for i, t in enumerate(types)}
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
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T); assert F.shape[1] == 2
        nom = np.zeros((nm, 2 * T)); ndrv = {c: int(len(chan[c][si])) for c in lib['channels']}
        for mi, m in enumerate(mixtures):
            for c, r in zip(m['channels'], m['rates']): nom[mi, lut[c]] += r * ndrv[c] / max(n[lut[c]], 1)
        inst[(bname, sname)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, nom=nom, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
other = lambda k: (k[0], X.SIDES[1 - X.SIDES.index(k[1])])
PRED = ('W_diff', 'W_diff_0pass', 'other_wiring', 'raw_drive', 'raw_drive_other', 'shrink', 'S_forward', 'S_change', 'r2_gain_per_unit', 'r3_ridge_identity')


def s_forward(nom, S, n, th, sl, gain, extra):
    fixed = nom > 0; R = gain * nom
    for _ in range(extra + 1): R = np.where(fixed, gain * nom, sl * np.maximum(tr_.drive(R, S, n) - th, 0))
    return R


def stat(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    if len(v) == 0: return dict(n=0, median=None, n_better=0, n_worse=0, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v))
    return dict(n=int(len(v)), median=round(med, 4), n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))


def both(d, mask):
    """The test at two levels: distinct channel sets (as in the earlier plans) and single channels (stimuli of one channel)."""
    g, c = {}, {}
    for i in np.flatnonzero(mask & np.isfinite(d)):
        g.setdefault(sets[i], []).append(d[i])
        if mixtures[i]['kind'] == 'single': c.setdefault(mixtures[i]['channels'][0], []).append(d[i])
    s_ = stat([np.mean(x) for x in g.values()]); c_ = stat([np.mean(x) for x in c.values()])
    return dict(sets=s_, channels=c_, holds=bool(s_['holds'] and c_['holds']))


def resid(M, x):
    """Each row of M with the least-squares line on the matching row of x (or on the single row x) removed, intercept included."""
    Mc = M - M.mean(1, keepdims=True); xc = x - x.mean(-1, keepdims=True); den = (xc * xc).sum(-1, keepdims=True)
    with np.errstate(invalid='ignore', divide='ignore'): beta = np.where(den > 0, (Mc * xc).sum(1, keepdims=True) / den, 0.0)
    return Mc - beta * xc


def run_pair(src, tgt):
    A, Bt, Ao = inst[src], inst[tgt], inst[other(src)]; FB, ignB = Bt['F'], Bt['ign']
    if a.dry: q = np.random.default_rng(0).permutation(nm); FB, ignB = FB[q], ignB[q]
    ok = ~(A['ign'] | ignB); Xf = A['F'].mean(1)
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (FB[ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = FB[:, :, U]; Y = Ytr.mean(1)
    ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]
    lev = {k: np.full(nm, np.nan) for k in ('r0_anatomical', 'W_diff')}
    sc = {k: np.zeros(nm) for k in PRED}; raw = {k: np.zeros(nm) for k in PRED}; cch = np.zeros(nm); mis = np.zeros(nm); rank = np.zeros(nm); done = np.zeros(nm, bool)
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved'); ti = np.flatnonzero(te)
        lad = tr_.Ladder.fit_cv(Xu[fit], Y[fit], Ytr[fit]); th, sl = tr_.fit_transfer(Ds[fit], Xu[fit])
        mk = A['nom'][fit] > 0; gain = float((Xf[fit][mk] * A['nom'][fit][mk]).sum() / max((A['nom'][fit][mk] ** 2).sum(), 1e-30))
        lev['r0_anatomical'][te] = tr_.primary(Xu[te], Ytr[te]); lev['W_diff'][te] = tr_.primary(tr_.wiring_predict(Xf[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl, 2, 'diff'), Ytr[te])
        sf_t = s_forward(Bt['nom'][te], Bt['S'], Bt['n'], th, sl, gain, 2)[:, U]; sf_s = s_forward(A['nom'][te], A['S'], A['n'], th, sl, gain, 2)[:, U]
        diffset = np.array([[sets[i] != sets[j] for j in ti] for i in ti])
        for h in (0, 1):                                    # the predictor sees source trial h; the simulated change is taken against source trial 1 - h
            Xa = A['F'][te, h]; Xau = Xa[:, U]; Xb = A['F'][te, 1 - h][:, U]
            w = lambda I, extra=2: tr_.wiring_predict(Xa, U, A['S'], A['n'], I['S'], I['n'], th, sl, extra, 'diff') - Xau
            dsrc = tr_.drive(Xa, A['S'], A['n']); ld = lad.predict(Xau)
            ch = dict(W_diff=w(Bt), W_diff_0pass=w(Bt, 0), other_wiring=w(Ao), raw_drive=(tr_.drive(Xa, Bt['S'], Bt['n']) - dsrc)[:, U],
                      raw_drive_other=(tr_.drive(Xa, Ao['S'], Ao['n']) - dsrc)[:, U], shrink=-Xau, S_forward=sf_t - Xau, S_change=sf_t - sf_s,
                      r2_gain_per_unit=ld['r2_gain_per_unit'] - Xau, r3_ridge_identity=ld['r3_ridge_identity'] - Xau)
            chr_ = {name: resid(p_, Xau) for name, p_ in ch.items()}            # predicted change with the source trial it saw regressed out
            for k_ in (0, 1):
                Yk = Ytr[te, k_]; Yr = resid(Yk, Xb)                             # target trial with the other source trial regressed out
                for name in ch: sc[name][te] += tr_.corr_rows(chr_[name], Yr) / 4; raw[name][te] += tr_.corr_rows(ch[name], Yk - Xb) / 4
                for i in range(len(ti)):                                       # the same predicted change against the target responses to other stimuli, source held fixed
                    c = tr_.corr_rows(np.repeat(chr_['W_diff'][i:i + 1], len(ti), 0), resid(Yk, Xb[i])); c[~diffset[i]] = np.nan
                    fin = np.isfinite(c); own = tr_.corr_rows(chr_['W_diff'][i:i + 1], Yr[i:i + 1])[0]
                    mis[ti[i]] += (c[fin].mean() if fin.any() else np.nan) / 4
                    rank[ti[i]] += ((own > c[fin]).mean() + 0.5 * (own == c[fin]).mean() - 0.5 if fin.any() and np.isfinite(own) else np.nan) / 4
            cch[te] += tr_.corr_rows(resid(Ytr[te, 0], Xau), resid(Ytr[te, 1], Xb)) / 2
        done |= te
    for v in list(sc.values()) + list(raw.values()) + [cch, mis, rank]: v[~done] = np.nan
    med = lambda v: None if not np.isfinite(v[ok]).any() else round(float(np.nanmedian(v[ok])), 4)
    D = lambda p, q: both(sc[p] - sc[q], ok)
    return dict(source='_'.join(src), target='_'.join(tgt), n_units=int(U.sum()), n_mixtures_analysed=int(ok.sum()),
                level_medians={k: tr_.summarise(v[ok], ceil[ok])['median'] for k, v in lev.items()},
                change_medians={k: med(v) for k, v in sc.items()}, raw_change_medians={k: med(v) for k, v in raw.items()}, change_ceiling=med(cch), mismatched_median=med(mis), specificity_rank_median=med(rank),
                n_undefined={k: int((~np.isfinite(v[ok])).sum()) for k, v in sc.items()},
                tests=dict(C1_W_diff_above_zero=both(sc['W_diff'], ok), C2_W_diff_vs_other_wiring=D('W_diff', 'other_wiring'), C3_matched_vs_mismatched=both(rank, ok), matched_minus_mean_mismatched=both(sc['W_diff'] - mis, ok),
                           raw_W_diff_vs_shrink=both(raw['W_diff'] - raw['shrink'], ok), W_diff_vs_raw_drive=D('W_diff', 'raw_drive'), raw_drive_above_zero=both(sc['raw_drive'], ok),
                           raw_drive_vs_raw_drive_other=D('raw_drive', 'raw_drive_other'), W_diff_vs_0pass=D('W_diff', 'W_diff_0pass'), W_diff_vs_S_change=D('W_diff', 'S_change'),
                           W_diff_vs_S_forward=D('W_diff', 'S_forward'), W_diff_vs_r2=D('W_diff', 'r2_gain_per_unit'), W_diff_vs_r3=D('W_diff', 'r3_ridge_identity'),
                           r3_above_zero=both(sc['r3_ridge_identity'], ok), S_change_above_zero=both(sc['S_change'], ok)))


keys = list(inst); primary = [(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] == k2[1]]
AP = [run_pair(*p) for p in primary]
repro = None
if not a.dry and a.repro:
    Cn = {(r['source'], r['target']): r['medians'] for r in json.load(open(a.repro))['across_primary']}
    rows = [dict(direction=f"{r['source']} -> {r['target']}", W_diff_here=r['level_medians']['W_diff'], W_diff_controls=Cn[(r['source'], r['target'])]['W_diff'],
                 r0_here=r['level_medians']['r0_anatomical'], r0_controls=Cn[(r['source'], r['target'])]['r0_anatomical']) for r in AP]
    repro = dict(rows=rows, holds=bool(all(abs(x[f'{q}_here'] - x[f'{q}_controls']) < 5e-5 for x in rows for q in ('W_diff', 'r0'))))
V = {c: bool(all(r['tests'][k]['holds'] for r in AP)) for c, k in (('C1', 'C1_W_diff_above_zero'), ('C2', 'C2_W_diff_vs_other_wiring'), ('C3', 'C3_matched_vs_mismatched'))}
result = dict(plan='docs/analysis_plan_change.md', dry=bool(a.dry), reproduction=repro, **V, across_primary=AP, wall_s=round(time.time() - t0, 1))
json.dump(result, open(out / 'results.json', 'w'), indent=1)
print('dry' if a.dry else 'real', '| reproduction', None if repro is None else repro['holds'], '|', V, '| wall', result['wall_s'], 's')
for r in AP:
    print(r['source'], '->', r['target'], '| change', r['change_medians'], '| raw', r['raw_change_medians'], '| ceiling', r['change_ceiling'], '| mismatched', r['mismatched_median'], '| rank', r['specificity_rank_median'])
    for k, t in r['tests'].items(): print('   ', k, 'holds', t['holds'], '| sets', t['sets']['median'], t['sets']['wilcoxon_p'], '| channels', t['channels']['n'], t['channels']['median'], t['channels']['wilcoxon_p'])
