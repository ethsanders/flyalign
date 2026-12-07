# The two-connectome result on a further stimulus library (seed 20261212): results

Plan: `docs/analysis_plan_replib.md` (frozen before any of this was computed). Written by `scripts/xa_controls_report.py` from `results/replib/s20261212/controls/results.json`. Analysis only, on the simulations in `results/replib/s20261212/`.

Reproduction check (r0, W-diff and W-forward medians equal the official analysis to four decimals): **holds**.

Every test is over distinct channel sets (stimuli that differ only in rates are averaged first). A comparison holds in a direction when the median over channel sets is positive and p < 0.01; a prediction holds when that is so in all four primary directions. Cells show: median difference (p; channel sets better / worse of all); **no** marks a direction where the comparison does not hold.

## Verdicts

|  | question | outcome |
|---|---|---|
| K0 | W-diff beats no correction and the best learned map, at channel-set level | **held** (r0: 4 of 4 directions; best learned: 4 of 4) |
| K1 | the gain needs the target animal's wiring | **held** (against the source's other side: 4 of 4; against a restricted permutation: 4 of 4) |
| K2 | the forward prediction needs the target animal's wiring | **held** (4 of 4) |
| K3 | W-diff beats a predictor that sees only the stimulus and the target's wiring (no prediction made) | **no** (0 of 4) |
| K4 | W-diff beats no correction and the best learned map on units with no direct input from stimulated groups | **held** (r0: 4 of 4; best learned: 4 of 4) |

**K3, by the plan: W-diff does not beat the stimulus-only predictor in all four primary directions. The documents may not say that the source animal's activity is what is translated. The supported statement is that the wiring difference predicts the activity difference on unseen stimuli, given the stimulus. Which wording the claim takes is Ethan's decision.**

## Medians over stimuli (new-channel test)

| source -> target | units | channel sets | r0 | ridge, channel folds | kernel ridge | **W-diff** | W-forward | W-diff, source's other side | W-diff, restricted permutation | W-diff, target's other side | W-forward, source wiring | **S-forward** | S-forward, 11 passes | S-forward, source | S-diff |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | 2256 | 98 | 0.640 | 0.664 | 0.660 | 0.858 | 0.868 | 0.619 | 0.265 | 0.692 | 0.656 | 0.901 | 0.900 | 0.658 | 0.877 |
| FlyWire right -> male right | 1856 | 98 | 0.597 | 0.615 | 0.633 | 0.852 | 0.871 | 0.643 | 0.314 | 0.719 | 0.613 | 0.894 | 0.902 | 0.637 | 0.858 |
| male left -> FlyWire left | 2256 | 98 | 0.640 | 0.675 | 0.647 | 0.908 | 0.897 | 0.631 | 0.323 | 0.839 | 0.642 | 0.905 | 0.902 | 0.649 | 0.887 |
| male right -> FlyWire right | 1856 | 98 | 0.599 | 0.668 | 0.634 | 0.867 | 0.878 | 0.676 | 0.211 | 0.750 | 0.593 | 0.888 | 0.883 | 0.589 | 0.837 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 0.99 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.198 (p = 4e-16; 87 / 5 of 92) | +0.202 (p = 2e-16; 88 / 4 of 92) | +0.185 (p = 8e-18; 98 / 0 of 98) | +0.560 (p = 8e-18; 98 / 0 of 98) | +0.105 (p = 5e-17; 96 / 1 of 97) |
| FlyWire right -> male right | +0.241 (p = 1e-16; 91 / 0 of 91) | +0.182 (p = 8e-17; 91 / 1 of 92) | +0.185 (p = 1e-16; 90 / 2 of 92) | +0.504 (p = 8e-17; 92 / 0 of 92) | +0.086 (p = 5e-13; 81 / 11 of 92) |
| male left -> FlyWire left | +0.156 (p = 1e-10; 79 / 13 of 92) | +0.165 (p = 9e-11; 79 / 13 of 92) | +0.152 (p = 2e-13; 82 / 10 of 92) | +0.476 (p = 9e-17; 90 / 2 of 92) | +0.050 (p = 1e-09; 79 / 13 of 92) |
| male right -> FlyWire right | +0.234 (p = 2e-13; 84 / 7 of 91) | +0.197 (p = 2e-13; 85 / 6 of 91) | +0.166 (p = 8e-12; 89 / 8 of 97) | +0.558 (p = 1e-17; 97 / 0 of 97) | +0.059 (p = 2e-15; 89 / 8 of 97) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.181 (p = 4e-17; 96 / 2 of 98) | -0.004 (p = 0.07; 45 / 53 of 98) **no** | -0.002 (p = 0.03; 41 / 57 of 98) **no** | -0.010 (p = 4e-04; 40 / 58 of 98) **no** | +0.004 (p = 0.1; 60 / 38 of 98) **no** | +0.190 (p = 9e-17; 96 / 2 of 98) | +0.226 (p = 2e-16; 89 / 3 of 92) |
| FlyWire right -> male right | +0.209 (p = 8e-17; 92 / 0 of 92) | -0.018 (p = 5e-07; 27 / 65 of 92) **no** | -0.001 (p = 0.08; 43 / 49 of 92) **no** | -0.038 (p = 3e-10; 17 / 75 of 92) **no** | +0.003 (p = 0.1; 55 / 37 of 92) **no** | +0.226 (p = 8e-17; 92 / 0 of 92) | +0.276 (p = 2e-16; 89 / 2 of 91) |
| male left -> FlyWire left | +0.211 (p = 2e-14; 87 / 5 of 92) | -0.001 (p = 0.03; 46 / 46 of 92) **no** | +0.000 (p = 0.1; 47 / 45 of 92) **no** | +0.003 (p = 0.3; 48 / 44 of 92) **no** | +0.010 (p = 0.001; 69 / 23 of 92) | +0.209 (p = 8e-17; 91 / 1 of 92) | +0.223 (p = 3e-16; 89 / 3 of 92) |
| male right -> FlyWire right | +0.264 (p = 1e-14; 87 / 10 of 97) | -0.024 (p = 6e-04; 34 / 63 of 97) **no** | +0.003 (p = 0.2; 58 / 39 of 97) **no** | -0.021 (p = 0.006; 35 / 62 of 97) **no** | +0.008 (p = 0.004; 67 / 30 of 97) | +0.276 (p = 4e-16; 91 / 6 of 97) | +0.293 (p = 1e-15; 86 / 5 of 91) |

