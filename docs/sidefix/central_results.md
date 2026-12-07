# The two-connectome result with central cell types as stimulus channels (FlyWire and male CNS): results

Plan: `docs/analysis_plan_central.md` (frozen before any of this was computed). Written by `scripts/xa_controls_report.py` from `results/central/controls/results.json`. Analysis only, on the simulations in `results/central/`.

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
| FlyWire left -> male left | 2107 | 137 | 0.804 | 0.802 | 0.816 | 0.849 | 0.860 | 0.813 | 0.646 | 0.838 | 0.750 | 0.853 | 0.806 | 0.748 | 0.831 |
| FlyWire right -> male right | 2127 | 137 | 0.786 | 0.779 | 0.767 | 0.838 | 0.844 | 0.790 | 0.646 | 0.800 | 0.755 | 0.842 | 0.703 | 0.760 | 0.812 |
| male left -> FlyWire left | 2107 | 137 | 0.806 | 0.806 | 0.812 | 0.885 | 0.845 | 0.791 | 0.611 | 0.852 | 0.755 | 0.834 | 0.804 | 0.738 | 0.877 |
| male right -> FlyWire right | 2127 | 137 | 0.784 | 0.787 | 0.790 | 0.876 | 0.856 | 0.790 | 0.585 | 0.835 | 0.760 | 0.853 | 0.834 | 0.758 | 0.888 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 1.00 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.047 (p = 7e-16; 114 / 18 of 132) | +0.045 (p = 1e-15; 114 / 19 of 133) | +0.042 (p = 8e-15; 115 / 18 of 133) | +0.128 (p = 2e-23; 131 / 2 of 133) | +0.004 (p = 9e-08; 99 / 34 of 133) |
| FlyWire right -> male right | +0.065 (p = 2e-15; 117 / 13 of 130) | +0.065 (p = 2e-15; 117 / 13 of 130) | +0.048 (p = 8e-16; 119 / 14 of 133) | +0.132 (p = 1e-23; 133 / 0 of 133) | +0.011 (p = 7e-14; 111 / 22 of 133) |
| male left -> FlyWire left | +0.052 (p = 2e-18; 112 / 20 of 132) | +0.051 (p = 2e-18; 115 / 20 of 135) | +0.051 (p = 5e-19; 119 / 16 of 135) | +0.132 (p = 1e-23; 132 / 3 of 135) | +0.013 (p = 6e-15; 116 / 19 of 135) |
| male right -> FlyWire right | +0.071 (p = 4e-18; 115 / 15 of 130) | +0.069 (p = 9e-18; 112 / 19 of 131) | +0.061 (p = 3e-17; 112 / 19 of 131) | +0.207 (p = 3e-23; 131 / 0 of 131) | +0.026 (p = 6e-16; 108 / 23 of 131) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.082 (p = 6e-20; 116 / 17 of 133) | +0.002 (p = 0.8; 69 / 64 of 133) **no** | +0.003 (p = 3e-05; 91 / 42 of 133) | +0.034 (p = 8e-04; 78 / 55 of 133) | +0.012 (p = 5e-18; 115 / 18 of 133) | +0.065 (p = 2e-18; 116 / 17 of 133) | +0.037 (p = 3e-05; 88 / 44 of 132) |
| FlyWire right -> male right | +0.077 (p = 4e-22; 127 / 6 of 133) | +0.009 (p = 0.8; 73 / 60 of 133) **no** | +0.001 (p = 0.04; 74 / 59 of 133) **no** | +0.074 (p = 1e-09; 97 / 36 of 133) | +0.012 (p = 4e-14; 109 / 24 of 133) | +0.064 (p = 1e-20; 121 / 12 of 133) | +0.037 (p = 4e-08; 91 / 39 of 130) |
| male left -> FlyWire left | +0.080 (p = 5e-19; 120 / 15 of 135) | +0.018 (p = 0.6; 81 / 54 of 135) **no** | -0.000 (p = 0.4; 64 / 71 of 135) **no** | +0.037 (p = 0.003; 84 / 51 of 135) | +0.003 (p = 2e-04; 89 / 46 of 135) | +0.080 (p = 5e-20; 124 / 11 of 135) | +0.016 (p = 2e-04; 84 / 48 of 132) |
| male right -> FlyWire right | +0.076 (p = 3e-20; 115 / 16 of 131) | +0.018 (p = 0.4; 78 / 53 of 131) **no** | -0.002 (p = 0.1; 55 / 76 of 131) **no** | +0.037 (p = 2e-04; 86 / 45 of 131) | +0.002 (p = 0.003; 80 / 51 of 131) | +0.089 (p = 5e-21; 117 / 14 of 131) | +0.053 (p = 9e-09; 92 / 38 of 130) |

Best learned map per direction: FlyWire left -> male left: kernel_ridge; FlyWire right -> male right: r1_global_gain; male left -> FlyWire left: kernel_ridge; male right -> FlyWire right: kernel_ridge.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 800 of 2107 | 0.604 | 0.604 (r1_global_gain) | 0.651 | +0.021 (p = 2e-05; 46 / 19 of 65) | +0.021 (p = 2e-05; 46 / 19 of 65) |
| FlyWire right -> male right | 785 of 2127 | 0.539 | 0.539 (r1_global_gain) | 0.578 | +0.087 (p = 2e-08; 51 / 14 of 65) | +0.087 (p = 2e-08; 51 / 14 of 65) |
| male left -> FlyWire left | 800 of 2107 | 0.619 | 0.619 (r1_global_gain) | 0.637 | +0.044 (p = 2e-06; 52 / 13 of 65) | +0.044 (p = 2e-06; 52 / 13 of 65) |
| male right -> FlyWire right | 785 of 2127 | 0.540 | 0.540 (r1_global_gain) | 0.622 | +0.079 (p = 2e-06; 51 / 14 of 65) | +0.079 (p = 2e-06; 51 / 14 of 65) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 29 of 37 | +0.224 (p = 0.2, 33 channels) | 131 | +0.045 (p = 2e-07; 63 / 16 of 79) |
| FlyWire right -> male right | 32 of 37 | -0.062 (p = 0.7, 31 channels) | 150 | +0.071 (p = 3e-15; 86 / 5 of 91) |
| male left -> FlyWire left | 29 of 37 | +0.113 (p = 0.5, 33 channels) | 131 | +0.043 (p = 2e-11; 66 / 13 of 79) |
| male right -> FlyWire right | 32 of 37 | -0.100 (p = 0.6, 31 channels) | 150 | +0.092 (p = 9e-15; 87 / 4 of 91) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
