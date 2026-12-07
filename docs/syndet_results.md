# A synapse-detection pair on FlyWire v783 (Buhmann against Princeton synapses): results

Plan: `docs/analysis_plan_syndet.md` (frozen before any simulation with the second detector). Written by `scripts/sd_report.py` from `results/syndet/results.json` and `results/syndet/inspect.json`. The Buhmann side and its male brain are the simulations of the official rerun.

## The two connectomes

Same 138,639 neurons, cell types, sides, signs and stimulated neurons. Buhmann (the model's own file): 15,091,983 pairs, 54,492,922 synapses. Princeton, built by the same rule: 19,770,562 pairs, 76,923,585 synapses. Pairs in both 13,447,535; sum of absolute differences in count 29,235,835. Signs: 138,001 presynaptic neurons take the sign of the model's file, 615 the Princeton transmitter label (for the first group the label agrees with the model's sign in 98.4 % of neurons).

Weight scales: Princeton build calibrated to the Buhmann one 0.7284; male calibrated to Buhmann FlyWire 0.5583; male calibrated to the Princeton build at scale 1 0.7720.

| simulation | weight scale | stimuli tripping the guard (of 180) | spikes |
|---|---|---|---|
| fwB_left | 1.0000 | 0 | 1,411,913 |
| fwB_right | 1.0000 | 0 | 1,236,349 |
| fwP1_left | 1.0000 | 5 | 4,188,366 |
| fwP1_right | 1.0000 | 5 | 3,987,270 |
| maleP_left | 0.7720 | 43 | 4,983,984 |
| maleP_right | 0.7720 | 17 | 3,585,464 |
| fwP_left | 0.7284 | 0 | 1,658,898 |
| fwP_right | 0.7284 | 0 | 1,530,360 |
| maleB_left | 0.5583 | 2 | 1,273,104 |
| maleB_right | 0.5583 | 1 | 1,147,878 |

## Check before anything else: held

The analysis of the Buhmann FlyWire and its male brain reproduces the controls study: True. The calibrations computed here equal those the simulations were run with: True.

## Primary: Princeton build calibrated to the Buhmann one

**D1 (a change of detector moves simulated activity less than a change of connectome): held.**

| side | units | stimuli (channel sets) | Buhmann trial against trial | **Princeton against Buhmann** | **male against Buhmann** | detector minus connectome, over channel sets | share of the shortfall (D2) | relative to the ceiling |
|---|---|---|---|---|---|---|---|---|
| left | 2435 | 178 (97) | 0.993 | **0.925** | **0.693** | +0.189 (p = 1e-14; 89 / 6 of 95) | 0.292 | 0.252 |
| right | 1838 | 179 (98) | 0.991 | **0.848** | **0.634** | +0.233 (p = 5e-14; 83 / 10 of 93) | 0.408 | 0.361 |

All values are pattern correlations without any correction (r0), predicting the Buhmann FlyWire; medians over stimuli. "Share of the shortfall" is (1 - detector) / (1 - connectome), median over stimuli.

Other direction (predicting the Princeton build, or the male brain, from the Buhmann FlyWire): left: Princeton 0.925 (its own trial against trial 0.993), male 0.692, difference +0.191 (p = 1e-14; 89 / 6 of 95); right: Princeton 0.849 (its own trial against trial 0.993), male 0.628, difference +0.230 (p = 4e-14; 83 / 10 of 93).

**D3 (the wiring correction predicts what the change of detector does): held.** left (tested): Princeton to Buhmann W-diff 0.937, difference from r0 +0.018 (p = 4e-07; 76 / 19 of 95); Buhmann to Princeton W-diff 0.956, difference from r0 +0.034 (p = 2e-14; 91 / 4 of 95); right (tested): Princeton to Buhmann W-diff 0.888, difference from r0 +0.018 (p = 8e-07; 73 / 23 of 96); Buhmann to Princeton W-diff 0.940, difference from r0 +0.078 (p = 2e-17; 96 / 0 of 96).

**D4 (the main result with the Princeton build on the FlyWire side): held.**

| direction | units | stimuli | no correction (r0) | best learned map | **W-diff** | W-forward | stimulus-only | W-diff minus r0, over channel sets | W-diff minus best learned |
|---|---|---|---|---|---|---|---|---|---|
| FlyWire (Princeton, calibrated) left -> male left | 2413 | 178 | 0.751 | 0.751 (r1_global_gain) | **0.833** | 0.869 | 0.885 | +0.096 (p = 8e-16; 88 / 9 of 97) | +0.096 (p = 8e-16; 88 / 9 of 97) |
| male left -> FlyWire (Princeton, calibrated) left | 2413 | 178 | 0.750 | 0.778 (ridge_cf) | **0.923** | 0.914 | 0.913 | +0.170 (p = 8e-16; 93 / 4 of 97) | +0.150 (p = 2e-15; 93 / 4 of 97) |
| FlyWire (Princeton, calibrated) right -> male right | 1815 | 179 | 0.630 | 0.658 (kernel_ridge) | **0.759** | 0.807 | 0.857 | +0.111 (p = 1e-15; 88 / 6 of 94) | +0.089 (p = 1e-11; 79 / 15 of 94) |
| male right -> FlyWire (Princeton, calibrated) right | 1815 | 179 | 0.628 | 0.647 (ridge_cf) | **0.902** | 0.904 | 0.900 | +0.263 (p = 1e-16; 90 / 4 of 94) | +0.249 (p = 1e-16; 90 / 4 of 94) |

## Secondary: Princeton build at scale 1 (male calibrated to it for D4)

**D1 (a change of detector moves simulated activity less than a change of connectome): DID NOT HOLD.**

| side | units | stimuli (channel sets) | Buhmann trial against trial | **Princeton against Buhmann** | **male against Buhmann** | detector minus connectome, over channel sets | share of the shortfall (D2) | relative to the ceiling |
|---|---|---|---|---|---|---|---|---|
| left | 4134 | 173 (94) | 0.994 | **0.737** | **0.697** | +0.004 (p = 0.8; 47 / 45 of 92) | 1.011 | 1.034 |
| right | 4002 | 174 (95) | 0.991 | **0.640** | **0.642** | -0.004 (p = 1; 44 / 46 of 90) | 1.055 | 1.063 |

All values are pattern correlations without any correction (r0), predicting the Buhmann FlyWire; medians over stimuli. "Share of the shortfall" is (1 - detector) / (1 - connectome), median over stimuli.

Other direction (predicting the Princeton build, or the male brain, from the Buhmann FlyWire): left: Princeton 0.735 (its own trial against trial 0.982), male 0.699, difference +0.003 (p = 0.9; 48 / 44 of 92); right: Princeton 0.639 (its own trial against trial 0.983), male 0.636, difference -0.007 (p = 1; 43 / 47 of 90).

**D3 (the wiring correction predicts what the change of detector does): DID NOT HOLD.** left (tested): Princeton to Buhmann W-diff 0.748, difference from r0 +0.008 (p = 0.06; 60 / 32 of 92); Buhmann to Princeton W-diff 0.858, difference from r0 +0.070 (p = 4e-15; 89 / 3 of 92); right (tested): Princeton to Buhmann W-diff 0.628, difference from r0 -0.007 (p = 0.03; 37 / 56 of 93); Buhmann to Princeton W-diff 0.834, difference from r0 +0.119 (p = 2e-16; 88 / 5 of 93).

**D4 (the main result with the Princeton build on the FlyWire side): DID NOT HOLD.**

| direction | units | stimuli | no correction (r0) | best learned map | **W-diff** | W-forward | stimulus-only | W-diff minus r0, over channel sets | W-diff minus best learned |
|---|---|---|---|---|---|---|---|---|---|
| FlyWire (Princeton, scale 1) left -> male (calibrated to Princeton) left | 5244 | 134 | 0.546 | 0.592 (ridge_cf) | **0.651** | 0.672 | 0.804 | +0.084 (p = 5e-10; 66 / 10 of 76) | +0.036 (p = 0.02; 48 / 28 of 76) |
| male (calibrated to Princeton) left -> FlyWire (Princeton, scale 1) left | 5244 | 134 | 0.544 | 0.671 (ridge_cf) | **0.758** | 0.804 | 0.831 | +0.138 (p = 2e-13; 75 / 1 of 76) | +0.084 (p = 0.006; 53 / 23 of 76) |
| FlyWire (Princeton, scale 1) right -> male (calibrated to Princeton) right | 5373 | 159 | 0.482 | 0.571 (ridge_cf) | **0.570** | 0.555 | 0.716 | +0.051 (p = 8e-12; 72 / 12 of 84) | +0.020 (p = 0.4; 46 / 38 of 84) |
| male (calibrated to Princeton) right -> FlyWire (Princeton, scale 1) right | 5373 | 159 | 0.492 | 0.634 (ridge_cf) | **0.767** | 0.797 | 0.798 | +0.173 (p = 9e-14; 77 / 7 of 84) | +0.132 (p = 0.02; 58 / 26 of 84) |

## For comparison: the main result with the Buhmann FlyWire (the controls study, recomputed here)

| direction | units | stimuli | no correction (r0) | best learned map | **W-diff** | W-forward | stimulus-only | W-diff minus r0, over channel sets | W-diff minus best learned |
|---|---|---|---|---|---|---|---|---|---|
| FlyWire (Buhmann) left -> male left | 2260 | 178 | 0.691 | 0.694 (ridge_cf) | **0.881** | 0.880 | 0.898 | +0.155 (p = 3e-15; 85 / 10 of 95) | +0.145 (p = 1e-15; 88 / 7 of 95) |
| male left -> FlyWire (Buhmann) left | 2260 | 178 | 0.696 | 0.729 (kernel_ridge) | **0.910** | 0.899 | 0.906 | +0.163 (p = 5e-13; 87 / 8 of 95) | +0.150 (p = 8e-13; 87 / 8 of 95) |
| FlyWire (Buhmann) right -> male right | 1619 | 179 | 0.633 | 0.676 (kernel_ridge) | **0.846** | 0.861 | 0.890 | +0.172 (p = 7e-17; 92 / 1 of 93) | +0.165 (p = 1e-16; 90 / 4 of 94) |
| male right -> FlyWire (Buhmann) right | 1619 | 179 | 0.635 | 0.635 (r1_global_gain) | **0.878** | 0.887 | 0.891 | +0.195 (p = 4e-15; 85 / 8 of 93) | +0.195 (p = 4e-15; 85 / 8 of 93) |

## By the plan

- D1 held: changing the synapse detector on fixed neurons moves simulated activity less than changing connectome does. The detector is not the whole of the between-connectome difference; imaging, segmentation, animal and sex remain together.
- D3 held: the wiring model also predicts what a change of detector does.
- D4 held: the main result does not depend on which of the two detectors is used for FlyWire.
- Secondary (no calibration): D1 DID NOT HOLD, D3 DID NOT HOLD, D4 DID NOT HOLD. This differs from the primary analysis: a dependence on the calibration rule.

## Limits

- Two detectors on one animal; what each detector filters internally is not documented.
- No minimum synapse count on either side (the convention of the model's own file), so weak pairs are included.
- The male brain has its own, third detector.
- Touch and taste stimuli, the same library as the official rerun.

## Deviations from the plan

- None.
