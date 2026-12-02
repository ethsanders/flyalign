# Plan: a synapse-detection pair on FlyWire v783

Written 2026-12-02, after a structure-only look at the two tables (`results/syndet/inspect.json`, wiring only) and
before any simulation with the second detector. Scripts `scripts/sd_common.py`, `sd_run.py`, `sd_analyze.py`,
`sd_report.py`; output `results/syndet/` and `docs/syndet_results.md`.

## Question

The main result compares two connectomes that differ in animal, sex, imaging, segmentation and synapse detection.
Prior work reports that the synapse detector alone changes model behaviour in a small circuit. On the whole brain and
our stimuli: how large is the difference in simulated activity between two synapse detectors on the same neurons,
compared with the difference between the two connectomes? And does the main result survive a change of detector on
the FlyWire side?

## What had been seen when this was written

`results/syndet/inspect.json` (tables and wiring only; sources in `docs/synapse_detector_pair_sources.md`):

- The model's own FlyWire v783 file is exactly the Buhmann table with no minimum count: 15,091,983 pairs and
  54,492,922 synapses in both, no pair differing. The existing FlyWire simulations are therefore the Buhmann side.
- The Princeton table has 22,285,323 rows and 76,944,499 synapses over 139,116 neurons, of which 138,639 are the
  model's (none of the model's is absent). Between model neurons: 19,770,562 pairs, 76,923,585 synapses.
- Pairs in both tables 13,447,535; in the Princeton table only 6,323,027; in the Buhmann table only 1,644,448. Sum of
  absolute differences in count 29,235,835. Median over neurons of input synapses, Buhmann over Princeton: 0.6914.
- The Princeton table carries one transmitter label per presynaptic neuron. 615 neurons with output in the Princeton
  table have none in the model's file.

No simulation of the Princeton connectome had been run and no activity from it had been seen.

## Building the Princeton connectome

Same rule as the model's own file turns out to follow: rows between the model's 138,639 neurons, autapses dropped,
counts summed over neuropils, every pair kept (no minimum). Every presynaptic neuron keeps the sign it has in the
model's file; the 615 neurons without output there are inhibitory if the Princeton table labels them GABA or
glutamate. Neurons, cell types, sides and stimulated neurons are those of the model's FlyWire. So the two connectomes
differ in synapse counts and in which pairs exist, and in nothing else.

## Brains

- **fwB**: the model's FlyWire v783 (Buhmann synapses), scale 1. Simulations of the official rerun.
- **maleB**: the male brain calibrated to fwB. Simulations of the official rerun.
- **fwP** (primary): Princeton-built, calibrated to fwB by the project's rule (`Brain.calibrate_to`, median over
  shared types of the ratio of mean input synapses), as the male brain is. The calibration rule is a stated condition
  of the main result, so the calibrated build is the primary one.
- **fwP1** (secondary): Princeton-built, scale 1.
- **maleP** (secondary): the male brain calibrated to fwP1.

New simulations: fwP, fwP1, maleP; official stimulus library, both sides, two trials, same model, guard and seeding
rule as the official rerun.

## Analysis

Cell-type groups, eligibility, the primary metric and the channel-set statistic as in the controls study
(`analysis_plan_controls.md`): differences averaged within each distinct channel set, Wilcoxon signed-rank test over
sets; "holds" means median above zero and p < 0.01. Stimuli of a comparison: those tripping the guard in none of its
brains. A comparison in which fewer than half of the 180 stimuli remain is reported as not testable.

- **Check before anything else.** The analysis of fwB and maleB reproduces the controls study (medians of r0, W-diff,
  W-forward and the stimulus-only predictor, four directions, to 1e-4), and the calibration of maleB equals the one
  recorded with the official simulations. If not, nothing else is read.
- **D1.** Detector r0 (fwP against fwB, target fwB) is higher than connectome r0 (maleB against fwB): holds on both
  sides. Reported next to it: the other direction (fwB predicting fwP, and fwB predicting maleB), and both ceilings.
- **D2 (descriptive).** Share of the between-connectome shortfall that the detector alone produces: median of
  (1 - detector r0) / (1 - connectome r0), per side, and relative to the ceiling.
- **D3.** On each side where the median detector r0 is more than 0.02 below the median ceiling: the wiring correction
  between the two builds (W-diff, new-channel test as in the official analysis) beats r0. Holds if it does so in both
  directions (fwP to fwB, fwB to fwP) on every such side. With no such side, D3 is not tested.
- **D4 (the main result with the other detector).** fwP and maleB, four primary directions: W-diff beats r0 and beats
  the best learned map (as K0 of the controls study) in all four. Reported next to it: W-forward and the
  stimulus-only predictor.
- **Secondary.** D1 to D3 with fwP1 in place of fwP; D4 with fwP1 and maleP.

## What each outcome means

- D1 holds: changing the detector on fixed neurons moves simulated activity less than changing connectome does. The
  detector is then not the whole of the difference; imaging, segmentation, animal and sex remain together.
- D1 fails: a detector change alone is as large as the difference between the two connectomes. The paper then says
  the between-connectome difference cannot be told apart from a difference in synapse detection.
- D3 holds: the wiring model also predicts what a change of detector does, which supports reading the main result as
  "wiring differences, whatever their origin, predict activity differences in this model". D3 fails: it does not, and
  the main result is not shown to extend to differences of this kind.
- D4 fails: the main result depends on which detector is used for FlyWire. That changes the claim and is a case for
  stopping and telling Ethan.
- A difference between primary and secondary (calibrated or not) is reported as a dependence on the calibration rule.

## Limits known in advance

Two detectors on one animal; what each detector filters internally is not documented; no minimum synapse count on
either side (the model's own convention), so weak pairs are included; the male brain has its own third detector;
touch and taste stimuli only.
