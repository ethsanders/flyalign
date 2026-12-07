# Central channels: predicted change against simulated change

Plan: `docs/analysis_plan_central.md` (frozen before any of this was computed on the real target activity). Written by `scripts/xa_change_report.py` from `results/central/change/results.json`. Analysis only. The change score is the correlation, over units, between a predicted change and the simulated target activity after the source activity has been regressed out of both (a partial correlation given the source), on test stimuli of channels not used in fitting. The predictor sees one source trial; the other source trial is the one regressed out of the target.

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
| **W-diff, target wiring** | 0.629 | 0.698 | 0.684 | 0.758 |
| W-diff, no extra passes | 0.601 | 0.663 | 0.636 | 0.699 |
| W-diff, wiring of the source's other side | 0.202 | 0.171 | 0.119 | 0.180 |
| difference in summed input, no fitted parameter | 0.381 | 0.418 | 0.414 | 0.465 |
| the same with the wiring of the source's other side | 0.116 | 0.078 | 0.064 | 0.119 |
| stimulus-only model, target minus source | 0.564 | 0.586 | 0.589 | 0.680 |
| stimulus-only model minus source activity | 0.600 | 0.600 | 0.536 | 0.617 |
| learned gain per unit (frozen grid) | 0.090 | 0.079 | 0.083 | 0.036 |
| learned ridge map (frozen grid) | 0.009 | 0.010 | 0.020 | 0.005 |
| minus the source activity (every unit moves towards zero) | n/a | n/a | n/a | n/a |
| W-diff scored against the target responses to other stimuli | 0.079 | 0.092 | 0.088 | 0.102 |
| share of other stimuli scored below the same stimulus, minus one half | +0.477 | +0.487 | +0.470 | +0.487 |
| ceiling | 0.970 | 0.971 | 0.969 | 0.971 |
| units; stimuli | 2119; 203 | 2132; 204 | 2119; 203 | 2132; 204 |

### Raw change score (descriptive)

Correlation between the predicted change and (target minus source) with nothing regressed out. A unit that is active in the source and silent in the target raises this score for any predictor that lowers it, which the "towards zero" row shows; this is why the score above regresses the source out.

| predicted change | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| **W-diff, target wiring** | 0.763 | 0.762 | 0.757 | 0.793 |
| W-diff, no extra passes | 0.740 | 0.737 | 0.736 | 0.743 |
| W-diff, wiring of the source's other side | 0.176 | 0.226 | 0.194 | 0.200 |
| difference in summed input, no fitted parameter | 0.547 | 0.519 | 0.521 | 0.536 |
| the same with the wiring of the source's other side | 0.126 | 0.140 | 0.125 | 0.167 |
| stimulus-only model, target minus source | 0.651 | 0.674 | 0.650 | 0.680 |
| stimulus-only model minus source activity | 0.719 | 0.642 | 0.493 | 0.562 |
| learned gain per unit (frozen grid) | 0.142 | 0.113 | 0.167 | 0.100 |
| learned ridge map (frozen grid) | 0.027 | 0.038 | 0.046 | 0.027 |
| minus the source activity (every unit moves towards zero) | 0.494 | 0.509 | 0.181 | 0.182 |

Stimuli with an undefined score (a predicted change that is constant or a multiple of the source activity; "towards zero" is undefined by construction), per direction: **W-diff, target wiring**: 12, 12, 14, 13; W-diff, no extra passes: 12, 12, 14, 13; W-diff, wiring of the source's other side: 12, 12, 14, 13; difference in summed input, no fitted parameter: 12, 12, 14, 13; the same with the wiring of the source's other side: 12, 12, 14, 13; stimulus-only model, target minus source: 12, 12, 14, 13; stimulus-only model minus source activity: 12, 12, 14, 13; learned gain per unit (frozen grid): 38, 35, 32, 25; learned ridge map (frozen grid): 38, 35, 32, 25; minus the source activity (every unit moves towards zero): 203, 204, 203, 204.

## Tests

