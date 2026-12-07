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
| FlyWire left -> male left | 2201 | 98 | 0.687 | 0.677 | 0.683 | 0.883 | 0.886 | 0.709 | 0.310 | 0.710 | 0.712 | 0.909 | 0.873 | 0.706 | 0.896 |
| FlyWire right -> male right | 1646 | 98 | 0.642 | 0.667 | 0.686 | 0.844 | 0.882 | 0.672 | 0.301 | 0.709 | 0.670 | 0.896 | 0.911 | 0.689 | 0.863 |
| male left -> FlyWire left | 2201 | 98 | 0.688 | 0.700 | 0.708 | 0.910 | 0.901 | 0.697 | 0.374 | 0.830 | 0.698 | 0.905 | 0.913 | 0.702 | 0.879 |
| male right -> FlyWire right | 1646 | 98 | 0.642 | 0.639 | 0.663 | 0.876 | 0.901 | 0.718 | 0.262 | 0.793 | 0.662 | 0.899 | 0.901 | 0.653 | 0.864 |

S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, 0.99 to 0.99 in the first direction), the target's wiring, the same transfer function; it never sees the source's activity on test stimuli.

## K0 and K1: differences over channel sets

| source -> target | W-diff minus r0 | W-diff minus best learned | true target minus source's other side | true target minus restricted permutation | true target minus target's other side (no prediction) |
|---|---|---|---|---|---|
| FlyWire left -> male left | +0.165 (p = 2e-16; 88 / 8 of 96) | +0.165 (p = 2e-16; 88 / 8 of 96) | +0.159 (p = 9e-18; 97 / 1 of 98) | +0.494 (p = 8e-18; 98 / 0 of 98) | +0.110 (p = 4e-16; 93 / 4 of 97) |
| FlyWire right -> male right | +0.174 (p = 4e-16; 93 / 2 of 95) | +0.153 (p = 7e-16; 91 / 4 of 95) | +0.129 (p = 7e-16; 91 / 4 of 95) | +0.440 (p = 3e-17; 95 / 0 of 95) | +0.080 (p = 3e-12; 78 / 17 of 95) |
| male left -> FlyWire left | +0.163 (p = 2e-13; 90 / 6 of 96) | +0.146 (p = 3e-13; 89 / 7 of 96) | +0.194 (p = 8e-15; 90 / 6 of 96) | +0.466 (p = 2e-17; 95 / 1 of 96) | +0.056 (p = 4e-13; 87 / 9 of 96) |
| male right -> FlyWire right | +0.200 (p = 4e-15; 90 / 5 of 95) | +0.190 (p = 5e-16; 93 / 5 of 98) | +0.133 (p = 3e-12; 88 / 10 of 98) | +0.528 (p = 1e-17; 97 / 0 of 97) | +0.059 (p = 5e-14; 89 / 9 of 98) |

## K2 and K3: differences over channel sets

| source -> target | W-forward: target minus source wiring | W-diff minus S-forward | W-forward minus S-forward | W-diff minus S-forward (11 passes) | W-diff minus S-diff | S-forward: target minus source | S-forward minus r0 |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | +0.156 (p = 1e-17; 94 / 4 of 98) | -0.004 (p = 0.03; 45 / 53 of 98) **no** | -0.003 (p = 4e-04; 34 / 64 of 98) **no** | +0.002 (p = 0.8; 51 / 47 of 98) **no** | +0.003 (p = 0.3; 58 / 40 of 98) **no** | +0.176 (p = 1e-17; 94 / 4 of 98) | +0.200 (p = 7e-16; 91 / 5 of 96) |
| FlyWire right -> male right | +0.194 (p = 3e-17; 95 / 0 of 95) | -0.026 (p = 1e-08; 25 / 70 of 95) **no** | -0.002 (p = 0.06; 37 / 58 of 95) **no** | -0.049 (p = 7e-13; 16 / 79 of 95) **no** | +0.005 (p = 0.01; 59 / 36 of 95) **no** | +0.185 (p = 3e-17; 95 / 0 of 95) | +0.226 (p = 4e-17; 93 / 2 of 95) |
| male left -> FlyWire left | +0.179 (p = 1e-14; 93 / 3 of 96) | -0.004 (p = 0.08; 46 / 50 of 96) **no** | +0.000 (p = 0.6; 51 / 45 of 96) **no** | -0.010 (p = 0.04; 38 / 58 of 96) **no** | +0.009 (p = 2e-05; 70 / 26 of 96) | +0.192 (p = 2e-17; 96 / 0 of 96) | +0.212 (p = 4e-16; 87 / 9 of 96) |
| male right -> FlyWire right | +0.231 (p = 1e-15; 93 / 5 of 98) | -0.016 (p = 4e-04; 35 / 63 of 98) **no** | -0.002 (p = 0.4; 44 / 54 of 98) **no** | -0.009 (p = 0.003; 35 / 63 of 98) **no** | +0.006 (p = 0.03; 60 / 38 of 98) **no** | +0.246 (p = 8e-17; 94 / 4 of 98) | +0.260 (p = 7e-17; 91 / 4 of 95) |

Best learned map per direction: FlyWire left -> male left: r1_global_gain; FlyWire right -> male right: kernel_ridge; male left -> FlyWire left: kernel_ridge; male right -> FlyWire right: kernel_ridge.

## K4: units with no direct input from any stimulated group

| source -> target | units | r0 | best learned | W-diff | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 1370 of 2201 | 0.340 | 0.340 (r1_global_gain) | 0.615 | +0.226 (p = 2e-13; 68 / 5 of 73) | +0.226 (p = 2e-13; 68 / 5 of 73) |
| FlyWire right -> male right | 977 of 1646 | 0.175 | 0.219 (ridge_cf) | 0.627 | +0.250 (p = 1e-11; 63 / 9 of 72) | +0.212 (p = 6e-13; 72 / 9 of 81) |
| male left -> FlyWire left | 1370 of 2201 | 0.298 | 0.506 (r2_gain_per_unit) | 0.832 | +0.295 (p = 9e-13; 71 / 2 of 73) | +0.185 (p = 9e-10; 62 / 11 of 73) |
| male right -> FlyWire right | 977 of 1646 | 0.137 | 0.351 (r2_gain_per_unit) | 0.772 | +0.333 (p = 2e-13; 71 / 1 of 72) | +0.238 (p = 1e-10; 63 / 9 of 72) |

## K5: unequal numbers of stimulated neurons (no prediction)

| source -> target | channels with a source/target ratio between 0.8 and 1.25 | Spearman, gain of W-diff against absolute log ratio (single-channel stimuli) | matched stimuli | W-diff minus r0 on matched stimuli |
|---|---|---|---|---|
| FlyWire left -> male left | 15 of 25 | -0.253 (p = 0.2, 23 channels) | 74 | +0.168 (p = 7e-12; 38 / 0 of 38) |
| FlyWire right -> male right | 12 of 25 | +0.090 (p = 0.7, 22 channels) | 47 | +0.171 (p = 5e-05; 23 / 1 of 24) |
| male left -> FlyWire left | 15 of 25 | +0.189 (p = 0.4, 23 channels) | 74 | +0.126 (p = 2e-07; 35 / 3 of 38) |
| male right -> FlyWire right | 12 of 25 | +0.231 (p = 0.3, 22 channels) | 47 | +0.166 (p = 0.002; 21 / 3 of 24) |

W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.

## Limits

- One pair of animals, four simulated instances; the four directions are not independent.
- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.
- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.

## Deviations from the plan

- None.
