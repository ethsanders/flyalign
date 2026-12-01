# Analysis plan: three animals (FlyWire female, male CNS, BANC female)

Frozen 2026-12-01, before any simulation on BANC and before any simulation with the channel set defined below, with
one exception stated here: a smoke test of the runner (two pilot stimuli, BANC left and FlyWire left) was run to see
that the code executes. Its outputs were deleted unread; only exit codes and run times were looked at (both exit 0,
about 25 s). Known from the wiring alone, before any simulation: the 14 candidate channels listed below, and the
calibration scalars 0.5583 for the male brain and 2.0857 for BANC. Deviations go at the end of
`docs/threeanimal_results.md`.

## Why

The two-animal result rests on one pair, and that pair differs in individual, sex, imaging method and
reconstruction pipeline at once. BANC is a second female, so FlyWire against BANC is a pair of the same sex, and
with three animals there are three pairs. Ethan's target claim ("across ... several fly brains") needs the result
in a second pair.

## What is known before running (`docs/more_animals.md`, `results/banc/inspect.json`; no simulation involved)

- BANC v888 loads as a `Brain` (`Brain.banc`, `tests/test_banc.py`): 124,943 neurons after removing the nerve cord,
  7,972,989 connections, 22,639,184 synapses; FlyWire has 54,492,922 synapses and the male brain 101,220,515.
- 71 % of the cell types the two-animal study rests on exist with non-sensory neurons on both sides in BANC.
- Stated limits of BANC for this purpose: its optic lobes are not complete; Johnston's-organ subtypes are annotated
  on one side only; its synapse detection finds far fewer synapses per connection than FlyWire's; it is a third
  imaging and reconstruction pipeline. None of the pairs is reconstruction-matched.

## Brains

FlyWire as before. Male from the official files. BANC by `Brain.banc` with all synapse counts. Male and BANC are each
calibrated to FlyWire by the existing wiring-only rule (median over shared cell types of the ratio of mean input
synapses per neuron); the scalars are reported. Same neuron model and parameters in all three.

## Stimuli (a new set, because the old channels do not all exist in BANC)

- Channel = sensory cell type name, with Johnston's-organ types reduced to their zone ('JO-' plus the first letter of
  the subtype). This rule comes from how BANC is annotated, not from any result.
- Candidates: channels with at least 5 neurons per side in all three animals whose FlyWire neurons are all of class
  gustatory or mechanosensory; names containing "unclear" excluded. From the tables: 14 candidates (BM_InOm, BM_MaPa,
  BM_Taste, BM_Vib, BM_vOcci_vPoOr, JO-A, JO-B, JO-C, JO-E, JO-F, LB1e, TPMN2, aPhM1, claw_tpGRN).
- Pilot, library, mixtures: as in the two-animal study, now with six instances (three animals, two sides). A channel
  that trips the guard in any instance is dropped. `xa_common.build_library`, same seed, five folds; with 2 or 3
  channels per fold the multi-channel mixtures differ mainly in their rates.
- All six instances are simulated with the new library, FlyWire and male included; no earlier run is reused.

## Analysis

`scripts/x3_analyze.py`, one animal pair at a time: units, frames, new-channel and known-channel tests, r0, the
ladder r1 to r3, W-diff and its "same wiring" and "permuted types" controls as in `scripts/xa_analyze.py`. Added
learned maps, tuned by leaving channel folds out: `ridge_cf` and `kernel_ridge` (`docs/baselines_results.md` showed
they are the stronger learners). "Best learned" below means the best of these five by median.

## Not testable

An animal pair is reported as not testable, and counts neither for nor against, if fewer than 10 channels survive the
pilot, or more than 25 % of the stimuli trip the guard in one of its instances, or one of its primary directions has
fewer than 500 analysed units.

## Predictions, and what would count against them

For each of the three animal pairs, in its four primary directions (same side, across animals), new channels:

- **T1.** W-diff beats r0: Wilcoxon over stimuli p < 0.01, positive median gain, fold median positive in at least 4
  of 5 folds.
- **T2.** W-diff beats the best learned map: p < 0.01, positive median difference.
- **T3.** Controls: "same wiring" returns r0 within 0.01; "permuted types" is below r0.

What I expect: T1 to T3 hold in FlyWire-male (it is the pair of the main study with coarser Johnston's-organ
channels). In the two pairs with BANC I expect T1 and T3 to hold and am less sure of T2; I expect W-diff to be lower
there than in FlyWire-male in at least three of four directions, because BANC's sparser synapse detection and
incomplete optic lobes make its group wiring a noisier description of the same circuit.

No prediction is made on whether the female-female pair is closer (higher r0) than the female-male pairs: sex and
reconstruction are confounded in every comparison available. The three r0 values are reported.

Consequences, fixed now:
- T1 or T2 failing in a testable pair with BANC: the result is not shown for a second pair of animals; the target
  claim's "several fly brains" is not made, and the document says in which pair and direction it failed.
- T1 or T2 failing in FlyWire-male with the new channels: the main result depends on the fine Johnston's-organ
  channels; reported as such and the claim re-examined.
- T3 failing: the gain is not specific to the target's wiring; reported in the first paragraph.
- All three pairs testable and passing T1 and T2: the "several fly brains" half of the target claim is met for these
  three animals, with the limits above stated next to it.

## What this cannot show

Three animals, three pipelines, one neuron model, touch and taste only. A pass says the result is not a property of
one pair. It does not separate individuality from reconstruction differences; only a reconstruction-only pair
(FlyWire v630 against v783, later in the queue) or a second connectome from one pipeline can do that.
