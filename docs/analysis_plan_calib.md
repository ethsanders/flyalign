# Plan: how the main result depends on the male brain's weight scale

Written 2026-12-02, before any of these simulations. Scripts: `scripts/gpu_run.py` (unchanged, option `--w-mult`),
`scripts/xa_analyze.py` and `scripts/xa_controls.py` (unchanged), `scripts/cs_report.py`, `cluster/job_calib.sbatch`.
Output `results/calib/` and `docs/calib_results.md`.

## Question

The main result is stated with a condition: the male brain's synaptic weights are scaled by one number fixed from
wiring alone (0.558, the median ratio of mean input synapses over shared cell types). How much does the result depend
on that number? Two readings:

- **Informed.** The male brain is simulated at a different scale and the wiring model is told the scale in use. This
  asks whether the result holds only near one operating point of the male brain.
- **Nominal.** The male brain is simulated at a different scale and the wiring model keeps the calibrated scale.
  This asks what a calibration error costs.

## What had been seen when this was written

The mismatch study (`docs/mismatch_results.md`, variant B; numbers from that first run, verdicts confirmed in the
official rerun): with the male weights
multiplied by 1.25 and the membrane time constant changed together, nominal reading, W-diff still beat no correction
in all four primary directions but fell from 0.84 to 0.91 down to 0.62 to 0.73, and 14 to 23 % of stimuli tripped
the ignition guard. No simulation with the weight scale changed alone has been run.

## Simulations

The male brain (official files) with its calibrated weight scale multiplied by 0.5, 0.7, 0.85, 1.2, 1.4 and 2.0;
official stimulus library, both sides, two trials, same model, guard and seeding rule as the official rerun. FlyWire
is not rerun. Twelve simulations.

## Analysis

For each multiplier and each reading, the main analysis and the controls analysis unchanged (four primary
directions, new-channel test, channel-set statistic; "holds" means median above zero and p < 0.01). In the informed
reading the male group wiring is multiplied by the same factor as the simulation (`FLYALIGN_MALE_WMULT`); in the
nominal reading it is not. A multiplier is testable in a reading if at least 90 of the 180 stimuli remain in every
direction after the guard.

- **C1 (informed).** W-diff beats no correction in all four directions at every testable multiplier among 0.7, 0.85,
  1.2 and 1.4, with at least three of them testable.
- **C2 (nominal).** With the scale wrong by 15 or 20 % (multipliers 0.85 and 1.2), both testable, W-diff still beats
  no correction in all four directions.
- **Reported without prediction:** the whole curve at all six multipliers in both readings: guard trips, r0, W-diff,
  the stimulus-only predictor, the comparison with the best learned map, and whether the true target's wiring still
  beats the source's other side (K1a).

## What each outcome means

- C1 holds: the result does not need the male brain at exactly the calibrated scale, as long as the wiring model is
  given the scale in use. The condition in the claim becomes "with the weight scale known", not "at one scale".
- C1 fails: the result holds only near one operating point. The claim says so.
- C2 holds: a calibration error of this size does not remove the result. C2 fails: the calibration rule is a sharp
  condition and is stated as one.
- Where a multiplier is not testable because the male brain ignites, that is reported as the edge of the regime in
  which the model can be read at all, not as evidence about the wiring model.

## Cost

Twelve simulations of a few minutes each on one GPU; twelve analyses on CPU, six at a time.

## Limits known in advance

One number of one brain is varied. Touch and taste stimuli only. The analysis of a multiplier may fail outright if
almost every stimulus trips the guard; such a multiplier is marked as failed and the others are reported.
