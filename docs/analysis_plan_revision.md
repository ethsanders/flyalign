# Analysis plan: revision analyses answering the cold review (R1 to R4)

**FROZEN 2026-12-08**, before any of these quantities is computed. Analysis only, on the main study's existing
simulations (`results/crossanimal_official`, male side rule `wiring_matched`). Script: `scripts/rv_analyze.py`, output
`results/revision/results.json`, report `docs/revision_results.md` written by `scripts/rv_report.py`. Prompted by
`docs/review_cold_2026-12-08.md` (M1, M2, M3, M4). Same four primary directions, folds, eligible units, analysed
stimuli, transfer-function fit and stimulus-only model (`s_forward`, as in `scripts/sd_analyze.py`) as the controls
study.

## Validity check (must pass before anything else is read)

Recomputed medians of no correction (`r0`), W-diff, W-forward and S-forward equal those of
`results/controls/results.json` to 1e-4 in all four directions. If not, nothing else is reported and the cause is
found first.

## R1. Within-connectome reference (review M1)

Per direction (source A, target B), on held-out folds, with the stimulus-only reduction
`s_forward(nom, S, n, theta, a, gain, 2)`:

- **S-fwd within source:** parameters fitted on A's fitting folds (as now), A's own wiring and nominal input, scored
  against A's own trials.
- **S-fwd within target:** parameters (theta, a, gain) fitted on B's fitting folds from B's activity, B's wiring and
  input, scored against B's trials. The best this reduction does on B.
- **S-fwd across (as published):** parameters from A, B's wiring and input, scored against B.
- **S-fwd, source wiring, scored on target:** the within-source prediction (A's wiring and input) scored against B:
  what the reduction predicts if the wiring difference is ignored.
- Transfer loss = within target minus across, per stimulus.

Predictions:
- **R1a.** The transfer loss is small: its median over stimuli is below 0.03 in all four directions.
- **R1b.** Across beats source wiring scored on target (the target's wiring is what makes the prediction right) in all
  four directions, by the channel-level test of R3 (median > 0, p < 0.01).

Framing rule, fixed now: if R1a and R1b hold, the paper's title and abstract describe the result as a cell-type
reduction of the model that, fitted on one connectome, transfers to the other with little loss, and the other
connectome's wiring is what makes its prediction right. If R1a fails, the transfer loss is reported as a result. If
R1b fails in any direction, Ethan is told (HANDOFF section 8) before the paper is changed.

## R2. Linear baseline (review M2)

`linear_k`: the same iteration as `s_forward` without the threshold (theta = 0, no rectification of the propagated
drive; slope by least squares on A's fitting folds), k = 0, 1, 2 extra passes, scored against B. Prediction **R2**:
S-forward scores above `linear_2` in all four directions (channel-level test). Descriptive otherwise.

## R3. Channel-level inference (review M3)

For every per-stimulus difference D used in the main study's headline comparisons (W-diff minus r0, W-diff minus the
main study's best learned map, W-diff minus S-forward) and in R1 and R2: channel score = mean of D over the analysed
held-out stimuli that contain the channel (a mixture counts for each of its channels). Test: Wilcoxon signed-rank
(two-sided) over channels; holds when the median is above 0 and p < 0.01; bootstrap 95 % interval of the median over
channels (10,000 resamples, seed 20261208). Reported next to the existing channel-set and single-channel tests; in the
revised paper this becomes the primary inference for these comparisons. Verdicts of the earlier plans are not changed
by it; where they differ, both are reported.

## R4. Where the prediction is right (review M4); descriptive, no predictions

- **Distance.** Hop distance of each unit from the stimulated groups (nominal input > 0) in B's group wiring, by
  breadth-first search, under two edge definitions fixed now: (i) any nonzero connection; (ii) connections whose
  absolute weight per postsynaptic neuron, |S_ij| / n_j, is at or above the median over nonzero connections. Bins 1,
  2, 3, >= 4 (stimulated units themselves are excluded). Per stimulus and bin, the correlation of r0, W-diff and
  S-fwd across with B's trials over the units in the bin, when the bin holds at least 10 units active in A or B on
  that stimulus; medians over stimuli, with the number of stimuli and active units per bin.
- **Per unit.** Changing units: |B mean - A mean| >= 5 Hz on that stimulus. For W-diff, the fraction of changing
  units whose predicted change (prediction minus A) has the sign of the actual change (chance 0.5), and the precision
  of the 20 units with the largest predicted |change| against the 20 with the largest actual |change| (chance 20 / U).
- **Rank metric.** Spearman correlation of r0 and W-diff against B's trial mean (a) over all analysed units, (b) over
  units non-zero in the prediction or in B, with the fraction of units tied at zero; to explain the reversal reported
  in the metrics study.

## What this does not do

No new simulations (the edge-presence versus weight split of review M5 needs its own plan). No change to earlier
verdicts. The channel-level test reduces but does not remove dependence (mixtures share channels; folds share fits).
