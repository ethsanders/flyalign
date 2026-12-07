# Cell-type matches shuffled in the target wiring: results

Plan: `docs/analysis_plan_shuffle.md` (frozen before any of this was computed on the real target activity). Written by `scripts/xa_shuffle_report.py` from `results/shuffle/results.json`. Analysis only, on the simulations of the official rerun. W-diff is given the target wiring with its eligible cell types relabelled by a permutation; the scoring keeps the true matching. 6949 eligible types of 10254; level B has 39 strata (6 with one type), level C 86 (18 with one type).

Reproduction check (complete shuffle with seed 11, W-diff and no correction against `results/controls/results.json`, four decimals, four directions): **holds**.

**Outcome. H1 held; H2 held.**

| | prediction | outcome |
|---|---|---|
| H1 | at levels A, B and C the true target beats the shuffled target in all four directions for every seed | **held** (seeds in which it does, per direction; A: 20 of 20, 20 of 20, 20 of 20, 20 of 20; B: 20 of 20, 20 of 20, 20 of 20, 20 of 20; C: 20 of 20, 20 of 20, 20 of 20, 20 of 20) |
| H2 | at level C the shuffled W-diff keeps less than half of the true gain over no correction, in every direction | **held** (fraction kept per direction: -1.824, -1.226, -2.023, -1.206) |

Tests are over distinct channel sets; a comparison holds when the median is positive and p < 0.01. "Fraction of the gain kept": median over seeds of (shuffled W-diff minus no correction) divided by (true W-diff minus no correction), both medians over channel sets. A negative fraction means the shuffled correction is worse than no correction.

## Scores

Median pattern correlation over test stimuli (new channels). Shuffle rows: median over seeds, with the range over seeds in brackets.

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| no correction (r0) | 0.691 | 0.633 | 0.696 | 0.635 |
| **W-diff, true target** | 0.881 | 0.846 | 0.910 | 0.878 |
| W-diff, A, complete shuffle | 0.343 (0.268 to 0.426) | 0.355 (0.196 to 0.418) | 0.311 (0.200 to 0.401) | 0.311 (0.182 to 0.402) |
| W-diff, B, within cell class | 0.353 (0.254 to 0.401) | 0.376 (0.318 to 0.412) | 0.341 (0.287 to 0.390) | 0.322 (0.261 to 0.392) |
| W-diff, C, within cell class and size bin | 0.339 (0.292 to 0.374) | 0.336 (0.278 to 0.409) | 0.321 (0.286 to 0.365) | 0.306 (0.246 to 0.357) |
| W-diff, D, 10 % of types | 0.848 (0.769 to 0.875) | 0.812 (0.777 to 0.836) | 0.871 (0.840 to 0.880) | 0.836 (0.809 to 0.860) |
| W-diff, D, 25 % of types | 0.785 (0.708 to 0.822) | 0.740 (0.660 to 0.797) | 0.787 (0.736 to 0.842) | 0.767 (0.709 to 0.814) |
| W-diff, D, 50 % of types | 0.639 (0.536 to 0.693) | 0.635 (0.575 to 0.681) | 0.647 (0.624 to 0.720) | 0.632 (0.563 to 0.701) |

## Gain over no correction and what a shuffle keeps of it

Per direction: gain over no correction, median over channel sets (for shuffles the median over seeds); in brackets the fraction of the true gain kept; then the number of seeds in which the true target beats the shuffled one, and in which the shuffled W-diff beats no correction.

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right | share of eligible types moved (median) |
|---|---|---|---|---|---|
| **W-diff, true target** | +0.155 | +0.172 | +0.163 | +0.195 | 0 |
| A, complete shuffle | -0.280 (-1.809); true better 20 of 20; beats r0 0 of 20 | -0.203 (-1.179); true better 20 of 20; beats r0 0 of 20 | -0.322 (-1.984); true better 20 of 20; beats r0 0 of 20 | -0.227 (-1.163); true better 20 of 20; beats r0 0 of 20 | 1.000 |
| B, within cell class | -0.268 (-1.729); true better 20 of 20; beats r0 0 of 20 | -0.188 (-1.087); true better 20 of 20; beats r0 0 of 20 | -0.323 (-1.986); true better 20 of 20; beats r0 0 of 20 | -0.232 (-1.187); true better 20 of 20; beats r0 0 of 20 | 0.994 |
| C, within cell class and size bin | -0.282 (-1.824); true better 20 of 20; beats r0 0 of 20 | -0.211 (-1.226); true better 20 of 20; beats r0 0 of 20 | -0.329 (-2.023); true better 20 of 20; beats r0 0 of 20 | -0.235 (-1.206); true better 20 of 20; beats r0 0 of 20 | 0.988 |
| D, 10 % of types | +0.115 (0.742); true better 10 of 10; beats r0 10 of 10 | +0.151 (0.879); true better 10 of 10; beats r0 10 of 10 | +0.142 (0.871); true better 10 of 10; beats r0 10 of 10 | +0.168 (0.861); true better 9 of 10; beats r0 10 of 10 | 0.100 |
| D, 25 % of types | +0.071 (0.462); true better 10 of 10; beats r0 8 of 10 | +0.082 (0.475); true better 10 of 10; beats r0 9 of 10 | +0.071 (0.437); true better 10 of 10; beats r0 8 of 10 | +0.122 (0.625); true better 10 of 10; beats r0 10 of 10 | 0.250 |
| D, 50 % of types | -0.046 (-0.298); true better 10 of 10; beats r0 0 of 10 | -0.001 (-0.008); true better 10 of 10; beats r0 0 of 10 | -0.028 (-0.172); true better 10 of 10; beats r0 0 of 10 | +0.030 (0.153); true better 10 of 10; beats r0 4 of 10 | 0.500 |

## By the plan

- H1 and H2 held: the gain depends on which cell type is which, beyond cell class and size.

## Limits

- One pair of connectomes, four simulated instances, 25 touch and taste channels; the four directions are not independent, and channel sets share channels.
- The strata use FlyWire's class annotation and FlyWire neuron counts; other definitions of "coarse properties kept" (input counts, neuropil) are not tried.
- Only the wiring given to the predictor is shuffled. Level D is descriptive.

## Deviations from the plan

- None.
