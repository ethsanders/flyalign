# Translation between two different animals: results

> **Correction, 2026-12-01, after the cluster check.** The male connectome used for everything below is not identical
> to the official one. Rebuilding it from the official files on the cluster showed 763 of 21,884,935 connections with
> a smaller synapse count here (380 postsynaptic neurons, 4,277 synapses in total; ids, cell types and signs identical).
> Cause: the third-party build divides each neuron's inputs by their total, which erases any factor common to all of
> a neuron's inputs, and `Brain.malecns_prebuilt` cannot restore it. Whether any number below changes is untested;
> `docs/analysis_plan_official_rerun.md` is the frozen plan for the rerun. Until it is done, treat these numbers as
> provisional.
>
> **Outcome of the rerun, 2026-12-01.** Done: `docs/official_rerun_results.md`. On the male brain built from the
> official files no spike count changed in any analysed stimulus, the calibration scalar is the same, and every
> median and verdict below is unchanged. The numbers in this document are superseded by that one as the source to
> cite; they happen to be identical.

Plan: `docs/analysis_plan_crossanimal.md` (frozen in commit 948af73, before the pilot). Every number below is
written by a script from `results/crossanimal/results.json` and `exploratory.json`; regenerate with
`scripts/xa_run.py` (pilot, then mix, four instances), `scripts/xa_library.py`, `scripts/xa_analyze.py`,
`scripts/xa_exploratory.py`.

## What was run

- Two brains in the same LIF model: FlyWire v783 (female) and male CNS v1.0 without the nerve cord
  (146,221 neurons, 21,884,935 connections, 101,216,238 synapses). Male synapse weight multiplied by 0.558, a
  scalar computed from wiring alone before any simulation.
- 26 candidate sensory channels; 1 dropped by the pilot rule (LB1e ignites in the male brain, left side). 25 channels
  in 5 folds, 180 stimuli (50 single-channel, 130 mixtures), 2 trials, 0.5 s, four instances (brain x side).
- Ignition guard tripped in 0 / 0 / 2 / 1 stimuli (FlyWire left, FlyWire right, male left, male right); those are
  excluded from the pairs they affect.
- 6949 cell types have non-sensory neurons on both sides of both brains and no sensory neurons; units are those
  types x (stimulated side, other side) that are active in the pair being compared.

## New channels (no channel of the test stimulus was ever used in fitting)

Median pattern correlation with the target animal. r0 = match by cell type, no correction. r2, r3 = maps learned
from paired activity on other channels. W-diff = correction computed from the two wiring diagrams, no target activity.
(r1, a single global gain, cannot change a correlation and equals r0.)

| source -> target | units | ceiling | r0 | r2 gain/unit | r3 ridge | **W-diff** | W-diff better / worse than r0 | folds positive | channels better / worse (p) |
|---|---|---|---|---|---|---|---|---|---|
| **Across animals, same side (primary)** | | | | | | | | | |
| FlyWire left -> male left | 2273 | 0.993 | 0.677 | 0.626 | 0.594 | **0.874** | 161 / 12 (p = 1e-27) | 5 of 5 | 20 / 3 (1e-05) |
| FlyWire right -> male right | 1631 | 0.989 | 0.591 | 0.598 | 0.418 | **0.841** | 158 / 4 (p = 3e-28) | 5 of 5 | 20 / 1 (2e-06) |
| male left -> FlyWire left | 2273 | 0.993 | 0.683 | 0.555 | 0.585 | **0.908** | 159 / 10 (p = 2e-24) | 5 of 5 | 19 / 4 (0.009) |
| male right -> FlyWire right | 1631 | 0.991 | 0.591 | 0.558 | 0.511 | **0.868** | 153 / 10 (p = 2e-26) | 5 of 5 | 20 / 1 (1e-05) |
| **Across animals, opposite sides (secondary)** | | | | | | | | | |
| FlyWire left -> male right | 1661 | 0.989 | 0.649 | 0.616 | 0.559 | **0.806** | 153 / 11 (p = 2e-25) | 5 of 5 | 18 / 4 (0.0005) |
| FlyWire right -> male left | 2237 | 0.993 | 0.652 | 0.584 | 0.449 | **0.900** | 169 / 0 (p = 2e-29) | 5 of 5 | 23 / 0 (2e-07) |
| male left -> FlyWire right | 2237 | 0.991 | 0.654 | 0.518 | 0.491 | **0.861** | 162 / 7 (p = 5e-28) | 5 of 5 | 21 / 2 (6e-06) |
| male right -> FlyWire left | 1661 | 0.993 | 0.649 | 0.621 | 0.564 | **0.913** | 157 / 7 (p = 1e-24) | 5 of 5 | 21 / 1 (1e-06) |
| **Within one animal, left vs right** | | | | | | | | | |
| FlyWire left -> FlyWire right | 1002 | 0.991 | 0.814 | 0.693 | 0.690 | **0.923** | 152 / 17 (p = 1e-17) | 5 of 5 | 19 / 2 (0.002) |
| FlyWire right -> FlyWire left | 1002 | 0.993 | 0.814 | 0.701 | 0.648 | **0.934** | 160 / 7 (p = 3e-27) | 5 of 5 | 18 / 3 (0.0005) |
| male left -> male right | 2199 | 0.989 | 0.762 | 0.641 | 0.580 | **0.892** | 142 / 20 (p = 9e-21) | 5 of 5 | 19 / 3 (0.004) |
| male right -> male left | 2199 | 0.993 | 0.767 | 0.624 | 0.604 | **0.926** | 160 / 4 (p = 1e-27) | 5 of 5 | 20 / 2 (2e-06) |

