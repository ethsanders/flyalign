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
| FlyWire left -> male left | 2275 | 101 | 0.724 | 0.723 | 0.726 | 0.875 | 0.892 | 0.689 | 0.303 | 0.696 | 0.746 | 0.907 | 0.851 | 0.724 | 0.891 |
| FlyWire right -> male right | 1644 | 101 | 0.694 | 0.663 | 0.712 | 0.887 | 0.904 | 0.730 | 0.333 | 0.761 | 0.741 | 0.910 | 0.913 | 0.738 | 0.887 |
| male left -> FlyWire left | 2275 | 101 | 0.724 | 0.735 | 0.725 | 0.914 | 0.917 | 0.730 | 0.349 | 0.855 | 0.717 | 0.919 | 0.919 | 0.727 | 0.896 |
| male right -> FlyWire right | 1644 | 101 | 0.698 | 0.686 | 0.664 | 0.889 | 0.899 | 0.726 | 0.329 | 0.806 | 0.682 | 0.900 | 0.901 | 0.675 | 0.842 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 0.99 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.154 (p = 4e-15; 86 / 13 of 99) | +0.147 (p = 8e-16; 90 / 11 of 101) | +0.154 (p = 3e-18; 101 / 0 of 101) | +0.459 (p = 3e-18; 100 / 1 of 101) | +0.110 (p = 3e-17; 97 / 4 of 101) |
| FlyWire right -> male right | +0.176 (p = 2e-17; 95 / 3 of 98) | +0.158 (p = 2e-17; 95 / 4 of 99) | +0.119 (p = 9e-17; 96 / 3 of 99) | +0.439 (p = 6e-18; 99 / 0 of 99) | +0.077 (p = 3e-13; 84 / 15 of 99) |
| male left -> FlyWire left | +0.154 (p = 2e-13; 88 / 11 of 99) | +0.152 (p = 2e-13; 87 / 12 of 99) | +0.159 (p = 2e-13; 90 / 9 of 99) | +0.464 (p = 7e-18; 96 / 3 of 99) | +0.045 (p = 4e-13; 86 / 13 of 99) |
| male right -> FlyWire right | +0.182 (p = 9e-13; 92 / 6 of 98) | +0.182 (p = 9e-13; 92 / 6 of 98) | +0.139 (p = 2e-11; 88 / 12 of 100) | +0.512 (p = 6e-18; 97 / 3 of 100) | +0.065 (p = 4e-17; 95 / 4 of 99) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.138 (p = 5e-17; 98 / 3 of 101) | -0.007 (p = 0.007; 49 / 52 of 101) **no** | -0.000 (p = 0.06; 49 / 52 of 101) **no** | +0.012 (p = 0.3; 60 / 41 of 101) **no** | +0.003 (p = 0.3; 64 / 37 of 101) **no** | +0.163 (p = 4e-17; 98 / 3 of 101) | +0.201 (p = 5e-17; 93 / 6 of 99) |
| FlyWire right -> male right | +0.174 (p = 6e-18; 98 / 1 of 99) | -0.013 (p = 9e-07; 30 / 69 of 99) **no** | -0.001 (p = 0.5; 43 / 56 of 99) **no** | -0.033 (p = 1e-10; 21 / 78 of 99) **no** | +0.005 (p = 0.05; 58 / 41 of 99) **no** | +0.146 (p = 6e-18; 98 / 1 of 99) | +0.192 (p = 4e-16; 95 / 3 of 98) |
| male left -> FlyWire left | +0.170 (p = 5e-15; 92 / 7 of 99) | -0.001 (p = 0.1; 48 / 51 of 99) **no** | +0.002 (p = 0.6; 63 / 36 of 99) **no** | -0.003 (p = 0.06; 46 / 53 of 99) **no** | +0.009 (p = 5e-06; 75 / 24 of 99) | +0.175 (p = 6e-18; 99 / 0 of 99) | +0.198 (p = 1e-17; 95 / 4 of 99) |
| male right -> FlyWire right | +0.214 (p = 2e-14; 93 / 6 of 99) | -0.010 (p = 0.003; 45 / 55 of 100) **no** | +0.003 (p = 0.3; 60 / 40 of 100) **no** | -0.003 (p = 0.04; 46 / 54 of 100) **no** | +0.012 (p = 7e-06; 75 / 25 of 100) | +0.225 (p = 1e-16; 94 / 5 of 99) | +0.215 (p = 3e-16; 94 / 4 of 98) |

Best learned map per direction: FlyWire left -> male left: kernel_ridge; FlyWire right -> male right: kernel_ridge; male left -> FlyWire left: ridge_cf; male right -> FlyWire right: r1_global_gain.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 1435 of 2275 | 0.269 | 0.269 (r1_global_gain) | 0.558 | +0.180 (p = 1e-13; 72 / 7 of 79) | +0.180 (p = 1e-13; 72 / 7 of 79) |
| FlyWire right -> male right | 974 of 1644 | 0.165 | 0.299 (ridge_cf) | 0.638 | +0.313 (p = 5e-14; 74 / 3 of 81) | +0.217 (p = 2e-15; 87 / 4 of 91) |
| male left -> FlyWire left | 1435 of 2275 | 0.272 | 0.462 (r2_gain_per_unit) | 0.812 | +0.372 (p = 5e-13; 69 / 10 of 79) | +0.272 (p = 7e-12; 68 / 11 of 79) |
| male right -> FlyWire right | 974 of 1644 | 0.163 | 0.293 (r3_ridge_identity) | 0.728 | +0.329 (p = 2e-14; 79 / 2 of 81) | +0.382 (p = 3e-13; 71 / 14 of 85) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 15 of 25 | -0.473 (p = 0.02, 23 channels) | 83 | +0.164 (p = 6e-10; 40 / 1 of 41) |
| FlyWire right -> male right | 12 of 25 | -0.085 (p = 0.7, 22 channels) | 46 | +0.204 (p = 6e-08; 25 / 0 of 25) |
| male left -> FlyWire left | 15 of 25 | +0.226 (p = 0.3, 23 channels) | 83 | +0.102 (p = 1e-09; 38 / 3 of 41) |
| male right -> FlyWire right | 12 of 25 | +0.303 (p = 0.2, 22 channels) | 46 | +0.178 (p = 9e-04; 22 / 3 of 25) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
