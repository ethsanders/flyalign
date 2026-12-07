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

Reproduction check: under M0 the medians of r0, r3 and W-diff computed here differ from those of the main analysis by at most 0.0073 over all 8 pairs. They are not identical because the main analysis takes its medians over the stimuli with a defined noise ceiling and this script over all stimuli with a defined score (1 to 5 more per pair); see the deviations.

**M4 as I defined it does not compare like with like, and I found that only after the run.** It takes each predictor's median over the units active in the prediction or in the target. The learned maps give a small non-zero value to almost every unit (median number of units predicted non-zero in FlyWire left -> male left: r0 38, r3 ridge 974, ridge, channel-fold tuning 993, kernel ridge 1601, W-diff 257; active in the target: 51), so their median is taken mostly over units that are silent in the target and are scored as nearly perfect, while r0 and W-diff are scored on the units that respond. The Q2 failure under M4 is reported as it came out and is not informative. A corrected version on the same units for every predictor (those active in the target; X1 in the tables) is post hoc: under it W-diff is better than r0 in 4 of 4 directions and better than the best learned map in 4 of 4.

## FlyWire left -> male left (2260 units, 178 stimuli)

| metric | ceiling | r0 | r3 ridge | ridge, channel-fold tuning | kernel ridge | **W-diff** | W-diff vs r0: median difference (better / worse, p) | W-diff vs best learned (which) |
|---|---|---|---|---|---|---|---|---|
| M0 Pearson, rates (main metric) | 0.993 | 0.691 | 0.612 | 0.695 | 0.694 | 0.882 | +0.151 (159 / 15, 3e-27) | +0.142 (6e-28; ridge, channel-fold tuning) |
| M1 Pearson, log(1 + rate) | 0.976 | 0.589 | 0.434 | 0.570 | 0.597 | 0.713 | +0.120 (140 / 34, 3e-19) | +0.115 (1e-23; kernel ridge) |
| M2 Spearman rank | 0.907 | 0.464 | 0.108 | 0.150 | 0.140 | 0.397 | -0.075 (59 / 115, 2e-04) | +0.258 (4e-29; ridge, channel-fold tuning) |
| M3a Pearson without the 20 loudest units | 0.956 | 0.315 | 0.228 | 0.323 | 0.332 | 0.588 | +0.220 (127 / 2, 1e-22) | +0.191 (1e-23; kernel ridge) |
| M3b Pearson without the 100 loudest units | 0.811 | 0.182 | 0.102 | 0.164 | 0.177 | 0.303 | +0.128 (50 / 0, 2e-15) | +0.133 (5e-10; kernel ridge) |
| M4 median absolute log error (lower is better) | 0.201 | 1.522 | 0.296 | 0.061 | 0.037 | 0.452 | +0.913 (177 / 0, 8e-31) | -0.416 (6e-31; kernel ridge) |
| X1 (post hoc) median absolute log error on the units active in the target (lower is better) | 0.201 | 1.134 | 0.973 | 1.004 | 1.072 | 0.572 | +0.550 (172 / 4, 3e-30) | +0.379 (1e-29; r3 ridge) |

Differences are signed so that positive means W-diff is better under that metric. Stimuli with a defined score: M0 174 to 177; M1 174 to 177; M2 174 to 177; M3a 129 to 134; M3b 50 to 51; M4 177 to 178; X1 177 to 177.

## FlyWire right -> male right (1619 units, 179 stimuli)

