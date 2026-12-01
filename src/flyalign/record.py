"""Spike recording, binning and checksummed export."""
from __future__ import annotations
import hashlib, json
import numpy as np


class SpikeRecord:
    def __init__(self, n_batch: int, n_neurons: int, dt: float = 1e-4, meta: dict | None = None):
        self.B, self.N, self.dt = n_batch, n_neurons, dt
        self.meta = dict(meta or {})
        self._s, self._b, self._i = [], [], []
        self._final = None

    def add(self, step, b_idx, n_idx):
        self._s.append(np.full(len(b_idx), step, dtype=np.int32))
        self._b.append(b_idx.astype(np.int16)); self._i.append(n_idx.astype(np.int32))

    def arrays(self):
        """(step, batch, neuron) int arrays, time-ordered."""
        if self._final is None or len(self._s):
            cat = lambda xs, d: np.concatenate(xs) if xs else np.empty(0, d)
            new = (cat(self._s, np.int32), cat(self._b, np.int16), cat(self._i, np.int32))
            self._final = new if self._final is None else tuple(np.concatenate([a, b]) for a, b in zip(self._final, new))
            self._s, self._b, self._i = [], [], []
        return self._final

    def counts(self, n_steps: int | None = None) -> np.ndarray:
        """Spike counts, shape (B, N)."""
        s, b, i = self.arrays()
        if n_steps is not None:
            m = s < n_steps; b, i = b[m], i[m]
        return np.bincount(b.astype(np.int64) * self.N + i, minlength=self.B * self.N).reshape(self.B, self.N)

    def binned(self, bin_steps: int, n_steps: int, neurons=None) -> np.ndarray:
        """Binned spike counts, shape (B, n_bins, n_selected)."""
        s, b, i = self.arrays()
        n_bins = n_steps // bin_steps
        if neurons is None:
            sel = np.arange(self.N); pos = i.astype(np.int64); keep = np.ones(len(i), bool)
        else:
            sel = np.asarray(neurons); lut = np.full(self.N, -1, np.int64); lut[sel] = np.arange(len(sel))
            pos = lut[i]; keep = pos >= 0
        tb = s // bin_steps
        keep &= tb < n_bins
        flat = (b[keep].astype(np.int64) * n_bins + tb[keep]) * len(sel) + pos[keep]
        return np.bincount(flat, minlength=self.B * n_bins * len(sel)).reshape(self.B, n_bins, len(sel))

    def sha256(self) -> str:
        h = hashlib.sha256()
        for a in self.arrays():
            h.update(np.ascontiguousarray(a).tobytes())
        return h.hexdigest()

    def save(self, path):
        s, b, i = self.arrays()
        meta = {**self.meta, "n_batch": self.B, "n_neurons": self.N, "dt": self.dt, "n_spikes": int(len(s)),
                "sha256": self.sha256()}
        np.savez_compressed(path, step=s, batch=b, neuron=i, meta=json.dumps(meta))
        return meta

    @classmethod
    def load(cls, path):
        z = np.load(path, allow_pickle=False)
        meta = json.loads(str(z["meta"]))
        r = cls(meta["n_batch"], meta["n_neurons"], meta["dt"], meta)
        r._final = (z["step"], z["batch"], z["neuron"])
        if r.sha256() != meta["sha256"]:
            raise ValueError("spike record checksum mismatch")
        return r
