# The two-connectome result on a further stimulus library (seed 20261214): results

Plan: `docs/analysis_plan_replib.md` (frozen before any of this was computed). Written by `scripts/xa_controls_report.py` from `results/replib/s20261214/controls/results.json`. Analysis only, on the simulations in `results/replib/s20261214/`.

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
| FlyWire left -> male left | 2328 | 101 | 0.645 | 0.680 | 0.651 | 0.865 | 0.891 | 0.643 | 0.301 | 0.704 | 0.682 | 0.904 | 0.871 | 0.674 | 0.883 |
| FlyWire right -> male right | 1687 | 101 | 0.605 | 0.637 | 0.643 | 0.853 | 0.900 | 0.662 | 0.245 | 0.728 | 0.652 | 0.901 | 0.911 | 0.671 | 0.859 |
| male left -> FlyWire left | 2328 | 101 | 0.649 | 0.700 | 0.705 | 0.902 | 0.903 | 0.660 | 0.338 | 0.833 | 0.651 | 0.905 | 0.911 | 0.660 | 0.887 |
| male right -> FlyWire right | 1687 | 101 | 0.611 | 0.631 | 0.628 | 0.872 | 0.891 | 0.672 | 0.256 | 0.793 | 0.601 | 0.895 | 0.892 | 0.600 | 0.838 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 1.00 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.195 (p = 2e-17; 94 / 4 of 98) | +0.171 (p = 1e-17; 95 / 3 of 98) | +0.194 (p = 3e-18; 101 / 0 of 101) | +0.496 (p = 3e-18; 101 / 0 of 101) | +0.113 (p = 2e-17; 97 / 3 of 100) |
| FlyWire right -> male right | +0.223 (p = 6e-18; 98 / 1 of 99) | +0.187 (p = 6e-18; 98 / 1 of 99) | +0.159 (p = 6e-18; 99 / 0 of 99) | +0.517 (p = 6e-18; 99 / 0 of 99) | +0.092 (p = 6e-16; 90 / 9 of 99) |
| male left -> FlyWire left | +0.154 (p = 2e-14; 87 / 11 of 98) | +0.140 (p = 2e-13; 86 / 12 of 98) | +0.135 (p = 1e-13; 88 / 10 of 98) | +0.429 (p = 8e-18; 98 / 0 of 98) | +0.048 (p = 2e-13; 87 / 11 of 98) |
| male right -> FlyWire right | +0.192 (p = 2e-15; 91 / 8 of 99) | +0.191 (p = 2e-15; 91 / 8 of 99) | +0.154 (p = 2e-11; 89 / 12 of 101) | +0.505 (p = 3e-18; 100 / 1 of 101) | +0.064 (p = 3e-14; 93 / 7 of 100) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.181 (p = 3e-18; 99 / 2 of 101) | -0.009 (p = 0.001; 34 / 67 of 101) **no** | -0.003 (p = 0.004; 39 / 62 of 101) **no** | -0.010 (p = 0.03; 37 / 64 of 101) **no** | +0.002 (p = 0.5; 59 / 42 of 101) **no** | +0.198 (p = 9e-18; 98 / 3 of 101) | +0.234 (p = 6e-17; 94 / 4 of 98) |
| FlyWire right -> male right | +0.212 (p = 6e-18; 97 / 2 of 99) | -0.030 (p = 4e-09; 23 / 76 of 99) **no** | -0.002 (p = 0.004; 38 / 61 of 99) **no** | -0.041 (p = 3e-12; 17 / 82 of 99) **no** | +0.001 (p = 0.5; 56 / 43 of 99) **no** | +0.215 (p = 6e-18; 97 / 2 of 99) | +0.264 (p = 3e-17; 97 / 2 of 99) |
| male left -> FlyWire left | +0.219 (p = 8e-16; 93 / 5 of 98) | -0.010 (p = 0.004; 41 / 57 of 98) **no** | +0.001 (p = 0.7; 55 / 43 of 98) **no** | -0.011 (p = 0.003; 38 / 60 of 98) **no** | +0.009 (p = 4e-04; 67 / 31 of 98) | +0.239 (p = 8e-18; 98 / 0 of 98) | +0.249 (p = 5e-17; 94 / 4 of 98) |
| male right -> FlyWire right | +0.237 (p = 7e-16; 93 / 7 of 100) | -0.024 (p = 2e-05; 36 / 65 of 101) **no** | -0.001 (p = 0.7; 49 / 52 of 101) **no** | -0.019 (p = 4e-04; 28 / 73 of 101) **no** | +0.007 (p = 0.001; 65 / 36 of 101) | +0.260 (p = 2e-17; 97 / 3 of 100) | +0.269 (p = 8e-18; 96 / 3 of 99) |

Best learned map per direction: FlyWire left -> male left: ridge_cf; FlyWire right -> male right: kernel_ridge; male left -> FlyWire left: kernel_ridge; male right -> FlyWire right: ridge_cf.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 1460 of 2328 | 0.276 | 0.284 (ridge_cf) | 0.609 | +0.238 (p = 2e-13; 70 / 2 of 72) | +0.166 (p = 3e-14; 78 / 9 of 87) |
| FlyWire right -> male right | 993 of 1687 | 0.168 | 0.244 (kernel_ridge) | 0.574 | +0.236 (p = 3e-13; 72 / 4 of 76) | +0.234 (p = 2e-15; 83 / 5 of 88) |
| male left -> FlyWire left | 1460 of 2328 | 0.262 | 0.602 (r2_gain_per_unit) | 0.793 | +0.352 (p = 2e-13; 71 / 1 of 72) | +0.144 (p = 3e-09; 60 / 12 of 72) |
| male right -> FlyWire right | 993 of 1687 | 0.167 | 0.353 (r2_gain_per_unit) | 0.766 | +0.296 (p = 4e-14; 76 / 0 of 76) | +0.220 (p = 4e-12; 69 / 7 of 76) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 15 of 25 | -0.374 (p = 0.09, 22 channels) | 62 | +0.162 (p = 5e-09; 30 / 1 of 31) |
| FlyWire right -> male right | 12 of 25 | +0.136 (p = 0.5, 23 channels) | 52 | +0.170 (p = 4e-09; 29 / 0 of 29) |
| male left -> FlyWire left | 15 of 25 | +0.186 (p = 0.4, 22 channels) | 62 | +0.108 (p = 3e-06; 26 / 5 of 31) |
| male right -> FlyWire right | 12 of 25 | +0.301 (p = 0.2, 23 channels) | 52 | +0.122 (p = 7e-05; 25 / 4 of 29) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
