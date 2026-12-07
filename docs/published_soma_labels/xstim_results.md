# Stimulation across animals: results

Plan: `docs/analysis_plan_xstim.md` (frozen before any stimulation was simulated across animals). Written by `scripts/xs_report.py` from `results/xstim/results.json`. The stimulated animal receives the same sensory stimulus as in the unstimulated runs plus a constant drive on up to 20 cell-type groups; the drive is chosen from the source animal's response and the two wiring diagrams. Outcome: correlation with the source animal's response across units. Primary outcome on units that receive no drive in any condition.

**Outcome, primary (unstimulated units), of 4 directions: X1 (wiring-chosen stimulation improves on none) held in 1; X2 (it beats all three controls) held in 0; X3 (no control improves on none) held in 4.**

## Primary outcome: units that are not stimulated in any condition

| direction | stimuli | units (median) | ceiling | no stimulation | **wiring-chosen** | control: wrong places | control: wrong target | control: wrong wiring | oracle (uses the stimulated animal) |
|---|---|---|---|---|---|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | 114 | 2207 | 0.993 | 0.359 | 0.350 | 0.359 | 0.343 | 0.342 | 0.387 |
| FlyWire right -> male right (male right stimulated) | 106 | 1568 | 0.988 | 0.245 | 0.252 | 0.248 | 0.250 | 0.260 | 0.254 |
| male left -> FlyWire left (FlyWire left stimulated) | 128 | 2209 | 0.989 | 0.367 | 0.336 | 0.328 | 0.342 | 0.356 | 0.347 |
| male right -> FlyWire right (FlyWire right stimulated) | 108 | 1569 | 0.988 | 0.277 | 0.243 | 0.251 | 0.259 | 0.256 | 0.267 |

Change against no stimulation, median (improved / worsened, p):

| direction | **wiring-chosen** | control: wrong places | control: wrong target | control: wrong wiring | oracle (uses the stimulated animal) |
|---|---|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | -0.001 (49 / 65, p = 0.1) | -0.000 (45 / 64, p = 0.08) | -0.000 (48 / 64, p = 0.2) | -0.008 (40 / 74, p = 0.002) | -0.001 (55 / 59, p = 0.3) |
| FlyWire right -> male right (male right stimulated) | +0.007 (67 / 37, p = 1e-03) | +0.000 (42 / 51, p = 1) | +0.000 (53 / 43, p = 0.09) | -0.000 (47 / 58, p = 0.3) | +0.005 (64 / 41, p = 0.04) |
| male left -> FlyWire left (FlyWire left stimulated) | -0.002 (56 / 70, p = 0.04) | -0.000 (32 / 77, p = 2e-07) | -0.002 (43 / 76, p = 2e-05) | -0.001 (60 / 66, p = 0.2) | -0.001 (56 / 67, p = 0.006) |
| male right -> FlyWire right (FlyWire right stimulated) | +0.000 (58 / 45, p = 0.5) | -0.000 (35 / 57, p = 0.03) | +0.000 (49 / 45, p = 0.7) | -0.000 (47 / 58, p = 0.08) | -0.000 (49 / 56, p = 0.2) |

Wiring-chosen minus each control, median (better / worse, p):

| direction | control: wrong places | control: wrong target | control: wrong wiring |
|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | +0.001 (59 / 55, p = 0.6) | -0.000 (51 / 61, p = 0.8) | +0.000 (59 / 54, p = 0.3) |
| FlyWire right -> male right (male right stimulated) | +0.003 (65 / 39, p = 0.006) | +0.000 (57 / 42, p = 0.08) | +0.004 (70 / 34, p = 0.001) |
| male left -> FlyWire left (FlyWire left stimulated) | +0.000 (69 / 56, p = 0.2) | +0.001 (71 / 53, p = 0.1) | +0.000 (64 / 59, p = 0.7) |
| male right -> FlyWire right (FlyWire right stimulated) | +0.001 (59 / 43, p = 0.3) | +0.000 (57 / 42, p = 0.2) | +0.001 (57 / 48, p = 0.5) |

## Secondary outcome: all analysed units

