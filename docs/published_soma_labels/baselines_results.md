# Stronger learned baselines and a learning curve: results

Plan: `docs/analysis_plan_baselines.md` (frozen before any learner was fitted to brain data). Written by `scripts/xa_baselines_report.py` from `results/baselines/`; the verdicts are also in `results/baselines/summary.json`. Two-animal study on the male brain from the official files; new channels; hyper-parameters of the new learners tuned by leaving whole channel folds out.

**Outcome. B1 failed: the wiring correction does not beat every activity-only learner (4 of 100 comparisons fail). Condition (b) of the claim decision is NOT met as the plan defines it; by that decision the claim falls back to the safe version. The closest any activity-only learner comes: W-diff ahead by 0.147 (median over test stimuli, p = 3e-28; ridge, channel-fold tuning, x2, FlyWire left -> male left). B2 failed, B3 held, B4 held.**

All 4 failing B1 comparisons involve the planned MLP, which has a numerical defect: it gives a defined score for only a small minority of the test stimuli (section 'Defined scores' below). With a corrected MLP, written after the result was seen, W-diff beats every activity-only learner in every comparison. The planned verdict is reported as it came out; the corrected one is post hoc. B2 does not depend on the MLP.

| prediction | rule | outcome |
|---|---|---|
| B1 | W-diff beats every activity-only learner, every size, all four primary directions (p < 0.01, positive median difference) | FAILED: MLP x0.5 male left -> FlyWire left; MLP x1 male left -> FlyWire left; MLP x2 male left -> FlyWire left; MLP x4 male left -> FlyWire left |
| B2 | no activity-only learner beats r0 in three or more directions at any size | FAILED: ridge, channel-fold tuning x0.5 in 3 of 4; ridge, channel-fold tuning x1 in 4 of 4; ridge, channel-fold tuning x2 in 4 of 4; ridge, channel-fold tuning x4 in 4 of 4; reduced-rank ridge x0.5 in 4 of 4; reduced-rank ridge x1 in 4 of 4; reduced-rank ridge x2 in 3 of 4; reduced-rank ridge x4 in 4 of 4; kernel ridge x0.25 in 4 of 4; kernel ridge x0.5 in 4 of 4; kernel ridge x1 in 4 of 4; kernel ridge x2 in 4 of 4; kernel ridge x4 in 4 of 4 |
| B3 | at x4 the best activity-only learner is still more than half as far from W-diff as the best one at x1, in at least three directions | held (4 of 4) |
| B4 | wired ridge beats r0 at x1 in at least three directions, and W-diff beats wired ridge at x1 in all four | held (beats r0 in 3 of 4; W-diff beats it in 4 of 4) |

Reproduction check: at the current training size the medians of r0, r3 and W-diff computed here equal those of `results/crossanimal_official/results.json` for all 8 pairs.

Fitting stimuli per test fold, by size: x0.25: 30 to 30; x0.5: 59 to 60; x1: 118 to 120; x2: 236 to 240; x4: 472 to 480.

## Learning curves, new channels (median pattern correlation with the target animal)

**FlyWire left -> male left** (2273 units)

| predictor | x0.25 | x0.5 | x1 | x2 | x4 | beats r0 at x4 | W-diff minus it at x4 (p) |
|---|---|---|---|---|---|---|---|
| r0 (no correction) | 0.677 | 0.677 | 0.677 | 0.677 | 0.677 |  |  |
| r3 ridge (as in the main study) | 0.651 | 0.625 | 0.594 | 0.492 | 0.509 | no (-0.096, p = 3e-21) | +0.299 (3e-30) |
| ridge, channel-fold tuning | 0.626 | 0.656 | 0.683 | 0.695 | 0.690 | yes (+0.007, p = 2e-15) | +0.150 (7e-28) |
| reduced-rank ridge | 0.630 | 0.684 | 0.683 | 0.690 | 0.685 | yes (+0.002, p = 6e-11) | +0.165 (9e-28) |
| kernel ridge | 0.685 | 0.686 | 0.689 | 0.686 | 0.679 | yes (+0.010, p = 1e-03) | +0.161 (3e-29) |
| MLP | 0.077 | 0.072 | 0.100 | 0.059 | 0.307 | no (+0.022, p = 0.3) | +0.473 (3e-05) |
| wired ridge (hybrid) | 0.677 | 0.677 | 0.678 | 0.672 | 0.674 | yes (+0.000, p = 9e-12) | +0.167 (2e-27) |
| **W-diff** | 0.868 | 0.873 | 0.874 | 0.868 | 0.870 | yes (+0.164, p = 2e-27) |  |

**FlyWire right -> male right** (1631 units)

