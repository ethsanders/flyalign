# ADR-0001: Simulation backend

Status: accepted, 2026-12-01 · Scope: Phases 1–3 · Evidence: `docs/phase0_report.md`, `results/phase0/`

## Context

The project needs to run many instances of the Shiu et al. 2024 whole-brain LIF model on a shared
stimulus, give each instance its own wiring, read state every step and inject stimulation every step.
The reference implementation (Brian2, `philshiu/Drosophila_brain_model`) builds one network per
process (about 4 GB), exposes a fixed-rate "activate / silence" interface and has no per-step hook.
Development hardware for Phase 0 was 2 CPU cores, 7 GB RAM, no GPU.

## Decision

Use flyalign's own NumPy/SciPy simulator (`flyalign.CompactLIF`; `BatchedLIF` is the dense twin) as
the primary backend. Keep the unmodified Brian2 reference as the oracle:

- CI compares both simulator classes with Brian2, spike for spike, on four random networks.
- `scripts/validate_vs_brian.py` does the same on the whole brain against `scripts/ref_det.py`.

No change to simulator dynamics is merged unless both still pass in float64.

## Why

| Requirement | Brian2 reference | Brian2CUDA / GeNN | fly-brain PyTorch (GPL) | flyalign |
|---|---|---|---|---|
| Faithful to reference | is the reference | not measured here | not quantified in its README | spike-exact (13,975 / 13,975 and 10,091 / 10,091) |
| Many brains per run | no | per-backend | yes | yes |
| Per-brain wiring | rebuild per brain | rebuild per brain | not provided | yes, shared sparsity pattern |
| Per-step read / stimulate | no | no (generated code) | would need changes | yes (`step`, `state`, controller hook) |
| Licence | MIT | GPL-family tools | GPL-2.0-or-later | MIT |
| Runs without a GPU | yes | no | CUDA path | yes |

Measured cost for 1 s of model time under 150 Hz sugar drive (same machine): Brian2 8.4 s per brain
with a warm compile cache (44–104 s cold); flyalign 3.7 s for one brain, 1.2 s per brain at batch 30,
1.0 s per brain for 8 brains with individual connectomes.

## Consequences

- Speed on CPU is modest (about 7x Brian2 when batched). It is sufficient for Phases 1–3; a campaign
  of 8 brains x 20 stimuli x 30 s is about 80 minutes in one process.
- The active-set optimisation depends on sparse activity (about 9 to 11% of neurons touched under
  gustatory drive). Broad stimuli will erode it; the dense class is the fallback.
- GPU is deferred, not rejected. The planned route is a PyTorch port of `CompactLIF.step`, accepted
  only if it passes the same spike-exact tests in float64.
- float32 is not spike-faithful (4,089 of 13,975 spikes at the exact step on the validation raster),
  although rates agree (r = 0.995; totals within 0.14% over 30 trials). Any float32 run must be
  validated statistically and must not be mixed with float64 runs inside one experiment.
- We own about 750 lines of simulator code and its tests.

## Revisit when

- a GPU is available (benchmark the PyTorch port and fly-brain's backends as external comparators), or
- stimuli activate most of the brain, or
- the model itself changes (conductance synapses, per-neuron parameters, gap junctions), at which
  point Brian2's flexibility may be worth more than batching.

## Amendment, 2026-12-01: licence

The original brief required MIT or Apache-2.0. The project owner dropped that requirement: GPL is
acceptable. fly-brain's code may therefore be adopted if it proves useful, at which point this
repository is relicensed to GPL-2.0-or-later (all code so far is ours or MIT, so that is permitted).
Nothing of theirs is used yet, because their advantage is GPU execution and no GPU was available;
the repository stays MIT until GPL code is actually incorporated.
