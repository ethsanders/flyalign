"""Stimulus protocols: named input channels with time-varying rates, realised as Bernoulli rasters.

`shared=True`  -> every instance receives the *same* input spike raster (identical sensory drive).
`shared=False` -> every instance receives the same *rates* but an independent realisation.
The raster of instance k depends only on (seed, channel order, k), never on the batch size, so a
brain simulated alone or inside a batch sees bit-identical input.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np


@dataclass
class Channel:
    name: str
    targets: np.ndarray          # model indices of the driven neurons
    rate_hz: np.ndarray | float  # scalar, or (n_steps,) array, or (n_steps, len(targets))


class Stimulus:
    def __init__(self, channels, n_steps: int, dt: float = 1e-4, seed: int = 0, shared: bool = True,
                 n_batch: int = 1, chunk: int = 2000):
        self.channels = list(channels)
        self.n_steps, self.dt, self.seed, self.shared, self.B, self.chunk = n_steps, dt, seed, shared, n_batch, chunk
        self.targets = np.concatenate([np.asarray(c.targets, dtype=np.int64) for c in self.channels])
        self._fixed = None

    @classmethod
    def from_raster(cls, targets, raster, n_batch=1, dt=1e-4):
        """Use an explicit boolean raster of shape (n_steps, len(targets)), shared by all instances."""
        s = cls([Channel("raster", np.asarray(targets), 0.0)], n_steps=raster.shape[0], dt=dt, n_batch=n_batch)
        s._fixed = np.asarray(raster, dtype=bool)
        return s

    @property
    def driven_neurons(self) -> np.ndarray:
        return np.unique(self.targets)

    def _prob(self, lo, hi):
        cols = []
        for c in self.channels:
            r = np.asarray(c.rate_hz, dtype=float)
            nt = len(c.targets)
            if r.ndim == 0:
                r = np.full((hi - lo, nt), float(r))
            elif r.ndim == 1:
                r = np.repeat(r[lo:hi, None], nt, axis=1)
            else:
                r = r[lo:hi]
            cols.append(r)
        return np.concatenate(cols, axis=1) * self.dt

    def _rng(self, k, chunk_idx):
        return np.random.default_rng(np.random.SeedSequence([0x5713, int(self.seed), int(k), int(chunk_idx)]))

    def __iter__(self):
        return self.events()

    def events(self):
        """Yield, per step, (b_idx, neuron_idx) of input events."""
        B, tg = self.B, self.targets
        for ci, lo in enumerate(range(0, self.n_steps, self.chunk)):
            hi = min(lo + self.chunk, self.n_steps)
            if self._fixed is not None:
                r = np.broadcast_to(self._fixed[lo:hi][None], (B, hi - lo, len(tg)))
            else:
                p = self._prob(lo, hi)
                if self.shared:
                    r = np.broadcast_to((self._rng(0, ci).random(p.shape) < p)[None], (B,) + p.shape)
                else:
                    r = np.stack([self._rng(k, ci).random(p.shape) < p for k in range(B)])
            for s in range(hi - lo):
                b, j = np.nonzero(r[:, s, :])
                yield (b, tg[j])
