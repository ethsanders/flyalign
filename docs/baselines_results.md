# Stronger learned baselines and a learning curve: results

Plan: `docs/analysis_plan_baselines.md` (frozen before any learner was fitted to brain data). Written by `scripts/xa_baselines_report.py` from `results/baselines/`; the verdicts are also in `results/baselines/summary.json`. Two-animal study on the male brain from the official files; new channels; hyper-parameters of the new learners tuned by leaving whole channel folds out.

**Outcome. B1 failed: the wiring correction does not beat every activity-only learner (4 of 100 comparisons fail). Condition (b) of the claim decision is NOT met as the plan defines it; by that decision the claim falls back to the safe version. The closest any activity-only learner comes: W-diff ahead by 0.130 (median over test stimuli, p = 0.09; MLP, x2, male left -> FlyWire left). B2 failed, B3 held, B4 held.**

All 4 failing B1 comparisons involve the planned MLP, which has a numerical defect: it gives a defined score for only a small minority of the test stimuli (section 'Defined scores' below). With a corrected MLP, written after the result was seen, W-diff beats every activity-only learner in every comparison. The planned verdict is reported as it came out; the corrected one is post hoc. B2 does not depend on the MLP.

| prediction | rule | outcome |
|---|---|---|
| B1 | W-diff beats every activity-only learner, every size, all four primary directions (p < 0.01, positive median difference) | FAILED: MLP x0.5 male left -> FlyWire left; MLP x1 male left -> FlyWire left; MLP x2 male left -> FlyWire left; MLP x4 male left -> FlyWire left |
| B2 | no activity-only learner beats r0 in three or more directions at any size | FAILED: ridge, channel-fold tuning x1 in 3 of 4; ridge, channel-fold tuning x2 in 4 of 4; ridge, channel-fold tuning x4 in 4 of 4; kernel ridge x0.25 in 4 of 4; kernel ridge x0.5 in 4 of 4; kernel ridge x1 in 3 of 4; kernel ridge x2 in 3 of 4; kernel ridge x4 in 4 of 4 |
| B3 | at x4 the best activity-only learner is still more than half as far from W-diff as the best one at x1, in at least three directions | held (4 of 4) |
| B4 | wired ridge beats r0 at x1 in at least three directions, and W-diff beats wired ridge at x1 in all four | held (beats r0 in 3 of 4; W-diff beats it in 4 of 4) |

Reproduction check: at the current training size the medians of r0, r3 and W-diff computed here equal those of `results/crossanimal_official/results.json` for all 8 pairs.

Fitting stimuli per test fold, by size: x0.25: 30 to 30; x0.5: 59 to 60; x1: 118 to 120; x2: 236 to 240; x4: 472 to 480.

## Learning curves, new channels (median pattern correlation with the target animal)

**FlyWire left -> male left** (2260 units)

| predictor | x0.25 | x0.5 | x1 | x2 | x4 | beats r0 at x4 | W-diff minus it at x4 (p) |
|---|---|---|---|---|---|---|---|
| r0 (no correction) | 0.691 | 0.691 | 0.691 | 0.691 | 0.691 |  |  |
| r3 ridge (as in the main study) | 0.657 | 0.634 | 0.614 | 0.494 | 0.520 | no (-0.124, p = 3e-22) | +0.290 (3e-30) |
| ridge, channel-fold tuning | 0.652 | 0.663 | 0.694 | 0.708 | 0.703 | yes (+0.003, p = 3e-08) | +0.143 (1e-27) |
| reduced-rank ridge | 0.652 | 0.700 | 0.699 | 0.700 | 0.699 | no (+0.001, p = 0.01) | +0.153 (1e-27) |
| kernel ridge | 0.697 | 0.695 | 0.692 | 0.694 | 0.698 | yes (+0.005, p = 7e-08) | +0.140 (3e-28) |
| MLP | 0.074 | 0.079 | 0.057 | 0.058 | 0.314 | no (+0.017, p = 0.5) | +0.462 (6e-05) |
| wired ridge (hybrid) | 0.700 | 0.699 | 0.697 | 0.699 | 0.699 | yes (+0.002, p = 2e-09) | +0.147 (2e-27) |
| **W-diff** | 0.870 | 0.878 | 0.881 | 0.874 | 0.878 | yes (+0.151, p = 5e-27) |  |

**FlyWire right -> male right** (1619 units)

