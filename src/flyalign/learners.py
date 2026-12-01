"""Stronger learned maps for the two-animal study (docs/analysis_plan_baselines.md).

Every learner maps source frames X (n, U) to target frames Y (n, U) and is fitted on paired activity only, except
`WiredRidge`, which also uses which groups are connected in the target animal (a hybrid, kept apart in the analysis).
All are anchored at the identity (they predict a correction to the source activity), like rung r3 of the ladder.
Hyper-parameters are chosen by `select`, an inner cross-validation that leaves whole channel folds out, so that they are
tuned for what is being tested: stimuli made of channels the map has not seen.
"""
from __future__ import annotations
import numpy as np
from .translate import primary

LAMS = [1e-2, 1e-1, 1, 1e1, 1e2, 1e3, 1e4]


class Ridge:
    """Ridge on the residual, dual form (identical to rung r3 of translate.Ladder)."""
    grid = [dict(lam=l) for l in LAMS]

    def __init__(self, X, Y, lam, **_):
        self.X = X; n = len(X); s = (X ** 2).mean() * n
        self.alpha = np.linalg.solve(X @ X.T + lam * s / n * np.eye(n), Y - X)

    def predict(self, x):
        return x + (x @ self.X.T) @ self.alpha


class ReducedRank(Ridge):
    """Ridge on the residual, with the fitted correction restricted to its leading `rank` output directions."""
    grid = [dict(lam=l, rank=k) for l in (1e-1, 1e1, 1e3) for k in (1, 2, 4, 8, 16)]

    def __init__(self, X, Y, lam, rank, **_):
        super().__init__(X, Y, lam)
        fitted = (X @ X.T) @ self.alpha
        self.V = np.linalg.svd(fitted, full_matrices=False)[2][:rank]

    def predict(self, x):
        return x + (((x @ self.X.T) @ self.alpha) @ self.V.T) @ self.V


class KernelRidge:
    """Gaussian-kernel ridge on log(1 + rate): a non-linear map from the source pattern to the correction."""
    grid = [dict(lam=l, width=s) for l in (1e-3, 1e-1, 1e1) for s in (0.5, 1.0, 2.0, 4.0)]

    def __init__(self, X, Y, lam, width, **_):
        self.L = np.log1p(X); d2 = self._d2(self.L, self.L); self.gamma = 1.0 / (width * np.median(d2[d2 > 0]))
        K = np.exp(-self.gamma * d2); n = len(X)
        self.alpha = np.linalg.solve(K + lam * np.eye(n), np.log1p(Y) - self.L)

    @staticmethod
    def _d2(A, B):
        return np.maximum((A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None] - 2 * A @ B.T, 0)

    def predict(self, x):
        l = np.log1p(x)
        return np.maximum(np.expm1(l + np.exp(-self.gamma * self._d2(l, self.L)) @ self.alpha), 0)


class MLP:
    """One hidden layer on log(1 + rate), trained with Adam and weight decay; fixed seed, fixed number of steps."""
    grid = [dict(hidden=h, decay=w) for h in (64, 256) for w in (1e-3, 1e-1, 1e1)]
    steps, lr, device = 400, 1e-3, None

    def __init__(self, X, Y, hidden, decay, **_):
        import torch
        dev = self.device or ('cuda' if torch.cuda.is_available() else 'cpu'); self.t = torch; self.dev = dev
        g = torch.Generator().manual_seed(0); U = X.shape[1]
        L = torch.tensor(np.log1p(X), dtype=torch.float32, device=dev); T = torch.tensor(np.log1p(Y), dtype=torch.float32, device=dev) - L
        self.mu, self.sd = L.mean(0, keepdim=True), L.std(0, keepdim=True) + 1e-6
        W1 = (torch.randn(U, hidden, generator=g) / np.sqrt(U)).to(dev).requires_grad_(); b1 = torch.zeros(hidden, device=dev, requires_grad=True)
        W2 = torch.zeros(hidden, U, device=dev, requires_grad=True); b2 = torch.zeros(U, device=dev, requires_grad=True)   # starts at the identity map
        opt = torch.optim.AdamW([W1, b1, W2, b2], lr=self.lr, weight_decay=decay); Z = (L - self.mu) / self.sd
        for _ in range(self.steps):
            opt.zero_grad(); loss = ((torch.relu(Z @ W1 + b1) @ W2 + b2 - T) ** 2).mean(); loss.backward(); opt.step()
        self.w = [p.detach() for p in (W1, b1, W2, b2)]

    def predict(self, x):
        t = self.t; l = t.tensor(np.log1p(x), dtype=t.float32, device=self.dev); W1, b1, W2, b2 = self.w
        return np.maximum(np.expm1((l + t.relu(((l - self.mu) / self.sd) @ W1 + b1) @ W2 + b2).cpu().numpy().astype(np.float64)), 0)


