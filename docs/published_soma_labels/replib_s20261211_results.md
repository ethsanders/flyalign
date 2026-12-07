# The two-connectome result on a further stimulus library (seed 20261211): results

Plan: `docs/analysis_plan_replib.md` (frozen before any of this was computed). Written by `scripts/xa_controls_report.py` from `results/replib/s20261211/controls/results.json`. Analysis only, on the simulations in `results/replib/s20261211/`.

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
| FlyWire left -> male left | 2213 | 98 | 0.669 | 0.675 | 0.672 | 0.866 | 0.886 | 0.681 | 0.282 | 0.701 | 0.698 | 0.909 | 0.873 | 0.697 | 0.893 |
| FlyWire right -> male right | 1658 | 98 | 0.606 | 0.632 | 0.622 | 0.843 | 0.882 | 0.640 | 0.299 | 0.714 | 0.636 | 0.897 | 0.911 | 0.641 | 0.861 |
| male left -> FlyWire left | 2213 | 98 | 0.670 | 0.693 | 0.701 | 0.909 | 0.904 | 0.655 | 0.369 | 0.831 | 0.667 | 0.909 | 0.913 | 0.676 | 0.878 |
| male right -> FlyWire right | 1658 | 98 | 0.606 | 0.629 | 0.619 | 0.874 | 0.902 | 0.710 | 0.240 | 0.793 | 0.620 | 0.898 | 0.901 | 0.608 | 0.862 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 0.99 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.168 (p = 9e-17; 91 / 5 of 96) | +0.166 (p = 3e-17; 94 / 2 of 96) | +0.167 (p = 8e-18; 98 / 0 of 98) | +0.506 (p = 8e-18; 98 / 0 of 98) | +0.108 (p = 1e-15; 93 / 4 of 97) |
| FlyWire right -> male right | +0.194 (p = 3e-16; 94 / 1 of 95) | +0.173 (p = 3e-16; 94 / 1 of 95) | +0.170 (p = 3e-16; 93 / 2 of 95) | +0.468 (p = 3e-17; 95 / 0 of 95) | +0.081 (p = 3e-13; 81 / 14 of 95) |
| male left -> FlyWire left | +0.164 (p = 1e-13; 90 / 6 of 96) | +0.164 (p = 3e-13; 89 / 7 of 96) | +0.203 (p = 6e-15; 90 / 6 of 96) | +0.468 (p = 2e-17; 94 / 2 of 96) | +0.057 (p = 4e-13; 87 / 9 of 96) |
| male right -> FlyWire right | +0.229 (p = 2e-15; 90 / 5 of 95) | +0.216 (p = 2e-15; 90 / 5 of 95) | +0.141 (p = 2e-12; 88 / 10 of 98) | +0.539 (p = 1e-17; 97 / 0 of 97) | +0.059 (p = 5e-14; 89 / 9 of 98) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.162 (p = 9e-18; 96 / 2 of 98) | -0.004 (p = 0.01; 45 / 53 of 98) **no** | -0.003 (p = 2e-04; 32 / 66 of 98) **no** | +0.002 (p = 0.8; 51 / 47 of 98) **no** | +0.002 (p = 0.4; 57 / 41 of 98) **no** | +0.179 (p = 9e-18; 96 / 2 of 98) | +0.228 (p = 1e-16; 91 / 5 of 96) |
| FlyWire right -> male right | +0.221 (p = 3e-17; 95 / 0 of 95) | -0.026 (p = 4e-09; 24 / 71 of 95) **no** | -0.002 (p = 0.08; 38 / 57 of 95) **no** | -0.051 (p = 4e-13; 16 / 79 of 95) **no** | +0.005 (p = 0.005; 61 / 34 of 95) | +0.233 (p = 3e-17; 95 / 0 of 95) | +0.258 (p = 4e-17; 93 / 2 of 95) |
| male left -> FlyWire left | +0.204 (p = 1e-14; 93 / 3 of 96) | -0.006 (p = 0.03; 42 / 54 of 96) **no** | +0.000 (p = 0.4; 51 / 45 of 96) **no** | -0.012 (p = 0.01; 37 / 59 of 96) **no** | +0.008 (p = 3e-05; 67 / 29 of 96) | +0.211 (p = 2e-17; 96 / 0 of 96) | +0.223 (p = 1e-16; 89 / 7 of 96) |
| male right -> FlyWire right | +0.259 (p = 8e-16; 93 / 5 of 98) | -0.016 (p = 2e-04; 33 / 65 of 98) **no** | -0.002 (p = 0.2; 43 / 55 of 98) **no** | -0.012 (p = 7e-04; 32 / 66 of 98) **no** | +0.006 (p = 0.09; 56 / 42 of 98) **no** | +0.284 (p = 5e-17; 94 / 4 of 98) | +0.283 (p = 6e-17; 91 / 4 of 95) |

Best learned map per direction: FlyWire left -> male left: ridge_cf; FlyWire right -> male right: ridge_cf; male left -> FlyWire left: kernel_ridge; male right -> FlyWire right: ridge_cf.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 1370 of 2213 | 0.335 | 0.335 (r1_global_gain) | 0.608 | +0.220 (p = 2e-13; 69 / 4 of 73) | +0.220 (p = 2e-13; 69 / 4 of 73) |
| FlyWire right -> male right | 977 of 1658 | 0.172 | 0.235 (ridge_cf) | 0.627 | +0.254 (p = 1e-12; 66 / 6 of 72) | +0.203 (p = 4e-14; 75 / 6 of 81) |
| male left -> FlyWire left | 1370 of 2213 | 0.296 | 0.476 (r2_gain_per_unit) | 0.834 | +0.296 (p = 9e-13; 71 / 2 of 73) | +0.216 (p = 7e-10; 62 / 11 of 73) |
| male right -> FlyWire right | 977 of 1658 | 0.129 | 0.351 (r2_gain_per_unit) | 0.762 | +0.328 (p = 2e-13; 71 / 1 of 72) | +0.236 (p = 1e-10; 62 / 10 of 72) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 15 of 25 | -0.162 (p = 0.5, 23 channels) | 74 | +0.168 (p = 7e-12; 38 / 0 of 38) |
| FlyWire right -> male right | 12 of 25 | +0.155 (p = 0.5, 22 channels) | 47 | +0.180 (p = 4e-05; 23 / 1 of 24) |
| male left -> FlyWire left | 15 of 25 | +0.243 (p = 0.3, 23 channels) | 74 | +0.125 (p = 3e-07; 35 / 3 of 38) |
| male right -> FlyWire right | 12 of 25 | +0.254 (p = 0.3, 22 channels) | 47 | +0.175 (p = 0.001; 21 / 3 of 24) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
