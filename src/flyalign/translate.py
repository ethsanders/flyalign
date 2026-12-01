"""Predicting one brain's activity from another's: the learned 'ladder' and the wiring-informed predictor.

All functions work on *frames*: arrays (mixtures, units) of mean firing rates per (cell type, side) group in the
stimulus-centred order of flyalign.brains.  Nothing here knows which animals are involved.
"""
from __future__ import annotations
import numpy as np
from scipy import stats

LAMS = [1e-2, 1e-1, 1, 1e1, 1e2, 1e3, 1e4]


# ---- metric ------------------------------------------------------------------------------------------------
def corr_rows(P, Y):
    """Pearson correlation of each row of P with the matching row of Y (NaN where either is constant)."""
    Pc = P - P.mean(1, keepdims=True); Yc = Y - Y.mean(1, keepdims=True)
    den = np.sqrt((Pc ** 2).sum(1) * (Yc ** 2).sum(1))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, (Pc * Yc).sum(1) / den, np.nan)


def primary(P, Ytr):
    """Primary metric: correlation with each target trial, averaged over trials.  P (n, U), Ytr (n, trials, U)."""
    with np.errstate(invalid="ignore"):
        return np.nanmean(np.stack([corr_rows(P, Ytr[:, k]) for k in range(Ytr.shape[1])]), 0)


def boot_ci(v, n=2000, seed=0):
    v = v[np.isfinite(v)]
    if len(v) == 0:
        return [float("nan")] * 2
    b = np.median(v[np.random.default_rng(seed).integers(0, len(v), (n, len(v)))], 1)
    return [round(float(np.quantile(b, .025)), 4), round(float(np.quantile(b, .975)), 4)]


def wilcoxon_p(d):
    d = d[np.isfinite(d)]
    return float(stats.wilcoxon(d).pvalue) if len(d) and np.any(d != 0) else 1.0


# ---- learned ladder ------------------------------------------------------------------------------------------
class Ladder:
    """r1 global gain, r2 gain per unit (shrunk to 1), r3 ridge on the residual (anchored at identity)."""

    def __init__(self, X, Y, lam_gain, lam_ridge):
        self.X = X; s = (X ** 2).mean() * X.shape[0]
        self.a = float((X * Y).sum() / max((X * X).sum(), 1e-30))
        sxx = (X * X).sum(0); sxy = (X * Y).sum(0); lg = lam_gain * s / X.shape[1]
        self.g = np.where(sxx > 0, (sxy + lg) / (sxx + lg), 1.0)
        n = len(X)
        self.alpha = np.linalg.solve(X @ X.T + lam_ridge * s / n * np.eye(n), Y - X)

    def predict(self, x):
        return dict(r1_global_gain=self.a * x, r2_gain_per_unit=self.g * x, r3_ridge_identity=x + (x @ self.X.T) @ self.alpha)

    @classmethod
    def fit_cv(cls, X, Y, Ytr, seed=0):
        """Hyper-parameters by 5-fold cross-validation over the fitting mixtures, each rung by the primary metric."""
        n = len(X); folds = np.random.default_rng(seed).permutation(n) % 5
        sc = dict(gain={l: [] for l in LAMS}, ridge={l: [] for l in LAMS})
        for f in range(5):
            tr, te = folds != f, folds == f
            for l in LAMS:
                pr = cls(X[tr], Y[tr], l, l).predict(X[te])
                sc["gain"][l].append(primary(pr["r2_gain_per_unit"], Ytr[te])); sc["ridge"][l].append(primary(pr["r3_ridge_identity"], Ytr[te]))
        best = {k: max(v, key=lambda h: np.nanmedian(np.concatenate(v[h]))) for k, v in sc.items()}
        m = cls(X, Y, best["gain"], best["ridge"]); m.hyper = dict(lam_gain=best["gain"], lam_ridge=best["ridge"])
        return m


# ---- wiring-informed predictor ---------------------------------------------------------------------------------
def drive(R, S, n):
    """Summed signed synaptic drive per postsynaptic neuron.  R (m, G) group rates, S (G, G) group wiring (rows presynaptic)."""
    return np.asarray(R @ S) / np.maximum(n, 1)


def fit_transfer(d, x):
    """Threshold-linear rate = a * max(d - theta, 0), least squares over a grid of thresholds.  Returns (theta, a)."""
    d, x = d.ravel(), x.ravel(); pos = d[d > 0]; best = None
    grid = np.concatenate([[0.0], np.quantile(pos, np.linspace(0.05, 0.95, 19))]) if len(pos) else [0.0]
    for th in grid:
        z = np.maximum(d - th, 0); a = (x * z).sum() / max((z * z).sum(), 1e-30); sse = ((x - a * z) ** 2).sum()
        if best is None or sse < best[0]:
            best = (sse, float(th), float(a))
    return best[1], best[2]


def wiring_predict(Xf, U, S_src, n_src, S_tgt, n_tgt, theta, slope, extra=2, kind="diff"):
    """Predict target activity of units U from full-frame source activity Xf (m, G).

    diff:    max(x + f(d_target) - f(d_source), 0)   (source activity corrected by the change in predicted drive)
    forward: f(d_target)                              (target drive alone)
    d_target is computed from the target's wiring and the current estimate of target activity: source activity on the
    first pass, then the prediction itself for the units in U (other groups stay at source activity)."""
    f = lambda d: slope * np.maximum(d - theta, 0)
    X = Xf[:, U]; Ds = drive(Xf, S_src, n_src)[:, U]; R = Xf; yh = None
    for it in range(extra + 1):
        if it:
            R = Xf.copy(); R[:, U] = yh
        Dt = drive(R, S_tgt, n_tgt)[:, U]
        yh = np.maximum(X + f(Dt) - f(Ds), 0) if kind == "diff" else f(Dt)
    return yh


def summarise(c, ceil, base=None):
    """Median, CI and fraction of the noise ceiling of per-mixture scores c; paired comparison with `base` if given."""
    good = np.isfinite(c) & np.isfinite(ceil) & (ceil > 0)
    e = dict(n=int(good.sum()), median=round(float(np.median(c[good])), 4) if good.any() else None, ci95=boot_ci(c[good]),
             median_fraction_of_ceiling=round(float(np.median(c[good] / ceil[good])), 4) if good.any() else None)
    if base is not None:
        d = (c - base)[good & np.isfinite(base)]
        e.update(median_gain=round(float(np.median(d)), 4) if len(d) else None, wilcoxon_p=wilcoxon_p(d),
                 n_better=int((d > 1e-12).sum()), n_worse=int((d < -1e-12).sum()))
    return e
