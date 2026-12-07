# Does the result depend on the metric? Results

Plan: `docs/analysis_plan_metrics.md` (frozen before any metric other than the main one was computed). Written by `scripts/xa_metrics_report.py` from `results/metrics/`. Two-animal study on the male brain from the official files, new channels, current training size; the same predictions scored under each metric.

**Outcome.** Directions (of 4) in which W-diff is better than no correction (Q1) and than the best learned map (Q2):

| metric | Q1: better than r0 | Q2: better than the best learned map |
|---|---|---|
| M1 Pearson, log(1 + rate) | held (4 of 4) | held (4 of 4) |
| M2 Spearman rank | FAILED (3 of 4) | held (4 of 4) |
| M3a Pearson without the 20 loudest units | held (4 of 4) | held (4 of 4) |
| M3b Pearson without the 100 loudest units | held (4 of 4) | held (4 of 4) |
| M4 median absolute log error (lower is better) | held (4 of 4) | FAILED (0 of 4) |

Reproduction check: under M0 the medians of r0, r3 and W-diff computed here differ from those of the main analysis by at most 0.0048 over all 8 pairs. They are not identical because the main analysis takes its medians over the stimuli with a defined noise ceiling and this script over all stimuli with a defined score (1 to 5 more per pair); see the deviations.

**M4 as I defined it does not compare like with like, and I found that only after the run.** It takes each predictor's median over the units active in the prediction or in the target. The learned maps give a small non-zero value to almost every unit (median number of units predicted non-zero in FlyWire left -> male left: r0 38, r3 ridge 979, ridge, channel-fold tuning 999, kernel ridge 1619, W-diff 257; active in the target: 51), so their median is taken mostly over units that are silent in the target and are scored as nearly perfect, while r0 and W-diff are scored on the units that respond. The Q2 failure under M4 is reported as it came out and is not informative. A corrected version on the same units for every predictor (those active in the target; X1 in the tables) is post hoc: under it W-diff is better than r0 in 4 of 4 directions and better than the best learned map in 4 of 4.

## FlyWire left -> male left (2273 units, 178 stimuli)

| metric | ceiling | r0 | r3 ridge | ridge, channel-fold tuning | kernel ridge | **W-diff** | W-diff vs r0: median difference (better / worse, p) | W-diff vs best learned (which) |
|---|---|---|---|---|---|---|---|---|
| M0 Pearson, rates (main metric) | 0.993 | 0.679 | 0.592 | 0.684 | 0.690 | 0.874 | +0.163 (162 / 12, 1e-27) | +0.164 (7e-29; kernel ridge) |
| M1 Pearson, log(1 + rate) | 0.976 | 0.568 | 0.432 | 0.565 | 0.584 | 0.709 | +0.123 (144 / 30, 2e-20) | +0.122 (3e-25; kernel ridge) |
| M2 Spearman rank | 0.907 | 0.448 | 0.107 | 0.149 | 0.139 | 0.395 | -0.070 (60 / 114, 0.001) | +0.254 (4e-29; ridge, channel-fold tuning) |
| M3a Pearson without the 20 loudest units | 0.956 | 0.282 | 0.221 | 0.285 | 0.298 | 0.570 | +0.243 (127 / 2, 1e-22) | +0.195 (2e-23; kernel ridge) |
| M3b Pearson without the 100 loudest units | 0.811 | 0.134 | 0.112 | 0.140 | 0.141 | 0.274 | +0.133 (50 / 0, 2e-15) | +0.127 (5e-10; kernel ridge) |
| M4 median absolute log error (lower is better) | 0.201 | 1.586 | 0.297 | 0.061 | 0.045 | 0.462 | +0.945 (177 / 0, 8e-31) | -0.411 (6e-31; kernel ridge) |
| X1 (post hoc) median absolute log error on the units active in the target (lower is better) | 0.201 | 1.134 | 0.973 | 0.988 | 1.043 | 0.566 | +0.582 (172 / 4, 4e-30) | +0.385 (1e-29; r3 ridge) |

Differences are signed so that positive means W-diff is better under that metric. Stimuli with a defined score: M0 174 to 177; M1 174 to 177; M2 174 to 177; M3a 129 to 134; M3b 50 to 51; M4 177 to 178; X1 177 to 177.

## FlyWire right -> male right (1631 units, 179 stimuli)

