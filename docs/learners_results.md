# Learned maps with widened grids and clipped predictions: results

Plan: `docs/analysis_plan_learners.md` (frozen before any of this was computed). Written by `scripts/xa_learners_report.py` from `results/learners/`; the verdicts are also in `results/learners/summary.json`. Analysis only, on the simulations of the official rerun and the additional fitting stimuli of the baselines study. Predictions are clipped to 0 to 454.545 Hz; a grid is widened while its edge still gains more than 0.001 in the inner cross-validation, at most 6 steps per side.

Reproduction check (with the frozen grids and without clipping, the medians equal `results/baselines` at every size and `results/controls` at the current size, to four decimals): **holds**.

**Outcome. L1 held; L2 held; L3 held; L4 held. Every search ended inside its grid, on a plateau or at a bound.**

Every test is over distinct channel sets (stimuli that differ only in rates are averaged first). A comparison holds in a direction when the median over channel sets is positive and p < 0.01. Cells show: median difference (p; channel sets better / worse of all); **no** marks a direction where the comparison does not hold.

## Verdicts

|  | prediction | outcome |
|---|---|---|
| L1 | current training size: W-diff beats the best learned map (any variant computed here), all four directions | **held** (4 of 4). Best learned map: FlyWire left -> male left: ridge, channel-fold tuning: widened grid, clipped; FlyWire right -> male right: kernel ridge: frozen grid, not clipped (as before); male left -> FlyWire left: ridge, channel-fold tuning: frozen grid, clipped; male right -> FlyWire right: gain per unit, channel-fold tuning: frozen grid, not clipped (as before) |
| L2 | four times the paired data: the same | **held** (4 of 4). Best learned map: FlyWire left -> male left: ridge, channel-fold tuning: frozen grid, clipped; FlyWire right -> male right: ridge, channel-fold tuning: widened grid, clipped; male left -> FlyWire left: ridge, channel-fold tuning: frozen grid, clipped; male right -> FlyWire right: gain per unit, channel-fold tuning: frozen grid, not clipped (as before) |
| L3 | no activity-only learned map gains a quarter of what W-diff gains over no correction (median over channel sets), any direction, either size | **held**. Largest: 0.16 of W-diff's gain (ridge, channel-fold tuning: widened grid, clipped, x4, FlyWire right -> male right) |
| L4 | W-diff beats the wired ridge (widened grid, clipped), all four directions, both sizes | **held** |

Size of the learned gain, for the claim's wording. Largest gain of any activity-only learned map over no correction: **+0.033** as the median over channel sets (ridge, channel-fold tuning: widened grid, clipped, x4, FlyWire right -> male right); **+0.032** as the paired median over test stimuli (ridge, channel-fold tuning: widened grid, clipped, x4, FlyWire right -> male right), the quantity that was 0.019 with the frozen grids.

## Current training size (x1; fitting stimuli per fold 118 to 120)

Median pattern correlation with the target connectome over test stimuli (new channels):

