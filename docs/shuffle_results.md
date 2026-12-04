# Cell-type matches shuffled in the target wiring: results

Plan: `docs/analysis_plan_shuffle.md` (frozen before any of this was computed on the real target activity). Written by `scripts/xa_shuffle_report.py` from `results/shuffle/results.json`. Analysis only, on the simulations of the official rerun. W-diff is given the target wiring with its eligible cell types relabelled by a permutation; the scoring keeps the true matching. 6949 eligible types of 10254; level B has 39 strata (6 with one type), level C 86 (18 with one type).

Reproduction check (complete shuffle with seed 11, W-diff and no correction against `results/controls/results.json`, four decimals, four directions): **holds**.

**Outcome. H1 held; H2 held.**

| | prediction | outcome |
|---|---|---|
| H1 | at levels A, B and C the true target beats the shuffled target in all four directions for every seed | **held** (seeds in which it does, per direction; A: 20 of 20, 20 of 20, 20 of 20, 20 of 20; B: 20 of 20, 20 of 20, 20 of 20, 20 of 20; C: 20 of 20, 20 of 20, 20 of 20, 20 of 20) |
| H2 | at level C the shuffled W-diff keeps less than half of the true gain over no correction, in every direction | **held** (fraction kept per direction: -1.528, -0.979, -1.726, -1.006) |

Tests are over distinct channel sets; a comparison holds when the median is positive and p < 0.01. "Fraction of the gain kept": median over seeds of (shuffled W-diff minus no correction) divided by (true W-diff minus no correction), both medians over channel sets. A negative fraction means the shuffled correction is worse than no correction.

## Scores

Median pattern correlation over test stimuli (new channels). Shuffle rows: median over seeds, with the range over seeds in brackets.

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| no correction (r0) | 0.677 | 0.591 | 0.683 | 0.591 |
| **W-diff, true target** | 0.874 | 0.841 | 0.908 | 0.868 |
| W-diff, A, complete shuffle | 0.333 (0.266 to 0.409) | 0.346 (0.183 to 0.409) | 0.310 (0.188 to 0.401) | 0.304 (0.181 to 0.373) |
| W-diff, B, within cell class | 0.341 (0.253 to 0.396) | 0.361 (0.309 to 0.396) | 0.334 (0.284 to 0.370) | 0.303 (0.247 to 0.384) |
| W-diff, C, within cell class and size bin | 0.328 (0.276 to 0.358) | 0.323 (0.268 to 0.395) | 0.312 (0.278 to 0.351) | 0.299 (0.228 to 0.333) |
| W-diff, D, 10 % of types | 0.844 (0.761 to 0.861) | 0.806 (0.770 to 0.830) | 0.871 (0.835 to 0.880) | 0.830 (0.803 to 0.860) |
| W-diff, D, 25 % of types | 0.780 (0.700 to 0.805) | 0.735 (0.658 to 0.793) | 0.783 (0.735 to 0.839) | 0.765 (0.700 to 0.799) |
| W-diff, D, 50 % of types | 0.630 (0.537 to 0.689) | 0.635 (0.562 to 0.661) | 0.644 (0.607 to 0.713) | 0.626 (0.560 to 0.697) |

## Gain over no correction and what a shuffle keeps of it

Per direction: gain over no correction, median over channel sets (for shuffles the median over seeds); in brackets the fraction of the true gain kept; then the number of seeds in which the true target beats the shuffled one, and in which the shuffled W-diff beats no correction.

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right | share of eligible types moved (median) |
|---|---|---|---|---|---|
| **W-diff, true target** | +0.168 | +0.206 | +0.171 | +0.223 | 0 |
| A, complete shuffle | -0.264 (-1.575); true better 20 of 20; beats r0 0 of 20 | -0.182 (-0.880); true better 20 of 20; beats r0 0 of 20 | -0.298 (-1.748); true better 20 of 20; beats r0 0 of 20 | -0.211 (-0.948); true better 20 of 20; beats r0 0 of 20 | 1.000 |
| B, within cell class | -0.247 (-1.475); true better 20 of 20; beats r0 0 of 20 | -0.180 (-0.873); true better 20 of 20; beats r0 0 of 20 | -0.295 (-1.726); true better 20 of 20; beats r0 0 of 20 | -0.223 (-1.002); true better 20 of 20; beats r0 0 of 20 | 0.994 |
| C, within cell class and size bin | -0.257 (-1.528); true better 20 of 20; beats r0 0 of 20 | -0.202 (-0.979); true better 20 of 20; beats r0 0 of 20 | -0.295 (-1.726); true better 20 of 20; beats r0 0 of 20 | -0.224 (-1.006); true better 20 of 20; beats r0 0 of 20 | 0.988 |
| D, 10 % of types | +0.133 (0.790); true better 10 of 10; beats r0 10 of 10 | +0.179 (0.866); true better 10 of 10; beats r0 10 of 10 | +0.155 (0.907); true better 10 of 10; beats r0 10 of 10 | +0.187 (0.840); true better 9 of 10; beats r0 10 of 10 | 0.100 |
| D, 25 % of types | +0.097 (0.575); true better 10 of 10; beats r0 9 of 10 | +0.108 (0.522); true better 10 of 10; beats r0 10 of 10 | +0.085 (0.499); true better 10 of 10; beats r0 8 of 10 | +0.148 (0.665); true better 10 of 10; beats r0 10 of 10 | 0.250 |
| D, 50 % of types | -0.016 (-0.094); true better 10 of 10; beats r0 0 of 10 | +0.020 (0.097); true better 10 of 10; beats r0 2 of 10 | -0.015 (-0.087); true better 10 of 10; beats r0 0 of 10 | +0.049 (0.219); true better 10 of 10; beats r0 4 of 10 | 0.500 |

## By the plan

- H1 and H2 held: the gain depends on which cell type is which, beyond cell class and size.

## Limits

- One pair of connectomes, four simulated instances, 25 touch and taste channels; the four directions are not independent, and channel sets share channels.
- The strata use FlyWire's class annotation and FlyWire neuron counts; other definitions of "coarse properties kept" (input counts, neuropil) are not tried.
- Only the wiring given to the predictor is shuffled. Level D is descriptive.

## Deviations from the plan

- None.