Per direction: median over channel sets (p), then median over single channels (p; number of channels). **Bold** where the comparison holds at both levels.

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right | holds in |
|---|---|---|---|---|---|
| C1: W-diff change score above zero | **+0.606 (8.0e-23); +0.449 (4.4e-09; 33)** | **+0.676 (7.3e-23); +0.648 (1.3e-08; 33)** | **+0.639 (7.0e-23); +0.543 (1.2e-07; 33)** | **+0.741 (6.8e-23); +0.688 (8.8e-09; 32)** | 4 of 4 |
| C2: W-diff, target wiring minus source's other side | **+0.341 (5.5e-18); +0.246 (1.6e-05; 33)** | **+0.445 (6.7e-22); +0.268 (8.7e-07; 33)** | **+0.508 (3.6e-20); +0.434 (2.5e-05; 33)** | **+0.445 (6.5e-22); +0.313 (2.5e-07; 32)** | 4 of 4 |
| C3: share of other stimuli scored below the same stimulus, minus one half | **+0.474 (1.7e-22); +0.468 (7.5e-07; 33)** | **+0.487 (4.0e-22); +0.481 (6.5e-06; 33)** | **+0.465 (2.6e-21); +0.466 (1.2e-05; 33)** | **+0.485 (6.5e-22); +0.485 (6.1e-06; 32)** | 4 of 4 |
| same stimulus minus the mean over other stimuli (descriptive) | **+0.475 (1.4e-22); +0.441 (1.6e-08; 33)** | **+0.570 (1.3e-22); +0.573 (3.2e-08; 33)** | **+0.502 (9.6e-23); +0.468 (1.8e-07; 33)** | **+0.590 (1.1e-22); +0.600 (1.2e-08; 32)** | 4 of 4 |
| W-diff minus difference in summed input | **+0.120 (1.5e-19); +0.077 (4.6e-05; 33)** | **+0.145 (9.3e-22); +0.101 (4.8e-08; 33)** | **+0.161 (2.8e-20); +0.100 (3.0e-06; 33)** | **+0.162 (1.8e-20); +0.143 (1.7e-07; 32)** | 4 of 4 |
| difference in summed input above zero | **+0.380 (1.2e-22); +0.324 (1.0e-08; 33)** | **+0.434 (2.0e-22); +0.391 (1.8e-07; 33)** | **+0.417 (7.8e-23); +0.326 (7.1e-08; 33)** | **+0.452 (6.5e-23); +0.407 (1.2e-08; 32)** | 4 of 4 |
| difference in summed input: target wiring minus source's other side | **+0.213 (1.1e-18); +0.201 (1.3e-06; 33)** | **+0.246 (3.7e-21); +0.131 (4.4e-06; 33)** | **+0.315 (4.4e-20); +0.189 (2.0e-05; 33)** | **+0.326 (1.9e-18); +0.355 (3.5e-05; 32)** | 4 of 4 |
| W-diff minus W-diff with no extra passes | **+0.032 (2.6e-13); +0.026 (8.2e-04; 33)** | **+0.025 (5.0e-12); +0.025 (6.2e-05; 33)** | **+0.027 (9.4e-12); +0.019 (0.004; 33)** | **+0.031 (1.1e-10); +0.017 (0.003; 32)** | 4 of 4 |
| W-diff minus stimulus-only change | +0.064 (4.0e-12); +0.000 (0.195; 33) | **+0.074 (2.0e-16); +0.051 (0.004; 33)** | **+0.060 (4.5e-13); +0.081 (0.002; 33)** | **+0.073 (7.4e-10); +0.074 (8.2e-05; 32)** | 3 of 4 |
| W-diff minus (stimulus-only model minus source activity) | +0.018 (0.359); +0.000 (0.972; 33) | +0.070 (1.1e-05); +0.027 (0.150; 33) | +0.088 (3.2e-05); +0.043 (0.135; 33) | +0.096 (1.6e-07); +0.068 (0.065; 32) | 0 of 4 |
| W-diff minus learned gain per unit | **+0.495 (1.0e-15); +0.469 (3.0e-04; 27)** | **+0.580 (6.0e-17); +0.584 (5.5e-05; 27)** | **+0.492 (1.3e-19); +0.440 (5.5e-05; 27)** | **+0.581 (5.6e-21); +0.614 (1.2e-07; 29)** | 4 of 4 |
| W-diff minus learned ridge map | **+0.577 (1.2e-20); +0.443 (2.8e-07; 27)** | **+0.666 (6.4e-20); +0.608 (1.3e-06; 27)** | **+0.609 (3.1e-21); +0.573 (2.0e-06; 27)** | **+0.730 (1.5e-21); +0.695 (2.0e-07; 29)** | 4 of 4 |
| learned ridge map above zero | +0.011 (8.6e-05); +0.004 (0.141; 27) | +0.011 (8.7e-05); +0.006 (0.081; 27) | +0.013 (3.9e-04); +0.003 (0.220; 27) | +0.009 (0.013); +0.001 (0.495; 29) | 0 of 4 |
| stimulus-only change above zero | **+0.543 (4.0e-21); +0.476 (1.2e-07; 33)** | **+0.562 (6.8e-23); +0.536 (4.4e-09; 33)** | **+0.566 (2.9e-21); +0.481 (4.7e-07; 33)** | **+0.651 (1.4e-21); +0.578 (5.0e-07; 32)** | 4 of 4 |
| W-diff minus "towards zero", raw change score | **+0.217 (7.7e-15); +0.296 (0.005; 33)** | **+0.272 (6.2e-16); +0.220 (0.005; 32)** | **+0.456 (4.3e-18); +0.415 (2.5e-05; 33)** | **+0.392 (4.0e-19); +0.337 (1.3e-05; 33)** | 4 of 4 |

## By the plan

- C1, C2 and C3 held: the wiring model predicts the simulated difference between the connectomes, it needs the target's wiring to do so, and the predicted difference is specific to the stimulus.
- The remaining rows are descriptive: no prediction was made for them.

## Limits

- One pair of connectomes, four simulated instances, one set of stimulus channels; the four directions are not independent, channel sets share channels, and channels of one fold share a fit.
- Two trials per stimulus; the ceiling row shows what that allows. Scores are not divided by the ceiling.
- The learned maps here are the two with frozen grids from `flyalign.translate`, not the widened-grid study.
- Regressing the source out removes its linear part only. C2 and C3 compare predictors or targets that share whatever remains.

## Deviations from the plan

- None.
