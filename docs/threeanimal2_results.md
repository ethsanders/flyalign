# Three animals, second attempt (FlyWire female, male CNS, BANC female): results

Plan: `docs/analysis_plan_threeanimal2.md` (frozen before any simulation under these rules). Written by `scripts/x3_report.py --second` from `results/threeanimal2/`. Regime rule used: `sign` (transmitter sign by cell type taken from FlyWire, in the male brain and BANC; one calibration scalar per animal). All six instances were simulated under it.

**Outcome. Not all three pairs pass T1 and T2; see the table. T3 (controls) holds in every pair.**

Channels: 14 candidates, dropped by the pilot rule: {'JO-F': ['banc_left']}; 13 channels in folds of [3, 3, 3, 2, 2]; 156 stimuli.

| animal pair | T1: W-diff beats r0 | T2: W-diff beats best learned | T3: controls | r0, primary directions | W-diff, primary directions |
|---|---|---|---|---|---|
| FlyWire (female) and male CNS | held (4 of 4) | held (4 of 4) | held (4 of 4) | 0.523 to 0.626 | 0.769 to 0.901 |
| FlyWire (female) and BANC (female) | held (4 of 4) | FAILED (2 of 4) | held (4 of 4) | 0.347 to 0.354 | 0.371 to 0.784 |
| male CNS and BANC (female) | FAILED (3 of 4) | FAILED (2 of 4) | held (4 of 4) | 0.291 to 0.369 | 0.273 to 0.601 |

The three r0 ranges are the comparison the plan makes no prediction about: one pair is female-female, two are female-male, and every pair also differs in imaging and reconstruction.

Verdict by the plan's rule: the result is NOT shown in a second pair of animals (no testable pair with BANC passes T1 and T2 in all four primary directions). Expectation stated in the plan, that W-diff is lower in the pairs with BANC than in FlyWire-male: FlyWire (female) and BANC (female): 4 of 4 directions lower, compared rank against rank; male CNS and BANC (female): 4 of 4 directions lower, compared rank against rank.

## Regime rules, tried in the order fixed by the plan

| order | rule | what it does | candidate channels surviving the pilot (needs 10) | tripped the guard (channel: instances) | outcome |
|---|---|---|---|---|---|
| 1 | `sign` | transmitter sign by cell type taken from FlyWire, in the male brain and BANC; one calibration scalar per animal | 13 of 14 | JO-F: banc_left | passes, **used** |

Rules after the first that passes were not run. The pilot decision looks only at which single-channel runs trip the ignition guard; no translation result existed when the rule was fixed.

What the rule used did to the wiring:

| animal | transmitter signs changed | connections kept | calibration scalars |
|---|---|---|---|
| FlyWire (female) | unchanged | all | 1 (reference) |
| male CNS | 7,333 neurons, 1.91 % of synapses (0.75 % made inhibitory, 1.17 % made excitatory) | all | 0.5583 |
| BANC (female) | 4,843 neurons, 5.32 % of synapses (3.12 % made inhibitory, 2.20 % made excitatory) | all | 2.0857 |

## FlyWire (female) and male CNS

Calibration scalars: FlyWire (female) 1.0000, male CNS 0.5583. Eligible cell types: 6949. Guard tripped, stimuli of 156: FlyWire left 0, FlyWire right 0, male left 0, male right 0.

