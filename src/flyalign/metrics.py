"""Evaluation metrics shared by Phases 2-4.  All take (n_samples, n_units) arrays."""
from __future__ import annotations
import numpy as np


def unit_correlation(X: np.ndarray, Y: np.ndarray) -> np.ndarray:
    """Pearson r per unit (column); NaN where a unit is constant in either array."""
    Xc = X - X.mean(0); Yc = Y - Y.mean(0)
    den = np.sqrt((Xc ** 2).sum(0) * (Yc ** 2).sum(0))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, (Xc * Yc).sum(0) / den, np.nan)


def r2_score(Y: np.ndarray, Y_hat: np.ndarray) -> float:
    """Variance-weighted R^2 over all units (linear predictivity)."""
    ss_res = ((Y - Y_hat) ** 2).sum()
    ss_tot = ((Y - Y.mean(0)) ** 2).sum()
    return float(1.0 - ss_res / ss_tot) if ss_tot > 0 else float("nan")


def linear_cka(X: np.ndarray, Y: np.ndarray) -> float:
    """Linear centred kernel alignment (Kornblith et al. 2019), feature-space form."""
    Xc = X - X.mean(0); Yc = Y - Y.mean(0)
    num = np.linalg.norm(Xc.T @ Yc, "fro") ** 2
    den = np.linalg.norm(Xc.T @ Xc, "fro") * np.linalg.norm(Yc.T @ Yc, "fro")
    return float(num / den) if den > 0 else float("nan")
