# Stimulation across animals: results

Plan: `docs/analysis_plan_xstim.md` (frozen before any stimulation was simulated across animals). Written by `scripts/xs_report.py` from `results/xstim/results.json`. The stimulated animal receives the same sensory stimulus as in the unstimulated runs plus a constant drive on up to 20 cell-type groups; the drive is chosen from the source animal's response and the two wiring diagrams. Outcome: correlation with the source animal's response across units. Primary outcome on units that receive no drive in any condition.

**Outcome, primary (unstimulated units), of 4 directions: X1 (wiring-chosen stimulation improves on none) held in 1; X2 (it beats all three controls) held in 2; X3 (no control improves on none) held in 4.**

## Primary outcome: units that are not stimulated in any condition

| direction | stimuli | units (median) | ceiling | no stimulation | **wiring-chosen** | control: wrong places | control: wrong target | control: wrong wiring | oracle (uses the stimulated animal) |
|---|---|---|---|---|---|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | 111 | 2194 | 0.993 | 0.398 | 0.431 | 0.350 | 0.419 | 0.385 | 0.425 |
| FlyWire right -> male right (male right stimulated) | 105 | 1556 | 0.988 | 0.255 | 0.292 | 0.244 | 0.274 | 0.272 | 0.306 |
| male left -> FlyWire left (FlyWire left stimulated) | 123 | 2196 | 0.989 | 0.407 | 0.314 | 0.232 | 0.334 | 0.328 | 0.339 |
| male right -> FlyWire right (FlyWire right stimulated) | 110 | 1558 | 0.987 | 0.313 | 0.303 | 0.323 | 0.317 | 0.276 | 0.296 |

Change against no stimulation, median (improved / worsened, p):

| direction | **wiring-chosen** | control: wrong places | control: wrong target | control: wrong wiring | oracle (uses the stimulated animal) |
|---|---|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | +0.014 (64 / 46, p = 0.06) | -0.000 (29 / 76, p = 6e-08) | -0.000 (50 / 60, p = 0.4) | -0.009 (48 / 62, p = 0.04) | -0.013 (47 / 64, p = 0.2) |
| FlyWire right -> male right (male right stimulated) | +0.019 (70 / 34, p = 2e-04) | -0.000 (37 / 54, p = 0.1) | +0.000 (52 / 45, p = 0.2) | +0.000 (54 / 50, p = 0.7) | +0.020 (76 / 28, p = 2e-04) |
| male left -> FlyWire left (FlyWire left stimulated) | -0.013 (43 / 78, p = 7e-05) | -0.030 (20 / 97, p = 1e-16) | -0.011 (34 / 85, p = 1e-08) | -0.036 (49 / 74, p = 1e-05) | -0.001 (55 / 63, p = 0.006) |
| male right -> FlyWire right (FlyWire right stimulated) | +0.001 (68 / 37, p = 0.01) | -0.000 (32 / 56, p = 0.1) | +0.000 (49 / 44, p = 0.2) | -0.001 (38 / 69, p = 0.01) | -0.001 (45 / 62, p = 0.02) |

Wiring-chosen minus each control, median (better / worse, p):

| direction | control: wrong places | control: wrong target | control: wrong wiring |
|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | +0.037 (78 / 32, p = 8e-07) | +0.005 (62 / 47, p = 0.008) | +0.014 (68 / 42, p = 0.002) |
| FlyWire right -> male right (male right stimulated) | +0.026 (78 / 26, p = 4e-08) | +0.004 (63 / 36, p = 0.008) | +0.013 (72 / 32, p = 1e-04) |
| male left -> FlyWire left (FlyWire left stimulated) | +0.031 (79 / 42, p = 4e-05) | +0.001 (64 / 56, p = 0.8) | +0.000 (60 / 60, p = 0.8) |
| male right -> FlyWire right (FlyWire right stimulated) | +0.002 (65 / 37, p = 0.02) | +0.000 (60 / 39, p = 0.2) | +0.005 (74 / 33, p = 6e-05) |

## Secondary outcome: all analysed units

