import numpy as np, scipy.sparse as sp, pytest
from flyalign import BatchedLIF, CompactLIF, LIFParams, Stimulus, Channel, MultiStimulus, SpikeRecord


def random_net(n, density, seed, scale=1.0, p=LIFParams()):
    rng = np.random.default_rng(seed)
    m = sp.random(n, n, density=density, random_state=rng, format='csr')
    m.data = rng.integers(1, 40, m.nnz) * np.where(rng.random(m.nnz) < 0.6, 1, -1) * p.w_syn * scale
    m.setdiag(0); m.eliminate_zeros()
    return m.tocsr()


def same_pattern(W, seed, p=LIFParams()):
    """Another weight matrix on the sparsity pattern of W (some entries exactly zero, like lost synapses)."""
    rng = np.random.default_rng(seed); W2 = W.copy()
    W2.data = rng.integers(0, 40, W.nnz) * np.where(rng.random(W.nnz) < 0.6, 1, -1) * p.w_syn
    return W2


def run(W, targets, raster, B=1, cls=BatchedLIF, **kw):
    p = LIFParams()
    sim = cls(W, p, n_batch=B if not isinstance(W, list) else None, no_refractory_idx=targets, **kw)
    rec = SpikeRecord(sim.B, sim.N, p.dt)
    sim.run(raster.shape[0], Stimulus.from_raster(targets, raster, n_batch=sim.B), rec)
    return rec


@pytest.mark.parametrize('seed,density,rate,scale', [(0, 0.05, 150, 1.0), (1, 0.2, 300, 1.0), (2, 0.1, 800, 3.0), (3, 0.3, 150, 0.5)])
def test_spike_exact_vs_brian(seed, density, rate, scale):
    # both simulator classes must reproduce Brian2 exactly
    pytest.importorskip('brian2')
    from brian_small import run_brian
    p = LIFParams(); n = 300; T = 3000
    W = random_net(n, density, seed, scale)
    targets = np.arange(20)
    raster = np.random.default_rng(seed + 100).random((T, 20)) < rate * p.dt
    ref = run_brian(W, targets, raster, p)
    s, b, i = run(W, targets, raster).arrays()
    got = set(zip(s.tolist(), i.tolist()))
    s, b, i = run(W, targets, raster, cls=CompactLIF).arrays()
    assert set(zip(s.tolist(), i.tolist())) == ref
    assert len(ref) > 500, 'test network too quiet to be informative'
    assert sum(1 for _, n in ref if n >= 20) > 200, 'too little recurrent (non-input) spiking'
    assert got == ref


def test_batch_equals_single_and_is_deterministic():
    p = LIFParams(); W = random_net(200, 0.1, 5); tg = np.arange(15)
    raster = np.random.default_rng(1).random((2000, 15)) < 0.03
    r1 = run(W, tg, raster, B=1); r3 = run(W, tg, raster, B=3)
    s, b, i = r3.arrays()
    for k in range(3):
        m = b == k
        assert np.array_equal(s[m], r1.arrays()[0]) and np.array_equal(i[m], r1.arrays()[2])
    assert run(W, tg, raster, B=1).sha256() == r1.sha256()


def test_per_instance_weights_match_shared_path():
    W = random_net(200, 0.1, 6); W2 = same_pattern(W, 7); tg = np.arange(15)
    raster = np.random.default_rng(2).random((2000, 15)) < 0.03
    for cls in (BatchedLIF, CompactLIF):
        both = run([W, W2], tg, raster, cls=cls)
        s, b, i = both.arrays()
        for k, w in enumerate([W, W2]):
            one = run(w, tg, raster).arrays(); m = b == k
            assert len(one[0]) > 300
            assert np.array_equal(s[m], one[0]) and np.array_equal(i[m], one[2])
    with pytest.raises(ValueError):
        BatchedLIF([W, random_net(200, 0.1, 99)], LIFParams())


def test_independent_rasters_do_not_depend_on_batch_size():
    tg = np.arange(10)
    ev = lambda B: [(b.copy(), n.copy()) for b, n in Stimulus([Channel('x', tg, 200.0)], 500, seed=3, shared=False, n_batch=B)]
    e2, e4 = ev(2), ev(4)
    for (b2, n2), (b4, n4) in zip(e2, e4):
        m = b4 < 2
        assert np.array_equal(b2, b4[m]) and np.array_equal(n2, n4[m])
    assert any(not np.array_equal(n[b == 0], n[b == 1]) for b, n in e2)