| metric | ceiling | r0 | r3 ridge | ridge, channel-fold tuning | kernel ridge | **W-diff** | W-diff vs r0: median difference (better / worse, p) | W-diff vs best learned (which) |
|---|---|---|---|---|---|---|---|---|
| M0 Pearson, rates (main metric) | 0.989 | 0.628 | 0.428 | 0.662 | 0.672 | 0.845 | +0.174 (158 / 6, 6e-28) | +0.165 (5e-28; kernel ridge) |
| M1 Pearson, log(1 + rate) | 0.971 | 0.543 | 0.339 | 0.494 | 0.550 | 0.732 | +0.198 (157 / 7, 7e-28) | +0.185 (8e-29; kernel ridge) |
| M2 Spearman rank | 0.902 | 0.425 | 0.086 | 0.143 | 0.157 | 0.496 | +0.094 (122 / 42, 1e-13) | +0.330 (4e-29; kernel ridge) |
| M3a Pearson without the 20 loudest units | 0.957 | 0.304 | 0.167 | 0.320 | 0.322 | 0.554 | +0.238 (110 / 1, 7e-20) | +0.231 (2e-20; kernel ridge) |
| M3b Pearson without the 100 loudest units | 0.820 | 0.155 | 0.096 | 0.166 | 0.161 | 0.271 | +0.112 (44 / 3, 5e-13) | +0.139 (8e-12; ridge, channel-fold tuning) |
| M4 median absolute log error (lower is better) | 0.251 | 1.574 | 0.407 | 0.145 | 0.003 | 0.626 | +0.788 (173 / 1, 3e-30) | -0.591 (8e-31; kernel ridge) |
| X1 (post hoc) median absolute log error on the units active in the target (lower is better) | 0.251 | 1.301 | 1.101 | 1.094 | 1.241 | 0.606 | +0.605 (163 / 4, 7e-28) | +0.410 (7e-26; ridge, channel-fold tuning) |

Differences are signed so that positive means W-diff is better under that metric. Stimuli with a defined score: M0 164 to 167; M1 164 to 167; M2 164 to 167; M3a 111 to 114; M3b 47 to 48; M4 175 to 179; X1 167 to 167.

## male left -> FlyWire left (2260 units, 178 stimuli)

| metric | ceiling | r0 | r3 ridge | ridge, channel-fold tuning | kernel ridge | **W-diff** | W-diff vs r0: median difference (better / worse, p) | W-diff vs best learned (which) |
|---|---|---|---|---|---|---|---|---|
| M0 Pearson, rates (main metric) | 0.993 | 0.692 | 0.592 | 0.702 | 0.728 | 0.909 | +0.159 (161 / 13, 3e-23) | +0.150 (4e-23; kernel ridge) |
| M1 Pearson, log(1 + rate) | 0.981 | 0.589 | 0.491 | 0.602 | 0.601 | 0.781 | +0.173 (157 / 17, 5e-25) | +0.169 (3e-26; ridge, channel-fold tuning) |
| M2 Spearman rank | 0.928 | 0.464 | 0.131 | 0.145 | 0.215 | 0.506 | +0.056 (118 / 56, 2e-06) | +0.256 (4e-30; kernel ridge) |
| M3a Pearson without the 20 loudest units | 0.966 | 0.297 | 0.289 | 0.318 | 0.320 | 0.619 | +0.297 (114 / 3, 9e-21) | +0.269 (4e-21; kernel ridge) |
| M3b Pearson without the 100 loudest units | 0.898 | 0.099 | 0.126 | 0.108 | 0.106 | 0.428 | +0.276 (41 / 2, 2e-12) | +0.269 (2e-11; r3 ridge) |
| M4 median absolute log error (lower is better) | 0.156 | 1.490 | 0.156 | 0.035 | 0.070 | 0.634 | +0.710 (172 / 4, 3e-30) | -0.537 (1e-30; ridge, channel-fold tuning) |
| X1 (post hoc) median absolute log error on the units active in the target (lower is better) | 0.156 | 1.099 | 0.936 | 0.975 | 1.063 | 0.454 | +0.593 (166 / 5, 8e-28) | +0.420 (9e-26; r3 ridge) |

Differences are signed so that positive means W-diff is better under that metric. Stimuli with a defined score: M0 174 to 174; M1 174 to 174; M2 174 to 174; M3a 117 to 119; M3b 43 to 43; M4 177 to 178; X1 174 to 174.

