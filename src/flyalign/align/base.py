"""Contract every aligner must satisfy (Phase 2).

Data convention
---------------
X_a, X_b : float arrays of shape (n_samples, n_units_a) and (n_samples, n_units_b).
           A sample is one time bin of one stimulus presentation; rows of X_a and X_b are paired
           (same stimulus, same bin).  Build them with SpikeRecord.binned(...) and
           flyalign.align.base.stack_trials(...).  Units are spike counts per bin (not Hz).
Train/test splits are made on *stimulus identity* and on *time*, never by shuffling bins.
"""
from __future__ import annotations
from typing import Protocol, runtime_checkable
import numpy as np


@runtime_checkable
class Aligner(Protocol):
    name: str

    def fit(self, X_a: np.ndarray, X_b: np.ndarray) -> "Aligner": ...
    def predict(self, X_a: np.ndarray) -> np.ndarray: ...        # -> estimate of X_b
    def state_dict(self) -> dict: ...                            # numpy arrays + hyper-parameters only
    @classmethod
    def from_state_dict(cls, state: dict) -> "Aligner": ...


class IdentityAligner:
    """Baseline: brain B is predicted to do exactly what brain A does (requires matched units)."""
    name = "identity"

    def fit(self, X_a, X_b):
        if X_a.shape[1] != X_b.shape[1]:
            raise ValueError("identity baseline needs the same units in both brains")
        return self

    def predict(self, X_a):
        return np.asarray(X_a, dtype=float)

    def state_dict(self):
        return {"name": self.name}

    @classmethod
    def from_state_dict(cls, state):
        return cls()


def stack_trials(binned: np.ndarray, instance: int) -> np.ndarray:
    """(B, n_bins, n_units) -> (n_bins, n_units) for one instance."""
    return np.asarray(binned[instance], dtype=float)
