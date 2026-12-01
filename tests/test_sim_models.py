"""Neuron-model variants of flyalign.sim_models against independent dense NumPy implementations written here, and
against the validated TorchLIF where the two must coincide.  Runs on CPU; on a GPU with FLYALIGN_DEVICE=cuda."""
import math, os
import numpy as np, scipy.sparse as sp, pytest
torch = pytest.importorskip('torch')
from flyalign import LIFParams, Stimulus
from flyalign.sim_torch import TorchLIF, events_to_tensors
from flyalign.sim_models import TorchNet, TorchRate, lif_rate

DEV = os.environ.get('FLYALIGN_DEVICE', 'cpu')
P = LIFParams()


def random_counts(n, density, seed):
    rng = np.random.default_rng(seed)
    m = sp.random(n, n, density=density, random_state=rng, format='csr')
    m.data = (rng.integers(1, 40, m.nnz) * np.where(rng.random(m.nnz) < 0.6, 1, -1)).astype(np.float64)
    m.setdiag(0); m.eliminate_zeros()
    return m.tocsr().astype(np.int32)


def setup(seed, n=200, T=1500, density=0.1, rate=300, n_drive=15):
    C = random_counts(n, density, seed); tg = np.arange(n_drive)
    raster = np.random.default_rng(seed + 100).random((T, n_drive)) < rate * P.dt
    return C, tg, raster, T


def events_per_step(tg, raster):
    return [tg[np.flatnonzero(row)] for row in raster]


def raster_of(out, T):
    r = [np.empty(0, np.int64)] * T
    for k, b, n in out['raster']: r[k] = np.sort(n)
    return r


def numpy_spiking(C, w, ev, driven, model='lif', vth=None, tm=None, e_exc=0.0, e_inh=-0.080):
    """One instance, dense, written from the model equations (not from the torch code).  Returns spikes per step and final state."""
    N = C.shape[0]; D = np.asarray(C.todense()).astype(np.int64); T = len(ev)
    vth = np.full(N, P.v_th) if vth is None else vth; tm = np.full(N, P.t_mbr) if tm is None else tm
    kg = math.exp(-P.dt / P.tau); kv = np.array([math.exp(-P.dt / x) for x in tm])
    c = np.array([P.tau * (-math.exp(P.dt / x) + math.exp(P.dt / P.tau)) * math.exp(-P.dt / x) * math.exp(-P.dt / P.tau) / (x - P.tau) for x in tm])
    v = np.full(N, P.v_0); g = np.zeros(N); gi = np.zeros(N); last = np.full(N, -(1 << 30)); rfc = np.full(N, P.rfc_steps); rfc[driven] = 0
    queue = [np.empty(0, np.int64)] * P.delay_steps; out = []; gmean = (1 - kg) * P.tau / P.dt
    for n in range(T):
        nr = (n - last) >= rfc
        if model == 'lif':
            new = g * c + v * kv + P.v_0 - P.v_0 * kv
        else:
            a = g * (gmean / (e_exc - P.v_0)); b = gi * (gmean / (P.v_0 - e_inh)); tot = 1 + a + b
            vinf = (P.v_0 + a * e_exc + b * e_inh) / tot; new = vinf + (v - vinf) * np.exp(-tot * (P.dt / tm))
            gi = np.where(nr, gi * kg, gi)
        v = np.where(nr, new, v); g = np.where(nr, g * kg, g)
        idx = np.flatnonzero((v > vth) & nr); last[idx] = n; nr[idx] = False
        arr = queue.pop(0); queue.append(idx)
        if len(arr):
            if model == 'lif':
                add = D[arr].sum(0) * w; g = np.where(nr & (add != 0), g + add, g)
            else:
                ae = np.clip(D[arr], 0, None).sum(0) * w; ai = np.clip(-D[arr], 0, None).sum(0) * w
                g = np.where(nr & (ae != 0), g + ae, g); gi = np.where(nr & (ai != 0), gi + ai, gi)
        e = ev[n]; e = e[nr[e]]; np.add.at(v, e, P.w_in)
        v[idx] = P.v_rst; g[idx] = 0; gi[idx] = 0
        out.append(idx)
    return out, v, g, gi


def torch_net(C, w, tg, raster, T, **kw):
    sim = TorchNet(C, w, P, n_batch=1, no_refractory_idx=tg, device=DEV, **kw)
    out = sim.run(T, events_to_tensors(Stimulus.from_raster(tg, raster, n_batch=1), T, DEV), raster=True)
    return sim, out


