# Predicted change against simulated change: results

Plan: `docs/analysis_plan_change.md` (frozen before any of this was computed on the real target activity). Written by `scripts/xa_change_report.py` from `results/change/results.json`. Analysis only, on the simulations of the official rerun. The change score is the correlation, over units, between a predicted change and the simulated target activity after the source activity has been regressed out of both (a partial correlation given the source), on test stimuli of channels not used in fitting. The predictor sees one source trial; the other source trial is the one regressed out of the target.

Reproduction check (W-diff and no correction, level scores, against `results/controls/results.json`, four decimals, four directions): **holds**.

**Outcome. C1 held; C2 held; C3 held.**

| | prediction | outcome |
|---|---|---|
| C1 | the change predicted by W-diff correlates positively with the simulated change, in all four directions | **held** (4 of 4) |
| C2 | it does so better with the target's wiring than with the wiring of the source's other side, in all four directions | **held** (4 of 4) |
| C3 | the predicted change for a stimulus matches the simulated change for that stimulus better than for other stimuli of the same fold, in all four directions | **held** (4 of 4) |

A comparison holds in a direction when it holds at both levels: over distinct channel sets and over single channels (stimuli of one channel, averaged per channel); at each level the median must be positive with Wilcoxon p < 0.01.

## Change scores

Median over test stimuli. "Ceiling": the same score between the two target trials, each with a different source trial regressed out.

| predicted change | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| **W-diff, target wiring** | 0.768 | 0.756 | 0.833 | 0.771 |
| W-diff, no extra passes | 0.718 | 0.625 | 0.690 | 0.650 |
| W-diff, wiring of the source's other side | 0.150 | 0.352 | 0.155 | 0.364 |
| difference in summed input, no fitted parameter | 0.583 | 0.535 | 0.553 | 0.520 |
| the same with the wiring of the source's other side | 0.036 | 0.310 | 0.104 | 0.274 |
| stimulus-only model, target minus source | 0.754 | 0.729 | 0.707 | 0.685 |
| stimulus-only model minus source activity | 0.788 | 0.795 | 0.806 | 0.802 |
| learned gain per unit (frozen grid) | 0.170 | 0.165 | 0.268 | 0.159 |
| learned ridge map (frozen grid) | 0.129 | 0.105 | 0.179 | 0.107 |
| minus the source activity (every unit moves towards zero) | n/a | n/a | n/a | n/a |
| W-diff scored against the target responses to other stimuli | 0.222 | 0.204 | 0.211 | 0.225 |
| share of other stimuli scored below the same stimulus, minus one half | +0.496 | +0.469 | +0.485 | +0.485 |
| ceiling | 0.978 | 0.973 | 0.978 | 0.973 |
| units; stimuli | 2273; 178 | 1631; 179 | 2273; 178 | 1631; 179 |

### Raw change score (descriptive)

Correlation between the predicted change and (target minus source) with nothing regressed out. A unit that is active in the source and silent in the target raises this score for any predictor that lowers it, which the "towards zero" row shows; this is why the score above regresses the source out.

| predicted change | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| **W-diff, target wiring** | 0.836 | 0.847 | 0.889 | 0.881 |
| W-diff, no extra passes | 0.771 | 0.763 | 0.787 | 0.786 |
| W-diff, wiring of the source's other side | 0.339 | 0.390 | 0.573 | 0.386 |
| difference in summed input, no fitted parameter | 0.678 | 0.639 | 0.663 | 0.659 |
| the same with the wiring of the source's other side | 0.247 | 0.322 | 0.500 | 0.331 |
| stimulus-only model, target minus source | 0.808 | 0.814 | 0.824 | 0.815 |
| stimulus-only model minus source activity | 0.792 | 0.830 | 0.855 | 0.853 |
| learned gain per unit (frozen grid) | 0.353 | 0.382 | 0.451 | 0.328 |
| learned ridge map (frozen grid) | 0.258 | 0.182 | 0.335 | 0.215 |
| minus the source activity (every unit moves towards zero) | 0.352 | 0.338 | 0.576 | 0.646 |

Stimuli with an undefined score (a predicted change that is constant or a multiple of the source activity; "towards zero" is undefined by construction), per direction: **W-diff, target wiring**: 2, 15, 9, 8; W-diff, no extra passes: 2, 15, 9, 8; W-diff, wiring of the source's other side: 2, 15, 9, 8; difference in summed input, no fitted parameter: 2, 15, 9, 8; the same with the wiring of the source's other side: 2, 15, 9, 8; stimulus-only model, target minus source: 2, 15, 9, 8; stimulus-only model minus source activity: 2, 15, 9, 8; learned gain per unit (frozen grid): 11, 23, 12, 21; learned ridge map (frozen grid): 11, 23, 12, 21; minus the source activity (every unit moves towards zero): 178, 179, 178, 179.

## Tests