## Known channels (reserved mixtures of channels used in fitting)

| source -> target | r0 | r3 ridge | W-diff | W-diff minus r3 (p) |
|---|---|---|---|---|
| FlyWire left -> male left | 0.612 | 0.969 | 0.854 | -0.067 (0.003) |
| FlyWire right -> male right | 0.550 | 0.972 | 0.828 | -0.106 (6e-06) |
| male left -> FlyWire left | 0.610 | 0.984 | 0.902 | -0.051 (0.001) |
| male right -> FlyWire right | 0.545 | 0.973 | 0.885 | -0.083 (0.006) |
| FlyWire left -> FlyWire right | 0.815 | 0.980 | 0.931 | -0.041 (6e-05) |
| FlyWire right -> FlyWire left | 0.814 | 0.985 | 0.947 | -0.022 (0.0001) |
| male left -> male right | 0.732 | 0.970 | 0.910 | -0.061 (0.006) |
| male right -> male left | 0.740 | 0.956 | 0.919 | -0.032 (0.4) |

## Controls and secondary predictors (new channels, across animals, primary pairs)

| source -> target | r0 | same wiring | permuted types | W-diff, 0 extra passes | W-forward | W-diff, calibration = 1 |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 0.677 | 0.677 | 0.479 | 0.845 | 0.880 | 0.794 |
| FlyWire right -> male right | 0.591 | 0.591 | 0.477 | 0.794 | 0.860 | 0.774 |
| male left -> FlyWire left | 0.683 | 0.683 | 0.560 | 0.862 | 0.899 | 0.823 |
| male right -> FlyWire right | 0.591 | 0.591 | 0.431 | 0.798 | 0.886 | 0.736 |

## Predictions against outcome

- **P1, distance: held.** r0 across animals is 0.59 to 0.68; within FlyWire 0.81, within the male 0.76 to 0.77.
- **P2, learned maps do not carry over: held, more strongly than predicted.** On new channels the ridge map (r3)
  is worse than no correction in every pair (0.42 to 0.59 across animals); gain per unit (r2) is worse in all but
  one pair, where it is level with r0 (0.598 against 0.591). On known channels
  the same ridge map reaches 0.97 to 0.98.
- **P3, wiring carries over: held in all four primary directions.** W-diff 0.84 to 0.91 against r0 0.59 to 0.68;
  better in 153 to 161 of about 170 stimuli per direction, positive in 5 of 5 folds in every direction, and
  better than the best learned rung. Channel-level test: 19 to 20 of 21 to 23 channels better, p at most 0.009.
- **P4, controls: held.** Source wiring in place of target wiring returns r0 exactly; permuting cell-type labels
  of the target wiring falls below r0.
