# A reconstruction-only pair (FlyWire v630 against v783): results

Plan: `docs/analysis_plan_recon.md` (frozen before the v630 simulation). Written by `scripts/rc_report.py` from `results/recon/results.json`. The v783 and male simulations are those of the official rerun.

Neurons: v630 127,400, v783 138,639, 106,220 IDs in both. Eligible cell types: 5,556 (of 6,949 in the official analysis; the rest have no typed readout neuron on both sides in v630).

**R1 (the two proofreading states differ less in simulated activity than the two connectomes do): held.**

| side | units | stimuli (channel sets) | v783 trial against trial | **v630 against v783** | the same, neurons with the same ID only | **male against v783** | v630 minus male, over channel sets | share of the shortfall (R2) | relative to the ceiling |
|---|---|---|---|---|---|---|---|---|---|
| left | 1390 | 169 (91) | 0.993 | **0.993** | 0.994 | **0.709** | +0.271 (p = 4e-16; 88 / 0 of 88) | 0.026 | 0.000 |
| right | 936 | 169 (91) | 0.991 | **0.992** | 0.992 | **0.659** | +0.332 (p = 1e-15; 85 / 1 of 86) | 0.030 | 0.001 |

All values are pattern correlations without any correction (r0), predicting v783; medians over stimuli. "Share of the shortfall" is (1 - recon) / (1 - animal), median over stimuli.

Other direction (predicting v630 or the male brain from v783): left: v630 0.992, male 0.711, difference +0.268 (p = 4e-16; 88 / 0 of 88); right: v630 0.990, male 0.658, difference +0.331 (p = 1e-15; 85 / 1 of 86).

R3 (no prediction), the wiring correction from v630 to v783 against no correction: left: W-diff 0.993, difference +0.000 (p = 0.2; 50 / 37 of 88); right: W-diff 0.991, difference +0.000 (p = 0.1; 53 / 34 of 89). The v630 group wiring leaves out the neurons that have no cell type there, so this is not a fair use of the correction.

Stimuli: left: 11 not run in v630 (they contain LB1c), guard tripped in v630 0, v783 0, male 2; right: 11 not run in v630 (they contain LB1c), guard tripped in v630 0, v783 0, male 1.

## By the plan

- R1 held: differences between two proofreading states of one brain change simulated activity less than the difference between the two connectomes does. Proofreading stage is removed as an explanation; synapse detection and imaging are not.
- The documents keep saying "connectomes" or "connectome datasets", not "animals", until a pair that isolates synapse detection has been run.

## Limits

- Same synapse detection in both versions; this bounds proofreading only.
- 21,180 v630 neurons have no cell type here because annotations exist for v783 IDs only; a v630 group is the mean over the neurons that kept their ID. That counts against R1.
- Touch and taste stimuli, the same library as the official rerun.

## Deviations from the plan

- None.