| direction | stimuli | units (median) | ceiling | no stimulation | **wiring-chosen** | control: wrong places | control: wrong target | control: wrong wiring | oracle (uses the stimulated animal) |
|---|---|---|---|---|---|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | 169 | 2260 | 0.998 | 0.691 | 0.868 | 0.627 | 0.703 | 0.831 | 0.826 |
| FlyWire right -> male right (male right stimulated) | 162 | 1619 | 0.998 | 0.633 | 0.836 | 0.590 | 0.666 | 0.821 | 0.839 |
| male left -> FlyWire left (FlyWire left stimulated) | 167 | 2260 | 0.998 | 0.692 | 0.865 | 0.613 | 0.704 | 0.829 | 0.856 |
| male right -> FlyWire right (FlyWire right stimulated) | 157 | 1619 | 0.997 | 0.635 | 0.873 | 0.526 | 0.654 | 0.803 | 0.850 |

Change against no stimulation, median (improved / worsened, p):

| direction | **wiring-chosen** | control: wrong places | control: wrong target | control: wrong wiring | oracle (uses the stimulated animal) |
|---|---|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | +0.133 (161 / 8, p = 1e-27) | -0.012 (40 / 121, p = 3e-17) | +0.000 (91 / 72, p = 0.5) | +0.102 (155 / 14, p = 3e-24) | +0.110 (139 / 30, p = 8e-13) |
| FlyWire right -> male right (male right stimulated) | +0.166 (151 / 11, p = 8e-24) | -0.002 (33 / 99, p = 5e-11) | +0.000 (87 / 64, p = 0.01) | +0.147 (149 / 13, p = 2e-22) | +0.152 (150 / 11, p = 2e-24) |
| male left -> FlyWire left (FlyWire left stimulated) | +0.125 (157 / 9, p = 6e-27) | -0.043 (14 / 138, p = 9e-24) | +0.000 (75 / 82, p = 0.8) | +0.096 (147 / 19, p = 4e-25) | +0.124 (154 / 12, p = 2e-25) |
| male right -> FlyWire right (FlyWire right stimulated) | +0.181 (154 / 3, p = 2e-26) | -0.025 (25 / 117, p = 2e-19) | +0.000 (79 / 67, p = 0.9) | +0.137 (148 / 9, p = 3e-26) | +0.146 (153 / 4, p = 2e-25) |

Wiring-chosen minus each control, median (better / worse, p):

| direction | control: wrong places | control: wrong target | control: wrong wiring |
|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | +0.202 (161 / 8, p = 4e-28) | +0.124 (151 / 16, p = 7e-25) | +0.034 (132 / 37, p = 2e-11) |
| FlyWire right -> male right (male right stimulated) | +0.188 (151 / 11, p = 2e-24) | +0.115 (143 / 17, p = 9e-21) | +0.022 (103 / 59, p = 4e-04) |
| male left -> FlyWire left (FlyWire left stimulated) | +0.200 (158 / 8, p = 4e-28) | +0.125 (145 / 22, p = 2e-24) | +0.022 (107 / 55, p = 3e-07) |
| male right -> FlyWire right (FlyWire right stimulated) | +0.285 (153 / 4, p = 1e-26) | +0.169 (144 / 12, p = 1e-24) | +0.052 (118 / 39, p = 1e-10) |

## Verdicts per direction (primary outcome)

| direction | X1 | X2 | X3 |
|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | FAILED | held | held |
| FlyWire right -> male right (male right stimulated) | held | held | held |
| male left -> FlyWire left (FlyWire left stimulated) | FAILED | FAILED | held |
| male right -> FlyWire right (FlyWire right stimulated) | FAILED | FAILED | held |

## Dose

Dose chosen per test fold by the rule of the plan (highest median outcome on 12 fitting-fold stimuli), primary outcome:

| direction | wiring-chosen, folds 0 to 4 | oracle, folds 0 to 4 |
|---|---|---|
| FlyWire left -> male left (male left stimulated) | 1, 0.5, 1, 1, 1 | 1, 2, 2, 2, 2 |
| FlyWire right -> male right (male right stimulated) | 0.5, 0.25, 0.25, 0.25, 2 | 0.25, 0.5, 0.5, 0.25, 1 |
| male left -> FlyWire left (FlyWire left stimulated) | 2, 2, 2, 2, 2 | 0.25, 0.5, 1, 0.5, 2 |
| male right -> FlyWire right (FlyWire right stimulated) | 0.25, 0.25, 0.25, 0.5, 0.25 | 0.25, 0.25, 0.25, 0.25, 2 |

