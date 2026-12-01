### Sugar GRN activation: authors' shipped spikes vs our Brian2 re-run vs flyalign

| Sugar rate | Source | Trials | MN9 (Hz, mean ± SD) | Spikes / trial | Active neurons | GRN rate (Hz) |
|---|---|---|---|---|---|---|
| 100 Hz | Shiu et al. shipped file | 30 | 67.03 ± 6.71 | 9635.8 | 404 | 98.98 |
| 100 Hz | Brian2 2.11 re-run | 30 | 69.57 ± 3.68 | 9852.4 | 405 | 99.2 |
| 100 Hz | flyalign | 30 | 68.0 ± 4.23 | 9698.3 | 404 | 98.73 |
| 200 Hz | Shiu et al. shipped file | 30 | 93.27 ± 3.2 | 17052.2 | 448 | 196.75 |
| 200 Hz | Brian2 2.11 re-run | 30 | 92.77 ± 5.56 | 16979.7 | 450 | 196.55 |
| 200 Hz | flyalign | 30 | 93.17 ± 4.24 | 16968.9 | 451 | 196.67 |

### Population agreement (per-neuron mean rates)

| Comparison | Pearson r | Neurons ≥ 1 Hz | Neurons with p < 0.05 | Null 95th pct | Permutation p | MN9 diff (Hz) | Welch p (MN9) | Spike-count ratio | Welch p (spikes/trial) |
|---|---|---|---|---|---|---|---|---|---|
| 100 Hz: flyalign vs shipped | 0.99962 | 348 | 5.5% | 12.6% | 0.3323 | 0.97 | 0.5076 | 1.0065 | 0.5027 |
| 100 Hz: Brian2 re-run vs shipped | 0.9995 | 351 | 14.2% | 12.5% | 0.0365 | 2.53 | 0.0765 | 1.0225 | 0.0226 |
| 100 Hz: flyalign vs Brian2 re-run | 0.99965 | 350 | 8.3% | 12.3% | 0.1374 | -1.57 | 0.1318 | 0.9844 | 0.0455 |
| 200 Hz: flyalign vs shipped | 0.99973 | 392 | 2.5% | 10.7% | 0.8536 | -0.1 | 0.9182 | 0.9951 | 0.2527 |
| 200 Hz: Brian2 re-run vs shipped | 0.99983 | 393 | 4.1% | 10.2% | 0.5777 | -0.5 | 0.6714 | 0.9957 | 0.2589 |
| 200 Hz: flyalign vs Brian2 re-run | 0.99972 | 392 | 3.6% | 10.5% | 0.6652 | 0.4 | 0.755 | 0.9994 | 0.8912 |
| 200 Hz: flyalign vs flyalign (independent seeds) | 0.99972 | 393 | 5.9% | 10.9% | 0.2849 | -0.03 | 0.9779 | 0.9988 | 0.8053 |
| 200 Hz sugar + 100 Hz bitter: flyalign vs Brian2 re-run | 0.99982 | 403 | 1.5% | 12.2% | 0.97 | 0.57 | 0.6298 | 1.0032 | 0.5299 |
| 100 Hz replication, fresh seeds: flyalign vs Brian2 re-run | 0.99987 | 347 | 4.0% | 13.3% | 0.5092 | 0.37 | 0.6778 | 0.9998 | 0.9809 |

Replication trials: flyalign 60 (MN9 67.95 ± 4.5 Hz, 9680.4 spikes/trial), Brian2 60 (MN9 67.58 ± 5.12 Hz, 9681.9 spikes/trial).

### Silencing one neuron during 100 Hz sugar drive (MN9, Hz)

| Silenced FlyWire ID | Shipped | flyalign | Welch p |
|---|---|---|---|
| 720575940617937543 | 63.27 ± 4.81 | 63.53 ± 4.83 | 0.8312 |
| 720575940621754367 | 66.9 ± 6.18 | 67.7 ± 4.75 | 0.5762 |
| 720575940622695448 | 71.17 ± 4.49 | 72.13 ± 5.68 | 0.4676 |

### MN9 rate vs sugar GRN rate (flyalign, 30 trials each)

| Sugar (Hz) | 10 | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 | 110 | 120 | 130 | 140 | 150 | 160 | 170 | 180 | 190 | 200 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MN9 (Hz) | 0.0 | 0.0 | 0.23 | 5.33 | 19.67 | 37.53 | 48.37 | 58.0 | 62.4 | 68.0 | 71.67 | 75.63 | 77.77 | 80.8 | 84.33 | 87.17 | 87.77 | 90.8 | 90.8 | 93.17 |

### MN9 rate with 200 Hz sugar plus bitter GRN drive (flyalign, 30 trials each)

| Bitter (Hz) | 0 | 20 | 40 | 60 | 80 | 100 | 120 | 140 | 160 | 180 | 200 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MN9 (Hz) | 93.2 | 85.0 | 82.23 | 75.0 | 66.73 | 55.47 | 42.97 | 33.43 | 21.33 | 16.17 | 9.87 |

Brian2 re-run at bitter = 100 Hz (30 trials): MN9 = 54.9 ± 5.19 Hz.

Spearman rho, MN9 vs sugar rate: 0.9992; MN9 vs bitter rate: -1.0.
