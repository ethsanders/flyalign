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
| FlyWire left -> male left | 2119 | 137 | 0.792 | 0.795 | 0.806 | 0.843 | 0.861 | 0.801 | 0.613 | 0.824 | 0.738 | 0.859 | 0.806 | 0.743 | 0.829 |
| FlyWire right -> male right | 2132 | 137 | 0.781 | 0.777 | 0.762 | 0.822 | 0.843 | 0.784 | 0.635 | 0.794 | 0.749 | 0.837 | 0.703 | 0.750 | 0.796 |
| male left -> FlyWire left | 2119 | 137 | 0.792 | 0.794 | 0.789 | 0.875 | 0.845 | 0.789 | 0.597 | 0.848 | 0.747 | 0.834 | 0.803 | 0.729 | 0.869 |
| male right -> FlyWire right | 2132 | 137 | 0.772 | 0.773 | 0.787 | 0.876 | 0.856 | 0.777 | 0.570 | 0.836 | 0.755 | 0.853 | 0.834 | 0.749 | 0.888 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 1.00 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.049 (p = 5e-16; 114 / 18 of 132) | +0.048 (p = 3e-15; 113 / 20 of 133) | +0.046 (p = 5e-15; 115 / 18 of 133) | +0.136 (p = 2e-23; 131 / 2 of 133) | +0.004 (p = 2e-08; 100 / 33 of 133) |
| FlyWire right -> male right | +0.066 (p = 1e-15; 117 / 13 of 130) | +0.066 (p = 1e-15; 117 / 13 of 130) | +0.049 (p = 7e-16; 119 / 14 of 133) | +0.132 (p = 1e-23; 133 / 0 of 133) | +0.010 (p = 1e-12; 107 / 26 of 133) |
| male left -> FlyWire left | +0.054 (p = 7e-19; 113 / 19 of 132) | +0.053 (p = 2e-19; 118 / 14 of 132) | +0.053 (p = 6e-20; 121 / 14 of 135) | +0.137 (p = 1e-23; 132 / 3 of 135) | +0.013 (p = 3e-14; 114 / 21 of 135) |
| male right -> FlyWire right | +0.072 (p = 3e-18; 115 / 15 of 130) | +0.071 (p = 1e-17; 111 / 20 of 131) | +0.062 (p = 2e-17; 112 / 19 of 131) | +0.214 (p = 3e-23; 131 / 0 of 131) | +0.026 (p = 3e-16; 109 / 22 of 131) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.083 (p = 3e-20; 118 / 15 of 133) | +0.001 (p = 0.4; 67 / 66 of 133) **no** | +0.002 (p = 0.001; 86 / 47 of 133) | +0.027 (p = 0.003; 76 / 57 of 133) | +0.011 (p = 1e-14; 110 / 23 of 133) | +0.071 (p = 4e-19; 117 / 16 of 133) | +0.038 (p = 6e-06; 89 / 43 of 132) |
| FlyWire right -> male right | +0.079 (p = 4e-22; 127 / 6 of 133) | +0.009 (p = 1; 73 / 60 of 133) **no** | +0.001 (p = 0.004; 78 / 55 of 133) | +0.074 (p = 7e-09; 97 / 36 of 133) | +0.012 (p = 5e-12; 106 / 27 of 133) | +0.066 (p = 1e-20; 121 / 12 of 133) | +0.039 (p = 2e-08; 92 / 38 of 130) |
| male left -> FlyWire left | +0.081 (p = 4e-19; 120 / 15 of 135) | +0.018 (p = 0.9; 78 / 57 of 135) **no** | -0.000 (p = 0.4; 64 / 71 of 135) **no** | +0.037 (p = 0.01; 82 / 53 of 135) **no** | +0.003 (p = 3e-04; 89 / 46 of 135) | +0.081 (p = 4e-20; 124 / 11 of 135) | +0.019 (p = 7e-05; 84 / 48 of 132) |
| male right -> FlyWire right | +0.082 (p = 3e-20; 115 / 16 of 131) | +0.018 (p = 0.6; 77 / 54 of 131) **no** | -0.002 (p = 0.2; 56 / 75 of 131) **no** | +0.033 (p = 8e-04; 84 / 47 of 131) | +0.002 (p = 0.007; 79 / 52 of 131) | +0.089 (p = 5e-21; 117 / 14 of 131) | +0.058 (p = 3e-09; 91 / 39 of 130) |

Best learned map per direction: FlyWire left -> male left: kernel_ridge; FlyWire right -> male right: r1_global_gain; male left -> FlyWire left: ridge_cf; male right -> FlyWire right: kernel_ridge.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 794 of 2119 | 0.595 | 0.595 (r1_global_gain) | 0.655 | +0.021 (p = 2e-05; 46 / 19 of 65) | +0.021 (p = 2e-05; 46 / 19 of 65) |
| FlyWire right -> male right | 782 of 2132 | 0.539 | 0.539 (r1_global_gain) | 0.578 | +0.090 (p = 2e-08; 51 / 13 of 64) | +0.090 (p = 2e-08; 51 / 13 of 64) |
| male left -> FlyWire left | 794 of 2119 | 0.624 | 0.624 (r1_global_gain) | 0.637 | +0.045 (p = 2e-06; 52 / 13 of 65) | +0.045 (p = 2e-06; 52 / 13 of 65) |
| male right -> FlyWire right | 782 of 2132 | 0.542 | 0.542 (r1_global_gain) | 0.621 | +0.076 (p = 3e-06; 50 / 14 of 64) | +0.076 (p = 3e-06; 50 / 14 of 64) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 29 of 37 | +0.223 (p = 0.2, 33 channels) | 131 | +0.045 (p = 2e-07; 63 / 16 of 79) |
| FlyWire right -> male right | 32 of 37 | -0.068 (p = 0.7, 31 channels) | 150 | +0.071 (p = 2e-15; 86 / 5 of 91) |
| male left -> FlyWire left | 29 of 37 | +0.134 (p = 0.5, 33 channels) | 131 | +0.043 (p = 2e-11; 66 / 13 of 79) |
| male right -> FlyWire right | 32 of 37 | -0.064 (p = 0.7, 31 channels) | 150 | +0.095 (p = 8e-15; 87 / 4 of 91) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
