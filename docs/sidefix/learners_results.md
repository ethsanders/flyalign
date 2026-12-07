# Learned maps with widened grids and clipped predictions: results

Plan: `docs/analysis_plan_learners.md` (frozen before any of this was computed). Written by `scripts/xa_learners_report.py` from `results/learners/`; the verdicts are also in `results/learners/summary.json`. Analysis only, on the simulations of the official rerun and the additional fitting stimuli of the baselines study. Predictions are clipped to 0 to 454.545 Hz; a grid is widened while its edge still gains more than 0.001 in the inner cross-validation, at most 6 steps per side.

Reproduction check (with the frozen grids and without clipping, the medians equal `results/baselines` at every size and `results/controls` at the current size, to four decimals): **DOES NOT HOLD; nothing below is to be relied on**.

**Outcome. L1 held; L2 held; L3 held; L4 held. Every search ended inside its grid, on a plateau or at a bound.**

Every test is over distinct channel sets (stimuli that differ only in rates are averaged first). A comparison holds in a direction when the median over channel sets is positive and p < 0.01. Cells show: median difference (p; channel sets better / worse of all); **no** marks a direction where the comparison does not hold.

## Verdicts

|  | prediction | outcome |
|---|---|---|
| L1 | current training size: W-diff beats the best learned map (any variant computed here), all four directions | **held** (4 of 4). Best learned map: FlyWire left -> male left: reduced-rank ridge: widened grid, clipped; FlyWire right -> male right: ridge, channel-fold tuning: frozen grid, clipped; male left -> FlyWire left: ridge, channel-fold tuning: widened grid, clipped; male right -> FlyWire right: gain per unit, channel-fold tuning: frozen grid, not clipped (as before) |
| L2 | four times the paired data: the same | **held** (4 of 4). Best learned map: FlyWire left -> male left: ridge, channel-fold tuning: frozen grid, clipped; FlyWire right -> male right: kernel ridge: frozen grid, not clipped (as before); male left -> FlyWire left: kernel ridge: widened grid, clipped; male right -> FlyWire right: ridge, channel-fold tuning: frozen grid, clipped |
| L3 | no activity-only learned map gains a quarter of what W-diff gains over no correction (median over channel sets), any direction, either size | **held**. Largest: 0.10 of W-diff's gain (ridge, channel-fold tuning: widened grid, clipped, x1, male left -> FlyWire left) |
| L4 | W-diff beats the wired ridge (widened grid, clipped), all four directions, both sizes | **held** |

Size of the learned gain, for the claim's wording. Largest gain of any activity-only learned map over no correction: **+0.017** as the median over channel sets (ridge, channel-fold tuning: widened grid, clipped, x1, male left -> FlyWire left); **+0.017** as the paired median over test stimuli (ridge, channel-fold tuning: frozen grid, clipped, x4, FlyWire right -> male right), the quantity that was 0.019 with the frozen grids.

## Current training size (x1; fitting stimuli per fold 118 to 120)

Median pattern correlation with the target connectome over test stimuli (new channels):