| predictor | x0.25 | x0.5 | x1 | x2 | x4 | beats r0 at x4 | W-diff minus it at x4 (p) |
|---|---|---|---|---|---|---|---|
| r0 (no correction) | 0.633 | 0.633 | 0.633 | 0.633 | 0.633 |  |  |
| r3 ridge (as in the main study) | 0.642 | 0.546 | 0.435 | 0.372 | 0.349 | no (-0.228, p = 9e-25) | +0.462 (1e-28) |
| ridge, channel-fold tuning | 0.640 | 0.644 | 0.669 | 0.668 | 0.655 | yes (+0.007, p = 5e-05) | +0.171 (1e-27) |
| reduced-rank ridge | 0.622 | 0.640 | 0.643 | 0.634 | 0.630 | no (-0.001, p = 0.9) | +0.185 (5e-28) |
| kernel ridge | 0.645 | 0.661 | 0.676 | 0.675 | 0.678 | yes (+0.004, p = 2e-05) | +0.160 (3e-28) |
| MLP | 0.316 | 0.321 | 0.310 | 0.187 | 0.393 | no (-0.013, p = 0.05) | +0.315 (1e-04) |
| wired ridge (hybrid) | 0.665 | 0.583 | 0.567 | 0.568 | 0.560 | no (+0.000, p = 0.004) | +0.206 (1e-27) |
| **W-diff** | 0.834 | 0.839 | 0.846 | 0.845 | 0.847 | yes (+0.177, p = 6e-28) |  |

**male left -> FlyWire left** (2260 units)

| predictor | x0.25 | x0.5 | x1 | x2 | x4 | beats r0 at x4 | W-diff minus it at x4 (p) |
|---|---|---|---|---|---|---|---|
| r0 (no correction) | 0.696 | 0.696 | 0.696 | 0.696 | 0.696 |  |  |
| r3 ridge (as in the main study) | 0.664 | 0.632 | 0.592 | 0.568 | 0.536 | no (-0.202, p = 5e-16) | +0.355 (8e-28) |
| ridge, channel-fold tuning | 0.704 | 0.703 | 0.703 | 0.715 | 0.714 | yes (+0.009, p = 3e-07) | +0.155 (6e-23) |
| reduced-rank ridge | 0.662 | 0.681 | 0.701 | 0.709 | 0.700 | yes (+0.002, p = 0.007) | +0.158 (3e-23) |
| kernel ridge | 0.709 | 0.710 | 0.729 | 0.718 | 0.737 | yes (+0.015, p = 9e-08) | +0.153 (3e-23) |
| MLP | 0.000 | 0.482 | 0.489 | 0.527 | 0.594 | no (+0.024, p = 0.8) | +0.156 (0.06) |
| wired ridge (hybrid) | 0.715 | 0.721 | 0.730 | 0.726 | 0.733 | yes (+0.004, p = 5e-10) | +0.148 (4e-22) |
| **W-diff** | 0.903 | 0.908 | 0.910 | 0.909 | 0.909 | yes (+0.162, p = 7e-24) |  |

**male right -> FlyWire right** (1619 units)

| predictor | x0.25 | x0.5 | x1 | x2 | x4 | beats r0 at x4 | W-diff minus it at x4 (p) |
|---|---|---|---|---|---|---|---|
| r0 (no correction) | 0.635 | 0.635 | 0.635 | 0.635 | 0.635 |  |  |
| r3 ridge (as in the main study) | 0.627 | 0.584 | 0.526 | 0.463 | 0.443 | no (-0.164, p = 2e-23) | +0.381 (4e-28) |
| ridge, channel-fold tuning | 0.639 | 0.658 | 0.607 | 0.646 | 0.633 | yes (+0.002, p = 0.002) | +0.201 (4e-26) |
| reduced-rank ridge | 0.634 | 0.635 | 0.643 | 0.637 | 0.627 | no (+0.000, p = 0.5) | +0.222 (2e-26) |
| kernel ridge | 0.645 | 0.648 | 0.627 | 0.636 | 0.643 | yes (+0.012, p = 3e-11) | +0.193 (5e-28) |
| MLP | 0.023 | 0.084 | 0.126 | 0.178 | 0.260 | no (+0.032, p = 0.5) | +0.379 (2e-06) |
| wired ridge (hybrid) | 0.694 | 0.693 | 0.679 | 0.677 | 0.677 | yes (+0.015, p = 1e-13) | +0.167 (4e-25) |
| **W-diff** | 0.877 | 0.877 | 0.878 | 0.876 | 0.873 | yes (+0.210, p = 3e-26) |  |

## B3 in detail

| direction | best activity-only learner at x1 | W-diff minus it | best at x4 | W-diff minus it | gap still more than half |
|---|---|---|---|---|---|
| FlyWire left -> male left | reduced-rank ridge | +0.147 | ridge, channel-fold tuning | +0.143 | yes |
| FlyWire right -> male right | kernel ridge | +0.165 | kernel ridge | +0.160 | yes |
| male left -> FlyWire left | kernel ridge | +0.150 | kernel ridge | +0.153 | yes |
| male right -> FlyWire right | reduced-rank ridge | +0.209 | kernel ridge | +0.193 | yes |

## Known channels, current size (can the learners learn at all?)

