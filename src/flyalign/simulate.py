"""Simulate stimulus libraries on a `Brain` with the Shiu et al. 2024 LIF model and summarise the response per
(cell type, side) group: the input the cross-connectome predictor and the quality checks work on.

A stimulus is a dict {'channels': [sensory cell type, ...], 'rates': [Hz, ...]}: every sensory neuron of each
listed type on the stimulated side receives independent Poisson input at that rate (as in the reference model,
where each input event adds w_syn * f_poi to v).  Stimuli are run as instances of one batched simulation.

Backends: 'numpy' (flyalign.sim.CompactLIF, the reference implementation, spike-for-spike equal to Brian2) and
'torch' (flyalign.sim_torch.TorchLIF, CPU or CUDA, spike-for-spike equal to the NumPy backend in tests).
"""
from __future__ import annotations
import numpy as np
from .brains import Brain, frame_order
from .params import LIFParams
from .stimulus import MultiStimulus
from .record import SpikeRecord

SIDE_INDEX = {"left": 0, "right": 1, 0: 0, 1: 1}


def stimulus_instances(brain: Brain, stimuli, side, trials: int = 1, min_per_side: int = 5, key_offset: int = 0):
    """MultiStimulus instance list: one per (stimulus, trial), trial-major inside each stimulus."""
    si = SIDE_INDEX[side]; chan = brain.sensory_channels(min_per_side); out = []
    for k, st in enumerate(stimuli):
        tg, rt = [], []
        for c, r in zip(st["channels"], st["rates"]):
            if c not in chan:
                raise KeyError(f"{brain.name}: no sensory channel {c!r} with >= {min_per_side} neurons per side")
            idx = chan[c][si]; tg.append(idx); rt.append(np.full(len(idx), float(r)))
        for t in range(trials):
            out.append(dict(targets=np.concatenate(tg), rate_hz=np.concatenate(rt), key=key_offset + k * 1000 + t))
    return out


def simulate_counts(brain: Brain, stimuli, side="left", seconds: float = 0.5, trials: int = 1, params: LIFParams = LIFParams(),
                    backend: str = "numpy", device: str = "cpu", seed: int = 0, guard: int | None = None):
    """Spike counts (n_stimuli * trials, N) and the per-instance ignition step (-1 = never; torch backend only)."""
    inst = stimulus_instances(brain, stimuli, side, trials)
    T = int(round(seconds / params.dt)); w = params.w_syn * brain.w_scale
    mk = lambda: MultiStimulus(inst, T, params.dt, seed=seed)
    if backend == "numpy":
        from .sim import CompactLIF
        sim = CompactLIF(brain.con.weights(w), params, n_batch=len(inst), no_refractory_idx=mk().driven_per_instance)
        rec = sim.run(T, mk(), SpikeRecord(len(inst), brain.n, params.dt))
        return rec.counts(T), np.full(len(inst), -1)
    if backend == "torch":
        import torch
        from .sim_torch import TorchLIF, events_to_tensors
        sim = TorchLIF(brain.con.counts, w, params, n_batch=len(inst), no_refractory_idx=mk().driven_per_instance, device=device)
        g = None if guard is None else torch.full((len(inst),), int(guard), device=device)
        out = sim.run(T, events_to_tensors(mk(), T, device), guard=g)
        return out["counts"].cpu().numpy(), out["ignited_at_step"].cpu().numpy()
    raise ValueError(f"backend must be 'numpy' or 'torch', got {backend!r}")


def type_frames(brain: Brain, counts, types, side, seconds: float):
    """Mean rate (Hz) per (type, side) group, columns in the stimulus-centred frame order
    [types on the stimulated side | types on the other side].  counts (m, N) -> (m, 2T)."""
    P, n_all = brain.group_matrix(types, "all")
    F = np.asarray(counts @ P) / np.maximum(n_all, 1) / seconds
    return F[:, frame_order(len(types), SIDE_INDEX[side])]


def simulate_types(brain: Brain, stimuli, types, side="left", seconds: float = 0.5, trials: int = 1, **kw):
    """Per-type response frames (n_stimuli, trials, 2T) and ignition flags (n_stimuli,)."""
    C, ign = simulate_counts(brain, stimuli, side, seconds, trials, **kw)
    F = type_frames(brain, C, types, side, seconds).reshape(len(stimuli), trials, 2 * len(types))
    return F, (ign.reshape(len(stimuli), trials) >= 0).any(1)
