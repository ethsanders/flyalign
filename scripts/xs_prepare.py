"""Stimulation across animals (docs/analysis_plan_xstim.md), step 1 of 3: per directed pair A -> B, everything the
stimulation runs need, computed once: the analysed units, the target pattern (A's response), predictions of B's
unstimulated response (W-diff, and W-diff with B's cell-type labels permuted), the transfer slope per test fold, and
which neurons of B belong to each unit.  Predictions for a stimulus of fold f are fitted on the other four folds.
  python scripts/xs_prepare.py --pair 0        # 0-3: the four primary directions
-> results/xstim/prep_<A>__<B>.npz"""
import argparse, json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign.brains import frame_order
from flyalign import translate as tr_
import xa_common as X

ap = argparse.ArgumentParser(); ap.add_argument('--pair', type=int, required=True)
ap.add_argument('--res', default='results/crossanimal_official'); ap.add_argument('--out', default='results/xstim'); a = ap.parse_args()
res, out = Path(a.res), Path(a.out); out.mkdir(parents=True, exist_ok=True)
lib = json.load(open(res / 'library.json')); mixtures = lib['mixtures']; nm = len(mixtures); nfold = len(lib['folds'])
fold = np.array([m['fold'] for m in mixtures]); kind = np.array([m['kind'] for m in mixtures])
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); T = len(types)
elig_t = np.ones(T, bool)
for b in B.values():
    na = b.group_matrix(types, 'all')[1].reshape(T, 2); nr = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (nr > 0).all(1) & (na == nr).all(1)
elig = np.concatenate([elig_t, elig_t])
keys = [(b, s) for b in X.BRAINS for s in X.SIDES]; src, tgt = [(k1, k2) for k1 in keys for k2 in keys if k1[0] != k2[0] and k1[1] == k2[1]][a.pair]

def instance(bname, sname):
    b = B[bname]; si = X.SIDES.index(sname); P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); o = frame_order(T, si)
    meta = json.load(open(res / f'meta_{bname}_{sname}.json')); assert [i['id'] for i in meta['items']] == [m['id'] for m in mixtures]
    M = sp.load_npz(res / f'counts_{bname}_{sname}.npz').tocsr().astype(float)
    F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
    return dict(F=F, S=S[o][:, o].tocsc(), n=n_all[o], ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))
A, Bt = instance(*src), instance(*tgt)
ok = ~(A['ign'] | Bt['ign']); Xf = A['F'].mean(1)
U = elig & ((A['F'][ok] > 0).any((0, 1)) | (Bt['F'][ok] > 0).any((0, 1))); units = np.flatnonzero(U); nU = len(units)
Xu = Xf[:, U]; Ytr = Bt['F'][:, :, U]; Y = Ytr.mean(1); Ds = tr_.drive(Xf, A['S'], A['n'])[:, U]
pt = np.random.default_rng(11).permutation(T); perm = np.concatenate([pt, pt + T]); S_perm = Bt['S'][perm][:, perm].tocsc(); n_perm = Bt['n'][perm]
y_hat = np.full((nm, nU), np.nan); y_perm = np.full((nm, nU), np.nan); slope = np.full(nm, np.nan); theta = np.full(nm, np.nan); train_active = np.zeros((nfold, nU), bool)
for f in range(nfold):
    te = ok & (fold == f); fit = ok & (fold != f) & (kind != 'reserved'); th, sl = tr_.fit_transfer(Ds[fit], Xu[fit])
    y_hat[te] = tr_.wiring_predict(Xf[te], U, A['S'], A['n'], Bt['S'], Bt['n'], th, sl)
    y_perm[te] = tr_.wiring_predict(Xf[te], U, A['S'], A['n'], S_perm, n_perm, th, sl)
    slope[te] = sl; theta[te] = th; train_active[f] = (Xu[fit] > 0).any(0) | (Y[fit] > 0).any(0)
# neurons of B per unit: non-sensory neurons of that cell type on that side (frame position 0 = B's stimulated side)
b = B[tgt[0]]; si = X.SIDES.index(tgt[1]); lut = {t: i for i, t in enumerate(types)}; code = np.array([lut.get(t, -1) for t in b.cell_type])
good = np.flatnonzero((code >= 0) & (b.side >= 0) & ~b.sensory); key = code[good] * 2 + b.side[good]; o = np.argsort(key, kind='stable'); good, key = good[o], key[o]
nptr = [0]; nidx = []
for u in units:
    t, pos = u % T, u // T; k = t * 2 + (si if pos == 0 else 1 - si); lo, hi = np.searchsorted(key, [k, k + 1]); nidx.append(good[lo:hi]); nptr.append(nptr[-1] + hi - lo)
name = f"prep_{'_'.join(src)}__{'_'.join(tgt)}.npz"
np.savez_compressed(out / name, source='_'.join(src), target='_'.join(tgt), units=units, n_types=T, ids=np.array([m['id'] for m in mixtures]), fold=fold, kind=kind, ok=ok,
                    x=Xu, xtr=A['F'][:, :, U], y=Y, ytr=Ytr, y_hat=y_hat, y_hat_perm=y_perm, slope=slope, theta=theta, train_active=train_active,
                    nptr=np.array(nptr), nidx=np.concatenate(nidx))
r0 = tr_.primary(Xu[ok], Ytr[ok]); wd = tr_.primary(y_hat[ok], Ytr[ok])
print(name, '| units', nU, '| stimuli', int(ok.sum()), '| neurons per unit: median', int(np.median(np.diff(nptr))), '| r0', round(float(np.nanmedian(r0)), 4), '| W-diff', round(float(np.nanmedian(wd)), 4))
