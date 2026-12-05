# Analysis plan: predicted change against simulated change

Frozen before any of this is computed on the real target activity. Analysis only, on the simulations of the official
rerun (`results/crossanimal_official`); no new simulation. Script: `scripts/xa_change.py`; report:
`scripts/xa_change_report.py`; job: `cluster/job_change.sbatch`.

## Why

The working title says that wiring differences predict activity differences. Every test so far scores a predicted
target pattern against the simulated target pattern. A prediction can score well that way without predicting the
difference between the connectomes, because the two patterns are already correlated at 0.59 to 0.68 (no correction).
Two independent checks of the draft raised this, together with two further points taken up here: the channel sets
used as the unit of the tests share channels, and no predictor without fitted parameters has been tried.

## What is computed

Loading, units, folds, the transfer function and its fit, and the W-diff predictor are those of
`scripts/xa_controls.py`. Four primary directions (between connectomes, same side). Test stimuli are those of the
held-out fold; ignited stimuli are excluded as before.

**Change score.** Each stimulus has two trials in the source and two in the target. For source trial h the predictor
is given that trial alone; its predicted change is its prediction minus that trial. The score is a partial
correlation given the source: over units, the correlation between the predicted change with source trial h regressed
out (least squares, with intercept, per stimulus) and the target activity of trial k with the other source trial,
1 - h, regressed out, averaged over the four combinations of h and k. Fits (transfer function, learned maps,
stimulus gain) are made on the fitting folds with trial-averaged activity, as in the main analysis.

**Why not the plain correlation with target minus source.** That was the first version of the score. The dry run
(below) showed that "minus the source activity", a predictor with no information about the target, scores 0.63 to
0.77 on it even when the target responses belong to other stimuli, because target minus source contains minus the
source. The plain score is still reported, labelled descriptive, with that predictor next to it.

**Predicted changes scored.**

| name | predicted change |
|---|---|
| W-diff | W-diff prediction with the target's wiring (two extra passes) minus the source trial |
| W-diff, no extra passes | the same with zero extra passes |
| other wiring | W-diff given the wiring of the source's other side as if it were the target's |
| difference in summed input | summed signed input per neuron under the target's wiring minus under the source's wiring, from the source trial; no transfer function, no fitted parameter |
| the same, other wiring | with the wiring of the source's other side |
| stimulus-only change | stimulus-only forward model with the target's wiring minus the same with the source's wiring; uses no simulated activity of the test stimulus |
| stimulus-only minus source | stimulus-only forward model of the target minus the source trial |
| learned gain per unit, learned ridge map | the two learned maps of `flyalign.translate` (frozen grids) minus the source trial |
| towards zero | minus the source trial: every unit moves towards zero in proportion to its activity (plain score only; its partial score is undefined) |

**Ceiling.** The same score between target trial 0 (source trial h regressed out) and target trial 1 (source trial
1 - h regressed out), averaged over h. Reported, not divided out.

**Specificity to the stimulus.** For W-diff, the predicted change for a test stimulus is also scored against the
target responses to every other test stimulus of the same fold with a different channel set, with the source held
fixed: the same source trial of the first stimulus is regressed out of those responses. Only the target response differs between the matched and the mismatched scores. The specificity
value of a stimulus is the share of its mismatched scores that lie below its matched score (ties count one half),
minus one half: zero when the matched response is no better placed than any other, at most one half. A share is
used, not the matched score minus the mean mismatched score, because the second dry run showed that mismatched
scores are skewed (most near zero, a few large), so that the mean of many sits above a typical single one and the
difference is negative when nothing is there. That difference is still reported as descriptive.

## Tests

A comparison holds in a direction when it holds at **both** levels: over distinct channel sets (per-stimulus values
averaged within a `(fold, channels)` set, as in the earlier plans) and over single channels (stimuli of one channel
only, averaged per channel). At each level the median must be positive with Wilcoxon signed-rank p < 0.01. The
single-channel level is added because channel sets share channels.

## Predictions

- **C1.** The W-diff change score is above zero in all four directions. (A difference between the connectomes that is
  the same for every stimulus counts here; C3 asks for more.)
- **C2.** The W-diff change score is higher with the target's wiring than with the wiring of the source's other side,
  in all four directions.
- **C3.** The specificity value of W-diff is above zero in all four directions.

No prediction is made for the other rows (W-diff against the difference in summed input, against the stimulus-only
change, against the learned maps, against zero extra passes; W-diff against "towards zero" on the plain score; the difference in summed input
above zero and against the other wiring). They are reported as descriptive, with the same two-level statistics.

## What each outcome means

- C1 fails: "wiring differences predict activity differences" is not supported. The title and claim are reworded to
  predicting the other connectome's activity, and the failure is reported in the paper.
- C1 holds, C2 fails: the predicted change is not shown to need the target's wiring; the claim about change is
  narrowed to that.
- C1 holds, C3 fails: the predicted change is not shown to be specific to the stimulus; it is described as a pattern
  common to stimuli.
- If the difference in summed input, which has no fitted parameter, scores as well as W-diff, the paper says that
  the transfer function adds nothing to predicting the change.
- If the stimulus-only change scores as well as or better than W-diff, the paper says, as it already does for the
  level score, that the source's simulated activity is not needed.

## Reproduction check

With trial-averaged source activity the script recomputes the level scores of no correction and W-diff. Their
medians must equal `results/controls/results.json` to four decimals in all four directions. If not, nothing is
reported until the cause is found.

## Dry run

`--dry` reassigns the target responses to other stimuli (one fixed permutation), so that no real score exists. It is
run before this plan is frozen to check that the script runs end to end. What it showed is recorded in the next
section.

## Limits known in advance

One pair of connectomes, four simulated instances, 25 touch and taste channels; directions are not independent;
channels of one fold share a fit. Two trials per stimulus, so the simulated change is noisy. Regressing the source out removes
only its linear part; C2 and C3 compare predictors or targets that share whatever remains. The learned maps are the frozen-grid ones, not those of the widened-grid study.