| source -> target | units | ceiling | r0 | r3 ridge | ridge, channel-fold tuning | kernel ridge | **W-diff** | W-diff better / worse than r0 | W-diff minus best learned | controls: same wiring / permuted types |
|---|---|---|---|---|---|---|---|---|---|---|
| **Across animals, same side (primary)** |  |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male left | 2036 | 0.992 | 0.523 | 0.429 | 0.543 | 0.527 | **0.769** | 138 / 17 (p = 1e-24), 5 of 5 folds | +0.158 (p = 1e-25; ridge_cf) | 0.523 / 0.362 |
| FlyWire right -> male right | 1320 | 0.990 | 0.626 | 0.611 | 0.636 | 0.648 | **0.886** | 141 / 8 (p = 6e-25), 5 of 5 folds | +0.205 (p = 6e-25; kernel_ridge) | 0.626 / 0.421 |
| male left -> FlyWire left | 2036 | 0.995 | 0.524 | 0.661 | 0.670 | 0.545 | **0.901** | 155 / 0 (p = 3e-27), 5 of 5 folds | +0.177 (p = 4e-26; ridge_cf) | 0.524 / 0.402 |
| male right -> FlyWire right | 1320 | 0.992 | 0.615 | 0.576 | 0.710 | 0.606 | **0.896** | 154 / 0 (p = 5e-27), 5 of 5 folds | +0.180 (p = 5e-27; ridge_cf) | 0.615 / 0.506 |
| **Across animals, opposite sides (secondary)** |  |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male right | 1308 | 0.990 | 0.692 | 0.575 | 0.653 | 0.656 | **0.810** | 121 / 28 (p = 1e-15), 4 of 5 folds | +0.068 (p = 4e-16; r1_global_gain) | 0.692 / 0.461 |
| FlyWire right -> male left | 2039 | 0.992 | 0.667 | 0.440 | 0.645 | 0.668 | **0.879** | 154 / 2 (p = 3e-27), 5 of 5 folds | +0.196 (p = 3e-27; kernel_ridge) | 0.667 / 0.431 |
| male left -> FlyWire right | 2039 | 0.992 | 0.668 | 0.587 | 0.737 | 0.655 | **0.850** | 156 / 0 (p = 2e-27), 5 of 5 folds | +0.114 (p = 2e-27; ridge_cf) | 0.668 / 0.508 |
| male right -> FlyWire left | 1308 | 0.995 | 0.693 | 0.587 | 0.737 | 0.709 | **0.926** | 153 / 0 (p = 7e-27), 5 of 5 folds | +0.182 (p = 7e-27; ridge_cf) | 0.693 / 0.533 |
| **Within one animal, left vs right** |  |  |  |  |  |  |  |  |  |  |
| FlyWire left -> FlyWire right | 977 | 0.992 | 0.736 | 0.625 | 0.717 | 0.692 | **0.889** | 128 / 27 (p = 2e-12), 4 of 5 folds | +0.052 (p = 2e-12; r1_global_gain) | 0.736 / 0.594 |
| FlyWire right -> FlyWire left | 977 | 0.995 | 0.737 | 0.628 | 0.737 | 0.738 | **0.930** | 155 / 0 (p = 3e-27), 5 of 5 folds | +0.184 (p = 9e-27; kernel_ridge) | 0.737 / 0.542 |
| male left -> male right | 1931 | 0.990 | 0.784 | 0.564 | 0.619 | 0.737 | **0.907** | 117 / 32 (p = 1e-08), 4 of 5 folds | +0.062 (p = 4e-09; r1_global_gain) | 0.784 / 0.586 |
| male right -> male left | 1931 | 0.992 | 0.786 | 0.361 | 0.720 | 0.766 | **0.900** | 152 / 2 (p = 4e-26), 5 of 5 folds | +0.096 (p = 4e-26; r1_global_gain) | 0.786 / 0.515 |

Known channels (reserved mixtures), primary directions: FlyWire left -> male left: r0 0.555, best learned 0.982, W-diff 0.758; FlyWire right -> male right: r0 0.668, best learned 0.987, W-diff 0.895; male left -> FlyWire left: r0 0.547, best learned 0.991, W-diff 0.910; male right -> FlyWire right: r0 0.631, best learned 0.987, W-diff 0.902.

## FlyWire (female) and BANC (female)

Calibration scalars: FlyWire (female) 1.0000, BANC (female) 2.0857. Eligible cell types: 5965. Guard tripped, stimuli of 156: FlyWire left 0, FlyWire right 0, BANC left 0, BANC right 0.

