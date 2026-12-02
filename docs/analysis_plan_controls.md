# Plan: controls for the two-animal result (FlyWire and male CNS)

Written 2026-12-02, before any of these analyses is run. Analysis only: it reads the simulations of the official
rerun (`results/crossanimal_official/`, plan `docs/analysis_plan_official_rerun.md`); nothing is simulated.
Script `scripts/xa_controls.py`, report `scripts/xa_controls_report.py`, output `results/controls/` and
`docs/controls_results.md`.

## Why

An independent audit of the analysis code (`docs/audit_2026-12-02.md`) found no leakage, and four gaps:
the two existing controls cannot fail; nothing shows what the source animal's activity adds beyond the stimulus; the
score may rest on units one synapse from the stimulated neurons; the p-values count rate variants of one channel set
as independent. Each is a question a reviewer would ask. This plan fixes the analyses that answer them.

## What had been seen when this was written

Every result of the official rerun, including: W-diff 0.841 to 0.908 against r0 0.591 to 0.683 in the four primary
directions; W-forward 0.860 to 0.899, as good as W-diff; "same wiring" equal to r0; "permuted types" 0.431 to 0.560;
the channel-level test of W-diff against r0 (p from 2e-6 to 0.009); the exploratory size-versus-pattern split. None
of the predictors or restrictions defined below has been computed, in whole or in part.

## Common settings

As in `scripts/xa_analyze.py` unless stated: the same brains, calibration, units, frames, folds, ignition exclusion,
transfer function fitted on the source animal on fitting stimuli only, new-channel test (one fold of channels left
out in turn), primary metric. Primary directions: the four across animals on the same side.

**Statistic, for every comparison in this plan.** The per-stimulus difference between two predictors is averaged
within each distinct channel set (the stimuli that share fold and channels and differ only in rates). The test is a
Wilcoxon signed-rank test over channel sets. A comparison **holds** in a direction when the median over channel sets
is positive and p < 0.01; a prediction holds when its comparison holds in all four primary directions. The four
directions reuse four simulated instances of one pair of animals and are not independent; they are reported
separately and never pooled.

**Check that the script reproduces the official analysis:** its r0 and W-diff medians per direction must equal those
in `results/crossanimal_official/results.json` to four decimals. If not, nothing is reported until the cause is found.

## K0. The headline at channel-set level

W-diff against r0, and W-diff against the best learned map among the ladder (r1 to r3), `ridge_cf` and
`kernel_ridge` (tuned by leaving channel folds out, as in the three-animal study). "Best" is chosen by test median,
which favours the learned maps. Expectation: both hold.

## K1. Does the gain need the target animal's wiring? (replaces "same wiring" and "permuted types")

W-diff with the true target wiring against W-diff given, in place of the target's wiring:
- **(a) the source animal's other side**, mirrored into the frame. A real brain's wiring, but not the target's.
- **(b) a restricted permutation of the target's wiring**: eligible non-sensory types are permuted among themselves;
  sensory and ineligible types stay in place (seed 11).
- (c) the target animal's other side, mirrored. Reported without a prediction: the right animal, wrong side.

Prediction K1: true target beats (a), and beats (b). If (a) is not beaten, the gain does not come from what differs
between the animals.

## K2. Does the forward prediction need the target animal's wiring?

W-forward with the target's wiring against W-forward with the source's own wiring (the model's reconstruction of the
source's activity, scored against the target). Prediction K2: the target's wiring wins. If it does not, the forward
predictors beat r0 by replacing measured activity with model output, not by using the target.

## K3. What does the source animal's activity add beyond the stimulus?

**S-forward**, a predictor that never sees the source's activity on the test stimuli. Input: the nominal stimulus as
delivered to the target (for each stimulated channel, rate times the number of stimulated neurons of that type and
side in the target, divided by the group's size), times one gain; the target's wiring; the same transfer function as
W-diff. The gain is fitted on the source animal's fitting stimuli (measured rate of stimulated groups against
nominal, through the origin). Stimulated groups are held at that rate; every other group starts at zero and is set
to the transfer function of its drive on each pass; three drive computations, as W-forward. Read out on the units.

- K3 compares W-diff against S-forward. **No prediction.** I expect the difference to be small, because W-forward
  already matches W-diff and the source's sensory activity is close to the stimulus.
- Also reported: W-forward against S-forward; S-forward with eleven drive computations; S-forward with the source's
  wiring and stimulated set; and S-diff, the source's activity plus the difference between the two S-forward
  predictions.

Consequence, fixed now: if W-diff does not beat S-forward in all four primary directions, the documents may not say
that the source's activity is what is translated. The supported statement is then that the wiring difference
predicts the activity difference on unseen stimuli, given the stimulus. Which wording the claim takes is Ethan's
decision. If W-diff does beat S-forward, the size of the difference is stated next to it.

## K4. Does the result hold away from the stimulated neurons?

Units restricted to cell types that receive no direct synapse from any stimulated group of the library, in either
animal of the direction. Scores of r0, the best learned map and W-diff are recomputed on these units (predictors
are not refitted). Not testable if fewer than 200 such units. Prediction K4: W-diff beats r0 and the best learned
map on these units.

## K5. Unequal numbers of stimulated neurons

For each channel and direction, the ratio of stimulated neurons in source and target. Reported: Spearman correlation
across channels between the gain of W-diff over r0 (single-channel stimuli) and the absolute log ratio; and K0's
comparison of W-diff with r0 restricted to stimuli whose channels all have a ratio between 0.8 and 1.25. No
prediction. If W-diff does not beat r0 on the matched stimuli (or fewer than eight channel sets remain), a
simulation with equalised numbers is planned next.

## What each outcome means

- K0 fails: the headline does not survive the stricter statistic. The claim is re-examined and Ethan is told.
- K1 or K2 fails: the gain is not tied to the target's wiring. The claim is re-examined and Ethan is told.
- K3: see above; wording only, either way.
- K4 fails or is not testable: the result is stated as holding for units next to the stimulated neurons, and no
  further.
- All of K0, K1, K2 and K4 hold: the two-animal result stands with real controls in place of the two that could not
  fail.

Everything is reported, whichever way it comes out. Anything computed beyond this plan is labelled post hoc.
