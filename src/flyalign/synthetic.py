"""Tiny synthetic connectomes for tests, the tutorial and trying the tools without downloading anything.

`make_pair` returns two `Brain` objects ("a" and "b") that share cell types, sides and sensory channels but differ in
wiring, the way two reconstructed connectomes do.  Options add the defects the quality checks look for:
  detector_scale : multiplies every synapse count of b (a synapse detector that finds more or fewer synapses
                   per contact); the wiring calibration should remove it.
  flip_types     : cell types of b whose left/right labels are exchanged (what the side-label check finds).
  count_change   : fraction of b's interneuron types whose neuron count per side differs from a's.
Everything is a pure function of the seed.  Nothing here is a model of a real brain; sizes are chosen so that the
Shiu et al. 2024 LIF parameters give graded activity a few synapses deep in a network of a few hundred neurons.
"""
from __future__ import annotations
import numpy as np
import scipy.sparse as sp
from .brains import Brain
from .connectome import Connectome


def _type_plan(rng, n_sensory_types, n_inter_types, sensory_per_side, inter_per_side):
    names = [f"S{i}" for i in range(n_sensory_types)] + [f"T{i:02d}" for i in range(n_inter_types)]
    sizes = [sensory_per_side] * n_sensory_types + list(rng.integers(inter_per_side[0], inter_per_side[1] + 1, n_inter_types))
    return names, np.array(sizes)


def _type_wiring(rng, n_s, n_i, ff_strength, rec_strength):
    """Mean synapse count per neuron pair between types: (K, K, 2) for ipsi (0) and contra (1)."""
    K = n_s + n_i; mu = np.zeros((K, K, 2))
    layer = np.r_[np.zeros(n_s, int), rng.integers(1, 4, n_i)]          # sensory = layer 0, interneurons 1..3
    for q in range(n_s, K):
        for p in range(K):
            if p == q:
                continue
            if layer[p] == layer[q] - 1 and rng.random() < (0.5 if layer[p] == 0 else 0.35):
                s = ff_strength if layer[p] == 0 else rec_strength
            elif layer[p] >= 1 and layer[q] >= 1 and rng.random() < 0.06:
                s = 0.5 * rec_strength                                   # sparse lateral / recurrent links
            else:
                continue
            mu[p, q, 0] = s * rng.uniform(0.5, 1.5)
            mu[p, q, 1] = mu[p, q, 0] * rng.uniform(0.0, 0.5) if layer[p] >= 1 else 0.0
    return mu, layer


def _build(name, names, sizes, n_s, mu, sign, rng, scale=1.0, flip=()):
    K = len(names); ids, ct, side = [], [], []
    for t in range(K):
        for s in (0, 1):
            ids += list(range(len(ids), len(ids) + sizes[t])); ct += [names[t]] * sizes[t]; side += [s] * sizes[t]
    ct = np.array(ct); side = np.array(side); n = len(ct)
    code = np.array([names.index(c) for c in ct])
    rows, cols, vals = [], [], []
    for i in range(n):
        p = code[i]
        lam = mu[p, code, np.where(side == side[i], 0, 1)] * scale        # (n,) mean count to every neuron
        lam[i] = 0
        c = rng.poisson(lam)
        j = np.flatnonzero(c)
        rows += [i] * len(j); cols += list(j); vals += list(c[j] * sign[p])
    C = sp.csr_matrix((np.array(vals, np.int32), (rows, cols)), shape=(n, n), dtype=np.int32); C.sort_indices()
    side_lab = side.copy()
    for t in flip:
        m = ct == t; side_lab[m] = 1 - side_lab[m]
    con = Connectome(ids=np.arange(1, n + 1, dtype=np.int64), counts=C,
                     provenance=dict(source="flyalign.synthetic", n_neurons=n, n_connections=int(C.nnz), n_synapses=int(abs(C.data).sum())))
    sensory = code < n_s
    return Brain(name, con, ct.astype(str), side_lab, sensory, 1.0,
                 dict(dataset="synthetic (flyalign.synthetic)", cell_class=np.where(sensory, "sensory", "intrinsic").astype(str)))


def make_pair(seed: int = 0, n_sensory_types: int = 6, n_inter_types: int = 40, sensory_per_side: int = 8,
              inter_per_side=(2, 5), ff_strength: float = 9.0, rec_strength: float = 7.0, wiring_sigma: float = 0.6,
              detector_scale: float = 1.0, flip_types=(), count_change: float = 0.0):
    """Two synthetic connectomes (a, b).  b = a's type-level wiring with every type-to-type strength multiplied by a
    log-normal factor (sigma = wiring_sigma), re-sampled at the neuron level, then the options in the module docstring."""
    rng = np.random.default_rng(np.random.SeedSequence([0x5E7, int(seed)]))
    names, sizes = _type_plan(rng, n_sensory_types, n_inter_types, sensory_per_side, inter_per_side)
    mu, layer = _type_wiring(rng, n_sensory_types, n_inter_types, ff_strength, rec_strength)
    sign = np.where(rng.random(len(names)) < 0.75, 1, -1); sign[:n_sensory_types] = 1
    a = _build("synthetic_a", names, sizes, n_sensory_types, mu, sign, np.random.default_rng([seed, 1]))
    mu_b = mu * rng.lognormal(0.0, wiring_sigma, mu.shape[:2])[..., None]
    sizes_b = sizes.copy()
    if count_change > 0:
        k = np.flatnonzero(rng.random(n_inter_types) < count_change) + n_sensory_types
        sizes_b[k] = np.maximum(1, sizes_b[k] * 2)
    b = _build("synthetic_b", names, sizes_b, n_sensory_types, mu_b, sign, np.random.default_rng([seed, 2]), detector_scale, flip_types)
    for x in (a, b):
        x.info["layer"] = dict(zip(names, layer.tolist()))
    return a, b


def make_detector_pair(seed: int = 0, detector_scale: float = 1.8, edge_noise: float = 0.3, **kw):
    """The same neurons and type-level wiring seen by two synapse detectors: b's counts are a's re-detected with a
    different number of synapses per contact (detector_scale) and per-connection noise (log-normal, edge_noise).
    Returns (a, b)."""
    a, _ = make_pair(seed, **kw)
    rng = np.random.default_rng([seed, 3]); C = a.con.counts.copy().astype(np.float64)
    C.data = np.sign(C.data) * np.rint(np.abs(C.data) * detector_scale * rng.lognormal(-0.5 * edge_noise ** 2, edge_noise, C.nnz))
    C = C.astype(np.int32); C.eliminate_zeros(); C.sort_indices()
    con = Connectome(ids=a.con.ids.copy(), counts=C, provenance=dict(a.con.provenance, detector_scale=detector_scale, edge_noise=edge_noise))
    b = Brain("synthetic_a_detector2", con, a.cell_type.copy(), a.side.copy(), a.sensory.copy(), 1.0, dict(a.info))
    return a, b
