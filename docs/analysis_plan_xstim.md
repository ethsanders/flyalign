# Analysis plan: stimulation across animals

Frozen 2026-12-01, before any stimulation was simulated across animals, with one exception stated here: a smoke test
of the runner (four stimuli, one pair, the five conditions at dose 1) was run to see that the code executes. Its
outputs were deleted unread; only the exit code and the run time were looked at (exit 0, 39 s). The preparation
step (`scripts/xs_prepare.py`: units, target patterns, predictions; no simulation) had been run and reproduces the
medians of the main analysis without its ceiling filter. Code: `scripts/xs_prepare.py`, `xs_run.py`,
`xs_analyze.py` (which applies X1 to X3), `xs_report.py`. Deviations go at the end of `docs/xstim_results.md`.

## Question

Can additive drive, chosen from the two wiring diagrams and the source animal's response, with no activity of the
stimulated animal, make the stimulated animal respond to a stimulus the way the source animal does? In both
directions (male driven towards female, female towards male), on stimulus channels never used in fitting, and judged
on cells that are **not** stimulated.

The earlier rung (`docs/stress_stim_results.md`) did this between the two halves of FlyWire, in one direction, read
out on all units, with one untuned dose, and its "oracle" overshot. This plan fixes those four points.

## Setup

- Brains, stimuli, input spike trains, units, folds: the two-animal study on the male brain from the official files
  (`results/crossanimal_official/`). Pairs: the four primary directions. In a pair "A to B", A is the source and B is
  stimulated; the target pattern is A's trial-mean response x to the same stimulus on its own side.
- Wanted change per unit: x minus a prediction of B's unstimulated response. The prediction for a stimulus of fold f
  comes from fitting on the other four folds, as in the new-channel test.
- Actuator, as before: a constant addition to the synaptic variable g of every non-sensory neuron of a (cell type,
  side) group of B, on every time step. A wanted change of D Hz becomes D / a extra reference-synapse events per
  second, a being the slope of the transfer function fitted on the source animal for that fold, capped at 10,000 in
  size; the per-step addition is dose x (D / a) x w_syn x dt.
- Groups stimulated: the 20 units with the largest absolute wanted change, per stimulus.
- 0.5 s, 2 trials, GPU runner, same ignition guard. A stimulus that trips the guard under stimulation, or in the
  unstimulated run of either animal, is excluded from that comparison and counted.

## Conditions

1. No stimulation (existing runs).
2. **Wiring-chosen**: prediction = W-diff. Uses no activity of B.
3. Control, wrong places: the drive values of condition 2 applied to as many units drawn at random (seeded per
   stimulus) from the units active in fitting. Same cost, wrong places.
4. Control, wrong target: the drive pattern condition 2 computes for a different stimulus of the same fold (a seeded
   derangement within the fold), applied during this stimulus. Right kind of pattern, wrong stimulus.
5. Control, wrong wiring: prediction = W-diff computed with the cell-type labels of B's wiring permuted (the
   "permuted" control of the main study, seed 11).
6. Oracle: prediction = B's measured unstimulated response. Uses B's activity; shown as a reference for what the
   actuator can do, not as an upper bound.

A "same wiring" control (B's wiring replaced by A's in the prediction) is degenerate here and is not run: the
prediction then equals x, the wanted change is zero and nothing is stimulated. That is stated instead of run.

## Dose rule, fixed in advance

Every condition is simulated at doses 0.25, 0.5, 1 and 2. For test fold f, the dose of the wiring-chosen condition is
the one with the highest median outcome on a calibration set: 12 non-reserved stimuli from the other four folds
(three per fold, the first three in the library's order that trip no guard). The three controls use that same dose.
The oracle gets its own dose by the same rule. Calibration uses B's stimulated responses on channels of the fitting
folds only; no response to a test-fold channel enters the choice. This is the one place where activity of B is used,
and it is used to set one number per fold.

## Outcome

Per stimulus: correlation across units between B's response (each trial) and the target x, averaged over B's trials.
**Primary: computed on the analysed units that are not stimulated in any condition for that stimulus** (the same set
for all conditions, so comparisons are paired on identical units). Secondary: on all analysed units. Ceiling:
correlation between A's two trials on the same units. Cost: neurons stimulated and summed absolute drive.

## Predictions, and what would count against them

In each of the four directions, on the primary outcome, test stimuli pooled over folds, paired Wilcoxon over stimuli:

- **X1.** Wiring-chosen stimulation improves on no stimulation (p < 0.01, positive median change).
- **X2.** Wiring-chosen beats each of the three controls (p < 0.01, positive median difference).
- **X3.** None of the three controls improves on no stimulation (no control has p < 0.01 with a positive median change).

I hold X1 with moderate confidence and less than for the translation result: the readout is restricted to cells that
receive no drive, so any gain has to travel through the stimulated animal's own wiring, and a uniform drive per cell
type is crude. No prediction is made about the oracle relative to the wiring-chosen condition; the earlier rung got
that wrong.

Consequences, fixed now:
- X1 failing in a direction: no stimulation claim is made for that direction; if it fails in all four, the paper says
  that wiring-derived translation did not turn into wiring-derived control with this actuator.
- X2 or X3 failing: the improvement is not specific to the wiring-chosen pattern, and the result is reported as
  unspecific stimulation, not as control derived from wiring.
- Whatever the outcome, the secondary outcome (all units) is reported next to the primary, and a gain that appears
  only on all units is described as a gain on the stimulated cells themselves.

## What this cannot show

The actuator adds current to every neuron of a cell type at once, which no experiment can do today. Both animals are
simulated in one neuron model. The result is about what the wiring correction implies inside the model.
