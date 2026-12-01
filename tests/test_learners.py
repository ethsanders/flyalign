"""Learned maps of flyalign.learners on synthetic frames."""
import numpy as np, scipy.sparse as sp, pytest
from flyalign import learners as L
from flyalign.translate import Ladder, primary


def frames(n=60, U=40, seed=0, noise=0.02):
    rng = np.random.default_rng(seed); Z = rng.random((n, 5)); A = rng.random((5, U)) * (rng.random((5, U)) < 0.4)
    X = Z @ A; M = np.eye(U) + 0.3 * rng.standard_normal((U, U)) * (rng.random((U, U)) < 0.1)
    Y = np.maximum(X @ M, 0); Ytr = np.stack([Y + noise * rng.standard_normal(Y.shape), Y + noise * rng.standard_normal(Y.shape)], 1)
    return X, Ytr.mean(1), Ytr, M


def test_ridge_is_rung_r3_of_the_ladder():
    X, Y, Ytr, _ = frames()
    for lam in (0.1, 10.0):
        assert np.allclose(L.Ridge(X[:40], Y[:40], lam).predict(X[40:]), Ladder(X[:40], Y[:40], 1.0, lam).predict(X[40:])['r3_ridge_identity'])


def test_reduced_rank_equals_ridge_at_full_rank_and_is_low_rank_otherwise():
    X, Y, Ytr, _ = frames()
    full = L.ReducedRank(X[:40], Y[:40], 1.0, rank=40).predict(X[40:])
    assert np.allclose(full, L.Ridge(X[:40], Y[:40], 1.0).predict(X[40:]), atol=1e-8)
    low = L.ReducedRank(X[:40], Y[:40], 1.0, rank=2).predict(X[40:]) - X[40:]
    assert np.linalg.matrix_rank(low, tol=1e-8) == 2


def test_kernel_ridge_interpolates_its_training_set_and_is_non_negative():
    X, Y, Ytr, _ = frames(noise=0.0)
    m = L.KernelRidge(X[:40], Y[:40], lam=1e-10, width=1.0)
    assert np.allclose(m.predict(X[:40]), Y[:40], atol=1e-5) and (m.predict(X[40:]) >= 0).all()


def test_mlp_starts_at_the_identity_and_learns():
    torch = pytest.importorskip('torch'); X, Y, Ytr, _ = frames(); L.MLP.device = 'cpu'
    L.MLP.steps = 0; m0 = L.MLP(X[:40], Y[:40], hidden=32, decay=0.0); assert np.allclose(m0.predict(X[40:]), X[40:], atol=1e-5)
    L.MLP.steps = 400; m = L.MLP(X[:40], Y[:40], hidden=32, decay=1e-3)
    err = lambda P: ((np.log1p(P) - np.log1p(Y[:40])) ** 2).mean()
    assert err(m.predict(X[:40])) < 0.5 * err(X[:40])
    again = L.MLP(X[:40], Y[:40], hidden=32, decay=1e-3); assert np.array_equal(m.predict(X[40:]), again.predict(X[40:])), 'fixed seed'


def test_wired_ridge_recovers_a_map_that_follows_the_wiring():
    rng = np.random.default_rng(1); n, G = 80, 30; Xfull = rng.random((n, G)); units = np.arange(10, 30)
    S = sp.random(G, G, density=0.15, random_state=rng, format='csc'); S.data = rng.standard_normal(S.nnz)
    Y = Xfull[:, units] + 0.2 * (Xfull @ S.toarray())[:, units]
    m = L.WiredRidge(Xfull[:60, units], Y[:60], lam=1e-6, Xfull=Xfull[:60], S_tgt=S, units=units)
    assert np.allclose(m.predict(Xfull[60:, units], xfull=Xfull[60:]), np.maximum(Y[60:], 0), atol=1e-3)


def test_select_leaves_whole_groups_out_and_returns_a_model_fitted_on_everything():
    X, Y, Ytr, _ = frames(n=80); g = np.repeat(np.arange(4), 20)
    m, h = L.select(L.Ridge, X, Y, Ytr, g); assert h in L.Ridge.grid
    assert np.allclose(m.predict(X), L.Ridge(X, Y, **h).predict(X))
    best = max(L.Ridge.grid, key=lambda hh: np.nanmedian(np.concatenate([primary(L.Ridge(X[g != k], Y[g != k], **hh).predict(X[g == k]), Ytr[g == k]) for k in range(4)])))
    assert h == best


def test_robust_mlp_stays_finite_on_units_that_were_silent_in_fitting():
    torch = pytest.importorskip('torch'); X, Y, Ytr, _ = frames(); L.MLP.device = 'cpu'; L.MLP.steps = 200
    Xf, Yf = X[:40].copy(), Y[:40].copy(); Xf[:, :5] = 0; Yf[:, :5] = 0                 # five units never active in fitting
    xt = X[40:].copy(); xt[:, :5] = 50.0                                                 # ... and strongly active at test
    old = L.MLP(Xf, Yf, hidden=32, decay=1e-3).predict(xt); new = L.MLPRobust(Xf, Yf, hidden=32, decay=1e-3).predict(xt)
    assert np.isfinite(new).all() and new.max() < 1e4
    assert (not np.isfinite(old).all()) or old.max() > 1e6, 'the planned MLP is expected to blow up here; if it does not, the docstring of MLPRobust is wrong'