## male right -> FlyWire right (1619 units, 179 stimuli)

| metric | ceiling | r0 | r3 ridge | ridge, channel-fold tuning | kernel ridge | **W-diff** | W-diff vs r0: median difference (better / worse, p) | W-diff vs best learned (which) |
|---|---|---|---|---|---|---|---|---|
| M0 Pearson, rates (main metric) | 0.991 | 0.634 | 0.522 | 0.607 | 0.625 | 0.877 | +0.207 (153 / 11, 3e-26) | +0.215 (9e-29; kernel ridge) |
| M1 Pearson, log(1 + rate) | 0.972 | 0.538 | 0.438 | 0.531 | 0.552 | 0.752 | +0.189 (154 / 10, 7e-26) | +0.156 (3e-29; kernel ridge) |
| M2 Spearman rank | 0.910 | 0.419 | 0.121 | 0.152 | 0.180 | 0.509 | +0.098 (132 / 32, 7e-16) | +0.282 (6e-30; kernel ridge) |
| M3a Pearson without the 20 loudest units | 0.940 | 0.218 | 0.159 | 0.214 | 0.243 | 0.531 | +0.221 (104 / 1, 7e-19) | +0.205 (1e-17; kernel ridge) |
| M3b Pearson without the 100 loudest units | 0.615 | 0.042 | 0.056 | 0.045 | 0.049 | 0.274 | +0.125 (30 / 2, 7e-09) | +0.180 (1e-07; r3 ridge) |
| M4 median absolute log error (lower is better) | 0.206 | 1.464 | 0.224 | 0.057 | 0.025 | 0.696 | +0.721 (167 / 7, 1e-29) | -0.649 (1e-30; kernel ridge) |
| X1 (post hoc) median absolute log error on the units active in the target (lower is better) | 0.206 | 1.099 | 1.099 | 1.095 | 1.091 | 0.518 | +0.556 (163 / 9, 6e-28) | +0.531 (3e-27; kernel ridge) |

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
| male left -> male right | M3a | 0.429 | 0.468 | 0.678 | +0.173 (6e-18) |
| male left -> male right | M3b | 0.373 | 0.395 | 0.489 | +0.095 (7e-11) |
| male left -> male right | M4 | 1.368 | 0.027 | 0.625 | +0.594 (4e-28) |
| male left -> male right | X1 | 1.099 | 1.030 | 0.540 | +0.526 (2e-28) |
| male right -> male left | M0 | 0.768 | 0.777 | 0.926 | +0.143 (9e-28) |
| male right -> male left | M1 | 0.667 | 0.665 | 0.796 | +0.121 (2e-27) |
| male right -> male left | M2 | 0.518 | 0.167 | 0.538 | +0.032 (8e-06) |
| male right -> male left | M3a | 0.435 | 0.408 | 0.679 | +0.222 (1e-20) |
| male right -> male left | M3b | 0.261 | 0.279 | 0.435 | +0.135 (6e-14) |
| male right -> male left | M4 | 1.361 | 0.032 | 0.671 | +0.624 (1e-30) |
| male right -> male left | X1 | 1.099 | 1.037 | 0.469 | +0.626 (3e-29) |

## What this does and does not show

- Every predictor is fitted by least squares on rates, so all are tuned towards M0. A predictor fitted under another metric might rank differently.
- The "loudest" units of M3 are defined per stimulus from the target animal's own response; they are part of how the score is computed, not information given to any predictor.

## Deviations from the plan

- The plan says the main metric must reproduce the main analysis. It does to the third decimal, not exactly: this script does not apply the main analysis' noise-ceiling filter. Left as it is and stated.
- X1 is a post hoc metric, added after M4 was seen to be ill-defined. The planned verdicts are computed on M1 to M4 as written.
- No other deviations.
