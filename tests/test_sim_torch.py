"""PyTorch backend against the NumPy reference (which the main test-suite ties to Brian2).  Runs on CPU; the same
tests run on a GPU with  FLYALIGN_DEVICE=cuda pytest tests/test_sim_torch.py"""
import os
import numpy as np, scipy.sparse as sp, pytest
torch = pytest.importorskip('torch')
from flyalign import BatchedLIF, LIFParams, Stimulus, MultiStimulus, SpikeRecord
from flyalign.sim_torch import TorchLIF, events_to_tensors

DEV = os.environ.get('FLYALIGN_DEVICE', 'cpu')
P = LIFParams()


def random_counts(n, density, seed):
    rng = np.random.default_rng(seed)
    m = sp.random(n, n, density=density, random_state=rng, format='csr')
    m.data = (rng.integers(1, 40, m.nnz) * np.where(rng.random(m.nnz) < 0.6, 1, -1)).astype(np.float64)
    m.setdiag(0); m.eliminate_zeros()
    return m.tocsr().astype(np.int32)


def reference(C, w, stim, T, B, driven):
    W = [sp.csr_matrix((c.data * w, c.indices, c.indptr), shape=c.shape) for c in C] if isinstance(C, list) else sp.csr_matrix((C.data * w, C.indices, C.indptr), shape=C.shape)
    sim = BatchedLIF(W, P, n_batch=None if isinstance(C, list) else B, no_refractory_idx=driven)
    rec = SpikeRecord(sim.B, sim.N, P.dt); sim.run(T, stim, rec)
    return rec.arrays()


def torch_run(C, w, stim, T, B, driven, delivery, **kw):
    sim = TorchLIF(C, w, P, n_batch=B, no_refractory_idx=driven, device=DEV, delivery=delivery)
    out = sim.run(T, events_to_tensors(stim, T, DEV), raster=True, **kw)
    s = np.concatenate([np.full(len(b), k) for k, b, n in out['raster']]) if out['raster'] else np.empty(0, int)
    b = np.concatenate([b for k, b, n in out['raster']]) if out['raster'] else np.empty(0, int)
    n = np.concatenate([n for k, b, n in out['raster']]) if out['raster'] else np.empty(0, int)
    return (s, b, n), out


@pytest.mark.parametrize('delivery', ['float', 'integer'])
@pytest.mark.parametrize('seed,density,rate,scale', [(0, 0.05, 150, 1.0), (1, 0.2, 300, 1.0), (2, 0.1, 800, 3.0), (3, 0.3, 150, 0.5)])
def test_spike_exact_vs_numpy(seed, density, rate, scale, delivery):
    n, T = 300, 3000; C = random_counts(n, density, seed); w = P.w_syn * scale; tg = np.arange(20)
    raster = np.random.default_rng(seed + 100).random((T, 20)) < rate * P.dt
    ref = reference(C, w, Stimulus.from_raster(tg, raster, n_batch=1), T, 1, tg)
    got, out = torch_run(C, w, Stimulus.from_raster(tg, raster, n_batch=1), T, 1, tg, delivery)
    assert len(ref[0]) > 500 and (ref[2] >= 20).sum() > 200
    assert all(np.array_equal(a, b) for a, b in zip(ref, got))
    cnt = np.zeros((1, n), int); np.add.at(cnt, (ref[1], ref[2]), 1)
    assert np.array_equal(out['counts'].cpu().numpy(), cnt)


@pytest.mark.parametrize('delivery', ['float', 'integer'])
def test_batch_of_different_stimuli_and_weights(delivery):
    n, T, B = 250, 2000, 4; C0 = random_counts(n, 0.1, 9); rng = np.random.default_rng(3)
    Cs = []
    for b in range(B):                                   # same pattern, different counts, some exactly zero
        c = C0.copy(); c.data = (rng.integers(0, 40, c.nnz) * np.where(rng.random(c.nnz) < 0.6, 1, -1)).astype(np.int32); Cs.append(c)
    inst = [dict(targets=rng.choice(n, 12, replace=False), rate_hz=float(r), key=b) for b, r in enumerate((150, 300, 500, 80))]
    mk = lambda: MultiStimulus(inst, T, P.dt, seed=1)
    for C in (C0, Cs):
        ref = reference(C, P.w_syn, mk(), T, B, mk().driven_per_instance)
        got, _ = torch_run(C, P.w_syn, mk(), T, B, mk().driven_per_instance, delivery)
        assert len(ref[0]) > 1000
        assert all(np.array_equal(a, b) for a, b in zip(ref, got))


def test_guard_freezes_only_the_offending_instance():
    n, T, B = 250, 1500, 3; C = random_counts(n, 0.1, 9)
    inst = [dict(targets=np.arange(12), rate_hz=r, key=b) for b, r in enumerate((150.0, 2000.0, 150.0))]
    mk = lambda: MultiStimulus(inst, T, P.dt, seed=1)
    free, o0 = torch_run(C, P.w_syn, mk(), T, B, mk().driven_per_instance, 'integer')
    per_window = np.array([np.bincount(free[1][(free[0] // 100) == k], minlength=B) for k in range(T // 100)])
    limit = int(per_window[:, [0, 2]].max()) + 1
    assert per_window[:, 1].max() > limit, 'instance 1 should exceed the limit'
    got, o1 = torch_run(C, P.w_syn, mk(), T, B, mk().driven_per_instance, 'integer', guard=torch.full((B,), limit, device=DEV))
    ign = o1['ignited_at_step'].cpu().numpy()
    assert ign[0] == -1 and ign[2] == -1 and ign[1] > 0
    for b in (0, 2):
        assert np.array_equal(o0['counts'][b].cpu().numpy(), o1['counts'][b].cpu().numpy())
    assert (got[0][got[1] == 1] < ign[1]).all()