- **P5, replication within the male: held.** 0.762 to 0.892 and 0.767 to 0.926.
- The earlier FlyWire left/right result also reproduces on this new stimulus set (0.814 to 0.923 and 0.934).

## What does not favour the wiring method, or limits it

- On channels the learned map has seen, the learned map wins (0.97 against 0.83 to 0.90). Wiring is the better
  tool only for stimuli outside the paired data.
- W-diff stops at 0.84 to 0.91 with a noise ceiling of 0.99. The group-level drive model predicts the *source*
  animal's own activity at only 0.91 to 0.94 (exploratory), so most of the remaining gap is the coarseness of the
  drive model, not something specific to translation.
- W-forward, which ignores the source value of the unit being predicted, does as well as W-diff across animals
  (0.86 to 0.90). So across animals the anchoring on source activity adds little; the information is in the target's
  wiring plus presynaptic activity. This was a secondary predictor; it is reported, not adopted.
- Without the calibration scalar the wiring correction is weaker (0.74 to 0.82) though still above r0. The scalar
  matters, and it is one number chosen by a rule, not a fit; a referee will ask for its sensitivity curve.
- Both brains run in the same neuron model, and the correction is computed from the same wiring that generates the
  activity. The result is about what wiring differences do in this model. It is not evidence about real activity.
- The two datasets differ by individual, sex, imaging method and reconstruction pipeline at once (see arXiv 2610.29205
  on reconstruction differences in the compass circuit). This study cannot say which of these the correction is fixing.
- The male connectome used here was recovered from a third-party build of the official release, not from the
  official files; `cluster/malecns_from_official.py` is the check, not yet run. (Since run: 763 connections differ;
  the rerun from the official files is `docs/official_rerun_results.md`.)

## Exploratory (decided after seeing the results above)

Size versus pattern. Share of the W-diff gain kept when the target wiring differs from the source only in the total
output of each sensory group (size only), or only in everything else (pattern only):

| source -> target | r0 | W-diff | size only | pattern only | share: size | share: pattern | drive model on source itself |
|---|---|---|---|---|---|---|---|
| FlyWire left -> FlyWire right | 0.813 | 0.921 | 0.855 | 0.878 | 0.39 | 0.60 | 0.919 |
| FlyWire left -> male left | 0.679 | 0.874 | 0.716 | 0.800 | 0.19 | 0.62 | 0.919 |
| FlyWire right -> FlyWire left | 0.812 | 0.933 | 0.883 | 0.876 | 0.59 | 0.53 | 0.912 |
| FlyWire right -> male right | 0.591 | 0.840 | 0.634 | 0.776 | 0.17 | 0.74 | 0.913 |
| male left -> FlyWire left | 0.678 | 0.907 | 0.741 | 0.839 | 0.27 | 0.70 | 0.937 |
| male left -> male right | 0.761 | 0.894 | 0.791 | 0.830 | 0.22 | 0.52 | 0.938 |
| male right -> FlyWire right | 0.591 | 0.867 | 0.608 | 0.835 | 0.06 | 0.89 | 0.928 |
| male right -> male left | 0.768 | 0.926 | 0.835 | 0.851 | 0.42 | 0.52 | 0.929 |

Across animals the correction is mostly about the pattern of wiring (62 to 89 % of the gain), not about the two
animals having different numbers of sensory neurons (6 to 27 %). Medians here are taken over all analysed stimuli
without the noise-ceiling filter, so they differ from the main table in the third decimal.

Units that are a single neuron per side versus larger groups (in `results.json`, `exploratory_unit_split`): W-diff
improves both in every pair; across animals the multi-neuron groups start much lower (r0 0.29 to 0.41) and end at
0.82 to 0.85.

## Deviations from the plan

- The plan said the candidate list had 26 channels; it did. One was dropped by the pilot rule, as planned.
- P2 was stated relative to "the best learned rung". Because a global gain cannot change a correlation, the best
  learned rung on new channels is r1 = r0 in most pairs, which makes "W-diff beats the best learned rung" the same
  test as "W-diff beats r0" there. Reported as is; the informative comparison is with r2 and r3.
- Channel-level tests have 21 to 23 channels, not 25: channels whose single-channel stimuli give an undefined
  correlation (no active unit varies) or tripped the guard drop out.
- No other deviations.
