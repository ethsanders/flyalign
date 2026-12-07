# The two-connectome result on a further stimulus library (seed 20261213): results

Plan: `docs/analysis_plan_replib.md` (frozen before any of this was computed). Written by `scripts/xa_controls_report.py` from `results/replib/s20261213/controls/results.json`. Analysis only, on the simulations in `results/replib/s20261213/`.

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
| FlyWire left -> male left | 2267 | 97 | 0.656 | 0.671 | 0.672 | 0.864 | 0.887 | 0.650 | 0.267 | 0.711 | 0.715 | 0.904 | 0.865 | 0.703 | 0.882 |
| FlyWire right -> male right | 1748 | 97 | 0.612 | 0.642 | 0.670 | 0.868 | 0.885 | 0.619 | 0.353 | 0.773 | 0.634 | 0.889 | 0.905 | 0.650 | 0.866 |
| male left -> FlyWire left | 2267 | 97 | 0.656 | 0.650 | 0.682 | 0.902 | 0.907 | 0.630 | 0.404 | 0.833 | 0.654 | 0.910 | 0.909 | 0.658 | 0.875 |
| male right -> FlyWire right | 1748 | 97 | 0.614 | 0.666 | 0.627 | 0.882 | 0.892 | 0.689 | 0.218 | 0.795 | 0.629 | 0.898 | 0.899 | 0.627 | 0.852 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 1.00 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.170 (p = 2e-14; 87 / 8 of 95) | +0.155 (p = 3e-14; 88 / 9 of 97) | +0.190 (p = 1e-17; 97 / 0 of 97) | +0.487 (p = 1e-17; 97 / 0 of 97) | +0.101 (p = 4e-16; 94 / 3 of 97) |
| FlyWire right -> male right | +0.229 (p = 6e-17; 92 / 1 of 93) | +0.212 (p = 2e-16; 88 / 5 of 93) | +0.167 (p = 6e-17; 92 / 1 of 93) | +0.479 (p = 6e-17; 93 / 0 of 93) | +0.068 (p = 1e-13; 83 / 10 of 93) |
| male left -> FlyWire left | +0.150 (p = 2e-11; 84 / 11 of 95) | +0.147 (p = 2e-11; 85 / 10 of 95) | +0.192 (p = 2e-12; 86 / 9 of 95) | +0.407 (p = 3e-17; 94 / 1 of 95) | +0.044 (p = 2e-14; 86 / 9 of 95) |
| male right -> FlyWire right | +0.230 (p = 2e-14; 88 / 5 of 93) | +0.207 (p = 2e-14; 88 / 5 of 93) | +0.157 (p = 9e-11; 85 / 12 of 97) | +0.565 (p = 1e-17; 96 / 1 of 97) | +0.059 (p = 2e-14; 92 / 5 of 97) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.144 (p = 2e-17; 96 / 0 of 96) | -0.011 (p = 7e-04; 36 / 61 of 97) **no** | -0.005 (p = 1e-04; 31 / 66 of 97) **no** | -0.008 (p = 0.8; 44 / 53 of 97) **no** | +0.006 (p = 0.04; 62 / 35 of 97) **no** | +0.181 (p = 2e-17; 96 / 0 of 96) | +0.223 (p = 3e-16; 90 / 5 of 95) |
| FlyWire right -> male right | +0.252 (p = 6e-17; 93 / 0 of 93) | -0.013 (p = 2e-05; 32 / 61 of 93) **no** | -0.001 (p = 0.4; 40 / 53 of 93) **no** | -0.033 (p = 2e-10; 20 / 73 of 93) **no** | +0.007 (p = 0.008; 62 / 31 of 93) | +0.240 (p = 6e-17; 93 / 0 of 93) | +0.250 (p = 1e-16; 91 / 2 of 93) |
| male left -> FlyWire left | +0.164 (p = 5e-12; 87 / 8 of 95) | -0.007 (p = 0.004; 37 / 58 of 95) **no** | +0.002 (p = 0.2; 54 / 41 of 95) **no** | -0.008 (p = 0.006; 36 / 59 of 95) **no** | +0.009 (p = 0.001; 68 / 27 of 95) | +0.191 (p = 3e-17; 95 / 0 of 95) | +0.214 (p = 3e-16; 92 / 3 of 95) |
| male right -> FlyWire right | +0.250 (p = 1e-14; 92 / 5 of 97) | -0.017 (p = 6e-05; 32 / 65 of 97) **no** | -0.001 (p = 0.4; 45 / 52 of 97) **no** | -0.014 (p = 4e-04; 30 / 67 of 97) **no** | +0.004 (p = 0.09; 57 / 40 of 97) **no** | +0.292 (p = 4e-17; 95 / 2 of 97) | +0.302 (p = 1e-16; 90 / 3 of 93) |

Best learned map per direction: FlyWire left -> male left: kernel_ridge; FlyWire right -> male right: kernel_ridge; male left -> FlyWire left: kernel_ridge; male right -> FlyWire right: ridge_cf.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 1418 of 2267 | 0.283 | 0.313 (kernel_ridge) | 0.572 | +0.224 (p = 3e-10; 67 / 7 of 74) | +0.157 (p = 1e-10; 75 / 13 of 88) |
| FlyWire right -> male right | 1043 of 1748 | 0.162 | 0.219 (ridge_cf) | 0.546 | +0.233 (p = 3e-14; 75 / 3 of 78) | +0.179 (p = 3e-15; 82 / 3 of 85) |
| male left -> FlyWire left | 1418 of 2267 | 0.252 | 0.433 (ridge_cf) | 0.804 | +0.302 (p = 4e-13; 71 / 3 of 74) | +0.239 (p = 1e-13; 73 / 6 of 79) |
| male right -> FlyWire right | 1043 of 1748 | 0.155 | 0.449 (ridge_cf) | 0.764 | +0.359 (p = 2e-14; 78 / 0 of 78) | +0.231 (p = 6e-15; 80 / 3 of 83) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 15 of 25 | -0.321 (p = 0.1, 23 channels) | 63 | +0.148 (p = 4e-09; 29 / 1 of 30) |
| FlyWire right -> male right | 12 of 25 | +0.037 (p = 0.9, 22 channels) | 45 | +0.182 (p = 1e-07; 24 / 0 of 24) |
| male left -> FlyWire left | 15 of 25 | +0.254 (p = 0.2, 23 channels) | 63 | +0.113 (p = 2e-07; 27 / 3 of 30) |
| male right -> FlyWire right | 12 of 25 | +0.207 (p = 0.4, 22 channels) | 45 | +0.137 (p = 2e-05; 23 / 1 of 24) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