@pytest.mark.parametrize('seed', [0, 1, 2])
def test_default_lif_is_torchlif_spike_for_spike(seed):
    C, tg, raster, T = setup(seed)
    ref = TorchLIF(C, P.w_syn, P, n_batch=1, no_refractory_idx=tg, device=DEV).run(T, events_to_tensors(Stimulus.from_raster(tg, raster, n_batch=1), T, DEV), raster=True)
    _, out = torch_net(C, P.w_syn, tg, raster, T)
    a, b = raster_of(ref, T), raster_of(out, T)
    assert sum(map(len, a)) > 500 and all(np.array_equal(x, y) for x, y in zip(a, b))
    assert torch.equal(ref['counts'], out['counts'])


@pytest.mark.parametrize('seed', [3, 4])
def test_heterogeneous_lif_against_dense_numpy(seed):
    C, tg, raster, T = setup(seed); rng = np.random.default_rng(seed); N = C.shape[0]
    grp = rng.integers(0, 12, N)                                     # 12 'cell types' with their own threshold and time constant
    vth = (P.v_0 + (P.v_th - P.v_0) * np.exp(0.25 * rng.standard_normal(12)))[grp]; tm = (P.t_mbr * np.exp(0.25 * rng.standard_normal(12)))[grp]
    ref, v, g, _ = numpy_spiking(C, P.w_syn, events_per_step(tg, raster), tg, 'lif', vth, tm)
    sim, out = torch_net(C, P.w_syn, tg, raster, T, v_th=vth, t_mbr=tm)
    got = raster_of(out, T)
    assert sum(map(len, ref)) > 500 and all(np.array_equal(x, y) for x, y in zip(ref, got))
    assert np.array_equal(sim.v.cpu().numpy()[0], v) and np.array_equal(sim.g.cpu().numpy()[0], g)
    hom, _, _, _ = numpy_spiking(C, P.w_syn, events_per_step(tg, raster), tg, 'lif')
    assert any(not np.array_equal(x, y) for x, y in zip(ref, hom)), 'heterogeneity should change the spikes'


@pytest.mark.parametrize('seed', [5, 6])
def test_conductance_model_against_dense_numpy(seed):
    """exp() of NumPy and of torch may differ in the last bit, so the comparison is over a window short enough that a
    last-bit difference does not get the chance to move a spike: spikes identical, final state equal to 1e-9."""
    C, tg, raster, T = setup(seed, T=600)
    ref, v, g, gi = numpy_spiking(C, P.w_syn, events_per_step(tg, raster), tg, 'cond')
    sim, out = torch_net(C, P.w_syn, tg, raster, T, model='cond')
    got = raster_of(out, T)
    assert sum(map(len, ref)) > 150 and all(np.array_equal(x, y) for x, y in zip(ref, got))
    for a, b in ((sim.v, v), (sim.g, g), (sim.gi, gi)):
        assert np.allclose(a.cpu().numpy()[0], b, rtol=1e-9, atol=1e-15)
    assert (gi >= 0).all() and gi.max() > 0 and v.min() > -0.080 - 1e-12, 'inhibition must not pass its reversal potential'
    cur, _, _, _ = numpy_spiking(C, P.w_syn, events_per_step(tg, raster), tg, 'lif')
    assert any(not np.array_equal(x, y) for x, y in zip(ref, cur)), 'the conductance model should differ from the current-based one'


def test_conductance_model_tends_to_the_current_model_for_distant_reversal_potentials():
    C, tg, raster, T = setup(7, T=3000)
    _, cur = torch_net(C, P.w_syn, tg, raster, T)
    _, far = torch_net(C, P.w_syn, tg, raster, T, model='cond', e_exc=1e4, e_inh=-1e4)
    _, near = torch_net(C, P.w_syn, tg, raster, T, model='cond')
    a, b, c = (o['counts'].cpu().numpy()[0].astype(float) for o in (cur, far, near))
    assert a.sum() > 1000
    assert abs(b.sum() - a.sum()) / a.sum() < 0.05 and np.corrcoef(a, b)[0, 1] > 0.95
    assert np.abs(b - a).sum() < np.abs(c - a).sum(), 'distant reversal potentials should be closer to the current model than realistic ones'


