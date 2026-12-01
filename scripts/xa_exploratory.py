"""EXPLORATORY additions to the cross-animal study (not in docs/analysis_plan_crossanimal.md; written after its results were seen).
 1. Size versus pattern: is the wiring correction just 'the other animal has a different number of sensory neurons'?
    size_only   : target wiring := source wiring with each sensory group's outputs scaled to the target's total output
    pattern_only: target wiring with each sensory group's outputs rescaled to the source's total output
 2. Fidelity of the group-level drive model on the source animal itself: correlation of f(d_source) with the source's own trials.
-> results/crossanimal/exploratory.json"""
import json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
import xa_common as X
res = X.RES; lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures)
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures]); nfold = len(lib['folds'])
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); T = len(types)
elig_t = np.ones(T, bool); inst = {}
for b in B.values():
    na = b.group_matrix(types, 'all')[1].reshape(T, 2); nr = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (nr > 0).all(1) & (na == nr).all(1)
elig = np.concatenate([elig_t, elig_t])
for bn, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); ns = b.group_matrix(types, 'sensory')[1]
    for si, sn in enumerate(X.SIDES):
        meta = json.load(open(res / f'meta_{bn}_{sn}.json')); M = sp.load_npz(res / f'counts_{bn}_{sn}.npz').tocsr().astype(float); o = frame_order(T, si)
        F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
        inst[(bn, sn)] = dict(F=F, S=S[o][:, o].tocsc(), n=n_all[o], sens=ns[o] > 0, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
def pair(src, tgt):
    A, Bt = inst[src], inst[tgt]; ok = ~(A['ign'] | Bt['ign']); Xf = A['F'].mean(1)
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Bt['F'][ok] > 0).any((0, 1))); Xu = Xf[:, U]; Ytr = Bt['F'][:, :, U]; Str = A['F'][:, :, U]
    Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]; sg = A['sens'] | Bt['sens']
    ts = np.asarray(abs(A['S']).sum(1)).ravel(); tt = np.asarray(abs(Bt['S']).sum(1)).ravel()
    ratio = np.where(sg & (ts > 0) & (tt > 0), tt / np.maximum(ts, 1e-30), 1.0)
    variants = dict(W_diff=(Bt['S'], Bt['n']), size_only=((sp.diags(ratio) @ A['S']).tocsc(), A['n']), pattern_only=((sp.diags(1 / ratio) @ Bt['S']).tocsc(), Bt['n']))
    sc = {k: np.full(nm, np.nan) for k in list(variants) + ['r0', 'self_fidelity']}
    for f in range(nfold):
        te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved'); th, sl = tr_.fit_transfer(Ds[fit], Xu[fit])
        sc['r0'][te] = tr_.primary(Xu[te], Ytr[te]); sc['self_fidelity'][te] = tr_.primary(sl * np.maximum(Ds[te] - th, 0), Str[te])
        for k, (S_t, n_t) in variants.items(): sc[k][te] = tr_.primary(tr_.wiring_predict(Xf[te], U, A['S'], A['n'], S_t, n_t, th, sl), Ytr[te])
    med = {k: round(float(np.nanmedian(v[ok])), 4) for k, v in sc.items()}; gain = med['W_diff'] - med['r0']
    return dict(source='_'.join(src), target='_'.join(tgt), medians=med,
                share_of_gain=dict(size_only=round((med['size_only'] - med['r0']) / gain, 3), pattern_only=round((med['pattern_only'] - med['r0']) / gain, 3)),
                sensory_output_ratio_iqr=[round(float(q), 3) for q in np.quantile(ratio[sg & (ts > 0) & (tt > 0)], [.25, .5, .75])])
keys = list(inst); out = [pair(a, b) for a in keys for b in keys if a != b and (a[0] == b[0] or a[1] == b[1])]
json.dump(dict(note='exploratory, see module docstring', pairs=out), open(res / 'exploratory.json', 'w'), indent=1)
for r in out: print(r['source'], '->', r['target'], r['medians'], r['share_of_gain'], r['sensory_output_ratio_iqr'])