| predictor | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right | beats r0 in |
|---|---|---|---|---|---|
| r0 (no correction) | 0.637 | 0.587 | 0.636 | 0.585 |  |
| r3 ridge (as in the main study) | 0.969 | 0.972 | 0.984 | 0.973 | 4 of 4 |
| ridge, channel-fold tuning | 0.947 | 0.900 | 0.927 | 0.911 | 4 of 4 |
| reduced-rank ridge | 0.921 | 0.877 | 0.842 | 0.766 | 4 of 4 |
| kernel ridge | 0.938 | 0.945 | 0.851 | 0.908 | 4 of 4 |
| MLP | 0.888 | 0.921 | 0.923 | 0.884 | 4 of 4 |
| wired ridge (hybrid) | 0.795 | 0.588 | 0.959 | 0.917 | 4 of 4 |
| **W-diff** | 0.848 | 0.828 | 0.903 | 0.894 |  |

## Within one animal, left vs right, current size (reported, not part of the predictions)

| predictor | FlyWire left -> FlyWire right | FlyWire right -> FlyWire left | male left -> male right | male right -> male left |
|---|---|---|---|---|
| r0 (no correction) | 0.814 | 0.814 | 0.762 | 0.767 |
| r3 ridge (as in the main study) | 0.690 | 0.648 | 0.580 | 0.604 |
| ridge, channel-fold tuning | 0.797 | 0.820 | 0.764 | 0.775 |
| reduced-rank ridge | 0.789 | 0.810 | 0.760 | 0.763 |
| kernel ridge | 0.796 | 0.808 | 0.778 | 0.774 |
| MLP | 0.000 | 0.184 | 0.762 | 0.143 |
| wired ridge (hybrid) | 0.801 | 0.818 | 0.780 | 0.770 |
| **W-diff** | 0.923 | 0.934 | 0.892 | 0.926 |

## Defined scores, and a corrected MLP (post hoc, not in the plan)

A score is undefined when a prediction is constant or not finite. Number of test stimuli with a defined score, smallest and largest over sizes:

| predictor | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| r3 ridge (as in the main study) | 173 to 173 | 162 to 162 | 169 to 169 | 163 to 163 |
| ridge, channel-fold tuning | 173 to 173 | 162 to 162 | 169 to 169 | 163 to 163 |
| reduced-rank ridge | 173 to 173 | 162 to 162 | 169 to 169 | 163 to 163 |
| kernel ridge | 176 to 176 | 164 to 164 | 169 to 169 | 171 to 171 |
| MLP | 9 to 16 | 12 to 17 | 9 to 34 | 17 to 22 |
| wired ridge (hybrid) | 173 to 173 | 162 to 162 | 169 to 169 | 163 to 163 |
| MLP, corrected preprocessing (post hoc) | 176 to 176 | 164 to 164 | 169 to 169 | 171 to 171 |
| **W-diff** | 176 to 176 | 164 to 164 | 169 to 169 | 171 to 171 |

The MLP of the plan divides each input by that unit's own standard deviation over the fitting stimuli. A unit that is silent in fitting and active for a new channel is divided by about 1e-6, the output overflows, and the score is undefined for most test stimuli. Where it fails B1, W-diff is ahead by a wide margin on the few stimuli with a defined score, but with so few stimuli the test cannot reach p < 0.01. That is a defect of my preprocessing, found after the run. `MLPRobust` (one scale for all units, predicted log-rate kept in the fitted range) is the same network without it. It was written after the results above were seen, so it is reported here and does not replace the planned verdicts.

| direction | x0.25 | x0.5 | x1 | x2 | x4 | W-diff minus it at x4 (p) | known channels |
|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | 0.649 | 0.650 | 0.662 | 0.635 | 0.633 | +0.216 (1e-29) | 0.908 |
| FlyWire right -> male right | 0.613 | 0.606 | 0.585 | 0.588 | 0.601 | +0.204 (1e-28) | 0.928 |
| male left -> FlyWire left | 0.666 | 0.620 | 0.630 | 0.644 | 0.626 | +0.212 (2e-24) | 0.933 |
| male right -> FlyWire right | 0.614 | 0.608 | 0.617 | 0.620 | 0.599 | +0.240 (3e-28) | 0.905 |

With the corrected MLP in place of the planned one, B1 would read: held. The corrected MLP beats r0 on new channels in this many of the four directions, by size: x0.25: 0, x0.5: 0, x1: 0, x2: 0, x4: 0.

## What this does and does not show

- Five learners and five training-set sizes do not exhaust learned maps. The statement is about these learners, with up to four times the paired data of the main study, on 25 touch and taste channels, in one neuron model.
- The wired ridge is a hybrid: it learns its weights from paired activity but takes its inputs from the target wiring. Its row says what wiring used as structure for a learned map achieves; it is not an activity-only learner.
- The MLP is small and trained for a fixed number of steps.

## Deviations from the plan

- Two analysis jobs ran at the same time on the first attempt (19065 and 19067; a waiting session that had lost its connection submitted the second). They compute the same thing and wrote the same files. The numbers in this document come from a later single run.
- The corrected MLP and the table of defined scores are post hoc (see that section). The planned verdicts B1 to B4 are computed with the learners of the plan, including the defective MLP.
- No other deviations.