| metric | ceiling | r0 | r3 ridge | ridge, channel-fold tuning | kernel ridge | **W-diff** | W-diff vs r0: median difference (better / worse, p) | W-diff vs best learned (which) |
|---|---|---|---|---|---|---|---|---|
| M0 Pearson, rates (main metric) | 0.989 | 0.591 | 0.416 | 0.625 | 0.658 | 0.840 | +0.212 (159 / 5, 3e-28) | +0.185 (3e-28; kernel ridge) |
| M1 Pearson, log(1 + rate) | 0.971 | 0.514 | 0.321 | 0.494 | 0.543 | 0.722 | +0.217 (157 / 7, 5e-28) | +0.185 (8e-29; kernel ridge) |
| M2 Spearman rank | 0.901 | 0.401 | 0.080 | 0.148 | 0.150 | 0.495 | +0.116 (127 / 37, 3e-16) | +0.340 (4e-29; kernel ridge) |
| M3a Pearson without the 20 loudest units | 0.957 | 0.229 | 0.163 | 0.278 | 0.268 | 0.537 | +0.268 (111 / 0, 6e-20) | +0.226 (3e-20; ridge, channel-fold tuning) |
| M3b Pearson without the 100 loudest units | 0.820 | 0.107 | 0.088 | 0.140 | 0.107 | 0.312 | +0.206 (46 / 2, 5e-14) | +0.173 (2e-13; ridge, channel-fold tuning) |
| M4 median absolute log error (lower is better) | 0.251 | 1.609 | 0.402 | 0.127 | 0.019 | 0.629 | +0.837 (173 / 1, 3e-30) | -0.571 (8e-31; kernel ridge) |
| X1 (post hoc) median absolute log error on the units active in the target (lower is better) | 0.251 | 1.354 | 1.119 | 1.099 | 1.244 | 0.604 | +0.677 (163 / 4, 5e-28) | +0.470 (3e-26; ridge, channel-fold tuning) |

Differences are signed so that positive means W-diff is better under that metric. Stimuli with a defined score: M0 164 to 167; M1 164 to 167; M2 164 to 167; M3a 111 to 114; M3b 48 to 48; M4 175 to 179; X1 167 to 167.

## male left -> FlyWire left (2273 units, 178 stimuli)

| metric | ceiling | r0 | r3 ridge | ridge, channel-fold tuning | kernel ridge | **W-diff** | W-diff vs r0: median difference (better / worse, p) | W-diff vs best learned (which) |
|---|---|---|---|---|---|---|---|---|
| M0 Pearson, rates (main metric) | 0.993 | 0.678 | 0.582 | 0.699 | 0.686 | 0.907 | +0.176 (162 / 12, 9e-24) | +0.165 (2e-23; ridge, channel-fold tuning) |
| M1 Pearson, log(1 + rate) | 0.981 | 0.568 | 0.487 | 0.592 | 0.597 | 0.771 | +0.177 (158 / 16, 4e-25) | +0.160 (4e-27; kernel ridge) |
| M2 Spearman rank | 0.928 | 0.452 | 0.130 | 0.146 | 0.196 | 0.497 | +0.073 (118 / 56, 7e-07) | +0.262 (4e-30; kernel ridge) |
| M3a Pearson without the 20 loudest units | 0.966 | 0.289 | 0.284 | 0.296 | 0.313 | 0.605 | +0.314 (115 / 3, 6e-21) | +0.266 (5e-21; kernel ridge) |
| M3b Pearson without the 100 loudest units | 0.898 | 0.097 | 0.124 | 0.110 | 0.099 | 0.428 | +0.267 (41 / 2, 2e-12) | +0.269 (4e-11; r3 ridge) |
| M4 median absolute log error (lower is better) | 0.156 | 1.541 | 0.157 | 0.042 | 0.063 | 0.642 | +0.721 (172 / 4, 3e-30) | -0.538 (1e-30; ridge, channel-fold tuning) |
| X1 (post hoc) median absolute log error on the units active in the target (lower is better) | 0.156 | 1.099 | 0.956 | 1.030 | 1.099 | 0.465 | +0.600 (167 / 4, 7e-28) | +0.464 (2e-26; r3 ridge) |

Differences are signed so that positive means W-diff is better under that metric. Stimuli with a defined score: M0 174 to 174; M1 174 to 174; M2 174 to 174; M3a 118 to 119; M3b 43 to 43; M4 177 to 178; X1 174 to 174.

## male right -> FlyWire right (1631 units, 179 stimuli)

| metric | ceiling | r0 | r3 ridge | ridge, channel-fold tuning | kernel ridge | **W-diff** | W-diff vs r0: median difference (better / worse, p) | W-diff vs best learned (which) |
|---|---|---|---|---|---|---|---|---|
| M0 Pearson, rates (main metric) | 0.991 | 0.591 | 0.510 | 0.638 | 0.621 | 0.867 | +0.234 (153 / 11, 2e-26) | +0.207 (2e-26; ridge, channel-fold tuning) |
| M1 Pearson, log(1 + rate) | 0.972 | 0.513 | 0.435 | 0.534 | 0.537 | 0.730 | +0.227 (154 / 10, 5e-26) | +0.162 (3e-29; kernel ridge) |
| M2 Spearman rank | 0.910 | 0.397 | 0.121 | 0.154 | 0.186 | 0.495 | +0.113 (135 / 29, 5e-17) | +0.270 (6e-30; kernel ridge) |
| M3a Pearson without the 20 loudest units | 0.940 | 0.185 | 0.158 | 0.220 | 0.227 | 0.504 | +0.225 (102 / 3, 8e-19) | +0.206 (3e-18; kernel ridge) |
| M3b Pearson without the 100 loudest units | 0.615 | 0.033 | 0.055 | 0.048 | 0.037 | 0.254 | +0.131 (30 / 2, 7e-09) | +0.180 (1e-07; r3 ridge) |
| M4 median absolute log error (lower is better) | 0.206 | 1.557 | 0.225 | 0.073 | 0.028 | 0.697 | +0.774 (167 / 7, 1e-29) | -0.647 (1e-30; kernel ridge) |
| X1 (post hoc) median absolute log error on the units active in the target (lower is better) | 0.206 | 1.119 | 1.099 | 1.056 | 1.105 | 0.545 | +0.591 (162 / 9, 7e-28) | +0.447 (3e-25; ridge, channel-fold tuning) |

