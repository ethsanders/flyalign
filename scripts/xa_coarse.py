"""Coarse corrections (input totals; class-and-size blocks) against the full wiring correction, exactly as frozen in docs/analysis_plan_coarse.md.
Analysis only.  The loading, the units, the predictor and the test are those of scripts/xa_controls.py.
  FLYALIGN_MALE_SOURCE=official python scripts/xa_coarse.py --res results/crossanimal_official --out results/coarse [--dry]
-> <out>/results.json   (nothing is printed before the file is written)"""
import argparse, json, time
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/crossanimal_official'); ap.add_argument('--out', default='results/coarse')
ap.add_argument('--dry', action='store_true', help='reassign the target responses to other stimuli: no real score exists')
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

# ---- strata of every (type, side) group: majority FlyWire cell class of the type, size bin by FlyWire neuron count, frame half
fw = B['flywire']; cc = np.asarray(fw.info['cell_class']); ct = np.asarray(fw.cell_type)
size_bin = lambda k: 0 if k <= 2 else 1 if k <= 6 else 2 if k <= 20 else 3
def stratum(t):
    m = ct == t; v, c = np.unique(cc[m], return_counts=True); return (str(v[np.argmax(c)]) if len(v) else '(not in FlyWire)', size_bin(int(m.sum())))
keys = [stratum(t) for t in types]; lut = {k: i for i, k in enumerate(sorted(set(keys), key=str))}; st_t = np.array([lut[k] for k in keys]); K = len(lut)
st = np.concatenate([st_t, st_t + K])                                      # the two halves of the frame (stimulated side, other side) kept apart


def coarse(Ss, ns, St, nt):
    """Two versions of the source wiring that take from the target only coarse quantities.  Returns {name: (S, n)}; n is the source's.
    input_total: every column (postsynaptic group) scaled so that its unsigned input per neuron equals the target's.
    class_size_block: every entry scaled by the ratio, target over source, of unsigned input per postsynaptic neuron summed over its (pre stratum, post stratum) block."""
    As, At = abs(Ss).tocsc(), abs(St).tocsc(); cs = np.asarray(As.sum(0)).ravel() / np.maximum(ns, 1); ctg = np.asarray(At.sum(0)).ravel() / np.maximum(nt, 1)
    r1 = np.where(cs > 0, ctg / np.maximum(cs, 1e-30), 1.0); out = dict(input_total=((Ss @ sp.diags(r1)).tocsc(), ns))
    I = sp.csr_matrix((np.ones(2 * T), (np.arange(2 * T), st)), shape=(2 * T, 2 * K)); bs = np.asarray((I.T @ As @ I).todense()); bt = np.asarray((I.T @ At @ I).todense())
    Ns = np.bincount(st, weights=ns, minlength=2 * K); Nt = np.bincount(st, weights=nt, minlength=2 * K)
    with np.errstate(invalid='ignore', divide='ignore'): r2 = np.where(bs > 0, (bt / np.maximum(Nt, 1)) / (bs / np.maximum(Ns, 1)), 1.0)
    C = Ss.tocoo(copy=True); C.data = C.data * r2[st[C.row], st[C.col]]; out['class_size_block'] = (C.tocsc(), ns)
    return out, dict(input_total=[float(np.quantile(r1[cs > 0], q)) for q in (0.05, 0.5, 0.95)], class_size_block=[float(np.quantile(r2[bs > 0], q)) for q in (0.05, 0.5, 0.95)])


