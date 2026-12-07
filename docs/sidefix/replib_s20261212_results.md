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
| FlyWire left -> male left | 2244 | 98 | 0.671 | 0.673 | 0.672 | 0.868 | 0.869 | 0.683 | 0.265 | 0.698 | 0.703 | 0.901 | 0.900 | 0.696 | 0.878 |
| FlyWire right -> male right | 1844 | 98 | 0.629 | 0.626 | 0.687 | 0.870 | 0.870 | 0.673 | 0.329 | 0.723 | 0.660 | 0.894 | 0.902 | 0.696 | 0.865 |
| male left -> FlyWire left | 2244 | 98 | 0.670 | 0.691 | 0.676 | 0.906 | 0.895 | 0.681 | 0.343 | 0.837 | 0.680 | 0.902 | 0.900 | 0.699 | 0.886 |
| male right -> FlyWire right | 1844 | 98 | 0.630 | 0.669 | 0.664 | 0.873 | 0.878 | 0.705 | 0.245 | 0.750 | 0.636 | 0.889 | 0.883 | 0.631 | 0.839 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 0.99 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.171 (p = 9e-16; 85 / 7 of 92) | +0.183 (p = 2e-16; 88 / 4 of 92) | +0.165 (p = 9e-18; 97 / 1 of 98) | +0.562 (p = 8e-18; 98 / 0 of 98) | +0.116 (p = 3e-17; 96 / 1 of 97) |
| FlyWire right -> male right | +0.188 (p = 1e-16; 91 / 0 of 91) | +0.172 (p = 8e-17; 91 / 1 of 92) | +0.160 (p = 1e-16; 90 / 2 of 92) | +0.478 (p = 8e-17; 92 / 0 of 92) | +0.087 (p = 1e-12; 79 / 13 of 92) |
| male left -> FlyWire left | +0.146 (p = 7e-10; 79 / 13 of 92) | +0.148 (p = 3e-10; 79 / 13 of 92) | +0.147 (p = 4e-13; 82 / 10 of 92) | +0.461 (p = 9e-17; 90 / 2 of 92) | +0.051 (p = 1e-09; 79 / 13 of 92) |
| male right -> FlyWire right | +0.214 (p = 4e-13; 84 / 7 of 91) | +0.183 (p = 2e-13; 84 / 7 of 91) | +0.152 (p = 2e-11; 89 / 8 of 97) | +0.523 (p = 1e-17; 97 / 0 of 97) | +0.063 (p = 2e-15; 89 / 8 of 97) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.152 (p = 6e-17; 95 / 3 of 98) | -0.005 (p = 0.1; 46 / 52 of 98) **no** | -0.002 (p = 0.02; 40 / 58 of 98) **no** | -0.008 (p = 0.001; 41 / 57 of 98) **no** | +0.004 (p = 0.08; 61 / 37 of 98) **no** | +0.178 (p = 1e-16; 95 / 3 of 98) | +0.200 (p = 1e-15; 87 / 5 of 92) |
| FlyWire right -> male right | +0.190 (p = 8e-17; 92 / 0 of 92) | -0.015 (p = 1e-05; 29 / 63 of 92) **no** | -0.000 (p = 0.1; 44 / 48 of 92) **no** | -0.032 (p = 1e-09; 17 / 75 of 92) **no** | +0.003 (p = 0.06; 54 / 38 of 92) **no** | +0.208 (p = 8e-17; 92 / 0 of 92) | +0.257 (p = 2e-16; 88 / 3 of 91) |
| male left -> FlyWire left | +0.173 (p = 5e-14; 86 / 6 of 92) | -0.001 (p = 0.07; 45 / 47 of 92) **no** | +0.001 (p = 0.1; 47 / 45 of 92) **no** | +0.005 (p = 0.5; 51 / 41 of 92) **no** | +0.009 (p = 0.001; 69 / 23 of 92) | +0.199 (p = 8e-17; 91 / 1 of 92) | +0.208 (p = 2e-15; 87 / 5 of 92) |
| male right -> FlyWire right | +0.243 (p = 2e-14; 87 / 10 of 97) | -0.024 (p = 0.002; 37 / 60 of 97) **no** | +0.002 (p = 0.3; 57 / 40 of 97) **no** | -0.014 (p = 0.02; 38 / 59 of 97) **no** | +0.011 (p = 9e-04; 68 / 29 of 97) | +0.258 (p = 5e-16; 91 / 6 of 97) | +0.278 (p = 1e-15; 86 / 5 of 91) |

Best learned map per direction: FlyWire left -> male left: ridge_cf; FlyWire right -> male right: kernel_ridge; male left -> FlyWire left: ridge_cf; male right -> FlyWire right: ridge_cf.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 1400 of 2244 | 0.314 | 0.373 (kernel_ridge) | 0.639 | +0.260 (p = 6e-13; 70 / 3 of 73) | +0.178 (p = 4e-13; 78 / 9 of 87) |
| FlyWire right -> male right | 1148 of 1844 | 0.111 | 0.281 (ridge_cf) | 0.560 | +0.279 (p = 9e-14; 73 / 1 of 74) | +0.246 (p = 6e-10; 67 / 13 of 80) |
| male left -> FlyWire left | 1400 of 2244 | 0.313 | 0.491 (r2_gain_per_unit) | 0.801 | +0.358 (p = 3e-13; 67 / 6 of 73) | +0.246 (p = 3e-08; 54 / 19 of 73) |
| male right -> FlyWire right | 1148 of 1844 | 0.110 | 0.410 (kernel_ridge) | 0.729 | +0.389 (p = 2e-13; 71 / 3 of 74) | +0.180 (p = 8e-10; 67 / 15 of 82) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 15 of 25 | -0.355 (p = 0.1, 22 channels) | 68 | +0.170 (p = 2e-11; 38 / 1 of 39) |
| FlyWire right -> male right | 12 of 25 | -0.175 (p = 0.5, 20 channels) | 45 | +0.164 (p = 1e-06; 21 / 0 of 21) |
| male left -> FlyWire left | 15 of 25 | +0.220 (p = 0.3, 22 channels) | 68 | +0.134 (p = 2e-05; 34 / 5 of 39) |
| male right -> FlyWire right | 12 of 25 | +0.196 (p = 0.4, 20 channels) | 45 | +0.168 (p = 0.004; 19 / 2 of 21) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
