# Interfaces for Phases 1–3

These are the contracts each specialist pass must satisfy. Everything named here already exists in
`src/flyalign/` either as working code (Phase 1 core) or as a typed stub with a baseline (Phases 2–3).

## Shared conventions

- Units are SI inside the simulator (volt, second). Rates in Hz. One step = `LIFParams.dt` = 0.1 ms.
- A neuron is addressed by its **model index** (row in the completeness file). Convert FlyWire root
  IDs with `Connectome.index_of(ids)`.
- An *instance* (brain) is a row of the batch. Arrays that carry instances are `(B, ...)`.
- Every run writes a `SpikeRecord` (`.npz`) whose metadata holds seeds, parameters, connectome
  checksums, software versions and a SHA-256 of the spike arrays. `SpikeRecord.load` re-verifies it.
- Randomness always comes from `numpy.random.SeedSequence([tag, seed, instance, ...])`. Nothing may
  depend on batch size or batch order (tested).

## Phase 1 — simulation harness (Simulation Engineering)

Exists:

| Object | Purpose |
|---|---|
| `Connectome.from_shiu_files(comp, con)` | load + checksum the reference data files |
| `Connectome.weights(w_syn)` | shared weight matrix (CSR, rows = presynaptic, volts) |
| `Connectome.individual(seed, p_drop, sigma_w)` | per-instance weights: binomial synapse loss and/or log-normal jitter |
| `Connectome.silenced(idx)` | zero outgoing synapses (reference `silence()` semantics) |
| `Stimulus(channels, n_steps, seed, shared, n_batch)` | time-varying rates → input events; `shared=True` gives every brain the identical raster |
| `BatchedLIF` / `CompactLIF` | dense and active-set simulators with identical spike output |
| `sim.step(in_events, stim_v, stim_g)` / `sim.run(n, stimulus, recorder, controller)` | stepping API |
| `sim.state(neuron_idx)` | read `(v, g)` for closed-loop control |
| `SpikeRecord.binned(bin_steps, n_steps, neurons)` | `(B, n_bins, n_units)` spike counts |

Still to build in Phase 1:

1. `flyalign.select`: population selection by cell type / neuropil / side from FlyWire annotation
   tables (not shipped in the Shiu repository; needs the FlyWire `classification` and
   `consolidated_cell_types` tables for materialisation 630 or 783, with licence recorded).
2. More sensory channels: Johnston's-organ mechanosensory (IDs are in the reference `figures.ipynb`),
   and a visual drive (needs photoreceptor / lamina IDs from annotations).
3. A PyTorch port of `CompactLIF.step` for GPU. Acceptance test: `tests/test_sim.py::test_spike_exact_vs_brian`
   and `scripts/validate_vs_brian.py` must pass unchanged in float64.
4. Chunked on-disk recording for runs longer than memory allows, and a `notebooks/` version of
   `examples/run_eight_brains.py`.

Rule: any new backend or optimisation is accepted only if it reproduces the Brian2 spike set exactly
in float64, or, for float32 / approximate modes, reports rate-level agreement next to the noise floor.

## Phase 2 — alignment (ML / Representation Learning)

Input: two `(n_samples, n_units)` arrays of binned spike counts with paired rows, built from
`SpikeRecord.binned`. Output: an object satisfying `flyalign.align.Aligner`:

```python
aligner.fit(X_a, X_b)            # returns self
aligner.predict(X_a) -> X_b_hat  # (n_samples, n_units_b)
aligner.state_dict() / Aligner.from_state_dict(state)
```

Required models: ridge, reduced-rank regression, CCA-family; a small neural aligner only if the linear
models leave explainable variance on the table. Required controls, reported in the same table:
`IdentityAligner`, shuffled pairing (rows of `X_b` permuted within stimulus), and the within-brain
noise ceiling (same brain, independent input realisation). Splits are by stimulus identity and by
time block; never by shuffling bins. Metrics come from `flyalign.metrics` (`r2_score`,
`unit_correlation`, `linear_cka`); RSA is to be added there, not inside a model.

## Phase 3 — virtual stimulation (Control + Simulation)

A controller satisfies `flyalign.control.Controller`:

```python
controller(sim, step, prev_spikes) -> {'stim_v': (idx, values[B, k]), 'stim_g': (idx, values[B, k])}
controller.energy() -> dict
```

`stim_v` adds volts to the membrane (current-pulse analogue), `stim_g` adds to the synaptic variable.
Both are applied in the synapse slot and are ignored for neurons that are refractory on that step, so
a controller cannot force a spike inside the 2.2 ms refractory window. Start with open-loop replay
(a precomputed `values` schedule derived from `aligner.predict`), then closed loop using
`sim.state(...)` and `prev_spikes`. Every experiment reports: match metric before/after on the target
population, the same metric on a non-target population (side effects), `energy()`, and the
`NoStimulation` and shuffled-translator baselines.