def numpy_rate(C, w, ev_fine, driven, T, sub=10):
    N = C.shape[0]; Wt = np.asarray(C.todense()).astype(float).T * w; dt = P.dt * sub
    kg, kr = math.exp(-dt / P.tau), math.exp(-dt / P.t_mbr); delay = max(1, round(P.t_dly / dt))
    g = np.zeros(N); r = np.zeros(N); counts = np.zeros(N); queue = [None] * delay; drv = np.zeros(N, bool); drv[driven] = True
    for k in range(T // sub):
        u = P.v_0 + g; F = np.zeros(N); m = u > P.v_th; F[m] = 1 / (P.t_rfc + P.t_mbr * np.log((u[m] - P.v_rst) / (u[m] - P.v_th)))
        r = r * kr + (1 - kr) * F; r[drv] = 0; e = r * dt
        for s in range(k * sub, (k + 1) * sub): np.add.at(e, ev_fine[s], 1.0)
        counts += e; arr = queue.pop(0); queue.append(e); g = g * kg
        if arr is not None: g = g + Wt @ arr
    return counts


@pytest.mark.parametrize('seed', [8, 9])
def test_rate_model_against_dense_numpy(seed):
    C, tg, raster, T = setup(seed, T=3000)
    ref = numpy_rate(C, P.w_syn, events_per_step(tg, raster), tg, T)
    sim = TorchRate(C, P.w_syn, P, n_batch=1, driven_per_instance=[tg], device=DEV)
    got = sim.run(T, events_to_tensors(Stimulus.from_raster(tg, raster, n_batch=1), T, DEV))['counts'].cpu().numpy()[0]
    assert np.allclose(got[tg], raster.sum(0)) and ref[len(tg):].sum() > 10, 'driven neurons relay their events; others respond'
    assert np.allclose(got, ref, rtol=1e-9, atol=1e-12)


def test_rate_model_batch_instances_are_independent_and_guard_freezes_one():
    C, tg, raster, T = setup(10, T=2000); tg2 = np.arange(40, 60)
    r2 = np.random.default_rng(5).random((T, 20)) < 2000 * P.dt
    one = TorchRate(C, P.w_syn, P, 1, [tg], DEV).run(T, events_to_tensors(Stimulus.from_raster(tg, raster, n_batch=1), T, DEV))['counts'][0]
    ptr1, b1, n1 = events_to_tensors(Stimulus.from_raster(tg, raster, n_batch=1), T, 'cpu'); ptr2, b2, n2 = events_to_tensors(Stimulus.from_raster(tg2, r2, n_batch=1), T, 'cpu')
    bs, ns, ptr = [], [], [0]
    for k in range(T):                                                # instance 0: the first stimulus, instance 1: a much stronger one
        bs += [b1[ptr1[k]:ptr1[k + 1]], b2[ptr2[k]:ptr2[k + 1]] + 1]; ns += [n1[ptr1[k]:ptr1[k + 1]], n2[ptr2[k]:ptr2[k + 1]]]; ptr.append(ptr[-1] + len(bs[-1]) + len(bs[-2]))
    ev = (torch.tensor(ptr), torch.cat(bs).to(DEV), torch.cat(ns).to(DEV))
    free = TorchRate(C, P.w_syn, P, 2, [tg, tg2], DEV).run(T, ev)
    assert torch.allclose(free['counts'][0], one, rtol=1e-12, atol=1e-15)
    out = TorchRate(C, P.w_syn, P, 2, [tg, tg2], DEV).run(T, ev, guard=torch.tensor([1e12, 50.0], device=DEV))   # instance 1 receives 400 events per window
    ign = out['ignited_at_step'].cpu().numpy()
    assert ign[0] == -1 and ign[1] > 0 and torch.allclose(out['counts'][0], one, rtol=1e-12, atol=1e-15)
    assert out['counts'][1].sum() < free['counts'][1].sum()


def test_lif_transfer_function():
    u = torch.tensor([-0.060, P.v_th, P.v_th + 1e-6, -0.040, -0.020, 10.0], dtype=torch.float64); r = lif_rate(u, P).numpy()
    assert r[0] == 0 and r[1] == 0 and 0 < r[2] < r[3] < r[4] < r[5] < 1 / P.t_rfc
    assert abs(r[3] - 1 / (P.t_rfc + P.t_mbr * math.log(0.012 / 0.005))) < 1e-9
    # the transfer function is the rate of the simulated neuron: one neuron, constant synaptic variable
    N = 1; sim = TorchNet(sp.csr_matrix((1, 1), dtype=np.int32), P.w_syn, P, n_batch=1, device=DEV)
    held = 0.010; n_spk = 0; T = 20000
    for _ in range(T):
        sim.g[:] = held / (sim.c / (1 - sim.kv))                      # value of g for which the membrane settles at v_0 + held
        n_spk += sim.step()[0].numel()
    assert abs(n_spk / (T * P.dt) - float(lif_rate(torch.tensor(P.v_0 + held, dtype=torch.float64), P))) < 2.5