Differences are signed so that positive means W-diff is better under that metric. Stimuli with a defined score: M0 164 to 172; M1 164 to 172; M2 164 to 172; M3a 105 to 105; M3b 32 to 32; M4 175 to 179; X1 172 to 172.

## Within one animal, left vs right (reported, not part of the predictions)

| direction | metric | r0 | best learned | W-diff | W-diff vs r0 (p) |
|---|---|---|---|---|---|
| FlyWire left -> FlyWire right | M0 | 0.813 | 0.797 | 0.921 | +0.060 (8e-18) |
| FlyWire left -> FlyWire right | M1 | 0.719 | 0.715 | 0.814 | +0.066 (3e-18) |
| FlyWire left -> FlyWire right | M2 | 0.576 | 0.240 | 0.413 | -0.090 (3e-11) |
| FlyWire left -> FlyWire right | M3a | 0.390 | 0.387 | 0.526 | +0.116 (2e-17) |
| FlyWire left -> FlyWire right | M3b | 0.209 | 0.209 | 0.297 | +0.089 (2e-09) |
| FlyWire left -> FlyWire right | M4 | 1.099 | 0.007 | 0.338 | +0.834 (8e-31) |
| FlyWire left -> FlyWire right | X1 | 0.799 | 0.745 | 0.471 | +0.324 (2e-28) |
| FlyWire right -> FlyWire left | M0 | 0.812 | 0.814 | 0.933 | +0.109 (1e-26) |
| FlyWire right -> FlyWire left | M1 | 0.726 | 0.685 | 0.846 | +0.107 (4e-22) |
| FlyWire right -> FlyWire left | M2 | 0.573 | 0.220 | 0.568 | +0.014 (0.3) |
| FlyWire right -> FlyWire left | M3a | 0.443 | 0.452 | 0.742 | +0.194 (2e-19) |
| FlyWire right -> FlyWire left | M3b | 0.276 | 0.269 | 0.616 | +0.285 (5e-13) |
| FlyWire right -> FlyWire left | M4 | 1.099 | 0.026 | 0.566 | +0.560 (7e-31) |
| FlyWire right -> FlyWire left | X1 | 1.027 | 0.954 | 0.437 | +0.534 (5e-29) |
| male left -> male right | M0 | 0.761 | 0.778 | 0.894 | +0.100 (3e-21) |
| male left -> male right | M1 | 0.664 | 0.676 | 0.807 | +0.113 (4e-27) |
| male left -> male right | M2 | 0.518 | 0.235 | 0.538 | +0.026 (9e-05) |
| male left -> male right | M3a | 0.429 | 0.468 | 0.678 | +0.173 (5e-18) |
| male left -> male right | M3b | 0.385 | 0.406 | 0.491 | +0.098 (1e-10) |
| male left -> male right | M4 | 1.368 | 0.027 | 0.625 | +0.594 (4e-28) |
| male left -> male right | X1 | 1.099 | 1.030 | 0.540 | +0.526 (2e-28) |
| male right -> male left | M0 | 0.768 | 0.777 | 0.926 | +0.143 (9e-28) |
| male right -> male left | M1 | 0.667 | 0.665 | 0.796 | +0.121 (2e-27) |
| male right -> male left | M2 | 0.518 | 0.167 | 0.538 | +0.032 (8e-06) |
| male right -> male left | M3a | 0.435 | 0.408 | 0.679 | +0.223 (1e-20) |
| male right -> male left | M3b | 0.261 | 0.279 | 0.442 | +0.135 (6e-14) |
| male right -> male left | M4 | 1.361 | 0.032 | 0.672 | +0.624 (1e-30) |
| male right -> male left | X1 | 1.099 | 1.037 | 0.469 | +0.626 (3e-29) |

## What this does and does not show

- Every predictor is fitted by least squares on rates, so all are tuned towards M0. A predictor fitted under another metric might rank differently.
- The "loudest" units of M3 are defined per stimulus from the target animal's own response; they are part of how the score is computed, not information given to any predictor.

## Deviations from the plan

- The plan says the main metric must reproduce the main analysis. It does to the third decimal, not exactly: this script does not apply the main analysis' noise-ceiling filter. Left as it is and stated.
- X1 is a post hoc metric, added after M4 was seen to be ill-defined. The planned verdicts are computed on M1 to M4 as written.
- No other deviations.
