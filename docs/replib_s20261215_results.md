# The two-connectome result on a further stimulus library (seed 20261215): results

Plan: `docs/analysis_plan_replib.md` (frozen before any of this was computed). Written by `scripts/xa_controls_report.py` from `results/replib/s20261215/controls/results.json`. Analysis only, on the simulations in `results/replib/s20261215/`.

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
| FlyWire left -> male left | 2287 | 101 | 0.707 | 0.712 | 0.699 | 0.869 | 0.892 | 0.678 | 0.303 | 0.682 | 0.733 | 0.907 | 0.851 | 0.708 | 0.886 |
| FlyWire right -> male right | 1656 | 101 | 0.631 | 0.642 | 0.657 | 0.875 | 0.905 | 0.683 | 0.317 | 0.759 | 0.674 | 0.910 | 0.913 | 0.685 | 0.876 |
| male left -> FlyWire left | 2287 | 101 | 0.707 | 0.717 | 0.693 | 0.911 | 0.917 | 0.705 | 0.338 | 0.854 | 0.685 | 0.919 | 0.919 | 0.692 | 0.893 |
| male right -> FlyWire right | 1656 | 101 | 0.632 | 0.658 | 0.650 | 0.883 | 0.896 | 0.702 | 0.246 | 0.804 | 0.633 | 0.900 | 0.901 | 0.628 | 0.842 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 0.99 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.171 (p = 9e-16; 88 / 11 of 99) | +0.176 (p = 5e-16; 90 / 9 of 99) | +0.183 (p = 3e-18; 101 / 0 of 101) | +0.480 (p = 3e-18; 101 / 0 of 101) | +0.106 (p = 4e-17; 96 / 5 of 101) |
| FlyWire right -> male right | +0.218 (p = 1e-17; 96 / 2 of 98) | +0.198 (p = 1e-17; 96 / 3 of 99) | +0.161 (p = 3e-17; 97 / 2 of 99) | +0.497 (p = 6e-18; 99 / 0 of 99) | +0.077 (p = 6e-15; 89 / 10 of 99) |
| male left -> FlyWire left | +0.169 (p = 1e-13; 88 / 11 of 99) | +0.161 (p = 1e-13; 88 / 11 of 99) | +0.163 (p = 9e-14; 90 / 9 of 99) | +0.472 (p = 7e-18; 96 / 3 of 99) | +0.043 (p = 4e-13; 86 / 13 of 99) |
| male right -> FlyWire right | +0.214 (p = 2e-13; 92 / 6 of 98) | +0.202 (p = 2e-13; 92 / 6 of 98) | +0.142 (p = 7e-12; 88 / 12 of 100) | +0.558 (p = 6e-18; 97 / 3 of 100) | +0.064 (p = 4e-17; 95 / 4 of 99) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.164 (p = 3e-17; 99 / 2 of 101) | -0.009 (p = 0.003; 48 / 53 of 101) **no** | -0.000 (p = 0.05; 49 / 52 of 101) **no** | +0.012 (p = 0.4; 60 / 41 of 101) **no** | +0.003 (p = 0.6; 62 / 39 of 101) **no** | +0.165 (p = 3e-17; 99 / 2 of 101) | +0.217 (p = 2e-17; 94 / 5 of 99) |
| FlyWire right -> male right | +0.213 (p = 6e-18; 98 / 1 of 99) | -0.017 (p = 7e-09; 27 / 72 of 99) **no** | -0.001 (p = 0.6; 44 / 55 of 99) **no** | -0.037 (p = 5e-12; 17 / 82 of 99) **no** | +0.004 (p = 0.05; 57 / 42 of 99) **no** | +0.207 (p = 6e-18; 98 / 1 of 99) | +0.237 (p = 3e-16; 95 / 3 of 98) |
| male left -> FlyWire left | +0.188 (p = 2e-15; 92 / 7 of 99) | -0.001 (p = 0.05; 48 / 51 of 99) **no** | +0.002 (p = 1; 60 / 39 of 99) **no** | -0.003 (p = 0.03; 44 / 55 of 99) **no** | +0.009 (p = 4e-06; 72 / 27 of 99) | +0.203 (p = 6e-18; 99 / 0 of 99) | +0.210 (p = 1e-17; 96 / 3 of 99) |
| male right -> FlyWire right | +0.252 (p = 1e-14; 93 / 6 of 99) | -0.013 (p = 2e-04; 40 / 60 of 100) **no** | +0.002 (p = 0.6; 56 / 44 of 100) **no** | -0.011 (p = 0.003; 39 / 61 of 100) **no** | +0.007 (p = 2e-04; 69 / 31 of 100) | +0.273 (p = 8e-17; 94 / 5 of 99) | +0.271 (p = 3e-16; 94 / 4 of 98) |

Best learned map per direction: FlyWire left -> male left: ridge_cf; FlyWire right -> male right: kernel_ridge; male left -> FlyWire left: ridge_cf; male right -> FlyWire right: ridge_cf.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 1435 of 2287 | 0.265 | 0.265 (r1_global_gain) | 0.561 | +0.179 (p = 8e-14; 73 / 6 of 79) | +0.179 (p = 8e-14; 73 / 6 of 79) |
| FlyWire right -> male right | 974 of 1656 | 0.165 | 0.241 (ridge_cf) | 0.633 | +0.280 (p = 4e-14; 74 / 3 of 81) | +0.222 (p = 1e-15; 83 / 8 of 91) |
| male left -> FlyWire left | 1435 of 2287 | 0.268 | 0.399 (r2_gain_per_unit) | 0.805 | +0.372 (p = 5e-13; 69 / 10 of 79) | +0.283 (p = 4e-12; 68 / 11 of 79) |
| male right -> FlyWire right | 974 of 1656 | 0.163 | 0.293 (r3_ridge_identity) | 0.727 | +0.356 (p = 2e-14; 79 / 2 of 81) | +0.403 (p = 4e-13; 71 / 14 of 85) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 15 of 25 | -0.367 (p = 0.08, 23 channels) | 83 | +0.164 (p = 6e-10; 40 / 1 of 41) |
| FlyWire right -> male right | 12 of 25 | +0.026 (p = 0.9, 22 channels) | 46 | +0.235 (p = 6e-08; 25 / 0 of 25) |
| male left -> FlyWire left | 15 of 25 | +0.379 (p = 0.07, 23 channels) | 83 | +0.102 (p = 1e-09; 38 / 3 of 41) |
| male right -> FlyWire right | 12 of 25 | +0.324 (p = 0.1, 22 channels) | 46 | +0.184 (p = 5e-04; 22 / 3 of 25) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