| source -> target | units | ceiling | r0 | r3 ridge | ridge, channel-fold tuning | kernel ridge | **W-diff** | W-diff better / worse than r0 | W-diff minus best learned | controls: same wiring / permuted types |
|---|---|---|---|---|---|---|---|---|---|---|
| **Across animals, same side (primary)** |  |  |  |  |  |  |  |  |  |  |
| FlyWire left -> BANC left | 2722 | 0.989 | 0.352 | 0.343 | 0.320 | 0.360 | **0.371** | 119 / 30 (p = 1e-11), 4 of 5 folds | +0.044 (p = 1e-08; kernel_ridge) | 0.352 / 0.103 |
| FlyWire right -> BANC right | 3154 | 0.979 | 0.354 | 0.370 | 0.574 | 0.425 | **0.460** | 129 / 25 (p = 9e-17), 5 of 5 folds | -0.107 (p = 1e-04; ridge_cf) | 0.354 / 0.157 |
| BANC left -> FlyWire left | 2722 | 0.995 | 0.350 | 0.359 | 0.473 | 0.442 | **0.784** | 149 / 4 (p = 1e-26), 5 of 5 folds | +0.161 (p = 1e-09; ridge_cf) | 0.350 / 0.334 |
| BANC right -> FlyWire right | 3154 | 0.992 | 0.347 | 0.478 | 0.553 | 0.572 | **0.395** | 101 / 53 (p = 2e-06), 4 of 5 folds | -0.099 (p = 2e-12; kernel_ridge) | 0.347 / 0.109 |
| **Across animals, opposite sides (secondary)** |  |  |  |  |  |  |  |  |  |  |
| FlyWire left -> BANC right | 3182 | 0.979 | 0.322 | 0.191 | 0.600 | 0.409 | **0.405** | 146 / 5 (p = 1e-24), 5 of 5 folds | +0.035 (p = 0.004; ridge_cf) | 0.322 / 0.124 |
| FlyWire right -> BANC left | 2680 | 0.989 | 0.348 | 0.319 | 0.208 | 0.383 | **0.402** | 118 / 32 (p = 2e-10), 4 of 5 folds | +0.071 (p = 3e-08; kernel_ridge) | 0.348 / 0.150 |
| BANC left -> FlyWire right | 2680 | 0.992 | 0.340 | 0.391 | 0.386 | 0.361 | **0.619** | 144 / 10 (p = 2e-25), 5 of 5 folds | +0.168 (p = 1e-07; r3_ridge_identity) | 0.340 / 0.292 |
| BANC right -> FlyWire left | 3182 | 0.995 | 0.312 | 0.596 | 0.606 | 0.616 | **0.451** | 142 / 11 (p = 1e-25), 5 of 5 folds | -0.057 (p = 2e-07; kernel_ridge) | 0.312 / 0.111 |
| **Within one animal, left vs right** |  |  |  |  |  |  |  |  |  |  |
| FlyWire left -> FlyWire right | 835 | 0.992 | 0.750 | 0.555 | 0.731 | 0.682 | **0.873** | 125 / 30 (p = 7e-12), 4 of 5 folds | +0.051 (p = 7e-12; r1_global_gain) | 0.750 / 0.549 |
| FlyWire right -> FlyWire left | 835 | 0.995 | 0.750 | 0.566 | 0.750 | 0.744 | **0.929** | 155 / 0 (p = 3e-27), 5 of 5 folds | +0.167 (p = 3e-27; ridge_cf) | 0.750 / 0.518 |
| BANC left -> BANC right | 3490 | 0.979 | 0.395 | 0.487 | 0.423 | 0.442 | **0.579** | 146 / 6 (p = 4e-26), 5 of 5 folds | +0.066 (p = 0.004; r3_ridge_identity) | 0.395 / 0.313 |
| BANC right -> BANC left | 3490 | 0.990 | 0.398 | 0.383 | 0.288 | 0.387 | **0.416** | 79 / 69 (p = 0.1), 2 of 5 folds | +0.009 (p = 0.2; r1_global_gain) | 0.398 / 0.123 |

Known channels (reserved mixtures), primary directions: FlyWire left -> BANC left: r0 0.370, best learned 0.977, W-diff 0.371; FlyWire right -> BANC right: r0 0.317, best learned 0.969, W-diff 0.418; BANC left -> FlyWire left: r0 0.344, best learned 0.978, W-diff 0.750; BANC right -> FlyWire right: r0 0.317, best learned 0.965, W-diff 0.304.

## male CNS and BANC (female)

Calibration scalars: male CNS 0.5583, BANC (female) 2.0857. Eligible cell types: 5217. Guard tripped, stimuli of 156: male left 0, male right 0, BANC left 0, BANC right 0.

