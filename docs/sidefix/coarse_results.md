# Coarse corrections against the full wiring correction: results

Plan: `docs/analysis_plan_coarse.md` (frozen before any of this was computed on the real target activity). Written by `scripts/xa_coarse_report.py` from `results/coarse/results.json`. Analysis only, on the simulations of the official rerun. Each coarse correction gives W-diff the source's wiring rescaled with coarse quantities of the target: the unsigned input per neuron of every postsynaptic group (input totals), or the input summed over blocks of cell class, size bin and frame half (class-and-size blocks; 116 strata per frame half).

Reproduction check (W-diff and no correction against `results/controls/results.json`, four decimals, four directions): **holds**.

**Outcome. G1 did not hold; G2 held.**

| | prediction | outcome |
|---|---|---|
| G1 | the full correction beats each coarse correction on the level score, in all four directions | **did not hold** (input totals: 3 of 4; class-and-size blocks: 4 of 4) |
| G2 | each coarse correction keeps less than half of the full correction's gain over no correction, in every direction | **held** (fraction kept, per direction; input totals: 0.240, 0.239, 0.378, 0.383; class-and-size blocks: -0.085, 0.004, 0.116, 0.097) |

A comparison holds in a direction when it holds over distinct channel sets and over single channels, each with a positive median and Wilcoxon p < 0.01. Cells of the test table: median over channel sets (p); median over single channels (p; number of channels); **bold** where both hold.

## Scores

Median over test stimuli of held-out channels.

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| level: no correction (r0) | 0.691 | 0.633 | 0.696 | 0.635 |
| level: W-diff, input totals | 0.726 | 0.711 | 0.784 | 0.739 |
| level: W-diff, class-and-size blocks | 0.673 | 0.642 | 0.737 | 0.664 |
| **level: W-diff, full target wiring** | 0.881 | 0.846 | 0.910 | 0.878 |
| change score: W-diff, input totals | 0.359 | 0.380 | 0.481 | 0.447 |
| change score: W-diff, class-and-size blocks | 0.114 | 0.071 | 0.264 | 0.240 |
| **change score: W-diff, full target wiring** | 0.759 | 0.756 | 0.830 | 0.769 |

## Tests

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right | holds in |
|---|---|---|---|---|---|
| full minus no correction, level | **+0.155 (3.5e-15); +0.122 (4.9e-05; 23)** | **+0.172 (7.5e-17); +0.144 (2.9e-06; 21)** | +0.163 (4.5e-13); +0.100 (0.012; 23) | **+0.195 (3.6e-15); +0.180 (1.3e-05; 21)** | 3 of 4 |
| G1: full minus input totals, level | **+0.122 (1.1e-15); +0.093 (1.8e-05; 25)** | **+0.134 (1.3e-16); +0.102 (3.3e-05; 22)** | +0.102 (3.2e-10); +0.031 (0.111; 23) | **+0.114 (1.5e-14); +0.101 (4.2e-05; 22)** | 3 of 4 |
| G1: full minus class-and-size blocks, level | **+0.166 (1.6e-16); +0.144 (4.2e-07; 25)** | **+0.170 (4.2e-17); +0.125 (9.5e-07; 22)** | **+0.143 (3.1e-12); +0.114 (0.004; 23)** | **+0.154 (7.9e-15); +0.144 (1.8e-04; 23)** | 4 of 4 |
| input totals minus no correction, level | +0.037 (1.7e-08); +0.039 (0.086; 23) | +0.041 (4.5e-08); +0.037 (0.103; 21) | **+0.061 (2.0e-16); +0.048 (1.7e-05; 23)** | **+0.075 (1.6e-12); +0.054 (4.3e-04; 21)** | 2 of 4 |
| class-and-size blocks minus no correction, level | -0.013 (0.002); -0.017 (0.042; 23) | +0.001 (0.405); +0.001 (0.785; 21) | +0.019 (1.1e-05); +0.002 (0.300; 23) | +0.019 (7.9e-08); +0.019 (0.082; 21) | 0 of 4 |
| full minus input totals, change score | **+0.332 (2.5e-17); +0.288 (3.3e-06; 25)** | **+0.352 (1.3e-16); +0.309 (1.6e-05; 22)** | **+0.270 (5.7e-13); +0.200 (0.002; 22)** | **+0.283 (9.9e-17); +0.288 (1.9e-06; 21)** | 4 of 4 |
| full minus class-and-size blocks, change score | **+0.576 (1.8e-17); +0.551 (6.0e-08; 25)** | **+0.594 (5.6e-17); +0.560 (4.8e-07; 22)** | **+0.523 (1.6e-14); +0.454 (3.0e-04; 22)** | **+0.517 (1.6e-16); +0.537 (2.1e-05; 22)** | 4 of 4 |
| input totals: change score above zero | **+0.338 (1.4e-16); +0.400 (1.2e-05; 25)** | **+0.386 (2.8e-16); +0.422 (2.6e-05; 22)** | **+0.487 (4.1e-17); +0.465 (1.4e-06; 22)** | **+0.477 (8.2e-17); +0.403 (6.7e-06; 21)** | 4 of 4 |
| class-and-size blocks: change score above zero | +0.099 (2.5e-06); +0.117 (0.101; 25) | +0.077 (2.0e-07); +0.088 (0.074; 22) | **+0.277 (5.2e-12); +0.268 (0.007; 22)** | **+0.236 (2.9e-13); +0.274 (4.3e-04; 22)** | 2 of 4 |

Scaling factors (5th, 50th, 95th percentile over groups or blocks with input in the source), per direction: input totals: 0.00, 0.91, 3.05 / 0.00, 0.91, 3.05 / 0.00, 0.89, 1.76 / 0.00, 0.89, 1.76; class-and-size blocks: 0.00, 0.83, 5.00 / 0.00, 0.83, 5.00 / 0.00, 0.89, 4.38 / 0.00, 0.89, 4.38.

## By the plan

- G1 did not hold: the full wiring is not shown, at both levels, to add to input totals in male left -> FlyWire left. By the plan the claim about cell-type-specific wiring beyond that coarse correction is limited to the directions where it holds, and the paper says so.
- G2 held: neither coarse correction keeps half of the gain in any direction.
- The rows without a prediction are descriptive.

## Limits

- Two constructions of "coarse" among many; strata from FlyWire's annotation.
- Same pair of connectomes, simulations and 25 channels as the main study; directions are not independent, channel sets share channels, channels of one fold share a fit.
- The coarse corrections use the source's wiring as their base, so they also carry whatever the source's own cell-type wiring predicts.

## Deviations from the plan

- None.