| predictor | x0.25 | x0.5 | x1 | x2 | x4 | beats r0 at x4 | W-diff minus it at x4 (p) |
|---|---|---|---|---|---|---|---|
| r0 (no correction) | 0.591 | 0.591 | 0.591 | 0.591 | 0.591 |  |  |
| r3 ridge (as in the main study) | 0.625 | 0.519 | 0.418 | 0.357 | 0.329 | no (-0.206, p = 3e-23) | +0.469 (1e-28) |
| ridge, channel-fold tuning | 0.638 | 0.632 | 0.626 | 0.639 | 0.632 | yes (+0.017, p = 3e-11) | +0.188 (3e-28) |
| reduced-rank ridge | 0.595 | 0.632 | 0.606 | 0.603 | 0.602 | yes (+0.010, p = 5e-08) | +0.190 (3e-28) |
| kernel ridge | 0.605 | 0.652 | 0.659 | 0.654 | 0.653 | yes (+0.014, p = 1e-07) | +0.179 (6e-29) |
| MLP | 0.310 | 0.322 | 0.000 | 0.000 | 0.306 | no (-0.013, p = 0.007) | +0.409 (1e-04) |
| wired ridge (hybrid) | 0.551 | 0.552 | 0.549 | 0.575 | 0.546 | no (+0.000, p = 0.003) | +0.241 (3e-28) |
| **W-diff** | 0.832 | 0.837 | 0.841 | 0.840 | 0.842 | yes (+0.212, p = 3e-28) |  |

**male left -> FlyWire left** (2273 units)

| predictor | x0.25 | x0.5 | x1 | x2 | x4 | beats r0 at x4 | W-diff minus it at x4 (p) |
|---|---|---|---|---|---|---|---|
| r0 (no correction) | 0.683 | 0.683 | 0.683 | 0.683 | 0.683 |  |  |
| r3 ridge (as in the main study) | 0.661 | 0.625 | 0.585 | 0.558 | 0.527 | no (-0.188, p = 3e-14) | +0.366 (7e-28) |
| ridge, channel-fold tuning | 0.696 | 0.696 | 0.702 | 0.705 | 0.705 | yes (+0.004, p = 3e-05) | +0.170 (6e-24) |
| reduced-rank ridge | 0.696 | 0.694 | 0.698 | 0.653 | 0.698 | yes (+0.002, p = 2e-04) | +0.175 (1e-23) |
| kernel ridge | 0.697 | 0.700 | 0.693 | 0.714 | 0.709 | yes (+0.015, p = 5e-08) | +0.166 (6e-24) |
| MLP | 0.041 | 0.473 | 0.476 | 0.554 | 0.579 | no (+0.043, p = 0.6) | +0.200 (0.04) |
| wired ridge (hybrid) | 0.700 | 0.700 | 0.702 | 0.704 | 0.700 | yes (+0.008, p = 3e-13) | +0.158 (8e-23) |
| **W-diff** | 0.901 | 0.906 | 0.908 | 0.908 | 0.908 | yes (+0.182, p = 2e-24) |  |

**male right -> FlyWire right** (1631 units)

| predictor | x0.25 | x0.5 | x1 | x2 | x4 | beats r0 at x4 | W-diff minus it at x4 (p) |
|---|---|---|---|---|---|---|---|
| r0 (no correction) | 0.591 | 0.591 | 0.591 | 0.591 | 0.591 |  |  |
| r3 ridge (as in the main study) | 0.620 | 0.569 | 0.511 | 0.463 | 0.443 | no (-0.131, p = 3e-22) | +0.376 (4e-28) |
| ridge, channel-fold tuning | 0.623 | 0.639 | 0.638 | 0.632 | 0.628 | yes (+0.002, p = 5e-04) | +0.212 (2e-26) |
| reduced-rank ridge | 0.608 | 0.611 | 0.635 | 0.615 | 0.632 | yes (+0.001, p = 0.005) | +0.216 (2e-26) |
| kernel ridge | 0.609 | 0.630 | 0.623 | 0.612 | 0.621 | yes (+0.011, p = 2e-09) | +0.213 (4e-28) |
| MLP | 0.025 | 0.079 | 0.255 | 0.157 | 0.261 | no (+0.038, p = 0.4) | +0.374 (5e-06) |
| wired ridge (hybrid) | 0.616 | 0.677 | 0.678 | 0.675 | 0.676 | yes (+0.030, p = 9e-14) | +0.172 (3e-25) |
| **W-diff** | 0.867 | 0.871 | 0.868 | 0.866 | 0.865 | yes (+0.235, p = 2e-26) |  |

## B3 in detail

| direction | best activity-only learner at x1 | W-diff minus it | best at x4 | W-diff minus it | gap still more than half |
|---|---|---|---|---|---|
| FlyWire left -> male left | kernel ridge | +0.164 | ridge, channel-fold tuning | +0.150 | yes |
| FlyWire right -> male right | kernel ridge | +0.185 | kernel ridge | +0.179 | yes |
| male left -> FlyWire left | ridge, channel-fold tuning | +0.165 | kernel ridge | +0.166 | yes |
| male right -> FlyWire right | ridge, channel-fold tuning | +0.207 | reduced-rank ridge | +0.216 | yes |

## Known channels, current size (can the learners learn at all?)

