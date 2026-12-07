# Predicted change against simulated change: results

Plan: `docs/analysis_plan_change.md` (frozen before any of this was computed on the real target activity). Written by `scripts/xa_change_report.py` from `results/change/results.json`. Analysis only. The change score is the correlation, over units, between a predicted change and the simulated target activity after the source activity has been regressed out of both (a partial correlation given the source), on test stimuli of channels not used in fitting. The predictor sees one source trial; the other source trial is the one regressed out of the target.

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
| **W-diff, target wiring** | 0.759 | 0.756 | 0.830 | 0.769 |
| W-diff, no extra passes | 0.712 | 0.632 | 0.691 | 0.653 |
| W-diff, wiring of the source's other side | 0.151 | 0.389 | 0.170 | 0.382 |
| difference in summed input, no fitted parameter | 0.577 | 0.538 | 0.534 | 0.520 |
| the same with the wiring of the source's other side | 0.039 | 0.330 | 0.103 | 0.355 |
| stimulus-only model, target minus source | 0.751 | 0.726 | 0.680 | 0.672 |
| stimulus-only model minus source activity | 0.778 | 0.788 | 0.797 | 0.786 |
| learned gain per unit (frozen grid) | 0.152 | 0.164 | 0.259 | 0.098 |
| learned ridge map (frozen grid) | 0.113 | 0.090 | 0.173 | 0.097 |
| minus the source activity (every unit moves towards zero) | n/a | n/a | n/a | n/a |
| W-diff scored against the target responses to other stimuli | 0.213 | 0.202 | 0.208 | 0.213 |
| share of other stimuli scored below the same stimulus, minus one half | +0.493 | +0.469 | +0.485 | +0.485 |
| ceiling | 0.977 | 0.971 | 0.977 | 0.971 |
| units; stimuli | 2260; 178 | 1619; 179 | 2260; 178 | 1619; 179 |

### Raw change score (descriptive)

Correlation between the predicted change and (target minus source) with nothing regressed out. A unit that is active in the source and silent in the target raises this score for any predictor that lowers it, which the "towards zero" row shows; this is why the score above regresses the source out.

| predicted change | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| **W-diff, target wiring** | 0.832 | 0.829 | 0.887 | 0.876 |
| W-diff, no extra passes | 0.760 | 0.749 | 0.786 | 0.796 |
| W-diff, wiring of the source's other side | 0.334 | 0.443 | 0.597 | 0.392 |
| difference in summed input, no fitted parameter | 0.669 | 0.634 | 0.659 | 0.658 |
| the same with the wiring of the source's other side | 0.247 | 0.344 | 0.522 | 0.334 |
| stimulus-only model, target minus source | 0.803 | 0.793 | 0.819 | 0.792 |
| stimulus-only model minus source activity | 0.792 | 0.814 | 0.853 | 0.838 |
| learned gain per unit (frozen grid) | 0.358 | 0.346 | 0.470 | 0.239 |
| learned ridge map (frozen grid) | 0.213 | 0.135 | 0.328 | 0.182 |
| minus the source activity (every unit moves towards zero) | 0.309 | 0.302 | 0.570 | 0.625 |

Stimuli with an undefined score (a predicted change that is constant or a multiple of the source activity; "towards zero" is undefined by construction), per direction: **W-diff, target wiring**: 2, 15, 9, 8; W-diff, no extra passes: 2, 15, 9, 8; W-diff, wiring of the source's other side: 2, 15, 9, 8; difference in summed input, no fitted parameter: 2, 15, 9, 8; the same with the wiring of the source's other side: 2, 15, 9, 8; stimulus-only model, target minus source: 2, 15, 9, 8; stimulus-only model minus source activity: 2, 15, 9, 8; learned gain per unit (frozen grid): 11, 23, 12, 21; learned ridge map (frozen grid): 11, 23, 12, 21; minus the source activity (every unit moves towards zero): 178, 179, 178, 179.

## Tests