| direction | stimuli | units (median) | ceiling | no stimulation | **wiring-chosen** | control: wrong places | control: wrong target | control: wrong wiring | oracle (uses the stimulated animal) |
|---|---|---|---|---|---|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | 169 | 2273 | 0.998 | 0.677 | 0.867 | 0.587 | 0.668 | 0.819 | 0.837 |
| FlyWire right -> male right (male right stimulated) | 162 | 1631 | 0.998 | 0.594 | 0.821 | 0.550 | 0.599 | 0.803 | 0.810 |
| male left -> FlyWire left (FlyWire left stimulated) | 170 | 2273 | 0.998 | 0.681 | 0.868 | 0.559 | 0.701 | 0.826 | 0.859 |
| male right -> FlyWire right (FlyWire right stimulated) | 159 | 1631 | 0.997 | 0.592 | 0.852 | 0.490 | 0.598 | 0.803 | 0.820 |

Change against no stimulation, median (improved / worsened, p):

| direction | **wiring-chosen** | control: wrong places | control: wrong target | control: wrong wiring | oracle (uses the stimulated animal) |
|---|---|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | +0.133 (160 / 9, p = 3e-27) | -0.013 (45 / 116, p = 9e-15) | +0.000 (91 / 74, p = 0.8) | +0.102 (155 / 14, p = 3e-24) | +0.128 (152 / 17, p = 7e-21) |
| FlyWire right -> male right (male right stimulated) | +0.170 (152 / 10, p = 4e-24) | -0.007 (26 / 107, p = 1e-14) | +0.000 (78 / 76, p = 0.2) | +0.152 (149 / 13, p = 6e-23) | +0.146 (152 / 9, p = 2e-26) |
| male left -> FlyWire left (FlyWire left stimulated) | +0.135 (161 / 8, p = 1e-27) | -0.044 (19 / 136, p = 5e-24) | -0.000 (76 / 86, p = 0.8) | +0.102 (151 / 18, p = 9e-26) | +0.139 (158 / 11, p = 3e-26) |
| male right -> FlyWire right (FlyWire right stimulated) | +0.182 (157 / 2, p = 9e-27) | -0.029 (20 / 124, p = 5e-21) | +0.000 (81 / 69, p = 0.8) | +0.160 (151 / 8, p = 5e-27) | +0.150 (155 / 4, p = 7e-26) |

Wiring-chosen minus each control, median (better / worse, p):

| direction | control: wrong places | control: wrong target | control: wrong wiring |
|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | +0.196 (161 / 8, p = 5e-28) | +0.119 (153 / 14, p = 4e-25) | +0.034 (127 / 42, p = 7e-10) |
| FlyWire right -> male right (male right stimulated) | +0.195 (154 / 8, p = 3e-25) | +0.144 (141 / 19, p = 6e-21) | +0.013 (96 / 66, p = 0.004) |
| male left -> FlyWire left (FlyWire left stimulated) | +0.221 (160 / 9, p = 1e-28) | +0.123 (149 / 20, p = 2e-25) | +0.024 (105 / 60, p = 5e-07) |
| male right -> FlyWire right (FlyWire right stimulated) | +0.302 (157 / 2, p = 5e-27) | +0.186 (145 / 12, p = 5e-25) | +0.036 (109 / 50, p = 5e-07) |

## Verdicts per direction (primary outcome)

| direction | X1 | X2 | X3 |
|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | FAILED | FAILED | held |
| FlyWire right -> male right (male right stimulated) | held | FAILED | held |
| male left -> FlyWire left (FlyWire left stimulated) | FAILED | FAILED | held |
| male right -> FlyWire right (FlyWire right stimulated) | FAILED | FAILED | held |

## Dose

Dose chosen per test fold by the rule of the plan (highest median outcome on 12 fitting-fold stimuli), primary outcome:

| direction | wiring-chosen, folds 0 to 4 | oracle, folds 0 to 4 |
|---|---|---|
| FlyWire left -> male left (male left stimulated) | 1, 0.25, 1, 1, 0.5 | 2, 0.25, 2, 2, 2 |
| FlyWire right -> male right (male right stimulated) | 0.25, 0.25, 0.25, 0.25, 0.25 | 0.25, 0.25, 0.25, 0.25, 0.5 |
| male left -> FlyWire left (FlyWire left stimulated) | 2, 0.25, 0.25, 0.25, 2 | 0.25, 0.5, 0.5, 0.5, 2 |
| male right -> FlyWire right (FlyWire right stimulated) | 0.25, 0.25, 0.25, 1, 0.25 | 0.25, 0.25, 0.25, 0.25, 2 |

