# Analysis plan: three animals, second attempt (FlyWire female, male CNS, BANC female)

Frozen 2026-12-01, before any simulation under the rules below was looked at. It follows
`docs/analysis_plan_threeanimal.md`, whose first attempt ended "not testable" (`docs/threeanimal_results.md`): with
its published signs and one calibration scalar, BANC ran away ("ignited") for most single-channel stimuli. Deviations
go at the end of `docs/threeanimal2_results.md`.

## Why

Ethan's target claim says "across ... several fly brains". The result so far rests on one pair of animals. BANC is a
second female; to use it, it has to be turned into a network in an operating regime comparable to the other two. This
plan fixes, in advance, a short ordered list of rules for doing that and how one of them is chosen, so that the choice
cannot be made with a translation result in view.

## What has been seen before freezing

- The first attempt's pilot: which single-channel stimuli tripped the guard in which instance, and spike totals
  (`docs/threeanimal_results.md`). No mixture has ever been simulated in BANC and no translation involving BANC has
  been computed.
- Wiring only, no simulation (`scripts/banc_regime_inspect.py`, `results/banc/regime_inspect.json`, exploratory):
  - Of BANC's output synapses that belong to neurons with a cell type named in FlyWire, 7.3 % come from neurons whose
    transmitter sign differs from the sign that cell type has in FlyWire: 4.3 % are excitatory in BANC and inhibitory
    in FlyWire, 3.0 % the reverse. In the male brain the figures are 2.05 %, 0.80 % and 1.25 %; inside FlyWire itself
    1.0 %, 0.3 % and 0.7 %. BANC's signs come from a per-neuron prediction.
  - The inhibitory fraction of a cell type's input is lower than in FlyWire in 74 % of BANC's shared types (median
    0.372 against 0.419) and in 77 % of the male brain's (0.387 against 0.423). The male brain does not ignite, so
    this alone does not explain BANC.
  - Keeping only connections with at least 5 synapses widens the spread of the per-type calibration ratio in BANC
    (interquartile range 1.44 to 2.98 with all connections, 2.61 to 9.01 at 5).
  - 1.7 % of BANC's output synapses come from neurons without a transmitter prediction.
- What each rule below does to the wiring (no simulation; printed by loading the brains under each rule, code at
  commit `34068cc`):

| rule | animal | signs changed | connections | calibration |
|---|---|---|---|---|
| `sign` | male | 7,333 neurons, 1.91 % of synapses (0.75 % made inhibitory, 1.17 % made excitatory) | all | 0.5583 |
| `sign` | BANC | 4,843 neurons, 5.32 % of synapses (3.12 % made inhibitory, 2.20 % made excitatory) | all | 2.0857 |
| `sign_ei` | male | as `sign` | all | excitatory 0.5278, inhibitory 0.6080 |
| `sign_ei` | BANC | as `sign` | all | excitatory 2.0533, inhibitory 2.1102 |
| `sign_ei_t5` | FlyWire | none | 2,700,513 of 15,091,983 | excitatory 1.7609, inhibitory 1.6210 |
| `sign_ei_t5` | male | as `sign` | 5,195,818 of 21,884,935 | excitatory 0.7720, inhibitory 0.8654 |
| `sign_ei_t5` | BANC | as `sign` | 1,013,892 of 7,972,989 | excitatory 4.9303, inhibitory 4.4704 |

- A smoke test of the runner under two of the rules (`sign`, `sign_ei_t5`; two pilot stimuli, BANC left). Outputs were
  written to a temporary folder and deleted unread; only exit codes and run times were looked at (both 0; 29 s and
  28 s). Five unit tests of the rules on synthetic brains pass (`tests/test_regime.py`).

## Regime rules, in this order

Reference in every rule: FlyWire as published and unthresholded, exactly as in all earlier studies.