Per direction: median over channel sets (p), then median over single channels (p; number of channels). **Bold** where the comparison holds at both levels.

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right | holds in |
|---|---|---|---|---|---|
| C1: W-diff change score above zero | **+0.759 (1.3e-17); +0.695 (1.2e-07; 25)** | **+0.758 (5.6e-17); +0.746 (4.8e-07; 22)** | **+0.829 (6.0e-17); +0.757 (2.4e-06; 22)** | **+0.771 (3.3e-17); +0.742 (4.8e-07; 22)** | 4 of 4 |
| C2: W-diff, target wiring minus source's other side | **+0.556 (1.2e-17); +0.526 (6.0e-08; 25)** | **+0.398 (6.1e-17); +0.403 (2.4e-06; 22)** | **+0.550 (3.6e-16); +0.456 (4.8e-06; 22)** | **+0.395 (1.2e-14); +0.443 (2.6e-05; 22)** | 4 of 4 |
| C3: share of other stimuli scored below the same stimulus, minus one half | **+0.492 (8.3e-18); +0.493 (1.4e-05; 25)** | **+0.469 (4.4e-17); +0.483 (3.6e-05; 22)** | **+0.485 (8.7e-16); +0.480 (5.7e-05; 22)** | **+0.480 (9.3e-17); +0.487 (3.7e-05; 22)** | 4 of 4 |
| same stimulus minus the mean over other stimuli (descriptive) | **+0.525 (1.3e-17); +0.582 (1.2e-07; 25)** | **+0.496 (5.6e-17); +0.578 (4.8e-07; 22)** | **+0.566 (6.4e-17); +0.591 (2.4e-06; 22)** | **+0.503 (3.3e-17); +0.576 (4.8e-07; 22)** | 4 of 4 |
| W-diff minus difference in summed input | **+0.157 (1.9e-17); +0.112 (1.8e-07; 25)** | **+0.197 (5.9e-17); +0.203 (4.8e-07; 22)** | **+0.249 (4.6e-15); +0.232 (1.6e-05; 22)** | **+0.266 (6.4e-16); +0.296 (9.5e-07; 22)** | 4 of 4 |
| difference in summed input above zero | **+0.574 (1.7e-17); +0.472 (3.0e-07; 25)** | **+0.536 (6.1e-17); +0.537 (1.4e-06; 22)** | **+0.551 (6.8e-17); +0.469 (3.3e-06; 22)** | **+0.489 (2.6e-17); +0.479 (4.8e-07; 22)** | 4 of 4 |
| difference in summed input: target wiring minus source's other side | **+0.441 (1.2e-17); +0.441 (6.0e-08; 25)** | **+0.231 (2.5e-14); +0.204 (0.001; 22)** | **+0.357 (1.9e-15); +0.322 (9.1e-06; 22)** | **+0.181 (3.5e-10); +0.237 (0.005; 22)** | 4 of 4 |
| W-diff minus W-diff with no extra passes | **+0.074 (6.6e-15); +0.066 (8.8e-05; 25)** | **+0.107 (8.4e-16); +0.075 (1.2e-05; 22)** | **+0.118 (3.6e-11); +0.118 (8.1e-04; 22)** | **+0.128 (2.8e-11); +0.138 (5.0e-04; 22)** | 4 of 4 |
| W-diff minus stimulus-only change | +0.032 (1.7e-04); +0.015 (0.024; 25) | +0.031 (1.8e-06); +0.013 (0.021; 22) | **+0.084 (5.7e-13); +0.082 (6.7e-06; 22)** | **+0.069 (4.7e-08); +0.078 (1.2e-04; 22)** | 2 of 4 |
| W-diff minus (stimulus-only model minus source activity) | +0.008 (0.921); +0.019 (0.751; 25) | -0.015 (0.002); -0.009 (0.147; 22) | +0.021 (0.011); +0.016 (0.610; 22) | +0.007 (0.853); +0.020 (0.524; 22) | 0 of 4 |
| W-diff minus learned gain per unit | **+0.518 (3.9e-16); +0.404 (5.2e-05; 21)** | **+0.521 (2.6e-16); +0.490 (3.8e-06; 20)** | **+0.531 (2.0e-16); +0.494 (9.5e-07; 21)** | **+0.540 (3.5e-16); +0.619 (1.9e-06; 20)** | 4 of 4 |
| W-diff minus learned ridge map | **+0.545 (5.6e-17); +0.531 (9.5e-07; 21)** | **+0.673 (2.6e-16); +0.616 (1.9e-06; 20)** | **+0.573 (1.4e-16); +0.594 (4.8e-06; 21)** | **+0.600 (2.4e-16); +0.604 (1.9e-06; 20)** | 4 of 4 |
| learned ridge map above zero | **+0.110 (7.4e-14); +0.092 (0.001; 21)** | +0.100 (3.7e-06); +0.061 (0.036; 20) | **+0.174 (9.0e-15); +0.111 (0.003; 21)** | **+0.100 (1.2e-10); +0.102 (0.002; 20)** | 3 of 4 |
| stimulus-only change above zero | **+0.746 (1.3e-17); +0.722 (1.8e-07; 25)** | **+0.739 (5.6e-17); +0.729 (4.8e-07; 22)** | **+0.695 (1.0e-16); +0.665 (4.8e-06; 22)** | **+0.673 (2.6e-17); +0.686 (4.8e-07; 22)** | 4 of 4 |
| W-diff minus "towards zero", raw change score | **+0.428 (6.3e-16); +0.728 (2.1e-05; 22)** | **+0.431 (6.3e-15); +0.314 (8.1e-05; 22)** | **+0.248 (1.1e-12); +0.171 (2.9e-04; 25)** | **+0.255 (1.8e-10); +0.210 (1.6e-05; 22)** | 4 of 4 |

## By the plan

- C1, C2 and C3 held: the wiring model predicts the simulated difference between the connectomes, it needs the target's wiring to do so, and the predicted difference is specific to the stimulus.
- The remaining rows are descriptive: no prediction was made for them.

## Limits

- One pair of connectomes, four simulated instances, 25 touch and taste channels; the four directions are not independent, channel sets share channels, and channels of one fold share a fit.
- Two trials per stimulus: the simulated change is noisy, which the ceiling shows. Scores are not divided by the ceiling.
- The learned maps here are the two with frozen grids from `flyalign.translate`, not the widened-grid study.
- Regressing the source out removes its linear part only. C2 and C3 compare predictors or targets that share whatever remains.

## Deviations from the plan

- None.
