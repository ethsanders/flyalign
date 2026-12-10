# Connectome variation against recorded variation between flies, antennal lobe: results

Plan: `docs/analysis_plan_recorded_al.md` (frozen before any recorded response value was analysed). Written by `scripts/al_recorded.py` from `results/antennal_lobe/inspect.json` (wiring of FlyWire, male CNS, BANC) and the projection-neuron recordings of Churgin et al. 2025 (`PN_analysis/allData`). A secondary analysis with low power, as the plan states.

Recordings read: 238 of 239 folders, 69 flies; 3 recordings had a label on two clusters (averaged); 0 cluster amplitudes were taken over fewer than six odours because a response was missing. Skipped: 1 whose response array does not match its label file, 0 with an unparsed folder name, 0 without exactly one response and one label file.

**Outcome: P1 did not hold. No relation was detected** between the wiring spread of a glomerulus across the three connectomes and its recorded spread between flies: over 17 glomeruli Spearman rho = 0.352, one-sided permutation p = 0.083. **Given the power of this test this is uninformative**: in the design calculation a true rank relation of 0.7 is detected in 29% to 54% of cases with 20 glomeruli and three animals. The claim is unchanged.

| test | glomeruli | Spearman rho | one-sided p | rho with one glomerulus left out |
|---|---|---|---|---|
| **P1** wiring spread (three animals) against recorded spread between flies | 17 | 0.352 | 0.083 | 0.245 to 0.484 |
| S1 left against right: wiring difference between lobes against recorded between-lobe component | 17 | -0.486 | 0.976 | -0.661 to -0.410 |
| S2 as P1, wiring spread from FlyWire and male only | 17 | 0.241 | 0.175 | 0.087 to 0.387 |
| S3 as P1, amplitudes divided by the recording median | 17 | 0.189 | 0.233 | 0.086 to 0.341 |
| S4 as P1, total synapses instead of per projection neuron | 17 | 0.494 | 0.023 | 0.406 to 0.615 |

The secondary tests are reported as planned and none is a substitute for P1. Described, not tested: rank correlation of recorded spread with mean amplitude 0.072, with the number of flies 0.136; of wiring spread with mean amplitude -0.108; P1 with mean amplitude partialled out 0.363. Post hoc (see deviations): rank correlation of wiring spread with the number of flies -0.001; P1 with the number of flies partialled out 0.356.

## Glomeruli analysed

| glomerulus | flies | recordings | mean amplitude (dF/F) | recorded spread between flies (CV) | between-lobe spread within a fly | wiring value: FlyWire, male CNS, BANC | wiring spread | wiring left-right |
|---|---|---|---|---|---|---|---|---|
| DA1 | 10 | 15 | 0.802 | 0.583 | 0.269 | -0.42, +0.26, -0.92 | 0.596 | 0.572 |
| DC2 | 68 | 201 | 0.720 | 0.349 | 0.355 | +0.05, +0.06, -0.64 | 0.403 | 0.235 |
| DC3 | 13 | 15 | 0.319 | 0.000 | 0.564 | -0.24, -0.07, -0.94 | 0.460 | 0.352 |
| DL1 | 40 | 95 | 0.433 | 0.438 | 0.000 | +0.73, +0.71, -1.29 | 1.159 | 0.485 |
| DL5 | 62 | 188 | 0.523 | 0.362 | 0.371 | +1.10, +0.82, -0.25 | 0.711 | 0.169 |
| DM1 | 50 | 135 | 0.601 | 0.406 | 0.314 | +1.69, +1.47, +1.57 | 0.111 | 0.249 |
| DM2 | 66 | 209 | 0.843 | 0.364 | 0.358 | +0.62, +0.49, +0.53 | 0.069 | 0.187 |
| DM3 | 69 | 226 | 0.414 | 0.466 | 0.228 | +0.05, -0.39, -1.73 | 0.926 | 0.368 |
| DM4 | 19 | 35 | 0.282 | 0.000 | 0.000 | +0.72, -0.24, +0.07 | 0.489 | 0.286 |
| DM5 | 10 | 14 | 0.467 | 0.000 | 2.518 | -0.92, -0.94, -0.20 | 0.422 | 0.138 |
| DM6 | 18 | 27 | 0.304 | 0.527 | 0.105 | -0.02, -0.07, -0.28 | 0.138 | 0.351 |
| DP1m | 25 | 57 | 0.422 | 0.328 | 0.078 | +1.01, +0.55, +0.51 | 0.281 | 0.106 |
| VC1 | 10 | 15 | 0.306 | 0.000 | 3.572 | +0.88, +0.84, +1.07 | 0.118 | 0.116 |
| VL1 | 14 | 21 | 0.155 | 0.689 | 1.196 | -1.04, +0.05, +0.77 | 0.910 | 0.043 |
| VL2a | 18 | 33 | 0.425 | 0.418 | 0.421 | -0.42, -0.09, -1.54 | 0.763 | 0.337 |
| VL2p | 22 | 47 | 0.333 | 0.000 | 1.219 | +0.16, -0.32, -0.12 | 0.242 | 0.138 |
| VM2 | 25 | 44 | 0.357 | 0.445 | 0.000 | -0.32, -0.04, +0.31 | 0.316 | 0.221 |

