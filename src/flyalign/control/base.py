"""Contract for virtual-stimulation controllers (Phase 3).

A controller is called once per simulation step *before* the step is taken:

    out = controller(sim, step, prev_spikes)

    sim         : the running BatchedLIF / CompactLIF (read state with sim.state(neuron_idx))
    step        : integer step about to be simulated
    prev_spikes : (b_idx, neuron_idx) emitted on the previous step, or None on the first step

and returns a dict with any of

    'stim_v' : (neuron_idx, values[B, len(neuron_idx)])   volts added to v   (current-pulse analogue)
    'stim_g' : (neuron_idx, values[B, len(neuron_idx)])   volts added to g   (synaptic-drive analogue)

Stimulation is applied in the same slot as synaptic input and is therefore ignored for a neuron
that is refractory on that step.  To stimulate only brain B of a pair, put zeros in the rows of the
other instances.  Controllers must expose `energy()` so that stimulation cost is always reported.
"""
from __future__ import annotations
from typing import Protocol, runtime_checkable


@runtime_checkable
class Controller(Protocol):
    def __call__(self, sim, step: int, prev_spikes) -> dict: ...
    def energy(self) -> dict: ...      # e.g. {'sum_abs_v': ..., 'sum_abs_g': ..., 'n_pulses': ...}


class NoStimulation:
    """Baseline controller: does nothing."""

    def __call__(self, sim, step, prev_spikes):
        return {}

    def energy(self):
        return {"sum_abs_v": 0.0, "sum_abs_g": 0.0, "n_pulses": 0}
