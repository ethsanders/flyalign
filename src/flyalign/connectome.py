"""Connectome loading, population selection and 'individual' perturbations."""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
import scipy.sparse as sp


def sha256_file(path, chunk=1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(chunk):
            h.update(b)
    return h.hexdigest()


@dataclass
class Connectome:
    """Signed synapse-count matrix.  `counts[i, j]` = (number of synapses i -> j) * (+1 exc / -1 inh)."""
    ids: np.ndarray                 # (N,) FlyWire root IDs, position = model index
    counts: sp.csr_matrix           # (N, N) int32, rows = presynaptic
    provenance: dict = field(default_factory=dict)

    @property
    def n(self) -> int:
        return len(self.ids)

    @classmethod
    def from_shiu_files(cls, path_comp, path_con, verify_sha256: dict | None = None) -> "Connectome":
        """Load the two files shipped with philshiu/Drosophila_brain_model."""
        path_comp, path_con = Path(path_comp), Path(path_con)
        prov = {"path_comp": path_comp.name, "path_con": path_con.name,
                "sha256_comp": sha256_file(path_comp), "sha256_con": sha256_file(path_con)}
        if verify_sha256:
            for k, v in verify_sha256.items():
                if prov[k] != v:
                    raise ValueError(f"checksum mismatch for {k}: {prov[k]} != {v}")
        ids = pd.read_csv(path_comp, index_col=0).index.values.astype(np.int64)
        df = pd.read_parquet(path_con, columns=["Presynaptic_Index", "Postsynaptic_Index", "Excitatory x Connectivity"])
        n = len(ids)
        m = sp.csr_matrix((df["Excitatory x Connectivity"].values.astype(np.int32),
                           (df["Presynaptic_Index"].values, df["Postsynaptic_Index"].values)), shape=(n, n))
        m.sort_indices()
        prov.update(n_neurons=n, n_connections=int(m.nnz), n_synapses=int(np.abs(m.data).sum()))
        return cls(ids=ids, counts=m, provenance=prov)

    # ---- selection -------------------------------------------------------------------------
    def index_of(self, flywire_ids) -> np.ndarray:
        if not hasattr(self, "_id2i"):
            self._id2i = {int(f): i for i, f in enumerate(self.ids)}
        return np.array([self._id2i[int(f)] for f in np.atleast_1d(flywire_ids)], dtype=np.int64)

    # ---- weights ---------------------------------------------------------------------------
    def weights(self, w_syn: float, dtype=np.float64) -> sp.csr_matrix:
        """Weight matrix in volts (rows = presynaptic), sharing index arrays with `counts`."""
        return sp.csr_matrix((self.counts.data.astype(dtype) * dtype(w_syn), self.counts.indices, self.counts.indptr),
                             shape=self.counts.shape)

    def silenced(self, neuron_idx) -> "Connectome":
        """Zero all *outgoing* synapses of the given neurons (what model.silence() in the reference does)."""
        c = self.counts.copy()
        for i in np.atleast_1d(neuron_idx):
            c.data[c.indptr[i]:c.indptr[i + 1]] = 0
        return Connectome(self.ids, c, {**self.provenance, "silenced": [int(i) for i in np.atleast_1d(neuron_idx)]})

    def with_signs(self, sign, note: str) -> "Connectome":
        """Copy in which every outgoing connection of neuron i takes sign[i] (+1 / -1); 0 keeps the sign on file."""
        sign = np.asarray(sign); c = self.counts.copy()
        per_edge = np.repeat(sign, np.diff(c.indptr))
        c.data = np.where(per_edge != 0, np.abs(c.data) * per_edge, c.data).astype(c.data.dtype)
        file_sign = np.zeros(self.n, dtype=np.int8)
        nz = np.diff(self.counts.indptr) > 0
        file_sign[nz] = np.sign(self.counts.data[self.counts.indptr[:-1][nz]])
        flipped = np.flatnonzero((sign != 0) & nz & (sign != file_sign))
        return Connectome(self.ids, c, {**self.provenance, "sign_correction": note, "n_neurons_flipped": int(len(flipped))})

    def individual(self, seed: int, p_drop: float = 0.0, sigma_w: float = 0.0, w_syn: float = 0.275e-3,
                   dtype=np.float64) -> sp.csr_matrix:
        """Weights for one synthetic 'individual'.

        p_drop  : every single synapse is independently lost with this probability
                  (binomial thinning of the integer synapse count of each connection).
        sigma_w : multiplicative log-normal jitter (mean 1) applied per connection.
        The sparsity pattern is kept (zeros are stored) so all individuals share index arrays.
        """
        rng = np.random.default_rng(np.random.SeedSequence([0xF17, int(seed)]))
        cnt = self.counts.data
        mag = np.abs(cnt).astype(np.int64)
        if p_drop > 0:
            mag = rng.binomial(mag, 1.0 - p_drop)
        w = np.sign(cnt) * mag * w_syn
        if sigma_w > 0:
            w = w * rng.lognormal(mean=-0.5 * sigma_w ** 2, sigma=sigma_w, size=w.shape)
        return sp.csr_matrix((w.astype(dtype), self.counts.indices, self.counts.indptr), shape=self.counts.shape)


RATIO_BINS = [(1, 1), (2, 2), (3, 3), (4, 4), (5, 6), (7, 9), (10, 14), (15, 19), (20, 29), (30, 49), (50, 99), (100, 10 ** 9)]


def mirror_ratio_kernel(count_a, count_b):
    """Empirical distribution of (count on the other side / count on this side), per count bin,
    from paired counts of mirror-image connections.  Both directions are pooled."""
    a = np.concatenate([count_a, count_b]).astype(float); b = np.concatenate([count_b, count_a]).astype(float)
    return [np.sort(b[(a >= lo) & (a <= hi)] / a[(a >= lo) & (a <= hi)]) for lo, hi in RATIO_BINS]


def empirical_individual(con: "Connectome", kernel, seed: int) -> "Connectome":
    """Synthetic individual: every synapse count c becomes round(c * r), r drawn from the measured
    mirror-ratio distribution of its count bin.  Signs and the sparsity pattern are kept (lost
    connections are stored as zeros; no connection can appear)."""
    rng = np.random.default_rng(np.random.SeedSequence([0xE1D, int(seed)]))
    c = con.counts.copy(); mag = np.abs(c.data).astype(np.int64); new = mag.copy()
    for (lo, hi), ratios in zip(RATIO_BINS, kernel):
        m = np.flatnonzero((mag >= lo) & (mag <= hi))
        if len(m):
            new[m] = np.rint(mag[m] * ratios[rng.integers(0, len(ratios), len(m))]).astype(np.int64)
    c.data = (np.sign(c.data) * new).astype(c.data.dtype)
    return Connectome(con.ids, c, {**con.provenance, "synthetic": "empirical mirror-ratio kernel", "seed": int(seed),
                                   "synapses_before": int(mag.sum()), "synapses_after": int(new.sum()),
                                   "connections_lost": int(((new == 0) & (mag > 0)).sum())})