| predictor | FlyWire left -> male left (2273 units) | FlyWire right -> male right (1631 units) | male left -> FlyWire left (2273 units) | male right -> FlyWire right (1631 units) |
|---|---|---|---|---|
| r0 (no correction) | 0.677 | 0.591 | 0.683 | 0.591 |
| r1 global gain | 0.677 | 0.591 | 0.683 | 0.591 |
| r2 gain per unit (as in the main study) | 0.626 | 0.598 | 0.555 | 0.558 |
| r3 ridge (as in the main study) | 0.594 | 0.418 | 0.585 | 0.511 |
| r3 ridge, clipped | 0.635 | 0.578 | 0.629 | 0.547 |
| gain per unit, channel-fold tuning: frozen grid, not clipped (as before) | 0.699 | 0.626 | 0.705 | 0.658 |
| gain per unit, channel-fold tuning: frozen grid, clipped | 0.699 | 0.626 | 0.705 | 0.658 |
| gain per unit, channel-fold tuning: widened grid, clipped | 0.699 | 0.626 | 0.705 | 0.658 |
| ridge, channel-fold tuning: frozen grid, not clipped (as before) | 0.683 | 0.626 | 0.702 | 0.638 |
| ridge, channel-fold tuning: frozen grid, clipped | 0.687 | 0.639 | 0.716 | 0.655 |
| ridge, channel-fold tuning: widened grid, clipped | 0.700 | 0.655 | 0.696 | 0.648 |
| reduced-rank ridge: frozen grid, not clipped (as before) | 0.683 | 0.606 | 0.698 | 0.635 |
| reduced-rank ridge: frozen grid, clipped | 0.691 | 0.629 | 0.708 | 0.654 |
| reduced-rank ridge: widened grid, clipped | 0.699 | 0.638 | 0.708 | 0.654 |
| kernel ridge: frozen grid, not clipped (as before) | 0.689 | 0.659 | 0.693 | 0.623 |
| kernel ridge: frozen grid, clipped | 0.689 | 0.659 | 0.693 | 0.623 |
| kernel ridge: widened grid, clipped | 0.690 | 0.659 | 0.693 | 0.622 |
| MLP (corrected preprocessing): frozen grid, not clipped (as before) | 0.639 | 0.608 | 0.592 | 0.593 |
| MLP (corrected preprocessing): frozen grid, clipped | 0.639 | 0.609 | 0.602 | 0.593 |
| MLP (corrected preprocessing): widened grid, clipped | 0.667 | 0.583 | 0.687 | 0.612 |
| wired ridge (hybrid): frozen grid, not clipped (as before) | 0.678 | 0.549 | 0.702 | 0.678 |
| wired ridge (hybrid): frozen grid, clipped | 0.678 | 0.549 | 0.702 | 0.678 |
| wired ridge (hybrid): widened grid, clipped | 0.678 | 0.549 | 0.702 | 0.678 |
| **W-diff** | 0.874 | 0.841 | 0.908 | 0.868 |

W-diff against the best learned map:

| source -> target | channel sets | best learned map | its median | W-diff | W-diff minus it |
|---|---|---|---|---|---|
| FlyWire left -> male left | 97 | ridge, channel-fold tuning: widened grid, clipped | 0.700 | 0.874 | +0.135 (p = 2e-15; 88 / 7 of 95) |
| FlyWire right -> male right | 98 | kernel ridge: frozen grid, not clipped (as before) | 0.659 | 0.841 | +0.185 (p = 9e-17; 90 / 4 of 94) |
| male left -> FlyWire left | 97 | ridge, channel-fold tuning: frozen grid, clipped | 0.716 | 0.908 | +0.150 (p = 9e-13; 87 / 8 of 95) |
| male right -> FlyWire right | 98 | gain per unit, channel-fold tuning: frozen grid, not clipped (as before) | 0.658 | 0.868 | +0.204 (p = 8e-15; 85 / 8 of 93) |

