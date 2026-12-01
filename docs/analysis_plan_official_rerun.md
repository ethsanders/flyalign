# Analysis plan: rerun of the two-animal study from the official male CNS files

Frozen 2026-12-01 by the chat session, after the cluster comparison (job 19016) and before any simulation on the
official rebuild. To be executed by the Claude Code session that drives the cluster.

## Why

`Brain.malecns_prebuilt` recovers integer synapse counts from weights that a third-party build had divided by each
neuron's total input. That division destroys any factor common to all of a neuron's inputs, and the recovery cannot
get it back. The check on the cluster found the consequence: 763 of 21,884,935 connections have a smaller count than
in the official files (380 postsynaptic neurons, 4,277 of 101,220,515 synapses; neuron ids, cell types and signs are
identical). The earlier statement that the counts were "recovered exactly" was wrong; the checks behind it could not
see a common factor. Whether any reported number moves is unknown. This rerun settles it.

## What to do

1. Add `Brain.malecns_official(raw_dir, drop_vnc=True)` to `src/flyalign/brains.py`, using the logic already in
   `cluster/malecns_from_official.py` (same neuron selection, same sign rule, same cell-type rule). Test: it equals the
   prebuilt brain everywhere except the connections listed in `results/malecns_official/diff_connections.csv`.
   Give `xa_common.load` and the two runners a `--male-source official|prebuilt` switch (default stays `prebuilt`
   so the old results remain reproducible).
2. Recompute the calibration scalar by the same rule (`Brain.calibrate_to`). Report it to four decimals next to 0.5583.
3. Rerun the male pilot, both sides, into `results/crossanimal_official/`. Apply the pilot rule unchanged.
   - If the same single channel is dropped (LB1e), the library is identical; copy it and reuse the FlyWire runs.
   - If the set of dropped channels differs, build the new library with the same seed, rerun all four instances, and
     say so at the top of the results document.
4. Rerun the male mixture simulations, both sides. Either runner may be used (the GPU runner passed validation
   against the NumPy runner on this cluster); say which.
5. Run `scripts/xa_analyze.py` and `scripts/xa_exploratory.py` unchanged on the new folder.
6. Rerun both model-mismatch variants (`docs/analysis_plan_mismatch.md`) on the official male brain and analyse them.
7. Write `docs/official_rerun_results.md` by script from the result files: the main tables side by side with the
   prebuilt-based ones, and the count of stimuli whose male spike counts changed at all.

## Predictions

- R1. Every median in the primary new-channel table (r0, r2, r3, W-diff, four directions) differs from the
  prebuilt-based value by less than 0.01.
- R2. The verdicts on P1 to P5 and on M1 to M3 are unchanged.
- No prediction is made about how many stimuli change at the level of single spikes; it is reported.

## Consequences fixed in advance

- From now on the paper reports the official-file numbers, whatever they are. The prebuilt-based numbers stay in the
  repository, labelled as superseded, with the differences tabulated.
- If R1 or R2 fails, that is reported in the results document's first paragraph and in `docs/claim.md`, and the
  claim is re-examined before any further experiment builds on it.