| predictor | FlyWire left -> male left (2260 units) | FlyWire right -> male right (1619 units) | male left -> FlyWire left (2260 units) | male right -> FlyWire right (1619 units) |
|---|---|---|---|---|
| r0 (no correction) | 0.691 | 0.633 | 0.696 | 0.635 |
| r1 global gain | 0.691 | 0.633 | 0.696 | 0.635 |
| r2 gain per unit (as in the main study) | 0.625 | 0.621 | 0.597 | 0.545 |
| r3 ridge (as in the main study) | 0.614 | 0.435 | 0.592 | 0.526 |
| r3 ridge, clipped | 0.642 | 0.578 | 0.634 | 0.551 |
| gain per unit, channel-fold tuning: frozen grid, not clipped (as before) | 0.701 | 0.616 | 0.726 | 0.662 |
| gain per unit, channel-fold tuning: frozen grid, clipped | 0.701 | 0.616 | 0.726 | 0.662 |
| gain per unit, channel-fold tuning: widened grid, clipped | 0.699 | 0.599 | 0.726 | 0.662 |
| ridge, channel-fold tuning: frozen grid, not clipped (as before) | 0.694 | 0.669 | 0.703 | 0.607 |
| ridge, channel-fold tuning: frozen grid, clipped | 0.702 | 0.684 | 0.722 | 0.629 |
| ridge, channel-fold tuning: widened grid, clipped | 0.705 | 0.683 | 0.736 | 0.637 |
| reduced-rank ridge: frozen grid, not clipped (as before) | 0.699 | 0.643 | 0.701 | 0.643 |
| reduced-rank ridge: frozen grid, clipped | 0.702 | 0.658 | 0.706 | 0.656 |
| reduced-rank ridge: widened grid, clipped | 0.711 | 0.658 | 0.731 | 0.658 |
| kernel ridge: frozen grid, not clipped (as before) | 0.692 | 0.676 | 0.729 | 0.627 |
| kernel ridge: frozen grid, clipped | 0.692 | 0.676 | 0.729 | 0.627 |
| kernel ridge: widened grid, clipped | 0.692 | 0.676 | 0.725 | 0.637 |
| MLP (corrected preprocessing): frozen grid, not clipped (as before) | 0.662 | 0.606 | 0.630 | 0.617 |
| MLP (corrected preprocessing): frozen grid, clipped | 0.662 | 0.607 | 0.630 | 0.617 |
| MLP (corrected preprocessing): widened grid, clipped | 0.690 | 0.614 | 0.659 | 0.635 |
| wired ridge (hybrid): frozen grid, not clipped (as before) | 0.697 | 0.567 | 0.730 | 0.679 |
| wired ridge (hybrid): frozen grid, clipped | 0.697 | 0.567 | 0.730 | 0.679 |
| wired ridge (hybrid): widened grid, clipped | 0.697 | 0.567 | 0.730 | 0.679 |
| **W-diff** | 0.881 | 0.846 | 0.910 | 0.878 |

W-diff against the best learned map:

| source -> target | channel sets | best learned map | its median | W-diff | W-diff minus it |
|---|---|---|---|---|---|
| FlyWire left -> male left | 97 | reduced-rank ridge: widened grid, clipped | 0.711 | 0.881 | +0.139 (p = 3e-15; 88 / 7 of 95) |
| FlyWire right -> male right | 98 | ridge, channel-fold tuning: frozen grid, clipped | 0.684 | 0.846 | +0.157 (p = 8e-17; 92 / 1 of 93) |
| male left -> FlyWire left | 97 | ridge, channel-fold tuning: widened grid, clipped | 0.736 | 0.910 | +0.136 (p = 2e-12; 86 / 9 of 95) |
| male right -> FlyWire right | 98 | gain per unit, channel-fold tuning: frozen grid, not clipped (as before) | 0.662 | 0.878 | +0.173 (p = 1e-14; 84 / 9 of 93) |

