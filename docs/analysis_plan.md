# Analysis plan: correction ladder between mirror twins (frozen before the mixture runs)

Written 2026-12-01, committed before any mixture stimulus was simulated. What had been seen at that
point: the single-channel hemisphere comparison (`results/twins/twin_results.json`, median
across-hemisphere pattern correlation 0.82) and the ignition pilot. Nothing below was tuned on
mixture data. Deviations from this plan are listed at the end of the results, not edited in here.

## Question

Given the same stimulus on the left and on the right of one brain (FlyWire v783, Shiu et al. LIF
model, unchanged parameters), how much of the difference between the two responses is removed by
corrections of increasing complexity, on stimuli the correction never saw?

## Stimuli

- Channels: the gustatory and mechanosensory cell types of `Annotations.sensory_library(5)` that did
  not ignite on either side in `twin_run.py` (4 trials x 1 s at 100 Hz).
- 10 channels are held out at random (seed 20261201) and never appear in training mixtures.
- A mixture = k channels drawn without replacement, k uniform in {2, 3, 4, 5}, each with its own drive
  rate uniform in [20, 100] Hz. The left version drives the left-side neurons of those channels, the
  right version the right-side neurons.
- Sets: 240 training mixtures and 60 test-A mixtures from the 41 remaining channels ("new combinations
  of known channels"); 60 test-B mixtures from the 10 held-out channels only, k uniform in {1, 2, 3}
  ("unknown channels").
- Each (mixture, side) is simulated for 0.5 s, 2 trials with independent Poisson input.
- Ignition guard as in `twin_run.py`. Ignition is recorded as an outcome. A mixture that ignites on
  either side in any trial is excluded from all pattern analyses, and the counts are reported per set.

## Readout

Spike counts over the full 0.5 s, non-sensory neurons only, averaged within (cell type, side) groups
and expressed in the stimulus-centred frame [stimulated side | other side], in Hz. Units = all groups
that are active in at least one analysed sample (training or test, either twin).

## Task

Twin A = left stimulation, twin B = right stimulation. Predict B's response to a mixture from A's
trial-averaged response to the same mixture. The reverse direction (B to A) is reported as a
replication.

## Ladder (each rung fitted on training mixtures only)

0. Anatomical matching: prediction = A's response.
1. Global gain: one scalar for all units and stimuli (least squares).
2. Gain per unit: g_j = (sum x_j y_j + lam) / (sum x_j^2 + lam), i.e. ridge-shrunk towards 1; units
   never active in training keep g = 1.
3. Ridge map anchored at identity: prediction = x + x W, W fitted by ridge on the residual y - x.
4. Reduced-rank version of rung 3 (rank chosen with lam by the inner validation).

Hyper-parameters (lam over 10^-2 ... 10^4 times the mean feature variance, rank over {1, 2, 5, 10, 20,
50}) are chosen by 5-fold cross-validation over training mixtures, maximising the primary metric.

Also reported, not part of the ladder: an oracle per-stimulus gain (upper bound for a pure scale
correction; uses the test response itself) and plain ridge not anchored at identity.

## Metrics

- Primary: per test mixture, Pearson correlation across units between the prediction and each of B's
  two single trials, averaged over the two; summarised as the median over test mixtures and as the
  median of the per-mixture ratio to the noise ceiling.
- Noise ceiling: per mixture, correlation between B's two trials.
- Secondary: pooled R^2 over all units and test mixtures (sensitive to gain); the primary metric on
  log(1 + rate).
- Uncertainty: bootstrap over test mixtures (2,000 resamples), 95% interval of the median. Rungs are
  compared with rung 0 by a paired Wilcoxon signed-rank test over test mixtures.

## Controls

- Shuffled pairing: rungs 1 to 4 refitted after permuting which B response goes with which A response
  in training.
- Shuffled cell-type matching for rung 0: units of B permuted.
- Direction swapped (B to A).

## Expectations stated in advance

- H1: rungs 2 to 4 beat rung 0 on test-A.
- H2: the gain on test-B is smaller than on test-A, because held-out channels drive units the
  training mixtures never activated.
- H3: no rung closes the gap to the noise ceiling.

Any outcome is reported. If H1 fails, that is the result.

## Not covered by this plan

Stimulation rungs (open and closed loop), synthetic individuals drawn from the measured left-right
distribution, proofreading-version and between-animal comparisons. Each gets its own plan.