def stat(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    if len(v) == 0: return dict(n=0, median=None, n_better=0, n_worse=0, wilcoxon_p=1.0, holds=False)
    p = tr_.wilcoxon_p(v); med = float(np.median(v))
    return dict(n=int(len(v)), median=round(med, 4), n_better=int((v > 1e-12).sum()), n_worse=int((v < -1e-12).sum()), wilcoxon_p=p, holds=bool(med > 0 and p < 0.01))
def both(d, mask):
    g, c = {}, {}
    for i in np.flatnonzero(mask & np.isfinite(d)):
        g.setdefault(sets[i], []).append(d[i])
        if mixtures[i]['kind'] == 'single': c.setdefault(mixtures[i]['channels'][0], []).append(d[i])
    s_ = stat([np.mean(x) for x in g.values()]); c_ = stat([np.mean(x) for x in c.values()])
    return dict(sets=s_, channels=c_, holds=bool(s_['holds'] and c_['holds']))
def resid(M, x):
    Mc = M - M.mean(1, keepdims=True); xc = x - x.mean(-1, keepdims=True); den = (xc * xc).sum(-1, keepdims=True)
    with np.errstate(invalid='ignore', divide='ignore'): beta = np.where(den > 0, (Mc * xc).sum(1, keepdims=True) / den, 0.0)
    return Mc - beta * xc
NAMES = ('true', 'input_total', 'class_size_block')


def run_pair(src, tgt):
    A, Bt = inst[src], inst[tgt]; FB, ignB = Bt['F'], Bt['ign']
    if a.dry: q = np.random.default_rng(0).permutation(nm); FB, ignB = FB[q], ignB[q]
    ok = ~(A['ign'] | ignB); Xf = A['F'].mean(1)
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (FB[ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = FB[:, :, U]
    ceil = tr_.corr_rows(Ytr[:, 0], Ytr[:, 1]); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]
    W, ratios = coarse(A['S'], A['n'], Bt['S'], Bt['n']); W['true'] = (Bt['S'], Bt['n'])
    lev = {k: np.full(nm, np.nan) for k in NAMES}; chg = {k: np.zeros(nm) for k in NAMES}; r0 = np.full(nm, np.nan); done = np.zeros(nm, bool)
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved'); th, sl = tr_.fit_transfer(Ds[fit], Xu[fit]); r0[te] = tr_.primary(Xu[te], Ytr[te])
        for k, (S_t, n_t) in W.items():
            lev[k][te] = tr_.primary(tr_.wiring_predict(Xf[te], U, A['S'], A['n'], S_t, n_t, th, sl, 2, 'diff'), Ytr[te])
            for h in (0, 1):                               # change score of docs/analysis_plan_change.md
                Xa = A['F'][te, h]; Xau = Xa[:, U]; Xb = A['F'][te, 1 - h][:, U]; pr = resid(tr_.wiring_predict(Xa, U, A['S'], A['n'], S_t, n_t, th, sl, 2, 'diff') - Xau, Xau)
                for k_ in (0, 1): chg[k][te] += tr_.corr_rows(pr, resid(Ytr[te, k_], Xb)) / 4
        done |= te
    for v in chg.values(): v[~done] = np.nan
    med = lambda v: tr_.summarise(v[ok], ceil[ok])['median']; cmed = lambda v: None if not np.isfinite(v[ok]).any() else round(float(np.nanmedian(v[ok])), 4)
    gt = both(lev['true'] - r0, ok); rows = {}
    for k in NAMES[1:]:
        g = both(lev[k] - r0, ok); gs, ts = g['sets']['median'], gt['sets']['median']
        rows[k] = dict(level_median=med(lev[k]), change_median=cmed(chg[k]), true_minus_coarse=both(lev['true'] - lev[k], ok), coarse_minus_r0=g,
                       fraction_of_true_gain_kept=round(gs / ts, 4) if ts and gs is not None else None, change_true_minus_coarse=both(chg['true'] - chg[k], ok), change_above_zero=both(chg[k], ok), ratio_quantiles_5_50_95=[round(x, 4) for x in ratios[k]])
    return dict(source='_'.join(src), target='_'.join(tgt), n_units=int(U.sum()), n_mixtures_analysed=int(ok.sum()),
                medians=dict(r0_anatomical=med(r0), W_diff=med(lev['true'])), change_median_true=cmed(chg['true']), W_diff_minus_r0=gt, coarse=rows)


keys = list(inst); primary = [(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] == k2[1]]
AP = [run_pair(*p) for p in primary]
repro = None
if not a.dry:
    C = {(r['source'], r['target']): r['medians'] for r in json.load(open('results/controls/results.json'))['across_primary']}
    rows = [dict(direction=f"{r['source']} -> {r['target']}", W_diff_here=r['medians']['W_diff'], W_diff_controls=C[(r['source'], r['target'])]['W_diff'], r0_here=r['medians']['r0_anatomical'], r0_controls=C[(r['source'], r['target'])]['r0_anatomical']) for r in AP]
    repro = dict(rows=rows, holds=bool(all(abs(x[f'{q}_here'] - x[f'{q}_controls']) < 5e-5 for x in rows for q in ('W_diff', 'r0'))))
G1 = bool(all(r['coarse'][k]['true_minus_coarse']['holds'] for r in AP for k in NAMES[1:]))
G2 = bool(all(r['coarse'][k]['fraction_of_true_gain_kept'] is not None and r['coarse'][k]['fraction_of_true_gain_kept'] < 0.5 for r in AP for k in NAMES[1:]))
result = dict(plan='docs/analysis_plan_coarse.md', dry=bool(a.dry), n_types=T, n_strata=K, reproduction=repro, G1=G1, G2=G2, across_primary=AP, wall_s=round(time.time() - t0, 1))
json.dump(result, open(out / 'results.json', 'w'), indent=1)
print('dry' if a.dry else 'real', '| strata', K, '| reproduction', None if repro is None else repro['holds'], '| G1', G1, '| G2', G2, '| wall', result['wall_s'], 's')
for r in AP:
    print(r['source'], '->', r['target'], r['medians'], 'change', r['change_median_true'], 'gain', r['W_diff_minus_r0']['sets']['median'])
    for k, x in r['coarse'].items(): print('   ', k, 'level', x['level_median'], 'change', x['change_median'], 'kept', x['fraction_of_true_gain_kept'], '| true-coarse', x['true_minus_coarse']['holds'], x['true_minus_coarse']['sets']['median'], x['true_minus_coarse']['channels']['median'], x['true_minus_coarse']['channels']['wilcoxon_p'], '| coarse-r0', x['coarse_minus_r0']['holds'], x['coarse_minus_r0']['sets']['median'], '| ratios', x['ratio_quantiles_5_50_95'])
