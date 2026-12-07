# Controls for the two-animal result (FlyWire and male CNS): results

Plan: `docs/analysis_plan_controls.md` (frozen before any of this was computed). Written by `scripts/xa_controls_report.py` from `results/controls/results.json`. Analysis only, on the simulations in `results/crossanimal_official/`.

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
| FlyWire left -> male left | 2273 | 97 | 0.677 | 0.683 | 0.689 | 0.874 | 0.880 | 0.670 | 0.307 | 0.691 | 0.695 | 0.898 | 0.866 | 0.675 | 0.879 |
| FlyWire right -> male right | 1631 | 98 | 0.591 | 0.626 | 0.659 | 0.841 | 0.860 | 0.657 | 0.352 | 0.717 | 0.600 | 0.890 | 0.903 | 0.614 | 0.854 |
| male left -> FlyWire left | 2273 | 97 | 0.683 | 0.702 | 0.693 | 0.908 | 0.899 | 0.688 | 0.324 | 0.827 | 0.661 | 0.905 | 0.905 | 0.672 | 0.894 |
| male right -> FlyWire right | 1631 | 98 | 0.591 | 0.638 | 0.623 | 0.868 | 0.886 | 0.677 | 0.256 | 0.765 | 0.576 | 0.891 | 0.882 | 0.563 | 0.840 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 0.99 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.168 (p = 2e-15; 88 / 7 of 95) | +0.157 (p = 3e-16; 91 / 6 of 97) | +0.196 (p = 1e-17; 97 / 0 of 97) | +0.469 (p = 1e-17; 97 / 0 of 97) | +0.124 (p = 2e-17; 94 / 3 of 97) |
| FlyWire right -> male right | +0.206 (p = 7e-17; 91 / 2 of 93) | +0.185 (p = 9e-17; 90 / 4 of 94) | +0.169 (p = 7e-17; 90 / 4 of 94) | +0.459 (p = 4e-17; 94 / 0 of 94) | +0.085 (p = 5e-13; 80 / 14 of 94) |
| male left -> FlyWire left | +0.171 (p = 2e-13; 87 / 8 of 95) | +0.166 (p = 5e-13; 87 / 8 of 95) | +0.173 (p = 2e-14; 90 / 5 of 95) | +0.479 (p = 3e-17; 95 / 0 of 95) | +0.060 (p = 1e-13; 88 / 7 of 95) |
| male right -> FlyWire right | +0.223 (p = 3e-15; 85 / 8 of 93) | +0.201 (p = 4e-15; 85 / 8 of 93) | +0.159 (p = 1e-12; 89 / 7 of 96) | +0.549 (p = 2e-17; 94 / 2 of 96) | +0.080 (p = 9e-15; 90 / 6 of 96) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.169 (p = 5e-17; 95 / 2 of 97) | -0.001 (p = 0.1; 48 / 49 of 97) **no** | -0.002 (p = 0.08; 40 / 57 of 97) **no** | +0.008 (p = 1; 55 / 42 of 97) **no** | +0.002 (p = 0.4; 55 / 42 of 97) **no** | +0.182 (p = 4e-17; 96 / 1 of 97) | +0.189 (p = 6e-16; 89 / 6 of 95) |
| FlyWire right -> male right | +0.236 (p = 4e-17; 94 / 0 of 94) | -0.025 (p = 1e-06; 28 / 66 of 94) **no** | -0.001 (p = 0.2; 42 / 52 of 94) **no** | -0.037 (p = 3e-09; 24 / 70 of 94) **no** | +0.006 (p = 0.03; 59 / 35 of 94) **no** | +0.235 (p = 4e-17; 94 / 0 of 94) | +0.259 (p = 1e-16; 91 / 2 of 93) |
| male left -> FlyWire left | +0.203 (p = 2e-15; 93 / 2 of 95) | -0.001 (p = 0.4; 45 / 50 of 95) **no** | +0.002 (p = 0.4; 56 / 39 of 95) **no** | -0.005 (p = 0.3; 43 / 52 of 95) **no** | +0.010 (p = 2e-06; 75 / 20 of 95) | +0.205 (p = 3e-17; 95 / 0 of 95) | +0.206 (p = 2e-16; 89 / 6 of 95) |
| male right -> FlyWire right | +0.255 (p = 5e-16; 90 / 6 of 96) | -0.009 (p = 0.002; 34 / 62 of 96) **no** | +0.001 (p = 0.7; 51 / 45 of 96) **no** | -0.009 (p = 0.05; 37 / 59 of 96) **no** | +0.008 (p = 0.008; 68 / 28 of 96) | +0.269 (p = 2e-16; 92 / 4 of 96) | +0.276 (p = 5e-16; 87 / 6 of 93) |

Best learned map per direction: FlyWire left -> male left: kernel_ridge; FlyWire right -> male right: kernel_ridge; male left -> FlyWire left: ridge_cf; male right -> FlyWire right: ridge_cf.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 1424 of 2273 | 0.313 | 0.376 (r2_gain_per_unit) | 0.608 | +0.221 (p = 9e-13; 67 / 5 of 72) | +0.222 (p = 1e-12; 67 / 5 of 72) |
| FlyWire right -> male right | 959 of 1631 | 0.166 | 0.297 (ridge_cf) | 0.628 | +0.241 (p = 3e-13; 70 / 4 of 74) | +0.180 (p = 3e-14; 74 / 5 of 79) |
| male left -> FlyWire left | 1424 of 2273 | 0.291 | 0.540 (r2_gain_per_unit) | 0.842 | +0.347 (p = 6e-13; 70 / 2 of 72) | +0.212 (p = 1e-09; 60 / 12 of 72) |
| male right -> FlyWire right | 959 of 1631 | 0.156 | 0.314 (r3_ridge_identity) | 0.708 | +0.311 (p = 8e-14; 73 / 1 of 74) | +0.402 (p = 8e-12; 71 / 10 of 81) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 15 of 25 | -0.320 (p = 0.1, 23 channels) | 71 | +0.140 (p = 2e-07; 33 / 1 of 34) |
| FlyWire right -> male right | 12 of 25 | +0.044 (p = 0.8, 21 channels) | 42 | +0.279 (p = 1e-06; 21 / 0 of 21) |
| male left -> FlyWire left | 15 of 25 | +0.384 (p = 0.07, 23 channels) | 71 | +0.108 (p = 7e-05; 29 / 5 of 34) |
| male right -> FlyWire right | 12 of 25 | +0.184 (p = 0.4, 21 channels) | 42 | +0.163 (p = 3e-04; 17 / 4 of 21) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
