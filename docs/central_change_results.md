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
| **W-diff, target wiring** | 0.628 | 0.709 | 0.676 | 0.755 |
| W-diff, no extra passes | 0.599 | 0.695 | 0.634 | 0.699 |
| W-diff, wiring of the source's other side | 0.207 | 0.165 | 0.119 | 0.189 |
| difference in summed input, no fitted parameter | 0.376 | 0.419 | 0.411 | 0.452 |
| the same with the wiring of the source's other side | 0.116 | 0.077 | 0.065 | 0.129 |
| stimulus-only model, target minus source | 0.564 | 0.580 | 0.589 | 0.678 |
| stimulus-only model minus source activity | 0.590 | 0.601 | 0.532 | 0.611 |
| learned gain per unit (frozen grid) | 0.065 | 0.075 | 0.114 | 0.060 |
| learned ridge map (frozen grid) | 0.013 | 0.005 | 0.021 | 0.006 |
| minus the source activity (every unit moves towards zero) | n/a | n/a | n/a | n/a |
| W-diff scored against the target responses to other stimuli | 0.076 | 0.092 | 0.087 | 0.095 |
| share of other stimuli scored below the same stimulus, minus one half | +0.475 | +0.487 | +0.465 | +0.486 |
| ceiling | 0.967 | 0.970 | 0.968 | 0.969 |
| units; stimuli | 2107; 203 | 2127; 204 | 2107; 203 | 2127; 204 |

### Raw change score (descriptive)

Correlation between the predicted change and (target minus source) with nothing regressed out. A unit that is active in the source and silent in the target raises this score for any predictor that lowers it, which the "towards zero" row shows; this is why the score above regresses the source out.

| predicted change | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| **W-diff, target wiring** | 0.759 | 0.763 | 0.751 | 0.781 |
| W-diff, no extra passes | 0.745 | 0.747 | 0.734 | 0.739 |
| W-diff, wiring of the source's other side | 0.177 | 0.195 | 0.181 | 0.221 |
| difference in summed input, no fitted parameter | 0.534 | 0.519 | 0.515 | 0.522 |
| the same with the wiring of the source's other side | 0.126 | 0.122 | 0.114 | 0.189 |
| stimulus-only model, target minus source | 0.648 | 0.674 | 0.647 | 0.680 |
| stimulus-only model minus source activity | 0.717 | 0.625 | 0.466 | 0.562 |
| learned gain per unit (frozen grid) | 0.127 | 0.068 | 0.099 | 0.085 |
| learned ridge map (frozen grid) | 0.027 | 0.018 | 0.020 | 0.034 |
| minus the source activity (every unit moves towards zero) | 0.515 | 0.462 | 0.103 | 0.182 |

Stimuli with an undefined score (a predicted change that is constant or a multiple of the source activity; "towards zero" is undefined by construction), per direction: **W-diff, target wiring**: 12, 11, 14, 13; W-diff, no extra passes: 12, 11, 14, 13; W-diff, wiring of the source's other side: 12, 11, 14, 13; difference in summed input, no fitted parameter: 12, 11, 14, 13; the same with the wiring of the source's other side: 12, 11, 14, 13; stimulus-only model, target minus source: 12, 11, 14, 13; stimulus-only model minus source activity: 12, 11, 14, 13; learned gain per unit (frozen grid): 38, 35, 33, 27; learned ridge map (frozen grid): 38, 35, 33, 27; minus the source activity (every unit moves towards zero): 203, 204, 203, 204.

## Tests