1. **`sign`.** In the male brain and in BANC, a neuron whose cell type is named in FlyWire takes, on all its outgoing
   synapses, the sign that cell type has in FlyWire (the sign of the majority of the type's output synapses there).
   Neurons of other types keep their own prediction. FlyWire is unchanged. One calibration scalar per animal, as
   before (it does not depend on signs).
   Reason: the transmitter of a cell type is not expected to differ between individuals, so a disagreement between
   datasets is a prediction error, a property of the reconstruction. It is the smallest change and the one the wiring
   inspection points to.
2. **`sign_ei`.** Rule 1, and two calibration scalars per animal in place of one: excitatory synapses are scaled by
   the median over shared cell types of FlyWire's mean excitatory input over the animal's, inhibitory synapses
   likewise. Weights are stored in units of 1/1024 synapse, rounded, so the simulator's exact integer delivery is
   kept. Reason: synapse detection need not be equally sensitive for both kinds of synapse.
3. **`sign_ei_t5`.** Rule 2 on connections with at least 5 synapses, in all three animals, FlyWire included (its two
   scalars bring its thresholded input back to that of the unthresholded FlyWire). Reason: the BANC authors analyse
   their data at this threshold; it is last because the wiring inspection shows it widens the calibration spread.

Limits of the sign rule, known now: cell types are matched by exact name, as in the first attempt. BANC's
automatically assigned optic-lobe types carry the prefix `auto:` and are not matched, so the rule reaches 66,528 of
BANC's 124,943 neurons; neurons with a type named in FlyWire carry 96.5 % of the output synapses of its central brain
and 43 % of those of its optic lobes. In the male brain the rule reaches 138,048 of 146,221 neurons.

**How the rule is chosen.** For rule 1 the pilot of the first plan is run in all six instances (each of the 14
candidate channels alone at 100 Hz, two trials of 0.5 s, the same ignition guard). The rule passes if at least 10 of
the 14 channels trip the guard in none of the six instances. If it passes it is used and no other rule is run. If
not, rule 2 is tried the same way, then rule 3. The decision reads only which runs tripped the guard
(`scripts/x3_rule.py`). If no rule passes: not testable, nothing further is simulated, and no further rule is tried
without a new plan.

## Everything else: as in the first plan

- **Brains and model.** FlyWire, male CNS from the official files, BANC by `Brain.banc`; the same neuron model and
  parameters in all three; the chosen rule applied by `x3_common.apply_rule`.
- **Stimuli.** The 14 candidate channels of the first plan (BM_InOm, BM_MaPa, BM_Taste, BM_Vib, BM_vOcci_vPoOr, JO-A,
  JO-B, JO-C, JO-E, JO-F, LB1e, TPMN2, aPhM1, claw_tpGRN). A channel that trips the guard in any instance under the
  chosen rule is dropped. Library by `xa_common.build_library`, same seed, five folds. All six instances are simulated
  under the chosen rule; no earlier run is reused.
- **Analysis.** `scripts/x3_analyze.py`, one animal pair at a time, unchanged: units, frames, new-channel and
  known-channel tests, r0, the ladder r1 to r3, `ridge_cf`, `kernel_ridge`, W-diff and its "same wiring" and "permuted
  types" controls. "Best learned" is the best of the five learned maps by median.
- **Not testable.** A pair is not testable, and counts neither for nor against, if more than 25 % of the stimuli trip
  the guard in one of its instances, or one of its primary directions has fewer than 500 analysed units.

## Predictions, and what would count against them

For each of the three animal pairs, in its four primary directions (same side, across animals), new channels:

- **T1.** W-diff beats r0: Wilcoxon over stimuli p < 0.01, positive median gain, fold median positive in at least 4
  of 5 folds.
- **T2.** W-diff beats the best learned map: p < 0.01, positive median difference.
- **T3.** Controls: "same wiring" returns r0 within 0.01; "permuted types" is below r0.

What I expect. I am not confident that rule 1 passes the pilot; the sign disagreement is the most visible difference
in the wiring, but the cause of the runaway was never established. If a rule passes: T1 to T3 hold in FlyWire-male;
in the two pairs with BANC T1 and T3 hold and I am less sure of T2; W-diff is lower in the pairs with BANC than in
FlyWire-male in at least three of four directions. No prediction on whether the female-female pair has the higher
r0: sex and reconstruction are confounded in every comparison available.

Consequences, fixed now:

- All three pairs testable and passing T1 and T2 in all four primary directions, T3 holding: the "several fly brains"
  half of the target claim is met for these three animals, stated together with the rule used and the limits below.
- One pair with BANC passes and the other does not: reported as it is, with the pair and directions that failed.
  "Several fly brains" is not claimed; the wording is Ethan's decision.
- T1 or T2 failing in every testable pair with BANC: the result is not shown for a second pair of animals, and the
  claim stays with one pair.
- T1 or T2 failing in FlyWire-male under the chosen rule: the main result depends on the male brain's own signs or
  scalars, or on the fine Johnston's-organ channels. Reported in the first paragraph, the claim is re-examined, and
  Ethan is told before anything else is built on it.
- T3 failing: the gain is not specific to the target's wiring; reported in the first paragraph.
- No rule passes the pilot: not testable. The female-female pair stays open.

## What this cannot show

Three animals, three imaging and reconstruction pipelines, one neuron model, touch and taste only. The rule is a
harmonisation of the reconstructions chosen from a fixed list by a pilot; under the published signs and one scalar
BANC cannot be tested at all, and that has to stand next to any positive result. With signs taken from FlyWire the
animals differ less in their signed wiring than their published tables do, which removes some of what the wiring
correction could have corrected and some of what a learned map would have had to learn. A pass says the result is
not a property of one pair under this harmonisation. It does not separate individuality from reconstruction
differences; only a reconstruction-only pair or a second connectome from one pipeline can do that.

## Compute

One job on two GPUs for the pilots and the mixtures (`bash cluster/submit.sh threeanimal2 sim`, limit 3 h, expected
well under 1 h), one job without GPU for the analysis (`threeanimal2 analyze`). Results in `results/threeanimal2/`.
