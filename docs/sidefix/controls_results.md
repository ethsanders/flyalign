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
| FlyWire left -> male left | 2260 | 97 | 0.691 | 0.694 | 0.692 | 0.881 | 0.880 | 0.687 | 0.322 | 0.701 | 0.714 | 0.898 | 0.868 | 0.697 | 0.890 |
| FlyWire right -> male right | 1619 | 98 | 0.633 | 0.669 | 0.676 | 0.846 | 0.861 | 0.696 | 0.357 | 0.728 | 0.631 | 0.890 | 0.903 | 0.672 | 0.858 |
| male left -> FlyWire left | 2260 | 97 | 0.696 | 0.703 | 0.729 | 0.910 | 0.899 | 0.728 | 0.328 | 0.827 | 0.694 | 0.906 | 0.906 | 0.698 | 0.894 |
| male right -> FlyWire right | 1619 | 98 | 0.635 | 0.607 | 0.627 | 0.878 | 0.887 | 0.693 | 0.298 | 0.767 | 0.617 | 0.891 | 0.883 | 0.618 | 0.842 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 0.99 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.155 (p = 3e-15; 85 / 10 of 95) | +0.145 (p = 1e-15; 88 / 7 of 95) | +0.166 (p = 1e-17; 97 / 0 of 97) | +0.452 (p = 1e-17; 97 / 0 of 97) | +0.126 (p = 2e-17; 94 / 3 of 97) |
| FlyWire right -> male right | +0.172 (p = 7e-17; 92 / 1 of 93) | +0.165 (p = 1e-16; 90 / 4 of 94) | +0.128 (p = 7e-17; 90 / 4 of 94) | +0.453 (p = 4e-17; 94 / 0 of 94) | +0.087 (p = 4e-12; 78 / 16 of 94) |
| male left -> FlyWire left | +0.163 (p = 5e-13; 87 / 8 of 95) | +0.150 (p = 8e-13; 87 / 8 of 95) | +0.162 (p = 3e-14; 90 / 5 of 95) | +0.479 (p = 3e-17; 95 / 0 of 95) | +0.059 (p = 1e-13; 88 / 7 of 95) |
| male right -> FlyWire right | +0.195 (p = 4e-15; 85 / 8 of 93) | +0.195 (p = 4e-15; 85 / 8 of 93) | +0.148 (p = 2e-12; 89 / 7 of 96) | +0.526 (p = 2e-17; 94 / 2 of 96) | +0.077 (p = 8e-15; 91 / 5 of 96) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.160 (p = 7e-17; 94 / 3 of 97) | -0.000 (p = 0.2; 48 / 49 of 97) **no** | -0.002 (p = 0.09; 40 / 57 of 97) **no** | +0.011 (p = 0.9; 55 / 42 of 97) **no** | +0.002 (p = 0.4; 56 / 41 of 97) **no** | +0.171 (p = 6e-17; 95 / 2 of 97) | +0.176 (p = 2e-15; 88 / 7 of 95) |
| FlyWire right -> male right | +0.206 (p = 4e-17; 94 / 0 of 94) | -0.025 (p = 2e-05; 30 / 64 of 94) **no** | -0.001 (p = 0.2; 43 / 51 of 94) **no** | -0.034 (p = 4e-08; 24 / 70 of 94) **no** | +0.007 (p = 0.02; 60 / 34 of 94) **no** | +0.193 (p = 4e-17; 94 / 0 of 94) | +0.214 (p = 1e-16; 91 / 2 of 93) |
| male left -> FlyWire left | +0.185 (p = 3e-15; 93 / 2 of 95) | -0.001 (p = 0.5; 44 / 51 of 95) **no** | +0.002 (p = 0.4; 56 / 39 of 95) **no** | -0.002 (p = 0.4; 46 / 49 of 95) **no** | +0.010 (p = 3e-06; 74 / 21 of 95) | +0.191 (p = 3e-17; 95 / 0 of 95) | +0.184 (p = 4e-16; 88 / 7 of 95) |
| male right -> FlyWire right | +0.230 (p = 5e-16; 90 / 6 of 96) | -0.010 (p = 0.02; 40 / 56 of 96) **no** | +0.001 (p = 0.6; 52 / 44 of 96) **no** | -0.007 (p = 0.2; 41 / 55 of 96) **no** | +0.011 (p = 0.002; 69 / 27 of 96) | +0.249 (p = 3e-16; 92 / 4 of 96) | +0.243 (p = 7e-16; 87 / 6 of 93) |

Best learned map per direction: FlyWire left -> male left: ridge_cf; FlyWire right -> male right: kernel_ridge; male left -> FlyWire left: kernel_ridge; male right -> FlyWire right: r1_global_gain.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 1424 of 2260 | 0.317 | 0.332 (r2_gain_per_unit) | 0.611 | +0.214 (p = 1e-12; 67 / 5 of 72) | +0.213 (p = 1e-11; 63 / 9 of 72) |
| FlyWire right -> male right | 959 of 1619 | 0.174 | 0.321 (ridge_cf) | 0.642 | +0.221 (p = 3e-13; 70 / 4 of 74) | +0.172 (p = 7e-13; 69 / 10 of 79) |
| male left -> FlyWire left | 1424 of 2260 | 0.296 | 0.540 (r2_gain_per_unit) | 0.843 | +0.343 (p = 6e-13; 70 / 2 of 72) | +0.218 (p = 7e-10; 60 / 12 of 72) |
| male right -> FlyWire right | 959 of 1619 | 0.156 | 0.313 (r3_ridge_identity) | 0.708 | +0.307 (p = 8e-14; 73 / 1 of 74) | +0.402 (p = 1e-11; 70 / 11 of 81) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 15 of 25 | -0.474 (p = 0.02, 23 channels) | 71 | +0.140 (p = 2e-07; 33 / 1 of 34) |
| FlyWire right -> male right | 12 of 25 | -0.069 (p = 0.8, 21 channels) | 42 | +0.204 (p = 1e-06; 21 / 0 of 21) |
| male left -> FlyWire left | 15 of 25 | +0.259 (p = 0.2, 23 channels) | 71 | +0.108 (p = 7e-05; 29 / 5 of 34) |
| male right -> FlyWire right | 12 of 25 | +0.103 (p = 0.7, 21 channels) | 42 | +0.163 (p = 3e-04; 17 / 4 of 21) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