| predictor | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right | beats r0 in |
|---|---|---|---|---|---|
| r0 (no correction) | 0.612 | 0.550 | 0.610 | 0.545 |  |
| r3 ridge (as in the main study) | 0.969 | 0.972 | 0.984 | 0.973 | 4 of 4 |
| ridge, channel-fold tuning | 0.946 | 0.897 | 0.913 | 0.903 | 4 of 4 |
| reduced-rank ridge | 0.893 | 0.874 | 0.823 | 0.889 | 4 of 4 |
| kernel ridge | 0.920 | 0.925 | 0.790 | 0.708 | 4 of 4 |
| MLP | 0.895 | 0.919 | 0.918 | 0.873 | 4 of 4 |
| wired ridge (hybrid) | 0.617 | 0.704 | 0.958 | 0.908 | 4 of 4 |
| **W-diff** | 0.854 | 0.828 | 0.902 | 0.885 |  |

## Within one animal, left vs right, current size (reported, not part of the predictions)

| predictor | FlyWire left -> FlyWire right | FlyWire right -> FlyWire left | male left -> male right | male right -> male left |
|---|---|---|---|---|
| r0 (no correction) | 0.814 | 0.814 | 0.762 | 0.767 |
| r3 ridge (as in the main study) | 0.690 | 0.648 | 0.580 | 0.604 |
| ridge, channel-fold tuning | 0.797 | 0.820 | 0.764 | 0.775 |
| reduced-rank ridge | 0.789 | 0.810 | 0.760 | 0.763 |
| kernel ridge | 0.796 | 0.808 | 0.779 | 0.774 |
| MLP | 0.000 | 0.184 | 0.754 | 0.132 |
| wired ridge (hybrid) | 0.801 | 0.818 | 0.782 | 0.770 |
| **W-diff** | 0.923 | 0.934 | 0.892 | 0.926 |

## Defined scores, and a corrected MLP (post hoc, not in the plan)

A score is undefined when a prediction is constant or not finite. Number of test stimuli with a defined score, smallest and largest over sizes:

| predictor | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| r3 ridge (as in the main study) | 173 to 173 | 162 to 162 | 169 to 169 | 163 to 163 |
| ridge, channel-fold tuning | 173 to 173 | 162 to 162 | 169 to 169 | 163 to 163 |
| reduced-rank ridge | 173 to 173 | 162 to 162 | 169 to 169 | 163 to 163 |
| kernel ridge | 176 to 176 | 164 to 164 | 169 to 169 | 171 to 171 |
| MLP | 9 to 16 | 12 to 28 | 9 to 18 | 17 to 22 |
| wired ridge (hybrid) | 173 to 173 | 162 to 162 | 169 to 169 | 163 to 163 |
| MLP, corrected preprocessing (post hoc) | 176 to 176 | 164 to 164 | 169 to 169 | 171 to 171 |
| **W-diff** | 176 to 176 | 164 to 164 | 169 to 169 | 171 to 171 |

The MLP of the plan divides each input by that unit's own standard deviation over the fitting stimuli. A unit that is silent in fitting and active for a new channel is divided by about 1e-6, the output overflows, and the score is undefined for most test stimuli. Where it fails B1, W-diff is ahead by a wide margin on the few stimuli with a defined score, but with so few stimuli the test cannot reach p < 0.01. That is a defect of my preprocessing, found after the run. `MLPRobust` (one scale for all units, predicted log-rate kept in the fitted range) is the same network without it. It was written after the results above were seen, so it is reported here and does not replace the planned verdicts.

| direction | x0.25 | x0.5 | x1 | x2 | x4 | W-diff minus it at x4 (p) | known channels |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | 0.656 | 0.651 | 0.640 | 0.615 | 0.626 | +0.224 (7e-30) | 0.911 |
| FlyWire right -> male right | 0.610 | 0.600 | 0.608 | 0.589 | 0.599 | +0.236 (1e-28) | 0.923 |
| male left -> FlyWire left | 0.627 | 0.597 | 0.593 | 0.596 | 0.605 | +0.222 (1e-24) | 0.928 |
| male right -> FlyWire right | 0.615 | 0.611 | 0.594 | 0.599 | 0.586 | +0.256 (5e-28) | 0.899 |

With the corrected MLP in place of the planned one, B1 would read: held. The corrected MLP beats r0 on new channels in this many of the four directions, by size: x0.25: 1, x0.5: 0, x1: 0, x2: 0, x4: 0.

## What this does and does not show

- Five learners and five training-set sizes do not exhaust learned maps. The statement is about these learners, with up to four times the paired data of the main study, on 25 touch and taste channels, in one neuron model.
- The wired ridge is a hybrid: it learns its weights from paired activity but takes its inputs from the target wiring. Its row says what wiring used as structure for a learned map achieves; it is not an activity-only learner.
- The MLP is small and trained for a fixed number of steps.

## Deviations from the plan

- Two analysis jobs ran at the same time on the first attempt (19065 and 19067; a waiting session that had lost its connection submitted the second). They compute the same thing and wrote the same files. The numbers in this document come from a later single run.
- The corrected MLP and the table of defined scores are post hoc (see that section). The planned verdicts B1 to B4 are computed with the learners of the plan, including the defective MLP.
- No other deviations.
