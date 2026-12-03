"""flyalign.learners_ext on synthetic frames: the widened grid search and the clipped predictions."""
import numpy as np, pytest
from flyalign import learners as L, learners_ext as LX
from flyalign.translate import Ladder
from test_learners import frames

G = np.repeat(np.arange(4), 20); RMAX = 1000 / 2.2


def test_unit_gain_is_rung_r2_of_the_ladder():
    X, Y, Ytr, _ = frames()
    for lam in (0.1, 10.0):
        assert np.allclose(LX.UnitGain(X[:40], Y[:40], lam).predict(X[40:]), Ladder(X[:40], Y[:40], lam, 1.0).predict(X[40:])['r2_gain_per_unit'])


def test_frozen_choice_is_the_one_select_makes():
    X, Y, Ytr, _ = frames(n=80)
    for name in ('ridge_cf', 'reduced_rank', 'kernel_ridge'):
        r = LX.select_ext(name, X, Y, Ytr, G, RMAX); m, h = L.select(L.LEARNERS[name], X, Y, Ytr, G)
        assert r['record']['frozen'] == h and np.allclose(r['model_frozen'].predict(X), m.predict(X))


def test_no_widening_keeps_the_frozen_grid_and_the_record_is_json():
    import json
    X, Y, Ytr, _ = frames(n=80); r = LX.select_ext('ridge_cf', X, Y, Ytr, G, RMAX, max_ext=0)['record']
    assert r['final_grid']['lam'] == list(L.LAMS) and r['widened']['lam'] == [0, 0] and r['status']['lam'] in ('interior', 'plateau', 'cap')
    json.dumps(r)


def test_grid_widens_while_the_edge_keeps_improving_and_stops_on_a_plateau():
    # the target equals the source, so any correction learned from noise hurts: more shrinkage is better until it stops mattering
    rng = np.random.default_rng(3); X = rng.random((80, 30)) * 10; Ytr = np.stack([X + rng.standard_normal(X.shape), X + rng.standard_normal(X.shape)], 1)
    r = LX.select_ext('ridge_cf', X, Ytr.mean(1), Ytr, G, RMAX, tol=1e-6, max_ext=3)['record']
    g = r['final_grid']['lam']; assert r['status']['lam'] in ('interior', 'plateau', 'cap') and r['selected']['lam'] in g
    assert set(L.LAMS) <= set(g) and g == sorted(g) and len(g) == len(L.LAMS) + sum(r['widened']['lam']) and max(r['widened']['lam']) <= 3
    if r['status']['lam'] == 'cap': assert 3 in r['widened']['lam']
    assert r['settings_evaluated'] == len(g)


def test_bounds_are_respected():
    X, Y, Ytr, _ = frames(n=80); r = LX.select_ext('reduced_rank', X, Y, Ytr, G, RMAX, tol=-1.0, max_ext=20)['record']   # tol < 0: widen whenever at an edge
    assert min(r['final_grid']['rank']) >= 1 and max(r['final_grid']['rank']) <= 512 and all(isinstance(k, int) for k in r['final_grid']['rank'])


def test_clip_limits_predictions_to_the_feasible_range():
    P = np.array([[-3.0, 10.0, 900.0]]); assert np.array_equal(LX.clip(P, RMAX), np.array([[0.0, 10.0, RMAX]]))


def test_robust_mlp_runs_on_the_widened_grid():
    torch = pytest.importorskip('torch'); X, Y, Ytr, _ = frames(n=80); L.MLP.device = 'cpu'; L.MLP.steps = 30
    r = LX.select_ext('mlp_robust', X, Y, Ytr, G, RMAX, max_ext=1)
    assert np.isfinite(r['model'].predict(X)).all() and max(r['record']['final_grid']['decay']) <= 1e3 and min(r['record']['final_grid']['hidden']) >= 16
    L.MLP.steps = 400
