"""Wiring-only census for docs/analysis_plan_depth.md (run before the plan was frozen; no simulation, no score).
  FLYALIGN_MALE_SOURCE=official FLYALIGN_XA_RES=results/crossanimal_official python scripts/dp_census.py  ->  results/depth/census.json
For every target instance (connectome, stimulated side) and every channel of the official library, alone, as the full
channel set of its fold, and all 25 channels together: the number of eligible units (cell type and side, no sensory neuron in
either connectome) at hop distance 1, 2, 3, >= 4 (finite) and unreachable from the stimulated groups in the target's group
wiring, under any-edge adjacency (Table 2 of the manuscript) and strong-edge adjacency (per-neuron weight >= the median,
scripts/rv_analyze.py).  Also the same counts restricted to the units analysed in the official study (active in at least one
analysed stimulus of the direction), to show how much of the far graph the official library reached."""
import json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import shortest_path
from flyalign.brains import frame_order
import xa_common as X

RES = X.RES; OUT = Path('results/depth'); OUT.mkdir(parents=True, exist_ok=True)
lib = json.load(open(RES / 'library.json')); mixtures = lib['mixtures']; ids = [m['id'] for m in mixtures]
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); T = len(types); lut = {t: i for i, t in enumerate(types)}
elig_t = np.ones(T, bool)
for b in B.values():
    n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); elig_t &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
elig = np.concatenate([elig_t, elig_t])
inst = {}
for name, b in B.items():
    P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types)
    for si, s in enumerate(X.SIDES):
        meta = json.load(open(RES / f'meta_{name}_{s}.json')); assert [i['id'] for i in meta['items']] == ids
        M = sp.load_npz(RES / f'counts_{name}_{s}.npz').tocsr().astype(float); o = frame_order(T, si)
        F = np.asarray((M @ P).todense())[:, o].reshape(len(mixtures), meta['trials'], 2 * T)
        inst[(name, s)] = dict(S=S[o][:, o].tocsr(), n=n_all[o], F=F, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]))


def adjacency(S, n):
    A = S.tocoo(); w = np.abs(A.data) / np.maximum(n[A.col], 1); cut = float(np.median(w[A.data != 0]))
    mk = lambda keep: sp.csr_matrix((np.ones(keep.sum()), (A.row[keep], A.col[keep])), shape=S.shape)
    return dict(any=mk(A.data != 0), strong=mk(w >= cut)), cut


def bins(dist, mask):
    d = dist[mask]; f = np.isfinite(d)
    return {'1': int((d == 1).sum()), '2': int((d == 2).sum()), '3': int((d == 3).sum()), '>=4': int(((d >= 4) & f).sum()), 'unreachable': int((~f).sum())}


sets = {f'channel:{c}': [c] for c in lib['channels']}
sets.update({f'fold{f}:all': list(ch) for f, ch in enumerate(lib['folds'])}); sets['all_25'] = list(lib['channels'])
out = dict(plan='docs/analysis_plan_depth.md (pre-freeze wiring census)', res=str(RES), n_eligible_units=int(elig.sum()), targets={})
for tgt in inst:
    I = inst[tgt]; adj, cut = adjacency(I['S'], I['n']); e = dict(strong_edge_cut=round(cut, 6), sets={})
    src_dirs = [s for s in inst if s[1] == tgt[1] and s[0] != tgt[0]]
    A = inst[src_dirs[0]]; ok = ~(A['ign'] | I['ign'])
    U = elig & ((A['F'][ok] > 0).any((0, 1)) | (I['F'][ok] > 0).any((0, 1)))
    for key, cs in sets.items():
        src = [lut[c] for c in cs]; r = {}
        for a, M in adj.items():
            d = shortest_path(M, unweighted=True, directed=True, indices=src); d = d.min(0) if d.ndim == 2 else d
            r[a] = dict(eligible=bins(d, elig), official_units=bins(d, U))
        e['sets'][key] = r
    e['n_official_units'] = int(U.sum()); out['targets']['_'.join(tgt)] = e
json.dump(out, open(OUT / 'census.json', 'w'), indent=1)
for t, e in out['targets'].items():
    for key in ('channel', 'fold', 'all_25'):
        rows = [v for k, v in e['sets'].items() if k.startswith(key)]
        for a in ('any', 'strong'):
            for which in ('eligible', 'official_units'):
                g4 = [r[a][which]['>=4'] for r in rows]; h3 = [r[a][which]['3'] for r in rows]
                print(t, key, a, which, 'hop3 median/min/max', int(np.median(h3)), min(h3), max(h3), '| >=4 median/min/max', int(np.median(g4)), min(g4), max(g4), '| sets with >=10 at >=4:', sum(x >= 10 for x in g4), 'of', len(g4))