Median outcome at each dose over all stimuli (descriptive; this includes test stimuli and played no part in choosing the dose):

| direction | condition | 0.25 | 0.5 | 1 | 2 |
|---|---|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | **wiring-chosen** | 0.352 | 0.353 | 0.339 | 0.317 |
| FlyWire left -> male left (male left stimulated) | oracle (uses the stimulated animal) | 0.360 | 0.361 | 0.358 | 0.349 |
| FlyWire right -> male right (male right stimulated) | **wiring-chosen** | 0.252 | 0.271 | 0.211 | 0.172 |
| FlyWire right -> male right (male right stimulated) | oracle (uses the stimulated animal) | 0.261 | 0.239 | 0.228 | 0.232 |
| male left -> FlyWire left (FlyWire left stimulated) | **wiring-chosen** | 0.340 | 0.338 | 0.307 | 0.279 |
| male left -> FlyWire left (FlyWire left stimulated) | oracle (uses the stimulated animal) | 0.352 | 0.355 | 0.301 | 0.263 |
| male right -> FlyWire right (FlyWire right stimulated) | **wiring-chosen** | 0.262 | 0.251 | 0.238 | 0.225 |
| male right -> FlyWire right (FlyWire right stimulated) | oracle (uses the stimulated animal) | 0.270 | 0.243 | 0.227 | 0.240 |

## Cost and guard

| direction | neurons stimulated (median, wiring-chosen, dose 1) | summed absolute drive, mV of g per s | stimuli tripping the guard, by run (only runs with any) |
|---|---|---|---|
| FlyWire left -> male left (male left stimulated) | 25 | 36783.8 | wiring_d0.5: 1, places_d1: 1, places_d2: 1, target_d1: 1, permuted_d0.5: 1, permuted_d1: 3, permuted_d2: 7 |
| FlyWire right -> male right (male right stimulated) | 22 | 29413.9 | places_d2: 1, permuted_d1: 1, permuted_d2: 1, oracle_d0.5: 1 |
| male left -> FlyWire left (FlyWire left stimulated) | 23 | 35250.4 | places_d1: 1, places_d2: 2, permuted_d1: 2, permuted_d2: 1, oracle_d1: 1, oracle_d2: 1 |
| male right -> FlyWire right (FlyWire right stimulated) | 22 | 31443.5 | places_d1: 4, places_d2: 5, permuted_d1: 1, permuted_d2: 1 |

## Reading the two outcomes together

- On all units the wiring-chosen stimulation raises agreement in every direction (medians 0.592 to 0.681 without, 0.821 to 0.868 with). On the units that receive no drive it does not (median change -0.0024 to +0.0067), and neither does the oracle (-0.0012 to +0.0047). As fixed in the plan, a gain that appears only on all units is a gain on the stimulated cells themselves: the drive moves the cells it is applied to and the change does not travel on to the rest in a way that helps.
- On all units the "wrong wiring" control gains almost as much as the wiring-chosen pattern (wiring-chosen ahead by 0.013 to 0.036). Both push the units with the largest wanted change towards the target; knowing the wiring adds little to that. The "wrong places" control lowers agreement and the "wrong target" control leaves it unchanged, so what matters on all units is driving the right cells towards the right target, not the wiring-derived prediction.
- The primary outcome is undefined for many stimuli (50 to 73 excluded per direction, against 8 to 20 on all units): once the up to 100 units stimulated in any condition are removed, the remaining units are silent in at least one trial for those stimuli and a correlation cannot be computed. Without the stimulated units the two animals agree much less to begin with (0.245 to 0.367), which says that the agreement measured on all units is carried by a small number of strongly responding units. This property of the metric was not anticipated in the plan.

## What this does and does not show

- The actuator adds current to every non-sensory neuron of a cell type at once; no experiment can do that today. Both animals run in one neuron model.
- The oracle is a reference, not an upper bound: it uses the same crude conversion from wanted rate to drive.
- A "same wiring" control is degenerate in this design (zero wanted change, nothing stimulated) and was not run, as the plan states.

## Deviations from the plan

- None.
