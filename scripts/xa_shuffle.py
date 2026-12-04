"""Cell-type matches shuffled in the target wiring given to W-diff, exactly as frozen in docs/analysis_plan_shuffle.md.
Analysis only.  The loading, the units, the predictor and the test are those of scripts/xa_controls.py.
  FLYALIGN_MALE_SOURCE=official python scripts/xa_shuffle.py --res results/crossanimal_official --out results/shuffle [--dry]
-> <out>/results.json   (nothing is printed before the file is written)"""
import argparse, json, time
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/crossanimal_official'); ap.add_argument('--out', default='results/shuffle')
ap.add_argument('--dry', action='store_true', help='reassign the target responses to other stimuli: no real score exists'); ap.add_argument('--seeds', type=int, default=20)
a = ap.parse_args(); res = Path(a.res); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); t0 = time.time()
lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures)
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
sets = [(m['fold'], tuple(m['channels'])) for m in mixtures]
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); T = len(types)
elig_t = np.ones(T, bool)
for b in B.values():
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t]); idx = np.flatnonzero(elig_t)

inst = {}
for bname, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types)
    for si, sname in enumerate(X.SIDES):
        meta = json.load(open(res / f'meta_{bname}_{sname}.json')); assert [i['id'] for i in meta['items']] == [m['id'] for m in mixtures]
        M = sp.load_npz(res / f'counts_{bname}_{sname}.npz').tocsr().astype(float); o = frame_order(T, si); n = n_all[o]
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
        inst[(bname, sname)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))

# ---- strata: majority FlyWire cell_class of each type, and a size bin by the number of FlyWire neurons of the type
fw = B['flywire']; cc = np.asarray(fw.info['cell_class']); ct = np.asarray(fw.cell_type); cls_of, n_fw = {}, {}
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
SH = []                                                                   # (level, seed, permutation of the T types)
for lev in 'ABC':
    for s in range(1, a.seeds + 1): SH.append((lev, s, perm_of(np.random.default_rng([ord(lev), s]), G[lev])))
for frac in (0.1, 0.25, 0.5):
    for s in range(1, a.seeds // 2 + 1): SH.append((f'D{frac:g}', s, perm_partial(np.random.default_rng([68, int(frac * 100), s]), frac)))
pr11 = np.arange(T); pr11[idx] = np.random.default_rng(11).permutation(idx); SH.append(('K1b', 11, pr11))     # drawn exactly as in xa_controls.py
other = lambda k: (k[0], X.SIDES[1 - X.SIDES.index(k[1])])


def set_stat(d, mask):
    g = {}
    for i in np.flatnonzero(mask & np.isfinite(d)): g.setdefault(sets[i], []).append(d[i])
    v = np.array([np.mean(x) for x in g.values()])
    if len(v) == 0: return dict(n_sets=0, median=None, n_better=0, n_worse=0, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v))
    return dict(n_sets=int(len(v)), median=round(med, 4), n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))