Gain over no correction, median over channel sets (in brackets: as a fraction of W-diff's gain in that direction):

| predictor | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| r1 global gain | +0.000 (0.00) | +0.000 (0.00) | +0.000 (0.00) | +0.000 (0.00) |
| r2 gain per unit (as in the main study) | -0.047 (-0.30) | -0.023 (-0.13) | -0.076 (-0.47) | -0.068 (-0.35) |
| r3 ridge (as in the main study) | -0.036 (-0.23) | -0.116 (-0.67) | -0.092 (-0.57) | -0.089 (-0.46) |
| r3 ridge, clipped | -0.018 (-0.11) | -0.035 (-0.20) | -0.044 (-0.27) | -0.067 (-0.34) |
| gain per unit, channel-fold tuning: widened grid, clipped | +0.003 (0.02) | +0.000 (0.00) | +0.012 (0.08) | +0.006 (0.03) |
| ridge, channel-fold tuning: widened grid, clipped | +0.007 (0.05) | +0.015 (0.08) | +0.017 (0.10) | +0.003 (0.01) |
| reduced-rank ridge: widened grid, clipped | +0.007 (0.05) | +0.004 (0.03) | +0.012 (0.07) | +0.004 (0.02) |
| kernel ridge: widened grid, clipped | +0.007 (0.05) | +0.003 (0.02) | +0.007 (0.05) | +0.001 (0.01) |
| MLP (corrected preprocessing): widened grid, clipped | +0.000 (0.00) | -0.000 (-0.00) | +0.000 (0.00) | +0.000 (0.00) |
| wired ridge (hybrid): widened grid, clipped | +0.001 | +0.000 | +0.007 | +0.017 |
| **W-diff** | +0.155 | +0.172 | +0.163 | +0.195 |

W-diff minus each learned map with the widened grid (reported; the prediction is about the best one):

| predictor | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| r1 global gain | +0.155 (p = 3e-15; 85 / 10 of 95) | +0.172 (p = 7e-17; 92 / 1 of 93) | +0.163 (p = 5e-13; 87 / 8 of 95) | +0.195 (p = 4e-15; 85 / 8 of 93) |
| r2 gain per unit (as in the main study) | +0.202 (p = 2e-16; 92 / 3 of 95) | +0.220 (p = 1e-16; 90 / 3 of 93) | +0.263 (p = 6e-15; 89 / 6 of 95) | +0.302 (p = 1e-15; 86 / 7 of 93) |
| r3 ridge (as in the main study) | +0.239 (p = 3e-16; 94 / 1 of 95) | +0.327 (p = 6e-17; 93 / 0 of 93) | +0.289 (p = 2e-15; 87 / 8 of 95) | +0.305 (p = 4e-16; 88 / 5 of 93) |
| r3 ridge, clipped | +0.192 (p = 3e-16; 93 / 2 of 95) | +0.246 (p = 6e-17; 93 / 0 of 93) | +0.236 (p = 3e-14; 86 / 9 of 95) | +0.294 (p = 7e-16; 88 / 5 of 93) |
| gain per unit, channel-fold tuning: widened grid, clipped | +0.144 (p = 4e-15; 87 / 8 of 95) | +0.186 (p = 7e-17; 92 / 1 of 93) | +0.158 (p = 4e-13; 88 / 7 of 95) | +0.173 (p = 1e-14; 84 / 9 of 93) |
| ridge, channel-fold tuning: widened grid, clipped | +0.141 (p = 2e-15; 88 / 7 of 95) | +0.152 (p = 7e-17; 92 / 1 of 93) | +0.136 (p = 2e-12; 86 / 9 of 95) | +0.198 (p = 4e-15; 85 / 8 of 93) |
| reduced-rank ridge: widened grid, clipped | +0.139 (p = 3e-15; 88 / 7 of 95) | +0.164 (p = 7e-17; 92 / 1 of 93) | +0.136 (p = 1e-12; 86 / 9 of 95) | +0.183 (p = 5e-15; 85 / 8 of 93) |
| kernel ridge: widened grid, clipped | +0.147 (p = 1e-15; 89 / 8 of 97) | +0.165 (p = 1e-16; 90 / 4 of 94) | +0.156 (p = 6e-13; 87 / 8 of 95) | +0.212 (p = 1e-16; 90 / 6 of 96) |
| MLP (corrected preprocessing): widened grid, clipped | +0.157 (p = 1e-15; 87 / 10 of 97) | +0.199 (p = 6e-17; 92 / 2 of 94) | +0.180 (p = 3e-12; 85 / 10 of 95) | +0.198 (p = 8e-16; 89 / 7 of 96) |
| wired ridge (hybrid): widened grid, clipped | +0.144 (p = 3e-15; 87 / 8 of 95) | +0.204 (p = 7e-17; 92 / 1 of 93) | +0.145 (p = 2e-12; 86 / 9 of 95) | +0.167 (p = 3e-14; 85 / 8 of 93) |

## Four times the paired data (x4; fitting stimuli per fold 472 to 480)

Median pattern correlation with the target connectome over test stimuli (new channels):

| predictor | FlyWire left -> male left (2260 units) | FlyWire right -> male right (1619 units) | male left -> FlyWire left (2260 units) | male right -> FlyWire right (1619 units) |
|---|---|---|---|---|
| r0 (no correction) | 0.691 | 0.633 | 0.696 | 0.635 |
| r1 global gain | 0.691 | 0.633 | 0.696 | 0.635 |
| r2 gain per unit (as in the main study) | 0.562 | 0.619 | 0.550 | 0.508 |
| r3 ridge (as in the main study) | 0.520 | 0.349 | 0.536 | 0.443 |
| r3 ridge, clipped | 0.556 | 0.505 | 0.576 | 0.490 |
| gain per unit, channel-fold tuning: frozen grid, not clipped (as before) | 0.701 | 0.612 | 0.706 | 0.663 |
| gain per unit, channel-fold tuning: frozen grid, clipped | 0.701 | 0.612 | 0.706 | 0.663 |
| gain per unit, channel-fold tuning: widened grid, clipped | 0.701 | 0.598 | 0.702 | 0.660 |
| ridge, channel-fold tuning: frozen grid, not clipped (as before) | 0.703 | 0.655 | 0.714 | 0.633 |
| ridge, channel-fold tuning: frozen grid, clipped | 0.705 | 0.672 | 0.726 | 0.664 |
| ridge, channel-fold tuning: widened grid, clipped | 0.700 | 0.672 | 0.726 | 0.655 |
| reduced-rank ridge: frozen grid, not clipped (as before) | 0.699 | 0.630 | 0.700 | 0.627 |
| reduced-rank ridge: frozen grid, clipped | 0.700 | 0.649 | 0.709 | 0.636 |
| reduced-rank ridge: widened grid, clipped | 0.699 | 0.659 | 0.725 | 0.652 |
| kernel ridge: frozen grid, not clipped (as before) | 0.698 | 0.678 | 0.737 | 0.643 |
| kernel ridge: frozen grid, clipped | 0.698 | 0.678 | 0.737 | 0.643 |
| kernel ridge: widened grid, clipped | 0.695 | 0.678 | 0.738 | 0.641 |
| MLP (corrected preprocessing): frozen grid, not clipped (as before) | 0.633 | 0.601 | 0.627 | 0.600 |
| MLP (corrected preprocessing): frozen grid, clipped | 0.633 | 0.602 | 0.635 | 0.600 |
| MLP (corrected preprocessing): widened grid, clipped | 0.690 | 0.583 | 0.686 | 0.634 |
| wired ridge (hybrid): frozen grid, not clipped (as before) | 0.699 | 0.560 | 0.733 | 0.677 |
| wired ridge (hybrid): frozen grid, clipped | 0.699 | 0.560 | 0.733 | 0.677 |
| wired ridge (hybrid): widened grid, clipped | 0.699 | 0.560 | 0.733 | 0.677 |
| **W-diff** | 0.878 | 0.847 | 0.909 | 0.873 |

W-diff against the best learned map:

| source -> target | channel sets | best learned map | its median | W-diff | W-diff minus it |
|---|---|---|---|---|---|
| FlyWire left -> male left | 97 | ridge, channel-fold tuning: frozen grid, clipped | 0.705 | 0.878 | +0.137 (p = 3e-15; 86 / 9 of 95) |
| FlyWire right -> male right | 98 | kernel ridge: frozen grid, not clipped (as before) | 0.678 | 0.847 | +0.159 (p = 5e-17; 90 / 4 of 94) |
| male left -> FlyWire left | 97 | kernel ridge: widened grid, clipped | 0.738 | 0.909 | +0.148 (p = 6e-13; 86 / 9 of 95) |
| male right -> FlyWire right | 98 | ridge, channel-fold tuning: frozen grid, clipped | 0.664 | 0.873 | +0.178 (p = 1e-14; 85 / 8 of 93) |

Gain over no correction, median over channel sets (in brackets: as a fraction of W-diff's gain in that direction):

| predictor | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| r1 global gain | +0.000 (0.00) | +0.000 (0.00) | +0.000 (0.00) | +0.000 (0.00) |
| r2 gain per unit (as in the main study) | -0.079 (-0.51) | -0.024 (-0.14) | -0.112 (-0.69) | -0.072 (-0.37) |
| r3 ridge (as in the main study) | -0.138 (-0.89) | -0.245 (-1.42) | -0.196 (-1.20) | -0.184 (-0.95) |
| r3 ridge, clipped | -0.089 (-0.58) | -0.088 (-0.51) | -0.127 (-0.78) | -0.150 (-0.77) |
| gain per unit, channel-fold tuning: widened grid, clipped | +0.002 (0.01) | +0.000 (0.00) | +0.001 (0.01) | +0.001 (0.01) |
| ridge, channel-fold tuning: widened grid, clipped | +0.003 (0.02) | +0.014 (0.08) | +0.010 (0.06) | +0.006 (0.03) |
| reduced-rank ridge: widened grid, clipped | +0.004 (0.02) | +0.007 (0.04) | +0.010 (0.06) | +0.002 (0.01) |
| kernel ridge: widened grid, clipped | +0.005 (0.03) | +0.005 (0.03) | +0.016 (0.10) | +0.010 (0.05) |
| MLP (corrected preprocessing): widened grid, clipped | +0.000 (0.00) | -0.000 (-0.00) | +0.000 (0.00) | +0.000 (0.00) |
| wired ridge (hybrid): widened grid, clipped | +0.001 | +0.000 | +0.006 | +0.017 |
| **W-diff** | +0.155 | +0.173 | +0.163 | +0.194 |

W-diff minus each learned map with the widened grid (reported; the prediction is about the best one):

| predictor | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| r1 global gain | +0.155 (p = 4e-15; 86 / 9 of 95) | +0.173 (p = 8e-17; 91 / 2 of 93) | +0.163 (p = 4e-13; 87 / 8 of 95) | +0.194 (p = 4e-15; 85 / 8 of 93) |
| r2 gain per unit (as in the main study) | +0.286 (p = 7e-17; 91 / 4 of 95) | +0.207 (p = 9e-17; 90 / 3 of 93) | +0.260 (p = 1e-15; 88 / 7 of 95) | +0.324 (p = 4e-16; 86 / 7 of 93) |
| r3 ridge (as in the main study) | +0.312 (p = 3e-17; 94 / 1 of 95) | +0.470 (p = 6e-17; 93 / 0 of 93) | +0.362 (p = 5e-16; 90 / 5 of 95) | +0.382 (p = 2e-16; 88 / 5 of 93) |
| r3 ridge, clipped | +0.260 (p = 6e-17; 93 / 2 of 95) | +0.299 (p = 6e-17; 93 / 0 of 93) | +0.320 (p = 2e-15; 89 / 6 of 95) | +0.340 (p = 2e-16; 88 / 5 of 93) |
| gain per unit, channel-fold tuning: widened grid, clipped | +0.133 (p = 5e-15; 87 / 8 of 95) | +0.192 (p = 8e-17; 91 / 2 of 93) | +0.184 (p = 3e-13; 88 / 7 of 95) | +0.173 (p = 1e-14; 85 / 8 of 93) |
| ridge, channel-fold tuning: widened grid, clipped | +0.153 (p = 3e-15; 87 / 8 of 95) | +0.153 (p = 7e-17; 91 / 2 of 93) | +0.149 (p = 1e-12; 86 / 9 of 95) | +0.194 (p = 6e-15; 85 / 8 of 93) |
| reduced-rank ridge: widened grid, clipped | +0.154 (p = 3e-15; 87 / 8 of 95) | +0.160 (p = 7e-17; 91 / 2 of 93) | +0.151 (p = 1e-12; 86 / 9 of 95) | +0.191 (p = 7e-15; 85 / 8 of 93) |
| kernel ridge: widened grid, clipped | +0.146 (p = 1e-15; 89 / 8 of 97) | +0.161 (p = 5e-17; 90 / 4 of 94) | +0.148 (p = 6e-13; 86 / 9 of 95) | +0.200 (p = 7e-16; 89 / 7 of 96) |
| MLP (corrected preprocessing): widened grid, clipped | +0.156 (p = 2e-15; 88 / 9 of 97) | +0.205 (p = 4e-17; 92 / 2 of 94) | +0.169 (p = 4e-13; 87 / 8 of 95) | +0.219 (p = 3e-16; 89 / 7 of 96) |
| wired ridge (hybrid): widened grid, clipped | +0.141 (p = 3e-15; 87 / 8 of 95) | +0.204 (p = 8e-17; 91 / 2 of 93) | +0.144 (p = 2e-12; 86 / 9 of 95) | +0.166 (p = 4e-14; 85 / 8 of 93) |

## Where the searches ended

One search per learner, direction, size and test fold (4 directions, 2 sizes, 5 folds). "Edge of the frozen grid": the setting the frozen grid selects is its lowest or highest value on that axis.

| learner | axis | searches | frozen choice at an edge of the frozen grid | selected values | selection moved | ended inside | on a plateau | at a bound | at the cap (still improving) | most steps widened |
|---|---|---|---|---|---|---|---|---|---|---|
| gain per unit, channel-fold tuning | lam | 40 | 0 lowest, 28 highest | 100 to 1e+07 | 8 | 37 | 3 | 0 | 0 | 0 down, 3 up |
| ridge, channel-fold tuning | lam | 40 | 0 lowest, 20 highest | 100 to 100000 | 11 | 39 | 1 | 0 | 0 | 0 down, 2 up |
| reduced-rank ridge | lam | 40 | 0 lowest, 40 highest | 1000 to 100000 | 3 | 38 | 2 | 0 | 0 | 0 down, 2 up |
| reduced-rank ridge | rank | 40 | 5 lowest, 17 highest | 1 to 128 | 23 | 21 | 18 | 1 | 0 | 0 down, 3 up |
| kernel ridge | lam | 40 | 3 lowest, 26 highest | 0.001 to 1000 | 4 | 37 | 3 | 0 | 0 | 1 down, 1 up |
| kernel ridge | width | 40 | 9 lowest, 16 highest | 0.25 to 64 | 15 | 29 | 11 | 0 | 0 | 2 down, 4 up |
| MLP (corrected preprocessing) | hidden | 40 | 30 lowest, 10 highest | 16 to 1024 | 30 | 8 | 20 | 12 | 0 | 1 down, 1 up |
| MLP (corrected preprocessing) | decay | 40 | 4 lowest, 32 highest | 1e-05 to 1000 | 22 | 19 | 4 | 17 | 0 | 1 down, 1 up |
| wired ridge (hybrid) | lam | 40 | 0 lowest, 6 highest | 1 to 1e+06 | 1 | 38 | 2 | 0 | 0 | 0 down, 1 up |

## Reproduction in detail

| source -> target | medians compared with `results/baselines` | with `results/controls` | largest difference | frozen selections equal to the stored ones | MLP on CPU here against GPU there (medians) |
|---|---|---|---|---|---|
| FlyWire left -> male left | 14 | 7 | 0.02 | 24 of 40 | x1: 0.662 / 0.640; x4: 0.633 / 0.626 |
| FlyWire right -> male right | 14 | 7 | 0.04 | 24 of 40 | x1: 0.606 / 0.608; x4: 0.601 / 0.599 |
| male left -> FlyWire left | 14 | 7 | 0.04 | 25 of 40 | x1: 0.630 / 0.593; x4: 0.627 / 0.605 |
| male right -> FlyWire right | 14 | 7 | 0.04 | 21 of 40 | x1: 0.617 / 0.594; x4: 0.600 / 0.586 |

The MLP is trained on CPU here and was trained on GPU in the baselines study; its medians are shown for comparison and are not part of the check.

## Limits

- One pair of connectomes, four simulated instances; the four directions are not independent. Touch and taste channels.
- Six learners. Widening a grid shows that these learners were not held back by their grids; it does not show that no learned map could do better.
- "Best learned map" is chosen by its test median, which favours the learned maps.
- The upper clip is given to the learned maps only; W-diff is as in the main analysis (clipped at zero).

## Deviations from the plan

- None.