Per direction: median over channel sets (p), then median over single channels (p; number of channels). **Bold** where the comparison holds at both levels.

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right | holds in |
|---|---|---|---|---|---|
| C1: W-diff change score above zero | **+0.605 (7.8e-23); +0.408 (3.3e-09; 33)** | **+0.684 (7.3e-23); +0.648 (1.3e-08; 33)** | **+0.637 (7.5e-23); +0.485 (2.1e-07; 33)** | **+0.739 (7.0e-23); +0.659 (1.2e-08; 32)** | 4 of 4 |
| C2: W-diff, target wiring minus source's other side | **+0.333 (6.5e-18); +0.246 (1.8e-05; 33)** | **+0.461 (6.7e-22); +0.268 (8.7e-07; 33)** | **+0.525 (6.4e-20); +0.300 (1.0e-04; 33)** | **+0.437 (6.7e-22); +0.313 (3.0e-07; 32)** | 4 of 4 |
| C3: share of other stimuli scored below the same stimulus, minus one half | **+0.474 (2.0e-22); +0.466 (8.3e-07; 33)** | **+0.487 (4.0e-22); +0.480 (6.4e-06; 33)** | **+0.464 (2.7e-21); +0.466 (1.2e-05; 33)** | **+0.481 (6.6e-22); +0.487 (5.4e-06; 32)** | 4 of 4 |
| same stimulus minus the mean over other stimuli (descriptive) | **+0.474 (1.4e-22); +0.363 (1.6e-08; 33)** | **+0.570 (1.3e-22); +0.565 (3.2e-08; 33)** | **+0.488 (9.6e-23); +0.438 (1.5e-07; 33)** | **+0.587 (1.1e-22); +0.595 (1.2e-08; 32)** | 4 of 4 |
| W-diff minus difference in summed input | **+0.112 (3.4e-19); +0.049 (1.1e-04; 33)** | **+0.139 (1.2e-21); +0.101 (4.8e-08; 33)** | **+0.155 (2.9e-20); +0.099 (5.0e-06; 33)** | **+0.159 (1.6e-20); +0.138 (2.1e-07; 32)** | 4 of 4 |
| difference in summed input above zero | **+0.373 (1.1e-22); +0.326 (4.4e-09; 33)** | **+0.445 (2.0e-22); +0.391 (1.8e-07; 33)** | **+0.415 (8.2e-23); +0.296 (1.0e-07; 33)** | **+0.451 (6.5e-23); +0.351 (1.2e-08; 32)** | 4 of 4 |
| difference in summed input: target wiring minus source's other side | **+0.213 (1.1e-18); +0.201 (7.5e-07; 33)** | **+0.253 (3.7e-21); +0.131 (4.4e-06; 33)** | **+0.321 (2.9e-19); +0.188 (1.3e-04; 33)** | **+0.322 (2.6e-18); +0.296 (3.5e-05; 32)** | 4 of 4 |
| W-diff minus W-diff with no extra passes | **+0.028 (1.3e-12); +0.024 (9.5e-04; 33)** | **+0.025 (5.2e-12); +0.025 (7.5e-05; 33)** | **+0.026 (2.5e-11); +0.015 (0.007; 33)** | **+0.028 (9.1e-11); +0.017 (0.003; 32)** | 4 of 4 |
| W-diff minus stimulus-only change | +0.069 (1.8e-13); +0.003 (0.135; 33) | **+0.075 (1.8e-17); +0.056 (0.003; 33)** | **+0.064 (4.2e-13); +0.082 (0.002; 33)** | **+0.069 (1.1e-09); +0.060 (1.6e-04; 32)** | 3 of 4 |
| W-diff minus (stimulus-only model minus source activity) | +0.020 (0.163); +0.000 (0.972; 33) | +0.072 (7.6e-07); +0.036 (0.101; 33) | +0.091 (2.1e-05); +0.043 (0.150; 33) | +0.099 (1.1e-07); +0.081 (0.057; 32) | 0 of 4 |
| W-diff minus learned gain per unit | **+0.514 (1.3e-15); +0.469 (2.1e-04; 27)** | **+0.566 (5.0e-17); +0.527 (4.7e-05; 27)** | **+0.447 (5.2e-20); +0.431 (1.1e-05; 27)** | **+0.558 (6.6e-20); +0.594 (1.8e-05; 29)** | 4 of 4 |
| W-diff minus learned ridge map | **+0.570 (1.1e-20); +0.410 (2.1e-07; 27)** | **+0.673 (6.4e-20); +0.608 (1.3e-06; 27)** | **+0.611 (3.6e-21); +0.538 (3.1e-06; 27)** | **+0.709 (1.5e-21); +0.659 (2.6e-07; 29)** | 4 of 4 |
| learned ridge map above zero | +0.015 (5.9e-05); +0.004 (0.123; 27) | +0.009 (7.4e-04); +0.003 (0.185; 27) | +0.019 (4.1e-04); +0.004 (0.178; 27) | +0.009 (0.006); +0.000 (0.495; 29) | 0 of 4 |
| stimulus-only change above zero | **+0.540 (4.3e-21); +0.476 (1.2e-07; 33)** | **+0.565 (6.8e-23); +0.536 (4.4e-09; 33)** | **+0.566 (3.0e-21); +0.470 (4.0e-07; 33)** | **+0.651 (1.6e-21); +0.578 (5.0e-07; 32)** | 4 of 4 |
| W-diff minus "towards zero", raw change score | **+0.202 (9.7e-15); +0.296 (0.005; 33)** | **+0.277 (1.4e-16); +0.250 (0.002; 32)** | **+0.472 (3.9e-18); +0.415 (2.2e-05; 33)** | **+0.393 (5.5e-19); +0.252 (1.8e-05; 33)** | 4 of 4 |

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

## Correction (2026-12-09)

Found by `scripts/r2c_analyze.py` (stream A1, `results/revision2_controls/results.json`, `studies.central.reproduction_change`):
`xa_change.py` scored rounding noise on stimuli whose predicted change has no residual given the source (verified in
FlyWire left -> male left: f0s001 and f1s055), where the score should be undefined. Only the two stimulus-only-model
rows of the table above are affected; corrected medians (undefined stimuli left out), with the values above for comparison:

| direction | stimulus-only model minus source activity: corrected / above | target minus source: corrected / above |
|---|---|---|
| flywire_left -> male_left | 0.5937 / 0.5902 | 0.5642 / 0.5639 |
| male_left -> flywire_left | 0.5336 / 0.5321 | 0.5895 / 0.5885 |
| flywire_right -> male_right | 0.6031 / 0.6010 | 0.5863 / 0.5796 |
| male_right -> flywire_right | 0.6122 / 0.6105 | 0.6790 / 0.6779 |

The largest change is 0.0067. No verdict of this study depends on these rows, and no number in the manuscript comes from them.
