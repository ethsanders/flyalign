"""How different is the wiring of the left and right hemispheres of one fly (FlyWire v783)?

Two levels:
  neuron level -- cell types with exactly one neuron per side give 1:1 mirror pairs; every connection
                  between two such neurons has a mirror-image connection on the other side.
  type level   -- synapses summed over all neurons of a (cell type, side) group.
For each connection the count on one side is compared with its mirror image (ipsilateral L->L vs R->R,
contralateral L->R vs R->L).  Output: results/twins/structure.json
"""
import argparse, json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from flyalign import Connectome
from flyalign.annotations import Annotations

ap = argparse.ArgumentParser()
ap.add_argument('--data', default='/home/claude/ref/Drosophila_brain_model')
ap.add_argument('--annot', default='/home/claude/data/annot/flywire_annotations/supplemental_files/Supplemental_file1_neuron_annotations.tsv')
ap.add_argument('--out', default='results/twins')
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
con = Connectome.from_shiu_files(f'{a.data}/Completeness_783.csv', f'{a.data}/Connectivity_783.parquet')
ann = Annotations.load(a.annot, con)
C = abs(con.counts).tocsr().astype(np.int64)
side = ann.side(); codes, names = ann.type_codes()
res = dict(connectome=con.provenance, annotation_coverage=ann.coverage,
           n_left=int((side == 0).sum()), n_right=int((side == 1).sum()), n_types=int(len(names)))

def mirror_stats(x, y, label):
    """x, y: counts of a connection and of its mirror image (both orders are included by symmetrising)."""
    a_, b_ = np.concatenate([x, y]), np.concatenate([y, x])          # condition on either side
    bins = [(1, 1), (2, 2), (3, 4), (5, 9), (10, 19), (20, 49), (50, 99), (100, 10**9)]
    rows = []
    for lo, hi in bins:
        m = (a_ >= lo) & (a_ <= hi)
        if m.sum() < 20: continue
        bb = b_[m].astype(float); aa = a_[m].astype(float)
        pres = bb > 0
        ratio = bb[pres] / aa[pres]
        rows.append(dict(count_bin=f'{lo}' if lo == hi else (f'{lo}-{hi}' if hi < 10**9 else f'{lo}+'), n=int(m.sum()),
                         p_mirror_present=round(float(pres.mean()), 4),
                         p_mirror_ge_half=round(float((bb >= 0.5 * aa).mean()), 4),
                         median_ratio=round(float(np.median(bb / aa)), 3),
                         sd_log2_ratio_present=round(float(np.std(np.log2(ratio))), 3) if pres.sum() > 5 else None))
    both = (x > 0) & (y > 0); either = (x > 0) | (y > 0)
    lx, ly = np.log1p(x[either].astype(float)), np.log1p(y[either].astype(float))
    return dict(label=label, n_connections_either=int(either.sum()), frac_present_both=round(float(both.sum() / either.sum()), 4),
                frac_synapses_in_shared=round(float((x[both].sum() + y[both].sum()) / (x.sum() + y.sum())), 4),
                pearson_log1p=round(float(np.corrcoef(lx, ly)[0, 1]), 4),
                pearson_log_present_both=round(float(np.corrcoef(np.log(x[both]), np.log(y[both]))[0, 1]), 4), by_count=rows)

# ---- neuron level: unique mirror pairs -----------------------------------------------------------
L, R, tn = ann.unique_pairs(); P = len(L)
res['n_unique_pairs'] = int(P)
LL = C[L][:, L]; RR = C[R][:, R]; LR = C[L][:, R]; RL = C[R][:, L]
def paired(A, B):
    U = (A + B).tocoo()                       # union of nonzeros
    return np.asarray(A[U.row, U.col]).ravel(), np.asarray(B[U.row, U.col]).ravel()
x, y = paired(LL.tocsr(), RR.tocsr()); res['neuron_ipsi'] = mirror_stats(x, y, 'identified neurons, ipsilateral (L->L vs R->R)')
x, y = paired(LR.tocsr(), RL.tocsr()); res['neuron_contra'] = mirror_stats(x, y, 'identified neurons, contralateral (L->R vs R->L)')
np.savez_compressed(out / 'unique_pair_edges.npz', ipsi_L=paired(LL.tocsr(), RR.tocsr())[0], ipsi_R=paired(LL.tocsr(), RR.tocsr())[1])

# ---- type level -------------------------------------------------------------------------------------
ok = (codes >= 0) & (side >= 0)
T = len(names); grp = np.where(ok, codes * 2 + side, -1)
idx = np.flatnonzero(ok)
Pm = sp.csr_matrix((np.ones(len(idx)), (idx, grp[idx])), shape=(con.n, 2 * T))
A = (Pm.T @ C @ Pm).tocsr()                   # (2T, 2T) synapses between (type, side) groups
nL = np.bincount(codes[ok & (side == 0)], minlength=T); nR = np.bincount(codes[ok & (side == 1)], minlength=T)
bil = np.flatnonzero((nL > 0) & (nR > 0)); res['n_bilateral_types'] = int(len(bil))
res['types_with_unequal_counts'] = round(float((nL[bil] != nR[bil]).mean()), 4)
gl, gr = bil * 2, bil * 2 + 1
x, y = paired(A[gl][:, gl].tocsr(), A[gr][:, gr].tocsr()); res['type_ipsi'] = mirror_stats(x, y, 'cell types, ipsilateral')
x, y = paired(A[gl][:, gr].tocsr(), A[gr][:, gl].tocsr()); res['type_contra'] = mirror_stats(x, y, 'cell types, contralateral')
json.dump(res, open(out / 'structure.json', 'w'), indent=1)
for k in ('neuron_ipsi', 'neuron_contra', 'type_ipsi', 'type_contra'):
    r = res[k]; print('\n##', r['label'], '| connections', r['n_connections_either'], '| present both', r['frac_present_both'],
                      '| synapses in shared', r['frac_synapses_in_shared'], '| r(log1p)', r['pearson_log1p'], '| r(log, both)', r['pearson_log_present_both'])
    for b in r['by_count']: print('  ', b)
print({k: v for k, v in res.items() if not isinstance(v, dict)})
