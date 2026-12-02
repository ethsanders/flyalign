# The model against recorded auditory activity by neuropil (Pacheco et al. 2021): results

Plan: `docs/analysis_plan_pacheco.md` (frozen before the simulation and the analysis). Written by `scripts/pa_report.py` from `results/pacheco/results.json`. This is a check of the model, not a test of the claim: no recorded fly has wiring.

Guard trips per rate (trials, FlyWire / male): 20 Hz: 0 / 0; 40 Hz: 0 / 0; 80 Hz: 0 / 0.

Rate used, by the plan's rule: **80 Hz**. Stimulated neurons (zone: left, right): flywire: JO-A 48, 51, JO-B 156, 103; male: JO-A 18, 32, JO-B 59, 29. Neurons firing at 1 Hz or more: FlyWire 491 of 138,639; male 340 of 146,221. 36 neuropils compared; left out (tracts, no FlyWire neuropil): mALT, GC, WEDC, iSADC, sSADC.

## Verdicts

|  | question | statistic | outcome |
|---|---|---|---|
| P1 | the model puts sound-driven activity where it was recorded (partial Spearman, controlling for neuropil size; needs p < 0.01) | +0.366 (one-sided p = 0.015, n = 36) | **did not hold** |
| P2 | the simulation adds to anatomy (also controlling for weight within two synaptic steps; needs p < 0.05; no expectation) | +0.212 (one-sided p = 0.11, n = 36) | **did not hold** |
| V1 | model difference between the connectomes follows recorded variability between flies (Spearman; needs p < 0.05) | -0.580 (one-sided p = 0.98, n = 12) | **did not hold** |
| V2 | the same beyond distance from the periphery and regions per fly (partial; needs p < 0.05) | -0.641 (one-sided p = 0.98, n = 12) | **did not hold** |

Reported next to them, as planned: anatomy alone against recorded "where", controlling for size: +0.308 (one-sided p = 0.036, n = 36); P1 with the stimulated neurons excluded: +0.366 (one-sided p = 0.015, n = 36); recorded "where" against model "where" without any control: +0.514 (one-sided p = 0.00067, n = 36); recorded variability against hop distance: +0.819 (one-sided p = 1.6e-06, n = 22); model difference against hop distance: +0.107 (one-sided p = 0.35, n = 15).

## By the plan

- **P1 did not hold: at neuropil level the model's placement of sound-driven activity is not supported by these recordings. That limits how far the simulated result can be read as being about brains.**
- P2 did not hold: at this resolution the simulation is not shown to add to counting synaptic steps.
- V2 did not hold: uninformative at this number of neuropils. V1 did not hold either.
- The claim's wording does not change: it is about simulations.

## Per neuropil

| neuropil | recorded auditory regions | model: share of weight on active neurons | anatomy: share within two steps | mean hop distance | flies with five or more regions | recorded variability between flies | model difference FlyWire vs male | cell types |
|---|---|---|---|---|---|---|---|---|
| AVLP | 1485 | 0.011 | 0.378 | 2.65 | 26 | 0.558 | 0.208 | 99 |
| AL | 1479 | 0.001 | 0.062 | 3.23 | 19 | 0.644 | 0.266 | 34 |
| AMMC | 1304 | 0.198 | 0.827 | 1.82 | 31 | 0.350 | 0.312 | 133 |
| WED | 1091 | 0.084 | 0.605 | 2.38 | 27 | 0.457 | 0.291 | 133 |
| PLP | 898 | 0.003 | 0.175 | 2.97 | 31 | 0.641 | 0.183 | 55 |
| GNG | 851 | 0.008 | 0.218 | 3.16 | 14 | 0.202 | 0.563 | 131 |
| SAD | 728 | 0.092 | 0.595 | 2.42 | 23 | 0.335 | 0.338 | 144 |
| LH | 723 | 0.000 | 0.060 | 3.29 | 19 | 0.736 | n/a | 14 |
| SLP | 666 | 0.000 | 0.026 | 3.54 | 16 | 0.775 | n/a | 3 |
| MB_CA | 553 | 0.000 | 0.015 | 3.33 | 23 | 0.725 | n/a | 0 |
| MB_ML | 479 | 0.000 | 0.002 | 3.77 | 14 | 0.771 | n/a | 0 |
| PVLP | 436 | 0.006 | 0.211 | 2.85 | 23 | 0.613 | 0.240 | 84 |
| SPS | 349 | 0.010 | 0.277 | 2.77 | 16 | 0.613 | 0.398 | 85 |
| LAL | 291 | 0.001 | 0.160 | 2.92 | 15 | 0.552 | 0.192 | 26 |
| CRE | 285 | 0.000 | 0.025 | 3.38 | 10 | 0.799 | n/a | 2 |
| ICL | 248 | 0.002 | 0.136 | 2.99 | 10 | 0.696 | n/a | 18 |
| MB_VL | 245 | 0.000 | 0.004 | 3.73 | 14 | 0.679 | n/a | 1 |
| SMP | 229 | 0.000 | 0.018 | 3.51 | 11 | 0.754 | n/a | 2 |
| SIP | 206 | 0.000 | 0.043 | 3.33 | 10 | 0.721 | n/a | 3 |
| SCL | 204 | 0.000 | 0.082 | 3.13 | 9 | n/a | n/a | 9 |
| MB_PED | 189 | 0.000 | 0.027 | 3.48 | 11 | 0.694 | n/a | 3 |
| IPS | 186 | 0.017 | 0.398 | 2.69 | 10 | 0.538 | 0.462 | 92 |
| VES | 155 | 0.004 | 0.216 | 2.89 | 15 | 0.546 | 0.554 | 48 |
| AOTU | 102 | 0.000 | 0.044 | 3.24 | 8 | n/a | n/a | 0 |
| FB | 96 | 0.000 | 0.002 | 3.85 | 5 | n/a | n/a | 3 |
| IB | 64 | 0.000 | 0.106 | 3.01 | 3 | n/a | n/a | 19 |
| CAN | 26 | 0.010 | 0.205 | 2.87 | 0 | n/a | 0.743 | 23 |
| EB | 25 | 0.000 | 0.000 | 3.93 | 1 | n/a | n/a | 0 |
| BU | 22 | 0.000 | 0.021 | 3.70 | 0 | n/a | n/a | 1 |
| GOR | 19 | 0.006 | 0.295 | 2.74 | 0 | n/a | 0.080 | 24 |
| PB | 18 | 0.000 | 0.011 | 3.65 | 0 | n/a | n/a | 3 |
| EPA | 18 | 0.011 | 0.380 | 2.62 | 0 | n/a | 0.097 | 39 |
| PRW | 7 | 0.000 | 0.004 | 3.88 | 0 | n/a | n/a | 1 |
| FLA | 6 | 0.001 | 0.041 | 3.72 | 0 | n/a | n/a | 11 |
| NO | 5 | 0.000 | 0.012 | 3.67 | 0 | n/a | n/a | 3 |
| ATL | 3 | 0.000 | 0.117 | 3.07 | 0 | n/a | n/a | 0 |

## Limits

- The recorded regions are only those the authors classed as auditory; how many regions were examined per neuropil is not in the file, so the recorded count depends on neuropil size and on which flies covered it.
- Each fly was imaged over a quarter of the brain. Calcium in neuropil is not spike rate. One model stimulus stands for three recorded ones.
- The recorded counts per neuropil had been seen before the plan was written; the model side had not been computed.
- Male neurons are placed in neuropils by FlyWire's placement of their cell type.

## Deviations from the plan

- None.