Wiring value: log of the receptor-to-projection-neuron synapses per projection neuron, relative to the median glomerulus of the same lobe, averaged over the valid lobes of the animal. A recorded spread of 0 means the variation between flies was no larger than the variation inside a fly.

## Labelled glomeruli not analysed

| glomerulus | reason |
|---|---|
| D | wiring: BANC: receptor neurons 17 / 2 |
| DA2 | labelled in 5 flies |
| DA3 | labelled in 3 flies |
| DA4l | labelled in 3 flies |
| DC4 | labelled in 1 flies |
| DL3 | wiring: BANC: receptor neurons 89 / 3 |
| DL4 | labelled in 6 flies |
| VA1d | labelled in 4 flies |
| VA1v | labelled in 4 flies |
| VA2 | labelled in 8 flies |
| VA3 | labelled in 5 flies |
| VA5 | wiring: male CNS: receptor neurons 3 / 7; BANC: receptor neurons 12 / 1 |
| VA6 | labelled in 5 flies |
| VA7l | labelled in 3 flies |
| VA7m | labelled in 4 flies |
| VC2 | labelled in 4 flies |

## Limits (from the plan)

- Calcium in a glomerulus is not the spike rate of a cell type. Flies differ in expression, preparation, imaging depth and segmentation as well as in wiring, and those differences can depend on the glomerulus.
- The three connectomes differ in sex, imaging method and reconstruction as well as in the animal; receptor-neuron reconstruction is uneven in the male and BANC data. A spread from three values is very noisy.
- Churgin et al. 2025 already related variation between flies to an antennal-lobe model whose wiring was resampled from one connectome. What is added here is the use of measured differences between connectomes.
- No fly here has a connectome. Nothing is predicted for an individual.

## Deviations from the plan

- Two details the plan did not fix: where a response to one of the six odours is missing, the amplitude is the mean over the odours present (count given above); S1 is computed for every analysed glomerulus that has at least one fly with both lobes and one pair of repeats in a lobe.
- One described quantity is post hoc: P1 with the number of flies partialled out. In the dry run (every amplitude a random number, as the plan provides) the estimated spread came out larger for glomeruli labelled in few flies, so the number of flies is a possible confound, and I meant to add this quantity before the real run. Through my error (an edit that failed without my noticing before I launched the run) the real run was made with the script as committed at `d48e9eb`, which implements the plan without the addition; the quantity was computed afterwards, with the planned results already seen. The planned tests were not changed: rerunning reproduces them exactly (fixed seed).
- No other deviations.