Median outcome at each dose over all stimuli (descriptive; this includes test stimuli and played no part in choosing the dose):

| direction | condition | 0.25 | 0.5 | 1 | 2 |
|---|---|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | **wiring-chosen** | 0.382 | 0.404 | 0.426 | 0.430 |
| FlyWire left -> male left (male left stimulated) | oracle (uses the stimulated animal) | 0.401 | 0.412 | 0.438 | 0.418 |
| FlyWire right -> male right (male right stimulated) | **wiring-chosen** | 0.299 | 0.319 | 0.340 | 0.311 |
| FlyWire right -> male right (male right stimulated) | oracle (uses the stimulated animal) | 0.308 | 0.289 | 0.340 | 0.324 |
| male left -> FlyWire left (FlyWire left stimulated) | **wiring-chosen** | 0.374 | 0.379 | 0.346 | 0.312 |
| male left -> FlyWire left (FlyWire left stimulated) | oracle (uses the stimulated animal) | 0.381 | 0.371 | 0.335 | 0.299 |
| male right -> FlyWire right (FlyWire right stimulated) | **wiring-chosen** | 0.304 | 0.295 | 0.300 | 0.288 |
| male right -> FlyWire right (FlyWire right stimulated) | oracle (uses the stimulated animal) | 0.308 | 0.298 | 0.300 | 0.297 |

## Cost and guard

| direction | neurons stimulated (median, wiring-chosen, dose 1) | summed absolute drive, mV of g per s | stimuli tripping the guard, by run (only runs with any) |
|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | 26 | 36450.4 | places_d1: 1, places_d2: 2, target_d0.25: 1, target_d1: 1, permuted_d0.5: 1, permuted_d1: 3, permuted_d2: 6 |
| FlyWire right -> male right (male right stimulated) | 22 | 27610.4 | wiring_d0.5: 1, places_d2: 2, permuted_d0.5: 1, permuted_d1: 2, permuted_d2: 1 |
| male left -> FlyWire left (FlyWire left stimulated) | 23 | 34401.2 | places_d1: 4, places_d2: 5, permuted_d1: 2, permuted_d2: 1, oracle_d1: 1, oracle_d2: 1 |
| male right -> FlyWire right (FlyWire right stimulated) | 22 | 29315.5 | places_d1: 6, places_d2: 10, permuted_d1: 1, permuted_d2: 2 |

## Reading the two outcomes together

- On all units the wiring-chosen stimulation raises agreement in every direction (medians 0.633 to 0.692 without, 0.836 to 0.873 with). On the units that receive no drive it does not (median change -0.0128 to +0.0186), and neither does the oracle (-0.0133 to +0.0196). As fixed in the plan, a gain that appears only on all units is a gain on the stimulated cells themselves: the drive moves the cells it is applied to and the change does not travel on to the rest in a way that helps.
- On all units the "wrong wiring" control gains almost as much as the wiring-chosen pattern (wiring-chosen ahead by 0.022 to 0.052). Both push the units with the largest wanted change towards the target; knowing the wiring adds little to that. The "wrong places" control lowers agreement and the "wrong target" control leaves it unchanged, so what matters on all units is driving the right cells towards the right target, not the wiring-derived prediction.
- The primary outcome is undefined for many stimuli (55 to 74 excluded per direction, against 9 to 22 on all units): once the up to 100 units stimulated in any condition are removed, the remaining units are silent in at least one trial for those stimuli and a correlation cannot be computed. Without the stimulated units the two animals agree much less to begin with (0.255 to 0.407), which says that the agreement measured on all units is carried by a small number of strongly responding units. This property of the metric was not anticipated in the plan.

## What this does and does not show

- The actuator adds current to every non-sensory neuron of a cell type at once; no experiment can do that today. Both animals run in one neuron model.
- The oracle is a reference, not an upper bound: it uses the same crude conversion from wanted rate to drive.
- A "same wiring" control is degenerate in this design (zero wanted change, nothing stimulated) and was not run, as the plan states.

## Deviations from the plan

- None.