def run_pair(src, tgt):
    A, Bt = inst[src], inst[tgt]; FB, ignB = Bt['F'], Bt['ign']
    if a.dry: q = np.random.default_rng(0).permutation(nm); FB, ignB = FB[q], ignB[q]
    ok = ~(A['ign'] | ignB); Xf = A['F'].mean(1)
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (FB[ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = FB[:, :, U]
    ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]
    tes, fits = [], []
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved'); tes.append(te); fits.append(tr_.fit_transfer(Ds[fit], Xu[fit]))
    def score(S_t, n_t):
        s = np.full(nm, np.nan)
        for te, (th, sl) in zip(tes, fits): s[te] = tr_.primary(tr_.wiring_predict(Xf[te], U, A['S'], A['n'], S_t, n_t, th, sl, 2, 'diff'), Ytr[te])
        return s
    r0 = np.full(nm, np.nan)
    for te in tes: r0[te] = tr_.primary(Xu[te], Ytr[te])
    true = score(Bt['S'], Bt['n']); med = lambda v: tr_.summarise(v[ok], ceil[ok])['median']; rows = []
    for lev, seed, pr in SH:
        p2 = np.concatenate([pr, pr + T]); s = score(Bt['S'][p2][:, p2].tocsc(), Bt['n'][p2])
        rows.append(dict(level=lev, seed=seed, share_of_eligible_types_moved=round(float((pr[idx] != idx).mean()), 4), median=med(s),
                         true_minus_shuffled=set_stat(true - s, ok), shuffled_minus_r0=set_stat(s - r0, ok)))
    return dict(source='_'.join(src), target='_'.join(tgt), n_units=int(U.sum()), n_mixtures_analysed=int(ok.sum()),
                medians=dict(r0_anatomical=med(r0), W_diff=med(true)), W_diff_minus_r0=set_stat(true - r0, ok), shuffles=rows)


keys = list(inst); primary = [(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] == k2[1]]
AP = [run_pair(*p) for p in primary]
levels = sorted({r['level'] for r in AP[0]['shuffles']} - {'K1b'}); summ = {}
for lev in levels:
    per_dir = []
    for r in AP:
        rs = [x for x in r['shuffles'] if x['level'] == lev]; g = [x['shuffled_minus_r0']['median'] for x in rs]; gt = r['W_diff_minus_r0']['median']
        per_dir.append(dict(direction=f"{r['source']} -> {r['target']}", seeds=len(rs), seeds_true_beats_shuffled=int(sum(x['true_minus_shuffled']['holds'] for x in rs)),
                            seeds_shuffled_beats_r0=int(sum(x['shuffled_minus_r0']['holds'] for x in rs)), median_score_over_seeds=round(float(np.median([x['median'] for x in rs])), 4),
                            score_range=[min(x['median'] for x in rs), max(x['median'] for x in rs)], median_gain_over_r0_over_seeds=round(float(np.median(g)), 4), true_gain_over_r0=gt,
                            fraction_of_true_gain_kept=round(float(np.median(g)) / gt, 4) if gt else None,
                            median_share_moved=round(float(np.median([x['share_of_eligible_types_moved'] for x in rs])), 4)))
    summ[lev] = dict(per_direction=per_dir, true_beats_shuffled_every_seed_all_directions=bool(all(d['seeds_true_beats_shuffled'] == d['seeds'] for d in per_dir)))
repro = None
if not a.dry:
    C = {(r['source'], r['target']): r for r in json.load(open('results/controls/results.json'))['across_primary']}; repro = []
    for r in AP:
        k = next(x for x in r['shuffles'] if x['level'] == 'K1b'); c = C[(r['source'], r['target'])]['medians']
        repro.append(dict(direction=f"{r['source']} -> {r['target']}", K1b_here=k['median'], K1b_controls=c['K1b_restricted_permutation'], W_diff_here=r['medians']['W_diff'], W_diff_controls=c['W_diff'],
                          r0_here=r['medians']['r0_anatomical'], r0_controls=c['r0_anatomical']))
    repro = dict(rows=repro, holds=bool(all(abs(x[f'{q}_here'] - x[f'{q}_controls']) < 5e-5 for x in repro for q in ('K1b', 'W_diff', 'r0'))))
H1 = bool(all(summ[l]['true_beats_shuffled_every_seed_all_directions'] for l in 'ABC'))
H2 = bool(all(d['fraction_of_true_gain_kept'] is not None and d['fraction_of_true_gain_kept'] < 0.5 for d in summ['C']['per_direction']))
result = dict(plan='docs/analysis_plan_shuffle.md', dry=bool(a.dry), n_types=T, n_eligible_types=int(len(idx)),
              strata=dict(B=dict(n=len(G['B']), n_single=int(sum(len(g) == 1 for g in G['B']))), C=dict(n=len(G['C']), n_single=int(sum(len(g) == 1 for g in G['C'])))),
              reproduction=repro, H1=H1, H2=H2, summary=summ, across_primary=AP, wall_s=round(time.time() - t0, 1))
json.dump(result, open(out / 'results.json', 'w'), indent=1)
print('dry' if a.dry else 'real', '| eligible types', len(idx), '| strata B', len(G['B']), 'C', len(G['C']), '| reproduction', None if repro is None else repro['holds'], '| H1', H1, '| H2', H2, '| wall', result['wall_s'], 's')
for lev in levels:
    for d in summ[lev]['per_direction']: print(lev, d)