Best learned map per direction: FlyWire left -> male left: ridge_cf; FlyWire right -> male right: kernel_ridge; male left -> FlyWire left: ridge_cf; male right -> FlyWire right: ridge_cf.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 1400 of 2256 | 0.310 | 0.370 (kernel_ridge) | 0.637 | +0.260 (p = 6e-13; 70 / 3 of 73) | +0.184 (p = 3e-13; 78 / 9 of 87) |
| FlyWire right -> male right | 1148 of 1856 | 0.108 | 0.277 (ridge_cf) | 0.553 | +0.264 (p = 1e-13; 73 / 1 of 74) | +0.229 (p = 3e-12; 69 / 11 of 80) |
| male left -> FlyWire left | 1400 of 2256 | 0.309 | 0.562 (r2_gain_per_unit) | 0.799 | +0.358 (p = 3e-13; 67 / 6 of 73) | +0.244 (p = 1e-07; 53 / 20 of 73) |
| male right -> FlyWire right | 1148 of 1856 | 0.104 | 0.482 (ridge_cf) | 0.728 | +0.429 (p = 3e-13; 71 / 3 of 74) | +0.160 (p = 1e-07; 66 / 13 of 79) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 15 of 25 | -0.245 (p = 0.3, 22 channels) | 68 | +0.170 (p = 2e-11; 38 / 1 of 39) |
| FlyWire right -> male right | 12 of 25 | -0.079 (p = 0.7, 20 channels) | 45 | +0.183 (p = 1e-06; 21 / 0 of 21) |
| male left -> FlyWire left | 15 of 25 | +0.359 (p = 0.1, 22 channels) | 68 | +0.135 (p = 2e-05; 34 / 5 of 39) |
| male right -> FlyWire right | 12 of 25 | +0.205 (p = 0.4, 20 channels) | 45 | +0.151 (p = 0.004; 19 / 2 of 21) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