class MLPRobust(MLP):
    """POST HOC, added after the frozen run of docs/analysis_plan_baselines.md.  `MLP` divides every input by that
    unit's own standard deviation over the fitting stimuli; a unit that is silent in fitting and active for a new
    channel is then divided by about 1e-6, the output overflows and the score is undefined (9 to 28 of about 170 test
    stimuli had a defined score).  That is a defect of the preprocessing, not a property of learned maps.  This
    version uses one scale for all units and keeps the predicted log-rate inside the range seen in fitting (plus 1).
    Everything else is as in `MLP`."""

    def __init__(self, X, Y, hidden, decay, **_):
        import torch
        dev = self.device or ('cuda' if torch.cuda.is_available() else 'cpu'); self.t = torch; self.dev = dev
        g = torch.Generator().manual_seed(0); U = X.shape[1]
        L = torch.tensor(np.log1p(X), dtype=torch.float32, device=dev); T = torch.tensor(np.log1p(Y), dtype=torch.float32, device=dev) - L
        self.mu, self.sd = L.mean(0, keepdim=True), L.std() + 1e-6; self.top = float(np.log1p(max(X.max(), Y.max()))) + 1.0
        W1 = (torch.randn(U, hidden, generator=g) / np.sqrt(U)).to(dev).requires_grad_(); b1 = torch.zeros(hidden, device=dev, requires_grad=True)
        W2 = torch.zeros(hidden, U, device=dev, requires_grad=True); b2 = torch.zeros(U, device=dev, requires_grad=True)
        opt = torch.optim.AdamW([W1, b1, W2, b2], lr=self.lr, weight_decay=decay); Z = (L - self.mu) / self.sd
        for _ in range(self.steps):
            opt.zero_grad(); loss = ((torch.relu(Z @ W1 + b1) @ W2 + b2 - T) ** 2).mean(); loss.backward(); opt.step()
        self.w = [p.detach() for p in (W1, b1, W2, b2)]

    def predict(self, x):
        t = self.t; l = t.tensor(np.log1p(x), dtype=t.float32, device=self.dev); W1, b1, W2, b2 = self.w
        out = (l + t.relu(((l - self.mu) / self.sd) @ W1 + b1) @ W2 + b2).clamp(0.0, self.top)
        return np.expm1(out.cpu().numpy().astype(np.float64))


class WiredRidge:
    """HYBRID: per target unit, ridge regression of the correction on the source activity of the groups that are
    presynaptic to it in the target animal's wiring (at most `fan` strongest, by absolute synapse total).  The weights
    are learned from paired activity; only the choice of inputs comes from wiring.  Needs full frames."""
    grid = [dict(lam=l) for l in (1e-2, 1, 1e2, 1e4)]
    fan = 64

    def __init__(self, X, Y, lam, Xfull=None, S_tgt=None, units=None, **_):
        S = S_tgt.tocsc(); self.models = []; n = len(X)
        for k, u in enumerate(units):
            col = S[:, u]; idx = col.indices
            if len(idx) > self.fan:
                idx = idx[np.argsort(-np.abs(col.data))[:self.fan]]
            idx = np.sort(idx); A = Xfull[:, idx]; keep = A.any(0); idx = idx[keep]; A = A[:, keep]
            if A.shape[1] == 0:
                self.models.append((idx, None)); continue
            s = (A ** 2).mean() * n + 1e-30
            beta = np.linalg.solve(A.T @ A + lam * s / A.shape[1] * np.eye(A.shape[1]), A.T @ (Y[:, k] - X[:, k]))
            self.models.append((idx, beta))

    def predict(self, x, xfull=None):
        out = x.copy()
        for k, (idx, beta) in enumerate(self.models):
            if beta is not None:
                out[:, k] += xfull[:, idx] @ beta
        return np.maximum(out, 0)


def select(cls, X, Y, Ytr, groups, extra=None):
    """Fit `cls` with the hyper-parameters that score best when whole groups (channel folds) are left out in turn.
    extra: dict of arrays indexed like X that the learner needs (Xfull) plus anything passed through unchanged.
    Returns (fitted model, chosen hyper-parameters)."""
    extra = extra or {}; rows = {k: v for k, v in extra.items() if isinstance(v, np.ndarray) and v.ndim == 2 and len(v) == len(X)}
    const = {k: v for k, v in extra.items() if k not in rows}
    best, best_h = -np.inf, cls.grid[0]
    if len(cls.grid) > 1 and len(np.unique(groups)) > 1:
        for h in cls.grid:
            sc = []
            for g in np.unique(groups):
                tr, te = groups != g, groups == g
                m = cls(X[tr], Y[tr], **h, **{k: v[tr] for k, v in rows.items()}, **const)
                p = m.predict(X[te], **({'xfull': rows['Xfull'][te]} if 'Xfull' in rows else {}))
                sc.append(primary(p, Ytr[te]))
            s = np.nanmedian(np.concatenate(sc))
            if s > best:
                best, best_h = s, h
    return cls(X, Y, **best_h, **rows, **const), best_h


LEARNERS = dict(ridge_cf=Ridge, reduced_rank=ReducedRank, kernel_ridge=KernelRidge, mlp=MLP, wired_ridge=WiredRidge)
POST_HOC = dict(mlp_robust=MLPRobust)          # not in the frozen plan; reported separately
LEARNERS.update(POST_HOC)
ACTIVITY_ONLY = ('ridge_cf', 'reduced_rank', 'kernel_ridge', 'mlp')
