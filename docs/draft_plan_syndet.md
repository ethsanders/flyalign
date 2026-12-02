# DRAFT, NOT FROZEN. Plan: a synapse-detection pair on FlyWire v783

Drafted 2026-12-02 before either table has been obtained or opened. It becomes `analysis_plan_syndet.md` and is
frozen after a structure-only look at the two files (rows, neuron coverage, columns) and before any simulation. The
items marked **to fix** are settled by that look and by nothing else.

## Question

The main result compares two connectomes that differ in animal, sex, imaging, segmentation and synapse detection.
Prior work reports that the synapse detector alone changes model behaviour in a small circuit. On the whole brain and
our stimuli: how large is the difference in simulated activity between two synapse detectors on the same neurons,
compared with the difference between the two connectomes? And does the main result survive a change of detector on
the FlyWire side?

## Data (`docs/synapse_detector_pair_sources.md`)

Two tables of synapse counts per pair and neuropil on FlyWire v783 IDs, one per detector (Buhmann; Princeton).

## Building the two connectomes

One rule for both tables:

1. Keep rows whose two neurons are both in the model's neuron list (`Completeness_783.csv`); drop autapses.
2. Sum synapse counts over neuropils per pair.
3. Keep pairs with at least T synapses. **To fix:** T is the value (among 1, 3, 5) at which the Buhmann table best
   reproduces the pairs of the shipped `Connectivity_783.parquet`; the same T is then used on the Princeton table.
4. Sign: every presynaptic neuron keeps the sign it has in the shipped file, in both connectomes. Neurons with no
   output in the shipped file: **to fix** (the majority transmitter in the Buhmann table, used for both).

So the two connectomes differ in synapse counts and in which pairs pass the threshold, and in nothing else: same
neurons, same cell types, same sides, same signs, same stimulated neurons.

Weight scale. Primary: the Princeton connectome is calibrated to the Buhmann one by the project's rule
(`Brain.calibrate_to`, median ratio of mean input synapses over shared types), as the male brain is. Secondary: no
calibration (scale 1).

## Simulations

Buhmann-built and Princeton-built FlyWire (both scales), and the male brain calibrated to the Princeton-built
FlyWire; official stimulus library, both sides, two trials, same model, guard and seeding rule as the official rerun.
Expected cost: minutes on one GPU.

## Analysis

Units, eligibility, metric and the channel-set statistic as in the controls study (`analysis_plan_controls.md`).
Stimuli: those tripping the guard in no brain compared.

- **S0 (sanity, must pass before anything else is read).** Buhmann-built against the shipped v783 simulation: r0
  within 0.02 of the shipped file's trial-to-trial ceiling on both sides. If not, stop and find out why.
- **D1.** Detector r0 (Princeton-built against Buhmann-built) is higher than connectome r0 (male against
  Buhmann-built), target Buhmann-built: median difference over channel sets positive and p < 0.01, both sides.
- **D2 (descriptive).** Share of the between-connectome shortfall that the detector alone produces: median of
  (1 - detector r0) / (1 - connectome r0), per side, and relative to the ceiling.
- **D3.** If detector r0 is more than 0.02 below the ceiling: the wiring correction between the two builds (W-diff,
  both directions, new-channel test) beats r0 at the channel-set level on both sides. If it is not, D3 is not
  tested.
- **D4 (the main result with the other detector).** FlyWire Princeton-built and the male brain, four primary
  directions: W-diff beats r0 at the channel-set level in all four, as K0 of the controls study.
- Each of D1 to D4 is also reported with the uncalibrated Princeton build, as secondary.

## What each outcome means

- D1 holds: changing the detector on fixed neurons moves simulated activity less than changing connectome does. The
  detector is then not the whole of the difference; imaging, segmentation, animal and sex remain together.
- D1 fails: a detector change alone is as large as the difference between the two connectomes. The paper then says
  the between-connectome difference cannot be told apart from a difference in synapse detection.
- D3 holds: the wiring model also predicts what a change of detector does, which supports reading the main result as
  "wiring differences, whatever their origin, predict activity differences in this model".
- D4 fails: the main result depends on which detector is used for FlyWire. That changes the claim and is a case for
  stopping and telling Ethan.

## Limits known in advance

Two detectors on one animal; what each detector filters internally is not documented; the male brain has its own
third detector; touch and taste stimuli only.