Per direction: median over channel sets (p), then median over single channels (p; number of channels). **Bold** where the comparison holds at both levels.

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right | holds in |
|---|---|---|---|---|---|
| C1: W-diff change score above zero | **+0.754 (1.3e-17); +0.694 (1.2e-07; 25)** | **+0.758 (5.6e-17); +0.743 (4.8e-07; 22)** | **+0.823 (6.0e-17); +0.724 (2.4e-06; 22)** | **+0.778 (3.3e-17); +0.745 (4.8e-07; 22)** | 4 of 4 |
| C2: W-diff, target wiring minus source's other side | **+0.504 (1.2e-17); +0.455 (6.0e-08; 25)** | **+0.354 (6.1e-17); +0.367 (2.4e-06; 22)** | **+0.549 (4.5e-16); +0.456 (6.7e-06; 22)** | **+0.383 (1.5e-14); +0.443 (2.6e-05; 22)** | 4 of 4 |
| C3: share of other stimuli scored below the same stimulus, minus one half | **+0.489 (4.8e-17); +0.493 (6.9e-05; 25)** | **+0.470 (4.3e-17); +0.487 (3.6e-05; 22)** | **+0.481 (7.4e-16); +0.475 (5.7e-05; 22)** | **+0.484 (7.9e-17); +0.487 (3.7e-05; 22)** | 4 of 4 |
| same stimulus minus the mean over other stimuli (descriptive) | **+0.521 (1.7e-17); +0.576 (1.8e-07; 25)** | **+0.502 (5.6e-17); +0.592 (4.8e-07; 22)** | **+0.573 (6.6e-17); +0.592 (2.4e-06; 22)** | **+0.522 (3.3e-17); +0.587 (4.8e-07; 22)** | 4 of 4 |
| W-diff minus difference in summed input | **+0.157 (1.9e-17); +0.112 (1.8e-07; 25)** | **+0.189 (9.4e-17); +0.164 (4.8e-07; 22)** | **+0.256 (5.5e-15); +0.232 (1.6e-05; 22)** | **+0.237 (6.8e-16); +0.253 (9.5e-07; 22)** | 4 of 4 |
| difference in summed input above zero | **+0.572 (2.3e-17); +0.431 (8.3e-07; 25)** | **+0.560 (6.1e-17); +0.560 (1.4e-06; 22)** | **+0.526 (6.8e-17); +0.445 (3.3e-06; 22)** | **+0.509 (2.6e-17); +0.517 (4.8e-07; 22)** | 4 of 4 |
| difference in summed input: target wiring minus source's other side | **+0.436 (1.3e-17); +0.441 (1.2e-07; 25)** | **+0.223 (2.0e-14); +0.196 (6.9e-04; 22)** | **+0.346 (7.6e-15); +0.315 (1.2e-05; 22)** | +0.177 (5.9e-09); +0.237 (0.013; 22) | 3 of 4 |
| W-diff minus W-diff with no extra passes | **+0.076 (2.2e-15); +0.066 (5.4e-05; 25)** | **+0.099 (1.7e-15); +0.074 (4.2e-05; 22)** | **+0.116 (8.3e-11); +0.111 (9.4e-04; 22)** | **+0.109 (2.5e-11); +0.126 (2.6e-04; 22)** | 4 of 4 |
| W-diff minus stimulus-only change | +0.034 (1.0e-04); +0.015 (0.019; 25) | +0.034 (6.1e-07); +0.027 (0.021; 22) | **+0.084 (4.3e-13); +0.077 (6.7e-06; 22)** | **+0.086 (2.0e-08); +0.083 (9.9e-05; 22)** | 2 of 4 |
| W-diff minus (stimulus-only model minus source activity) | +0.010 (0.845); +0.019 (0.979; 25) | -0.015 (0.014); -0.007 (0.235; 22) | +0.023 (0.009); +0.015 (0.524; 22) | +0.012 (0.369); +0.019 (0.371; 22) | 0 of 4 |
| W-diff minus learned gain per unit | **+0.480 (3.8e-16); +0.391 (6.7e-05; 21)** | **+0.537 (2.7e-16); +0.525 (3.8e-06; 20)** | **+0.512 (1.6e-16); +0.452 (9.5e-07; 21)** | **+0.602 (3.4e-16); +0.654 (1.9e-06; 20)** | 4 of 4 |
| W-diff minus learned ridge map | **+0.544 (5.6e-17); +0.523 (9.5e-07; 21)** | **+0.659 (2.6e-16); +0.616 (1.9e-06; 20)** | **+0.575 (1.4e-16); +0.594 (4.8e-06; 21)** | **+0.633 (2.2e-16); +0.637 (1.9e-06; 20)** | 4 of 4 |
| learned ridge map above zero | **+0.103 (2.0e-12); +0.095 (0.003; 21)** | +0.092 (8.5e-05); +0.061 (0.058; 20) | **+0.173 (9.2e-15); +0.111 (0.003; 21)** | **+0.093 (1.3e-08); +0.090 (0.004; 20)** | 3 of 4 |
| stimulus-only change above zero | **+0.744 (1.3e-17); +0.722 (1.8e-07; 25)** | **+0.725 (5.6e-17); +0.716 (4.8e-07; 22)** | **+0.679 (1.1e-16); +0.652 (4.8e-06; 22)** | **+0.666 (2.6e-17); +0.688 (4.8e-07; 22)** | 4 of 4 |
| W-diff minus "towards zero", raw change score | **+0.432 (6.9e-16); +0.728 (2.1e-05; 22)** | **+0.431 (6.4e-15); +0.348 (9.9e-05; 22)** | **+0.267 (1.5e-12); +0.172 (2.9e-04; 25)** | **+0.269 (7.4e-11); +0.246 (1.6e-05; 22)** | 4 of 4 |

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