Gain over no correction, median over channel sets (in brackets: as a fraction of W-diff's gain in that direction):

| predictor | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| r1 global gain | +0.000 (0.00) | +0.000 (0.00) | +0.000 (0.00) | +0.000 (0.00) |
| r2 gain per unit (as in the main study) | -0.030 (-0.18) | -0.003 (-0.01) | -0.076 (-0.45) | -0.035 (-0.16) |
| r3 ridge (as in the main study) | -0.030 (-0.18) | -0.096 (-0.47) | -0.091 (-0.53) | -0.058 (-0.26) |
| r3 ridge, clipped | -0.007 (-0.04) | -0.009 (-0.04) | -0.028 (-0.16) | -0.031 (-0.14) |
| gain per unit, channel-fold tuning: widened grid, clipped | +0.006 (0.03) | +0.009 (0.04) | +0.012 (0.07) | +0.012 (0.05) |
| ridge, channel-fold tuning: widened grid, clipped | +0.011 (0.07) | +0.027 (0.13) | +0.005 (0.03) | +0.011 (0.05) |
| reduced-rank ridge: widened grid, clipped | +0.009 (0.05) | +0.021 (0.10) | +0.015 (0.09) | +0.013 (0.06) |
| kernel ridge: widened grid, clipped | +0.010 (0.06) | +0.014 (0.07) | +0.003 (0.02) | +0.016 (0.07) |
| MLP (corrected preprocessing): widened grid, clipped | +0.000 (0.00) | +0.000 (0.00) | +0.000 (0.00) | +0.000 (0.00) |
| wired ridge (hybrid): widened grid, clipped | +0.000 | +0.000 | +0.008 | +0.032 |
| **W-diff** | +0.168 | +0.206 | +0.171 | +0.223 |

W-diff minus each learned map with the widened grid (reported; the prediction is about the best one):

| predictor | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| r1 global gain | +0.168 (p = 2e-15; 88 / 7 of 95) | +0.206 (p = 7e-17; 91 / 2 of 93) | +0.171 (p = 2e-13; 87 / 8 of 95) | +0.223 (p = 3e-15; 85 / 8 of 93) |
| r2 gain per unit (as in the main study) | +0.231 (p = 1e-15; 91 / 4 of 95) | +0.224 (p = 1e-16; 90 / 3 of 93) | +0.289 (p = 2e-15; 87 / 8 of 95) | +0.282 (p = 1e-15; 86 / 7 of 93) |
| r3 ridge (as in the main study) | +0.253 (p = 3e-16; 94 / 1 of 95) | +0.333 (p = 6e-17; 92 / 1 of 93) | +0.308 (p = 2e-15; 87 / 8 of 95) | +0.297 (p = 4e-16; 88 / 5 of 93) |
| r3 ridge, clipped | +0.200 (p = 3e-16; 93 / 2 of 95) | +0.257 (p = 6e-17; 92 / 1 of 93) | +0.243 (p = 2e-14; 87 / 8 of 95) | +0.282 (p = 7e-16; 88 / 5 of 93) |
| gain per unit, channel-fold tuning: widened grid, clipped | +0.140 (p = 3e-15; 88 / 7 of 95) | +0.200 (p = 7e-17; 91 / 2 of 93) | +0.175 (p = 2e-13; 90 / 5 of 95) | +0.204 (p = 8e-15; 85 / 8 of 93) |
| ridge, channel-fold tuning: widened grid, clipped | +0.135 (p = 2e-15; 88 / 7 of 95) | +0.181 (p = 7e-17; 91 / 2 of 93) | +0.167 (p = 5e-13; 87 / 8 of 95) | +0.194 (p = 8e-15; 85 / 8 of 93) |
| reduced-rank ridge: widened grid, clipped | +0.135 (p = 2e-15; 87 / 8 of 95) | +0.181 (p = 7e-17; 91 / 2 of 93) | +0.147 (p = 7e-13; 87 / 8 of 95) | +0.184 (p = 7e-15; 85 / 8 of 93) |
| kernel ridge: widened grid, clipped | +0.157 (p = 3e-16; 91 / 6 of 97) | +0.185 (p = 9e-17; 90 / 4 of 94) | +0.179 (p = 3e-13; 87 / 8 of 95) | +0.212 (p = 6e-16; 89 / 7 of 96) |
| MLP (corrected preprocessing): widened grid, clipped | +0.169 (p = 5e-16; 91 / 6 of 97) | +0.240 (p = 5e-17; 92 / 2 of 94) | +0.167 (p = 1e-12; 86 / 9 of 95) | +0.234 (p = 3e-16; 89 / 7 of 96) |
| wired ridge (hybrid): widened grid, clipped | +0.166 (p = 2e-15; 89 / 6 of 95) | +0.248 (p = 7e-17; 91 / 2 of 93) | +0.151 (p = 2e-12; 87 / 8 of 95) | +0.164 (p = 4e-14; 85 / 8 of 93) |

## Four times the paired data (x4; fitting stimuli per fold 472 to 480)

Median pattern correlation with the target connectome over test stimuli (new channels):

| predictor | FlyWire left -> male left (2273 units) | FlyWire right -> male right (1631 units) | male left -> FlyWire left (2273 units) | male right -> FlyWire right (1631 units) |
|---|---|---|---|---|
| r0 (no correction) | 0.677 | 0.591 | 0.683 | 0.591 |
| r1 global gain | 0.677 | 0.591 | 0.683 | 0.591 |
| r2 gain per unit (as in the main study) | 0.588 | 0.586 | 0.576 | 0.539 |
| r3 ridge (as in the main study) | 0.509 | 0.329 | 0.527 | 0.443 |
| r3 ridge, clipped | 0.552 | 0.497 | 0.564 | 0.463 |
| gain per unit, channel-fold tuning: frozen grid, not clipped (as before) | 0.698 | 0.627 | 0.704 | 0.660 |
| gain per unit, channel-fold tuning: frozen grid, clipped | 0.698 | 0.627 | 0.704 | 0.660 |
| gain per unit, channel-fold tuning: widened grid, clipped | 0.698 | 0.610 | 0.704 | 0.660 |
| ridge, channel-fold tuning: frozen grid, not clipped (as before) | 0.690 | 0.632 | 0.705 | 0.628 |
| ridge, channel-fold tuning: frozen grid, clipped | 0.700 | 0.656 | 0.718 | 0.648 |
| ridge, channel-fold tuning: widened grid, clipped | 0.694 | 0.661 | 0.718 | 0.648 |
| reduced-rank ridge: frozen grid, not clipped (as before) | 0.685 | 0.602 | 0.698 | 0.632 |
| reduced-rank ridge: frozen grid, clipped | 0.686 | 0.636 | 0.714 | 0.643 |
| reduced-rank ridge: widened grid, clipped | 0.693 | 0.658 | 0.715 | 0.643 |
| kernel ridge: frozen grid, not clipped (as before) | 0.679 | 0.653 | 0.709 | 0.621 |
| kernel ridge: frozen grid, clipped | 0.679 | 0.653 | 0.709 | 0.621 |
| kernel ridge: widened grid, clipped | 0.679 | 0.653 | 0.709 | 0.621 |
| MLP (corrected preprocessing): frozen grid, not clipped (as before) | 0.627 | 0.599 | 0.609 | 0.586 |
| MLP (corrected preprocessing): frozen grid, clipped | 0.630 | 0.603 | 0.612 | 0.586 |
| MLP (corrected preprocessing): widened grid, clipped | 0.632 | 0.585 | 0.667 | 0.618 |
| wired ridge (hybrid): frozen grid, not clipped (as before) | 0.674 | 0.546 | 0.700 | 0.676 |
| wired ridge (hybrid): frozen grid, clipped | 0.674 | 0.546 | 0.700 | 0.676 |
| wired ridge (hybrid): widened grid, clipped | 0.674 | 0.546 | 0.700 | 0.676 |
| **W-diff** | 0.870 | 0.842 | 0.908 | 0.865 |

W-diff against the best learned map:

| source -> target | channel sets | best learned map | its median | W-diff | W-diff minus it |
|---|---|---|---|---|---|
| FlyWire left -> male left | 97 | ridge, channel-fold tuning: frozen grid, clipped | 0.700 | 0.870 | +0.142 (p = 2e-15; 87 / 8 of 95) |
| FlyWire right -> male right | 98 | ridge, channel-fold tuning: widened grid, clipped | 0.661 | 0.842 | +0.175 (p = 7e-17; 91 / 2 of 93) |
| male left -> FlyWire left | 97 | ridge, channel-fold tuning: frozen grid, clipped | 0.718 | 0.908 | +0.155 (p = 6e-13; 87 / 8 of 95) |
| male right -> FlyWire right | 98 | gain per unit, channel-fold tuning: frozen grid, not clipped (as before) | 0.660 | 0.865 | +0.203 (p = 8e-15; 85 / 8 of 93) |

Gain over no correction, median over channel sets (in brackets: as a fraction of W-diff's gain in that direction):

| predictor | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| r1 global gain | +0.000 (0.00) | +0.000 (0.00) | +0.000 (0.00) | +0.000 (0.00) |
| r2 gain per unit (as in the main study) | -0.047 (-0.28) | -0.026 (-0.13) | -0.073 (-0.43) | -0.040 (-0.18) |
| r3 ridge (as in the main study) | -0.131 (-0.79) | -0.220 (-1.07) | -0.189 (-1.11) | -0.148 (-0.66) |
| r3 ridge, clipped | -0.089 (-0.53) | -0.072 (-0.35) | -0.127 (-0.75) | -0.121 (-0.54) |
| gain per unit, channel-fold tuning: widened grid, clipped | +0.007 (0.04) | +0.005 (0.03) | +0.012 (0.07) | +0.010 (0.04) |
| ridge, channel-fold tuning: widened grid, clipped | +0.008 (0.05) | +0.033 (0.16) | +0.013 (0.08) | +0.013 (0.06) |
| reduced-rank ridge: widened grid, clipped | +0.010 (0.06) | +0.029 (0.14) | +0.014 (0.08) | +0.011 (0.05) |
| kernel ridge: widened grid, clipped | +0.006 (0.03) | +0.015 (0.07) | +0.019 (0.11) | +0.014 (0.06) |
| MLP (corrected preprocessing): widened grid, clipped | +0.000 (0.00) | -0.000 (-0.00) | +0.000 (0.00) | +0.000 (0.00) |
| wired ridge (hybrid): widened grid, clipped | +0.000 | +0.000 | +0.009 | +0.030 |
| **W-diff** | +0.166 | +0.207 | +0.170 | +0.222 |

W-diff minus each learned map with the widened grid (reported; the prediction is about the best one):

| predictor | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| r1 global gain | +0.166 (p = 2e-15; 88 / 7 of 95) | +0.207 (p = 7e-17; 91 / 2 of 93) | +0.170 (p = 2e-13; 87 / 8 of 95) | +0.222 (p = 3e-15; 85 / 8 of 93) |
| r2 gain per unit (as in the main study) | +0.258 (p = 5e-16; 92 / 3 of 95) | +0.246 (p = 9e-17; 90 / 3 of 93) | +0.280 (p = 1e-14; 88 / 7 of 95) | +0.279 (p = 7e-16; 86 / 7 of 93) |
| r3 ridge (as in the main study) | +0.328 (p = 3e-17; 94 / 1 of 95) | +0.471 (p = 6e-17; 93 / 0 of 93) | +0.375 (p = 4e-16; 90 / 5 of 95) | +0.369 (p = 2e-16; 88 / 5 of 93) |
| r3 ridge, clipped | +0.293 (p = 6e-17; 93 / 2 of 95) | +0.304 (p = 6e-17; 93 / 0 of 93) | +0.328 (p = 2e-15; 89 / 6 of 95) | +0.336 (p = 2e-16; 88 / 5 of 93) |
| gain per unit, channel-fold tuning: widened grid, clipped | +0.135 (p = 4e-15; 88 / 7 of 95) | +0.205 (p = 8e-17; 90 / 3 of 93) | +0.155 (p = 2e-13; 88 / 7 of 95) | +0.203 (p = 8e-15; 85 / 8 of 93) |
| ridge, channel-fold tuning: widened grid, clipped | +0.159 (p = 2e-15; 87 / 8 of 95) | +0.175 (p = 7e-17; 91 / 2 of 93) | +0.155 (p = 6e-13; 87 / 8 of 95) | +0.190 (p = 7e-15; 85 / 8 of 93) |
| reduced-rank ridge: widened grid, clipped | +0.157 (p = 2e-15; 87 / 8 of 95) | +0.184 (p = 7e-17; 91 / 2 of 93) | +0.154 (p = 7e-13; 87 / 8 of 95) | +0.185 (p = 1e-14; 85 / 8 of 93) |
| kernel ridge: widened grid, clipped | +0.152 (p = 2e-16; 91 / 6 of 97) | +0.173 (p = 4e-17; 92 / 2 of 94) | +0.162 (p = 3e-13; 87 / 8 of 95) | +0.214 (p = 5e-16; 89 / 7 of 96) |
| MLP (corrected preprocessing): widened grid, clipped | +0.182 (p = 2e-16; 94 / 3 of 97) | +0.239 (p = 6e-17; 91 / 3 of 94) | +0.188 (p = 1e-13; 87 / 8 of 95) | +0.230 (p = 4e-16; 88 / 8 of 96) |
| wired ridge (hybrid): widened grid, clipped | +0.166 (p = 2e-15; 88 / 7 of 95) | +0.246 (p = 7e-17; 91 / 2 of 93) | +0.152 (p = 1e-12; 87 / 8 of 95) | +0.158 (p = 3e-14; 85 / 8 of 93) |

## Where the searches ended

One search per learner, direction, size and test fold (4 directions, 2 sizes, 5 folds). "Edge of the frozen grid": the setting the frozen grid selects is its lowest or highest value on that axis.

| learner | axis | searches | frozen choice at an edge of the frozen grid | selected values | selection moved | ended inside | on a plateau | at a bound | at the cap (still improving) | most steps widened |
|---|---|---|---|---|---|---|---|---|---|---|
| gain per unit, channel-fold tuning | lam | 40 | 0 lowest, 24 highest | 1000 to 100000 | 3 | 39 | 1 | 0 | 0 | 0 down, 2 up |
| ridge, channel-fold tuning | lam | 40 | 0 lowest, 16 highest | 100 to 10000 | 11 | 39 | 1 | 0 | 0 | 0 down, 1 up |
| reduced-rank ridge | lam | 40 | 0 lowest, 40 highest | 1000 to 100000 | 1 | 40 | 0 | 0 | 0 | 0 down, 2 up |
| reduced-rank ridge | rank | 40 | 2 lowest, 25 highest | 2 to 128 | 24 | 22 | 18 | 0 | 0 | 0 down, 3 up |
| kernel ridge | lam | 40 | 3 lowest, 27 highest | 0.001 to 10 | 1 | 39 | 1 | 0 | 0 | 1 down, 1 up |
| kernel ridge | width | 40 | 1 lowest, 25 highest | 0.5 to 64 | 11 | 32 | 8 | 0 | 0 | 1 down, 5 up |
| MLP (corrected preprocessing) | hidden | 40 | 30 lowest, 10 highest | 16 to 1024 | 34 | 6 | 22 | 12 | 0 | 1 down, 1 up |
| MLP (corrected preprocessing) | decay | 40 | 3 lowest, 36 highest | 1e-05 to 1000 | 27 | 14 | 6 | 20 | 0 | 1 down, 1 up |
| wired ridge (hybrid) | lam | 40 | 0 lowest, 12 highest | 1 to 10000 | 0 | 39 | 1 | 0 | 0 | 0 down, 1 up |

## Reproduction in detail

| source -> target | medians compared with `results/baselines` | with `results/controls` | largest difference | frozen selections equal to the stored ones | MLP on CPU here against GPU there (medians) |
|---|---|---|---|---|---|
| FlyWire left -> male left | 14 | 7 | 0 | 40 of 40 | x1: 0.639 / 0.640; x4: 0.627 / 0.626 |
| FlyWire right -> male right | 14 | 7 | 0 | 40 of 40 | x1: 0.608 / 0.608; x4: 0.599 / 0.599 |
| male left -> FlyWire left | 14 | 7 | 0 | 40 of 40 | x1: 0.592 / 0.593; x4: 0.609 / 0.605 |
| male right -> FlyWire right | 14 | 7 | 0 | 40 of 40 | x1: 0.593 / 0.594; x4: 0.586 / 0.586 |

The MLP is trained on CPU here and was trained on GPU in the baselines study; its medians are shown for comparison and are not part of the check.

## Limits

- One pair of connectomes, four simulated instances; the four directions are not independent. Touch and taste channels.
- Six learners. Widening a grid shows that these learners were not held back by their grids; it does not show that no learned map could do better.
- "Best learned map" is chosen by its test median, which favours the learned maps.
- The upper clip is given to the learned maps only; W-diff is as in the main analysis (clipped at zero).

## Deviations from the plan

- None.
