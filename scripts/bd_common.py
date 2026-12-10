"""Shared statistics for docs/analysis_plan_diag_baker.md (exploratory diagnosis of the Baker inversion).
Every correlation is descriptive: Spearman rho, 95 % bootstrap interval over classes (10,000 resamples, seed 0) and a
two-sided permutation p (10,000 permutations, seed 0)."""
import numpy as np
from scipy import stats

NBOOT = NPERM = 10_000


def rk(x): return stats.rankdata(np.asarray(x, float))


def spear(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if np.ptp(x) == 0 or np.ptp(y) == 0: return float('nan')
    return float(stats.pearsonr(rk(x), rk(y))[0])


def stat(x, y, n_perm=NPERM, n_boot=NBOOT):
    """Spearman with bootstrap CI and two-sided permutation p over the finite pairs."""
    x, y = np.asarray(x, float), np.asarray(y, float); k = np.isfinite(x) & np.isfinite(y); x, y = x[k], y[k]; n = len(x)
    r = spear(x, y)
    if not np.isfinite(r): return dict(n=n, rho=None, ci95=None, p_two_sided=None)
    rx, ry = rk(x), rk(y); rx = (rx - rx.mean()) / np.linalg.norm(rx - rx.mean()); ry = (ry - ry.mean()) / np.linalg.norm(ry - ry.mean())
    g = np.random.default_rng(0); P = np.argsort(g.random((n_perm, n)), 1); pr = ry[P] @ rx
    p = float((1 + (np.abs(pr) >= abs(r) - 1e-12).sum()) / (1 + n_perm))
    g = np.random.default_rng(0); bs = []
    for _ in range(n_boot):
        j = g.integers(0, n, n)
        if np.ptp(x[j]) == 0 or np.ptp(y[j]) == 0: continue
        bs.append(spear(x[j], y[j]))
    return dict(n=n, rho=round(r, 4), ci95=np.quantile(bs, [.025, .975]).round(4).tolist(), p_two_sided=round(p, 5))


def pspear(x, y, covs=()):
    """Partial Spearman (ranks, covariates regressed out), one-sided t-distribution p as scripts/pa_analyze.py, plus the two-sided p."""
    n = len(x); df = n - 2 - len(covs); R = [rk(v) for v in (x, y) + tuple(covs)]; C = np.column_stack([np.ones(n)] + R[2:])
    rx = R[0] - C @ np.linalg.lstsq(C, R[0], rcond=None)[0]; ry = R[1] - C @ np.linalg.lstsq(C, R[1], rcond=None)[0]
    r = float((rx @ ry) / np.sqrt((rx @ rx) * (ry @ ry))); tt = r * np.sqrt(df / max(1 - r * r, 1e-12))
    return dict(n=n, r=round(r, 4), p_one_sided_positive=float(stats.t.sf(tt, df)), p_two_sided=float(2 * stats.t.sf(abs(tt), df)), df=df)
