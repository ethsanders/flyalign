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
| FlyWire left -> male left | 2316 | 101 | 0.681 | 0.704 | 0.664 | 0.882 | 0.890 | 0.682 | 0.305 | 0.715 | 0.707 | 0.904 | 0.871 | 0.690 | 0.884 |
| FlyWire right -> male right | 1675 | 101 | 0.642 | 0.673 | 0.686 | 0.858 | 0.893 | 0.712 | 0.263 | 0.730 | 0.709 | 0.901 | 0.911 | 0.705 | 0.860 |
| male left -> FlyWire left | 2316 | 101 | 0.677 | 0.730 | 0.708 | 0.904 | 0.904 | 0.721 | 0.349 | 0.838 | 0.678 | 0.905 | 0.912 | 0.695 | 0.888 |
| male right -> FlyWire right | 1675 | 101 | 0.644 | 0.661 | 0.662 | 0.874 | 0.892 | 0.713 | 0.309 | 0.793 | 0.641 | 0.896 | 0.893 | 0.645 | 0.839 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 1.00 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.170 (p = 3e-17; 93 / 5 of 98) | +0.168 (p = 1e-17; 96 / 2 of 98) | +0.173 (p = 3e-18; 101 / 0 of 101) | +0.484 (p = 3e-18; 101 / 0 of 101) | +0.110 (p = 2e-17; 97 / 3 of 100) |
| FlyWire right -> male right | +0.198 (p = 9e-18; 97 / 2 of 99) | +0.169 (p = 1e-17; 97 / 2 of 99) | +0.129 (p = 1e-17; 98 / 1 of 99) | +0.517 (p = 6e-18; 99 / 0 of 99) | +0.091 (p = 1e-14; 86 / 13 of 99) |
| male left -> FlyWire left | +0.150 (p = 2e-14; 87 / 11 of 98) | +0.144 (p = 2e-14; 90 / 8 of 98) | +0.128 (p = 2e-13; 88 / 10 of 98) | +0.439 (p = 8e-18; 98 / 0 of 98) | +0.050 (p = 2e-13; 87 / 11 of 98) |
| male right -> FlyWire right | +0.186 (p = 3e-15; 91 / 8 of 99) | +0.159 (p = 2e-16; 93 / 8 of 101) | +0.137 (p = 4e-11; 89 / 12 of 101) | +0.454 (p = 3e-18; 100 / 1 of 101) | +0.064 (p = 3e-14; 93 / 7 of 100) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.170 (p = 4e-18; 97 / 4 of 101) | -0.007 (p = 0.005; 39 / 62 of 101) **no** | -0.003 (p = 0.004; 38 / 63 of 101) **no** | -0.009 (p = 0.05; 39 / 62 of 101) **no** | +0.002 (p = 0.4; 59 / 42 of 101) **no** | +0.186 (p = 1e-17; 96 / 5 of 101) | +0.200 (p = 1e-16; 92 / 6 of 98) |
| FlyWire right -> male right | +0.177 (p = 6e-18; 97 / 2 of 99) | -0.028 (p = 1e-08; 26 / 73 of 99) **no** | -0.002 (p = 0.003; 39 / 60 of 99) **no** | -0.034 (p = 5e-12; 18 / 81 of 99) **no** | +0.001 (p = 0.5; 56 / 43 of 99) **no** | +0.168 (p = 6e-18; 97 / 2 of 99) | +0.234 (p = 4e-17; 97 / 2 of 99) |
| male left -> FlyWire left | +0.207 (p = 1e-15; 93 / 5 of 98) | -0.006 (p = 0.01; 42 / 56 of 98) **no** | +0.001 (p = 0.8; 57 / 41 of 98) **no** | -0.009 (p = 0.008; 41 / 57 of 98) **no** | +0.008 (p = 4e-04; 67 / 31 of 98) | +0.206 (p = 8e-18; 98 / 0 of 98) | +0.225 (p = 1e-16; 92 / 6 of 98) |
| male right -> FlyWire right | +0.212 (p = 1e-15; 93 / 7 of 100) | -0.024 (p = 1e-04; 39 / 62 of 101) **no** | -0.001 (p = 0.5; 46 / 55 of 101) **no** | -0.013 (p = 0.002; 32 / 69 of 101) **no** | +0.008 (p = 4e-04; 68 / 33 of 101) | +0.223 (p = 3e-17; 97 / 3 of 100) | +0.252 (p = 8e-18; 96 / 3 of 99) |

Best learned map per direction: FlyWire left -> male left: ridge_cf; FlyWire right -> male right: kernel_ridge; male left -> FlyWire left: ridge_cf; male right -> FlyWire right: kernel_ridge.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 1460 of 2316 | 0.282 | 0.344 (ridge_cf) | 0.631 | +0.238 (p = 2e-13; 70 / 2 of 72) | +0.162 (p = 2e-13; 76 / 11 of 87) |
| FlyWire right -> male right | 993 of 1675 | 0.168 | 0.217 (kernel_ridge) | 0.590 | +0.239 (p = 7e-13; 70 / 6 of 76) | +0.220 (p = 1e-14; 80 / 8 of 88) |
| male left -> FlyWire left | 1460 of 2316 | 0.280 | 0.594 (r2_gain_per_unit) | 0.803 | +0.348 (p = 2e-13; 71 / 1 of 72) | +0.176 (p = 3e-09; 59 / 13 of 72) |
| male right -> FlyWire right | 993 of 1675 | 0.167 | 0.338 (r2_gain_per_unit) | 0.751 | +0.321 (p = 5e-14; 75 / 0 of 75) | +0.226 (p = 3e-12; 69 / 6 of 75) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 15 of 25 | -0.447 (p = 0.04, 22 channels) | 62 | +0.162 (p = 5e-09; 30 / 1 of 31) |
| FlyWire right -> male right | 12 of 25 | +0.043 (p = 0.8, 23 channels) | 52 | +0.170 (p = 4e-09; 29 / 0 of 29) |
| male left -> FlyWire left | 15 of 25 | +0.234 (p = 0.3, 22 channels) | 62 | +0.108 (p = 3e-06; 26 / 5 of 31) |
| male right -> FlyWire right | 12 of 25 | +0.310 (p = 0.1, 23 channels) | 52 | +0.122 (p = 8e-05; 25 / 4 of 29) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
