"""Shared pieces of the depth study (docs/analysis_plan_depth.md): library construction, loading simulated instances,
hop distances and the per-bin score convention."""
import json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import shortest_path
from flyalign.brains import frame_order
import xa_common as X

OFFICIAL = Path('results/crossanimal_official')
# Pilot conditions, fixed in the plan: (window in s, lowest rate, highest rate).  Order is the tie-break order.
CONDITIONS = {'C1': (0.5, 20.0, 100.0), 'C2': (1.0, 20.0, 100.0), 'C3': (1.0, 100.0, 200.0), 'C4': (2.0, 100.0, 200.0)}
PILOT_SEED = 20261211; MAIN_SEED = 20261212
BINS = ('1', '2', '3', '>=4'); ADJ = ('any', 'strong')
DIRECTIONS = [(('flywire', s), ('male', s)) if k == 0 else (('male', s), ('flywire', s)) for s in X.SIDES for k in (0, 1)]


def block(folds, rng, lo, hi, prefix, n_mix=5):
    """One block: per fold, every channel alone once, then n_mix mixtures of 2 or 3 channels of that fold."""
    out = []; rate = lambda k: [round(float(r), 1) for r in rng.uniform(lo, hi, size=k)]
    for f, pool in enumerate(folds):
        for c in pool: out.append(dict(id=f'{prefix}f{f}s{len(out):03d}', fold=f, kind='single', channels=[c], rates=rate(1)))
        for _ in range(n_mix):
            k = int(rng.choice([2, 3])); cs = sorted(rng.choice(pool, size=k, replace=False).tolist())
            out.append(dict(id=f'{prefix}f{f}m{len(out):03d}', fold=f, kind='multi', channels=cs, rates=rate(k)))
    return out


def library(cond, n_blocks, seed, tag):
    off = json.load(open(OFFICIAL / 'library.json')); sec, lo, hi = CONDITIONS[cond]; rng = np.random.default_rng(seed); mix = []
    for b in range(n_blocks): mix += block(off['folds'], rng, lo, hi, f'{tag}{cond}b{b:02d}')
    return dict(seed=seed, condition=cond, seconds=sec, rate_range=[lo, hi], n_blocks=n_blocks, channels=off['channels'], folds=off['folds'], mixtures=mix)


def load_instances(res, B, types, prefix='counts', meta_prefix='meta'):
    """Rates (Hz) per (type, side) group in the frame of the stimulated side, wiring, sizes, nominal input, ignition."""
    lib = json.load(open(Path(res) / 'library.json')); mixtures = lib['mixtures']; ids = [m['id'] for m in mixtures]; nm = len(mixtures); T = len(types)
    lut = {t: i for i, t in enumerate(types)}; inst = {}
    for name, b in B.items():
        P, n_all = b.group_matrix(types, 'all'); S, _ = b.group_wiring(types); chan = b.sensory_channels(5)
        for si, s in enumerate(X.SIDES):
            meta = json.load(open(Path(res) / f'{meta_prefix}_{name}_{s}.json')); assert [i['id'] for i in meta['items']] == ids
            M = sp.load_npz(Path(res) / f'{prefix}_{name}_{s}.npz').tocsr().astype(float); o = frame_order(T, si); n = n_all[o]
            F = (np.asarray((M @ P).todense()) / np.maximum(n_all, 1) / meta['seconds'])[:, o].reshape(nm, meta['trials'], 2 * T)
            nom = np.zeros((nm, 2 * T)); ndrv = {c: int(len(chan[c][si])) for c in lib['channels']}
            for mi, m in enumerate(mixtures):
                for c, r in zip(m['channels'], m['rates']): nom[mi, lut[c]] += r * ndrv[c] / max(n[lut[c]], 1)
            inst[(name, s)] = dict(F=F, S=S[o][:, o].tocsc(), n=n, nom=nom, ign=np.array([i['ignited_at_step'] is not None for i in meta['items']]), seconds=meta['seconds'])
    return lib, inst


def eligible(B, types):
    T = len(types); e = np.ones(T, bool)
    for b in B.values():
        n_all = b.group_matrix(types, 'all')[1].reshape(T, 2); n_ro = b.group_matrix(types, 'readout')[1].reshape(T, 2); e &= (n_ro > 0).all(1) & (n_all == n_ro).all(1)
    return np.concatenate([e, e])


def adjacency(S, n):
    """Any-edge and strong-edge (per-neuron weight >= the median over connections, scripts/rv_analyze.py) adjacency."""
    A = S.tocoo(); nz = A.data != 0; w = np.abs(A.data) / np.maximum(n[A.col], 1); cut = float(np.median(w[nz]))
    mk = lambda keep: sp.csr_matrix((np.ones(keep.sum()), (A.row[keep], A.col[keep])), shape=S.shape)
    return dict(any=mk(nz), strong=mk(nz & (w >= cut))), cut


def dist_from(adj, srcs):
    d = shortest_path(adj, unweighted=True, directed=True, indices=list(srcs)); return d.min(0) if d.ndim == 2 else d


def bin_mask(dist, b):
    return (dist >= 4) & np.isfinite(dist) if b == '>=4' else dist == int(b)


def score(p, Ytr):
    """Per-stimulus score on the units of one bin (plan, 'score convention'): Pearson correlation with each target trial,
    averaged over trials; a trial that is constant over the bin's units is left out (NaN); a constant prediction scores 0
    against a non-constant trial.  p (U,), Ytr (trials, U)."""
    v = []
    for y in Ytr:
        yc = y - y.mean(); sy = np.sqrt((yc ** 2).sum())
        if sy == 0: v.append(np.nan); continue
        pc = p - p.mean(); sp_ = np.sqrt((pc ** 2).sum())
        v.append(0.0 if sp_ == 0 else float((pc * yc).sum() / (sp_ * sy)))
    v = np.array(v); return float(np.nanmean(v)) if np.isfinite(v).any() else np.nan


def score_matrix(P, Yt):
    """Scores of every prediction P[i] (on its own unit mask, already applied) against every target Yt[j] restricted to
    the same mask: P list of (mask, vector) per i; Yt (n, trials, U).  Returns C[i, j] (convention of score())."""
    n = len(P); C = np.full((n, Yt.shape[0]), np.nan)
    for i, (m, p) in enumerate(P):
        Y = Yt[:, :, m]; yc = Y - Y.mean(2, keepdims=True); sy = np.sqrt((yc ** 2).sum(2))           # (n, trials)
        pc = p - p.mean(); sp_ = np.sqrt((pc ** 2).sum())
        if sp_ == 0: r = np.where(sy > 0, 0.0, np.nan)
        else:
            with np.errstate(invalid='ignore', divide='ignore'): r = np.where(sy > 0, (yc * pc).sum(2) / (sp_ * np.where(sy > 0, sy, 1.0)), np.nan)
        with np.errstate(invalid='ignore'):
            C[i] = np.where(np.isfinite(r).any(1), np.nanmean(np.where(np.isfinite(r), r, np.nan), 1), np.nan)
    return C