| source -> target | units | ceiling | r0 | r3 ridge | ridge, channel-fold tuning | kernel ridge | **W-diff** | W-diff better / worse than r0 | W-diff minus best learned | controls: same wiring / permuted types |
|---|---|---|---|---|---|---|---|---|---|---|
| **Across animals, same side (primary)** |  |  |  |  |  |  |  |  |  |  |
| male left -> BANC left | 2782 | 0.989 | 0.369 | 0.397 | 0.334 | 0.352 | **0.494** | 117 / 32 (p = 5e-13), 4 of 5 folds | +0.168 (p = 2e-10; r3_ridge_identity) | 0.369 / 0.242 |
| male right -> BANC right | 3010 | 0.979 | 0.294 | 0.546 | 0.499 | 0.401 | **0.527** | 145 / 5 (p = 4e-26), 5 of 5 folds | +0.012 (p = 0.5; r3_ridge_identity) | 0.294 / 0.181 |
| BANC left -> male left | 2782 | 0.993 | 0.306 | 0.229 | 0.268 | 0.419 | **0.601** | 132 / 21 (p = 1e-21), 5 of 5 folds | +0.195 (p = 7e-10; kernel_ridge) | 0.306 / 0.268 |
| BANC right -> male right | 3010 | 0.990 | 0.291 | 0.478 | 0.444 | 0.528 | **0.273** | 89 / 58 (p = 0.004), 3 of 5 folds | -0.140 (p = 7e-09; kernel_ridge) | 0.291 / 0.202 |
| **Across animals, opposite sides (secondary)** |  |  |  |  |  |  |  |  |  |  |
| male left -> BANC right | 3140 | 0.979 | 0.330 | 0.576 | 0.549 | 0.399 | **0.481** | 148 / 6 (p = 3e-24), 5 of 5 folds | -0.056 (p = 0.03; r3_ridge_identity) | 0.330 / 0.198 |
| male right -> BANC left | 2612 | 0.989 | 0.274 | 0.411 | 0.314 | 0.303 | **0.710** | 129 / 19 (p = 5e-22), 5 of 5 folds | +0.170 (p = 3e-06; r3_ridge_identity) | 0.274 / 0.170 |
| BANC left -> male right | 2612 | 0.990 | 0.277 | 0.339 | 0.414 | 0.378 | **0.535** | 120 / 28 (p = 9e-22), 4 of 5 folds | +0.162 (p = 4e-04; r2_gain_per_unit) | 0.277 / 0.253 |
| BANC right -> male left | 3140 | 0.993 | 0.330 | 0.494 | 0.492 | 0.554 | **0.256** | 72 / 82 (p = 1), 2 of 5 folds | -0.062 (p = 5e-08; kernel_ridge) | 0.330 / 0.209 |
| **Within one animal, left vs right** |  |  |  |  |  |  |  |  |  |  |
| male left -> male right | 1575 | 0.990 | 0.795 | 0.604 | 0.686 | 0.732 | **0.901** | 114 / 34 (p = 1e-07), 4 of 5 folds | +0.045 (p = 8e-08; r1_global_gain) | 0.795 / 0.592 |
| male right -> male left | 1575 | 0.993 | 0.791 | 0.461 | 0.756 | 0.764 | **0.895** | 145 / 8 (p = 2e-25), 5 of 5 folds | +0.080 (p = 2e-25; r1_global_gain) | 0.791 / 0.533 |
| BANC left -> BANC right | 3230 | 0.979 | 0.402 | 0.471 | 0.425 | 0.447 | **0.583** | 146 / 6 (p = 4e-26), 5 of 5 folds | +0.078 (p = 0.004; r3_ridge_identity) | 0.402 / 0.347 |
| BANC right -> BANC left | 3230 | 0.990 | 0.406 | 0.388 | 0.299 | 0.397 | **0.417** | 79 / 69 (p = 0.2), 2 of 5 folds | +0.009 (p = 0.2; r1_global_gain) | 0.406 / 0.304 |

Known channels (reserved mixtures), primary directions: male left -> BANC left: r0 0.333, best learned 0.968, W-diff 0.543; male right -> BANC right: r0 0.256, best learned 0.963, W-diff 0.477; BANC left -> male left: r0 0.276, best learned 0.965, W-diff 0.632; BANC right -> male right: r0 0.287, best learned 0.957, W-diff 0.193.

## What this does and does not show

- Three animals from three imaging and reconstruction pipelines, one neuron model, touch and taste channels only.
- BANC has incomplete optic lobes, far fewer detected synapses per connection than FlyWire, and Johnston's-organ subtypes on one side only; the stimulus set was coarsened to zones for that reason.
- Nothing here separates individual differences from reconstruction differences.
- The regime rule was chosen by a pilot from a fixed, ordered list, without sight of any translation result. It is still a choice: under the first attempt's rule (each dataset's own signs, one scalar) BANC could not be tested at all. With signs taken from FlyWire the animals differ less in their signed wiring than their published tables do, and that is part of what is being compared.

## Deviations from the plan

- None.
