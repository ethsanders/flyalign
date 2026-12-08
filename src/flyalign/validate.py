"""Spike-for-spike check of the PyTorch backend against the NumPy reference on random networks, for use on a new
machine or GPU before trusting it (`flyalign validate --device cuda`).  The NumPy reference is itself tied to the
Brian2 code of Shiu et al. 2024 by tests/test_sim.py::test_spike_exact_vs_brian (needs the [reference] extra) and,
on the whole brain, by scripts/validate_vs_brian.py.

The same networks and stimuli as tests/test_sim_torch.py: 300 neurons, random signed synapse counts, Poisson input
to 20 neurons, 0.3 s, four density / rate / weight-scale settings, both delivery modes."""
from __future__ import annotations
import numpy as np
import scipy.sparse as sp
from .params import LIFParams
from .sim import BatchedLIF
from .stimulus import Stimulus
from .record import SpikeRecord

CASES = [(0, 0.05, 150, 1.0), (1, 0.2, 300, 1.0), (2, 0.1, 800, 3.0), (3, 0.3, 150, 0.5)]


def random_counts(n, density, seed):
    rng = np.random.default_rng(seed)
    m = sp.random(n, n, density=density, random_state=rng, format="csr")
    m.data = (rng.integers(1, 40, m.nnz) * np.where(rng.random(m.nnz) < 0.6, 1, -1)).astype(np.float64)
    m.setdiag(0); m.eliminate_zeros()
    return m.tocsr().astype(np.int32)


def run_case(seed, density, rate, scale, device="cpu", delivery="integer", n=300, T=3000, p=LIFParams()):
    from .sim_torch import TorchLIF, events_to_tensors
    C = random_counts(n, density, seed); w = p.w_syn * scale; tg = np.arange(20)
    raster = np.random.default_rng(seed + 100).random((T, 20)) < rate * p.dt
    W = sp.csr_matrix((C.data * w, C.indices, C.indptr), shape=C.shape)
    ref = SpikeRecord(1, n, p.dt); BatchedLIF(W, p, n_batch=1, no_refractory_idx=tg).run(T, Stimulus.from_raster(tg, raster), ref)
    rs, rb, ri = ref.arrays()
    sim = TorchLIF(C, w, p, n_batch=1, no_refractory_idx=tg, device=device, delivery=delivery)
    out = sim.run(T, events_to_tensors(Stimulus.from_raster(tg, raster), T, device), raster=True)
    got = sorted((int(k), int(i)) for k, b, ns in out["raster"] for i in ns)
    want = sorted(zip(rs.tolist(), ri.tolist()))
    return dict(case=dict(seed=seed, density=density, rate_hz=rate, weight_scale=scale), delivery=delivery,
                n_reference_spikes=len(want), n_torch_spikes=len(got), identical=got == want)


def validate(device="cpu", log=print) -> bool:
    ok = True
    for c in CASES:
        for d in ("float", "integer"):
            r = run_case(*c, device=device, delivery=d); ok &= r["identical"]
            log(f"{'PASS' if r['identical'] else 'FAIL'}  {r['case']}  delivery={d}  spikes ref={r['n_reference_spikes']} torch={r['n_torch_spikes']}")
    log("VALIDATION PASSED" if ok else "VALIDATION FAILED")
    return ok