def test_record_binning_and_roundtrip(tmp_path):
    W = random_net(100, 0.2, 8); tg = np.arange(10)
    raster = np.random.default_rng(4).random((1000, 10)) < 0.05
    r = run(W, tg, raster, B=2)
    assert r.binned(100, 1000).sum() == len(r.arrays()[0])
    assert np.array_equal(r.binned(100, 1000).sum(axis=1), r.counts())
    r.save(tmp_path / 'x.npz')
    assert SpikeRecord.load(tmp_path / 'x.npz').sha256() == r.sha256()


@pytest.mark.parametrize('seed,density,B', [(11, 0.02, 1), (12, 0.1, 3), (13, 0.3, 2)])
def test_compact_equals_dense(seed, density, B):
    W = random_net(400, density, seed); tg = np.arange(12)
    raster = np.random.default_rng(seed).random((2500, 12)) < 0.03
    a = run(W, tg, raster, B=B); c = run(W, tg, raster, B=B, cls=CompactLIF)
    assert len(a.arrays()[0]) > 300
    for x, y in zip(a.arrays(), c.arrays()):
        assert np.array_equal(x, y)


def test_compact_per_instance_and_stimulation_match_dense():
    p = LIFParams(); W0 = random_net(300, 0.1, 21); W = [W0, same_pattern(W0, 22)]; tg = np.arange(12)
    stim_idx = np.array([50, 51, 52, 200]); rng = np.random.default_rng(0)
    out = []
    for cls in (BatchedLIF, CompactLIF):
        sim = cls(W, p, no_refractory_idx=tg); rec = SpikeRecord(2, 300, p.dt)
        r = np.random.default_rng(5)
        ctrl = lambda s, n, prev: {'stim_v': (stim_idx, r.random((2, 4)) * 2e-3), 'stim_g': (stim_idx, r.random((2, 4)) * 1e-3)}
        raster = np.random.default_rng(6).random((1500, 12)) < 0.02
        sim.run(1500, Stimulus.from_raster(tg, raster, n_batch=2), rec, controller=ctrl)
        out.append((rec.arrays(), sim.state(np.arange(300))))
    for x, y in zip(out[0][0], out[1][0]):
        assert np.array_equal(x, y)
    assert len(out[0][0][0]) > 300
    assert np.allclose(out[0][1][0], out[1][1][0], rtol=0, atol=1e-12) and np.allclose(out[0][1][1], out[1][1][1], rtol=0, atol=1e-12)


def test_metrics_sanity():
    from flyalign import metrics as M
    rng = np.random.default_rng(0); X = rng.normal(size=(200, 7)); Q = np.linalg.qr(rng.normal(size=(7, 7)))[0]
    assert abs(M.linear_cka(X, X @ Q) - 1) < 1e-9          # invariant to rotation
    assert M.linear_cka(X, rng.normal(size=(200, 7))) < 0.3
    assert abs(M.r2_score(X, X) - 1) < 1e-12 and np.allclose(M.unit_correlation(X, 2 * X + 1), 1)


@pytest.mark.parametrize('cls', [BatchedLIF, CompactLIF])
def test_multistimulus_batch_equals_separate_runs(cls):
    """Different stimuli per instance (with per-instance zero-refractory sets) must give exactly what
    each stimulus gives when simulated alone."""
    p = LIFParams(); W = random_net(300, 0.15, 31); T = 2000
    specs = [dict(targets=np.arange(0, 10), rate_hz=300, key=1), dict(targets=np.arange(5, 30), rate_hz=150, key=2),
             dict(targets=np.arange(100, 104), rate_hz=800, key=3)]
    ms = MultiStimulus(specs, T, p.dt, seed=9)
    sim = cls(W, p, n_batch=3, no_refractory_idx=ms.driven_per_instance); rec = SpikeRecord(3, 300, p.dt)
    sim.run(T, ms, rec); s, b, i = rec.arrays()
    assert len(s) > 600
    for k, sp in enumerate(specs):
        one = MultiStimulus([sp], T, p.dt, seed=9)
        sim1 = cls(W, p, n_batch=1, no_refractory_idx=one.driven_per_instance); r1 = SpikeRecord(1, 300, p.dt)
        sim1.run(T, one, r1); m = b == k
        assert np.array_equal(s[m], r1.arrays()[0]) and np.array_equal(i[m], r1.arrays()[2])
