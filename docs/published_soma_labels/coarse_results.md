# Coarse corrections against the full wiring correction: results

Plan: `docs/analysis_plan_coarse.md` (frozen before any of this was computed on the real target activity). Written by `scripts/xa_coarse_report.py` from `results/coarse/results.json`. Analysis only, on the simulations of the official rerun. Each coarse correction gives W-diff the source's wiring rescaled with coarse quantities of the target: the unsigned input per neuron of every postsynaptic group (input totals), or the input summed over blocks of cell class, size bin and frame half (class-and-size blocks; 116 strata per frame half).

Reproduction check (W-diff and no correction against `results/controls/results.json`, four decimals, four directions): **holds**.

**Outcome. G1 did not hold; G2 held.**

| | prediction | outcome |
|---|---|---|
| G1 | the full correction beats each coarse correction on the level score, in all four directions | **did not hold** (input totals: 3 of 4; class-and-size blocks: 4 of 4) |
| G2 | each coarse correction keeps less than half of the full correction's gain over no correction, in every direction | **held** (fraction kept, per direction; input totals: 0.222, 0.176, 0.379, 0.340; class-and-size blocks: -0.028, 0.000, 0.104, -0.003) |

A comparison holds in a direction when it holds over distinct channel sets and over single channels, each with a positive median and Wilcoxon p < 0.01. Cells of the test table: median over channel sets (p); median over single channels (p; number of channels); **bold** where both hold.

## Scores

Median over test stimuli of held-out channels.

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| level: no correction (r0) | 0.677 | 0.591 | 0.683 | 0.591 |
| level: W-diff, input totals | 0.708 | 0.654 | 0.755 | 0.679 |
| level: W-diff, class-and-size blocks | 0.651 | 0.608 | 0.697 | 0.575 |
| **level: W-diff, full target wiring** | 0.874 | 0.841 | 0.908 | 0.868 |
| change score: W-diff, input totals | 0.347 | 0.347 | 0.480 | 0.386 |
| change score: W-diff, class-and-size blocks | 0.172 | 0.113 | 0.216 | 0.102 |
| **change score: W-diff, full target wiring** | 0.768 | 0.756 | 0.833 | 0.771 |

## Tests

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right | holds in |
|---|---|---|---|---|---|
| full minus no correction, level | **+0.168 (1.7e-15); +0.129 (1.3e-05; 23)** | **+0.206 (7.5e-17); +0.168 (1.9e-06; 21)** | **+0.171 (2.4e-13); +0.113 (0.009; 23)** | **+0.223 (3.4e-15); +0.187 (1.3e-05; 21)** | 4 of 4 |
| G1: full minus input totals, level | **+0.133 (6.5e-16); +0.094 (1.2e-05; 25)** | **+0.171 (1.1e-16); +0.132 (1.6e-05; 22)** | +0.122 (9.3e-11); +0.045 (0.075; 23) | **+0.139 (6.6e-15); +0.113 (2.6e-05; 22)** | 3 of 4 |
| G1: full minus class-and-size blocks, level | **+0.184 (9.6e-17); +0.144 (3.0e-07; 25)** | **+0.211 (4.3e-17); +0.173 (9.5e-07; 22)** | **+0.162 (6.5e-13); +0.133 (0.003; 23)** | **+0.252 (1.9e-15); +0.152 (1.1e-04; 23)** | 4 of 4 |
| input totals minus no correction, level | +0.037 (2.1e-08); +0.039 (0.086; 23) | +0.036 (1.5e-07); +0.036 (0.128; 21) | **+0.065 (1.5e-16); +0.049 (1.3e-05; 23)** | **+0.076 (2.0e-12); +0.054 (4.3e-04; 21)** | 2 of 4 |
| class-and-size blocks minus no correction, level | -0.005 (0.077); -0.016 (0.075; 23) | +0.000 (0.838); +0.001 (0.683; 21) | +0.018 (3.9e-05); +0.008 (0.345; 23) | -0.001 (0.052); -0.006 (0.495; 21) | 0 of 4 |
| full minus input totals, change score | **+0.356 (1.8e-17); +0.288 (1.5e-06; 25)** | **+0.404 (1.3e-16); +0.350 (1.6e-05; 22)** | **+0.310 (2.5e-13); +0.264 (0.001; 22)** | **+0.293 (1.0e-16); +0.319 (1.9e-06; 21)** | 4 of 4 |
| full minus class-and-size blocks, change score | **+0.568 (2.2e-17); +0.551 (6.0e-08; 25)** | **+0.595 (5.6e-17); +0.560 (4.8e-07; 22)** | **+0.564 (6.2e-15); +0.531 (1.5e-04; 22)** | **+0.639 (9.2e-17); +0.638 (1.6e-05; 22)** | 4 of 4 |
| input totals: change score above zero | **+0.338 (3.0e-16); +0.364 (3.2e-05; 25)** | **+0.333 (6.3e-16); +0.399 (5.2e-05; 22)** | **+0.480 (4.1e-17); +0.410 (1.4e-06; 22)** | **+0.407 (8.2e-17); +0.380 (6.7e-06; 21)** | 4 of 4 |
| class-and-size blocks: change score above zero | **+0.143 (6.4e-13); +0.118 (0.004; 25)** | +0.106 (5.5e-10); +0.097 (0.021; 22) | **+0.223 (4.3e-12); +0.225 (0.005; 22)** | **+0.094 (4.7e-08); +0.130 (0.006; 22)** | 3 of 4 |

Scaling factors (5th, 50th, 95th percentile over groups or blocks with input in the source), per direction: input totals: 0.00, 0.91, 3.06 / 0.00, 0.91, 3.06 / 0.00, 0.89, 1.76 / 0.00, 0.89, 1.76; class-and-size blocks: 0.00, 0.83, 5.07 / 0.00, 0.83, 5.07 / 0.00, 0.89, 4.48 / 0.00, 0.89, 4.48.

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
