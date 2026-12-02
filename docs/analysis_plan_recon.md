# Plan: a reconstruction-only pair (FlyWire v630 against v783)

Written 2026-12-02, before the v630 simulation and the analysis are run. Scripts `scripts/rc_run.py`,
`scripts/rc_analyze.py`, `scripts/rc_report.py`; output `results/recon/` and `docs/recon_results.md`.

## Question

The claim is about two connectomes that differ in animal, sex, imaging and reconstruction at once. How large is the
difference in simulated activity between two reconstruction states of the *same* animal, compared with the difference
between the two animals? FlyWire v630 and v783 are the same brain and the same synapse detection at two stages of
proofreading.

**What this pair can and cannot bound.** Proofreading only. Prior work (`docs/related_work_closest.md`) reports that
the large reconstruction effect comes from the synapse detector, not from proofreading, and that v630 and v783 are
nearly identical at one motor neuron. So the expected result here is "small", and it does not settle the reviewer's
question. A pair of synapse tables on the same neurons is the stronger test and is being looked into separately.

## What had been seen when this was written

`results/recon/inspect.json` (wiring and annotations only): v630 has 127,400 neurons, v783 138,639; 106,220 IDs are
in both; between those neurons the two versions' synapses differ by 293,907 of about 30.1 million. Cell types exist
for v783 IDs only, so the 21,180 v630 neurons whose ID later changed carry no type here (105,259 typed in v630
against 137,147). Of the 25 channels of the official library, one (LB1c) has too few typed neurons in v630; the
others have the same or nearly the same neurons. No v630 simulation has been run.

## Simulation

FlyWire v630 from the Shiu et al. files, same model and parameters, weight scale 1 (same synapse detection as v783).
The official stimulus library (`results/crossanimal_official/library.json`), both sides, two trials, same seeding
rule; mixtures that contain LB1c are left out. The v783 and male simulations are those of the official rerun.

## Analysis

Units and groups as in the official analysis (cell types eligible in FlyWire v783 and the male brain), further
restricted to types with readout neurons on both sides in v630. Stimuli: those run in v630 and tripping the guard in
none of the three brains on that side. For each side and stimulus, pattern correlation over these units (the primary
metric), without any correction (r0):

- **recon**: v630 against v783. Because edited neurons have no type in v630, a v630 group is the mean over the
  neurons that kept their ID; the v783 group is the mean over all its neurons. This counts the typing gap as part of
  the reconstruction difference, which works against the prediction.
- **recon, matched neurons**: both versions restricted to the neurons whose ID is in both. Reported as secondary.
- **animal**: male against v783, same units and stimuli.
- **ceiling**: v783 trial against trial.

Statistic as in the controls study: differences averaged within each distinct channel set, Wilcoxon signed-rank test
over channel sets, per side.

- **R1.** recon r0 is higher than animal r0 (target v783): median difference positive and p < 0.01 on both sides.
- **R2 (descriptive).** The share of the between-animal shortfall that proofreading alone produces: median of
  (1 - recon r0) / (1 - animal r0), per side, and the same with the ceiling in place of 1.
- **R3 (no prediction).** The wiring correction from v630 to v783 against r0, new-channel test as in the official
  analysis. If recon r0 is already at the ceiling there is nothing to predict.

## What each outcome means

- R1 holds: differences between two proofreading states of one brain change simulated activity less than the
  difference between the two connectomes does. That removes proofreading stage as an explanation; it does not remove
  synapse detection or imaging.
- R1 fails: proofreading differences alone are as large as the difference between the two connectomes in this model.
  The claim can then speak only of connectome datasets, and that is said wherever it is stated.
- Either way the documents keep saying "connectomes" or "connectome datasets", not "animals" or "individuals", until
  a pair that isolates synapse detection has been run.
