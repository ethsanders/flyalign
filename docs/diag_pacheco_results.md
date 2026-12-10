# Why the Pacheco et al. 2021 checks failed: exploratory diagnosis, results

Plan: `docs/analysis_plan_diag_pacheco.md` (frozen in commit b83566d before any computation). Written by `scripts/diag_report.py` from `results/diag_pacheco/results.json` (`scripts/diag_pacheco.py`, run on <cluster-login-host>, CPU). **Exploratory diagnosis, not a test. No failed test is re-scored: P1, P2, V1 and V2 of `docs/pacheco_results.md` did not hold and still do not.** No p-value is given for any modified statistic. With this many checks and thresholds, some "supports" readings are expected by chance alone; none was corrected for multiplicity. A supported cause is written "consistent with"; a cause would be called confirmed only after a conditional GPU resimulation supports it.

**Check 0 (reproduction):** passed: `scripts/pa_analyze.py` rerun gives P1 +0.366 (n = 36), P2 +0.212 (n = 36), anatomy_alone +0.308 (n = 36), P1_stimulated_neurons_excluded +0.366 (n = 36), raw_spearman_where +0.514 (n = 36), V1 -0.580 (n = 12), V2 -0.641 (n = 12), variability_vs_hop +0.819 (n = 22), model_difference_vs_hop +0.107 (n = 15); every coefficient, n, verdict and per-neuropil row equals `results/pacheco/results.json`. P1 coefficient +0.3660; needed for p < 0.01: 0.3916.

## Summary: every check and variant

| check | hypothesis or variant | numbers | reading (rules fixed in the plan) |
|---|---|---|---|
| 0 | reproduction of the committed analysis | all values equal | passed |
| A1 | a few cell types carry the P1 shortfall | largest leave-one-type-out change +0.013 (SAD013); top three positive sum +0.033; 105 groups | does not decide |
| A2 | shortfall from neuropils the model does not reach | top five by leave-one-out change: MB_ML, MB_CA, IPS, MB_VL, EPA; unreached among them 3 of 5 | does not decide |
| A3 | binary 1 Hz readout and zero ties cost P1 | zero ties at 1 Hz 12; any_spike +0.348 (ties 11); rate_weighted +0.378 (ties 11); rate_ge_2Hz +0.399 (ties 15); rate_ge_5Hz +0.395 (ties 15) | does not decide |
| A3 variants | any spike / rate-weighted / 2 Hz / 5 Hz readouts | as in A3 | descriptive |
| A4 | recorded "where" includes inhibited regions the model cannot show | recorded negative share 0.0417 of 12476 classified ROIs; with inhibited neurons r +0.337 (change -0.029) | refutes (recorded side) |
| A4 descriptive | inhibited input share against recorded negative share, per neuropil | Spearman +0.462 | descriptive |
| B0 | one neuropil carries the V1 inversion | V1-type coefficient with one neuropil removed: -0.727 to -0.455 | refutes |
| B1 | transmitter-sign disagreement makes the model difference (and the inversion) | JO negative-fraction difference max 0.000; Spearman(s, d_mod) +0.189, s > 0 in 12 of 12; Spearman(s, variability) -0.336 | refutes |
| B1 variant | d_mod without sign-disagreeing types | V1-type -0.580 | descriptive |
| B2 | model difference mostly noise of near-silent types | median noise / d_mod 0.0197; Spearman(noise, d_mod) +0.168; Spearman with variability: noise -0.056, silent share +0.147 | refutes |
| B2 variant | d_mod over types >= 1 Hz only | V1-type -0.350 (12 neuropils computable) | descriptive |
| B3 | type-matching errors make the model difference | 115 of 7175 shared types suspect; Spearman(suspect share, d_mod) -0.350; Spearman(absent share, d_mod) -0.105 | does not decide |
| B4 | unequal JO drive shapes the difference and the inversion | driven FlyWire 358, male 138; matched FlyWire rate 40 Hz; V1-type -0.455 (committed -0.580) | refutes |
| B4 variants | 3 x 3 grid of rate pairs | fw20_male20 -0.400; fw20_male40 +0.300; fw20_male80 +0.224; fw40_male20 +0.119; fw40_male40 -0.336; fw40_male80 -0.455; fw80_male20 +0.327; fw80_male40 -0.287; fw80_male80 -0.580 | descriptive |
| B4-GPU | conditional GPU run | condition (B4 supports) not met; not run | not run |
| B5 | pooled between-fly variability is the wrong counterpart | Spearman(d_mod, between-sex distance) -0.450 over 15 neuropils; V1-type within female -0.571, within male -0.371 | refutes |
| C1 | drive level matters | 20 Hz: P1 +0.554, V1-type -0.400; 40 Hz: P1 +0.400, V1-type -0.336; 80 Hz: P1 +0.366, V1-type -0.580; P1 range 0.1881 | supports |
| C2 | zone (JO-A only, JO-B only) | JO-A only P1 +0.310; JO-B only P1 +0.391 | descriptive |
| C3 | pooling three recorded stimuli costs P1 | Pulse +0.474 (7274 ROIs); Sine +0.374 (10108 ROIs); White Noise +0.537 (7727 ROIs); span 0.1632 | supports |
| C3 variants | recorded stimulus x model drive | Pulse/both zones +0.474; Pulse/JO-A only +0.423; Pulse/JO-B only +0.484; Sine/both zones +0.374; Sine/JO-A only +0.305; Sine/JO-B only +0.401; White Noise/both zones +0.537; White Noise/JO-A only +0.490; White Noise/JO-B only +0.549 | descriptive |
| D1 | Baker and Pacheco fail in the same place | classes with net input <= 0: 15, in neuropils with positive residual 0.9333; net input > 0: 10, share 1.0 | refutes |

## What the diagnosis says (plain reading of the rules)

- Supported: C1, C3. Refuted: A4, B0, B1, B2, B4, B5, D1. Not decided: A1, A2, A3, B3. No conditional GPU run was due (B4 refutes).
- **P1 shortfall: consistent with the drive level and with pooling the recorded stimuli; neither is confirmed.** The P1 coefficient falls as the drive rises (20 Hz +0.554, 40 Hz +0.400, 80 Hz +0.366); the frozen Pacheco plan took the highest rate without guard trips (80 Hz). Against each recorded stimulus separately the coefficient is Pulse +0.474, Sine +0.374, White Noise +0.537. Several of these values exceed the coefficient P1 needed (0.3916); that is not a pass: they are post hoc variants, chosen among many.
- Not decided: whether a few cell types carry the shortfall (largest single-type change +0.013, below the 0.026 needed), whether unreached neuropils carry it (three of the five most influential are the mushroom-body neuropils MB_ML, MB_CA, MB_VL; the rule needed four), and the readout threshold (a 2 Hz readout gives +0.399, but the rule looks at any-spike and rate-weighted readouts).
- Refuted: inhibition the model cannot show (only 4.2% of classified auditory ROIs respond negatively; adding inhibited neurons lowers the coefficient to +0.337).
- **V1/V2 inversion: none of the planned candidates explains it.** It does not rest on one neuropil (B0), JO outputs are excitatory in both connectomes (B1: negative fraction 0 in every zone and side), spike-count noise is about 2% of the model difference (B2), matching the JO input does not remove it (B4: -0.455), and the between-sex recorded distance runs the same wrong way (B5: -0.450). Descriptively, the V1-type coefficient changes sign across pairs of drive rates (B4 grid, -0.580 to +0.327), so at 12 neuropils it is not a stable property of the model.
- Baker (D1): refuted as a shared location: Baker classes of both signs sit mostly in AVLP, WED and SAD, whose residuals are positive (22 of 25 classes), whatever the sign of their model net input (net input <= 0: 93% of 15; > 0: 100% of 10). The two failures cannot be told apart by place at this resolution.

## Details

### A1. Leave-one-type-out (ten largest and five smallest changes)

| type | neurons | driven | mean rate (Hz) | change in r | main neuropils |
|---|---|---|---|---|---|
| SAD013 | 2 | 0 | 18.0 | +0.0134 | IPS, WED, SAD |
| DNp12 | 2 | 0 | 29.75 | +0.0109 | GNG, WED, SAD |
| PVLP010 | 1 | 0 | 1.0 | +0.0090 | AVLP, PVLP, AMMC |
| CB0677 | 1 | 0 | 1.0 | +0.0050 | VES, IPS, LAL |
| DNp18 | 2 | 0 | 2.0 | +0.0042 | SPS, SAD, IPS |
| PVLP076 | 1 | 0 | 1.0 | +0.0035 | AVLP, PVLP, PLP |
| PVLP141 | 1 | 0 | 1.0 | +0.0017 | AVLP, SPS, PVLP |
| DNpe014 | 2 | 0 | 14.5 | +0.0009 | SPS, IPS, SAD |
| AN_multi_33 | 1 | 0 | 24.0 | +0.0000 | AMMC, SAD, AVLP |
| CB0104 | 2 | 0 | 16.75 | +0.0000 | SAD, AMMC, GNG |
| CB1076 | 3 | 0 | 5.83 | -0.0027 | WED, SAD, AVLP |
| WED119 | 2 | 0 | 9.0 | -0.0027 | WED, AVLP, SAD |
| CB0010 | 1 | 0 | 24.0 | -0.0067 | GNG, VES, AMMC |
| WEDPN9 | 1 | 0 | 14.5 | -0.0111 | IPS, PLP, WED |
| DNb05 | 1 | 0 | 35.0 | -0.0138 | PLP, AL, SPS |

### A2. Leave-one-neuropil-out (eight largest changes)

| neuropil | change in r | rank residual | unreached | recorded ROIs | model share | mean hop |
|---|---|---|---|---|---|---|
| MB_ML | +0.0627 | 12.49 | yes | 479 | 0.0 | 3.765 |
| MB_CA | +0.0627 | 12.931 | yes | 553 | 0.0 | 3.333 |
| IPS | +0.0492 | -11.996 | no | 186 | 0.0166 | 2.688 |
| MB_VL | +0.0457 | 11.524 | yes | 245 | 0.0 | 3.727 |
| EPA | +0.0325 | -7.955 | no | 18 | 0.0114 | 2.624 |
| VES | +0.0253 | -8.443 | no | 155 | 0.0042 | 2.891 |
| GOR | +0.0203 | -7.235 | no | 19 | 0.0057 | 2.744 |
| FLA | +0.0190 | -11.715 | yes | 6 | 0.0005 | 3.717 |

### A4 and C3. Recorded responses

Classified ROIs in the 36 neuropils: 12476 (unclassified 1215); negative 520 (4.2%). Model: theta 574.5 (from 22 neurons at 1 to 2 Hz); 366 inhibited neurons added. Spearman of the inhibited input share with the recorded negative share across neuropils: +0.462 (descriptive).

| recorded stimulus | responding ROIs | r, both zones | r, JO-A only | r, JO-B only |
|---|---|---|---|---|
| Pulse | 7274 | +0.474 | +0.423 | +0.484 |
| Sine | 10108 | +0.374 | +0.305 | +0.401 |
| White Noise | 7727 | +0.537 | +0.490 | +0.549 |

### B. Model difference per neuropil

| neuropil | sign-disagreeing share | silent-type share | noise floor | suspect-type share | absent-type share | d_mod, types >= 1 Hz | d_mod, no disagreeing types |
|---|---|---|---|---|---|---|---|
| AMMC | 0.0177 | 0.1729 | 0.0063 | 0.0095 | 0.1021 | 0.3386 | 0.3125 |
| SAD | 0.021 | 0.1241 | 0.0065 | 0.0066 | 0.0999 | 0.3608 | 0.3385 |
| GNG | 0.0242 | 0.274 | 0.0082 | 0.007 | 0.066 | 0.6195 | 0.5628 |
| WED | 0.0156 | 0.1898 | 0.0057 | 0.0074 | 0.1235 | 0.3286 | 0.2913 |
| AVLP | 0.0102 | 0.3832 | 0.0044 | 0.0142 | 0.1051 | 0.2269 | 0.2076 |
| PVLP | 0.0075 | 0.2442 | 0.0076 | 0.0124 | 0.0628 | 0.2522 | 0.2403 |
| PLP | 0.0128 | 0.2708 | 0.0118 | 0.006 | 0.0665 | 0.1954 | 0.1833 |
| AL | 0.1328 | 0.1317 | 0.0006 | 0.0051 | 0.0444 | 0.5372 | 0.2659 |
| LAL | 0.0117 | 0.0041 | 0.0051 | 0.0104 | 0.0973 | 0.1912 | 0.1917 |
| VES | 0.0048 | 0.2379 | 0.0049 | 0.0013 | 0.0579 | 0.5686 | 0.5538 |
| SPS | 0.0083 | 0.2724 | 0.0095 | 0.0063 | 0.0944 | 0.4523 | 0.4008 |
| IPS | 0.0196 | 0.2411 | 0.0087 | 0.0084 | 0.1044 | 0.5558 | 0.4657 |

B4 grid of V1-type coefficients (FlyWire rate x male rate): fw20_male20 -0.400; fw20_male40 +0.300; fw20_male80 +0.224; fw40_male20 +0.119; fw40_male40 -0.336; fw40_male80 -0.455; fw80_male20 +0.327; fw80_male40 -0.287; fw80_male80 -0.580.

B5: 17 female and 16 male flies, each with one sex; V1-type coefficient within females -0.571, within males -0.371.

### D1. Baker classes

| class | FlyWire neurons | firing >= 1 Hz | model net input | recorded R | dominant neuropil | Pacheco residual |
|---|---|---|---|---|---|---|
| AVLP_pr01 | 14 | 0 | -1033.5 | 0.0689535764474025 | AVLP | 3.073 |
| AVLP_pr04 | 2 | 0 | -12.8 | 0.01825379775230499 | AVLP | 3.073 |
| AVLP_pr05 | 19 | 0 | -18.9 | 0.01955299309872234 | AVLP | 3.073 |
| AVLP_pr02 | 5 | 0 | -114.0 | 0.1312180749759952 | SIP | 2.253 |
| WED-VLP | 25 | 0 | -2087.0 | 0.07360377886832654 | AVLP | 3.073 |
| IPS_pr01 | 7 | 1 | +801.8 | 0.001592916052458516 | WED | 9.84 |
| WED_pr01 | 6 | 0 | -1038.6 | 0.02864949410944647 | WED | 9.84 |
| AVLP_pr11 | 5 | 0 | -10.8 | 0.0025122385733896196 | AVLP | 3.073 |
| AVLP_pr12 | 10 | 0 | +0.0 | 0.009257795553337998 | ICL | -3.381 |
| A2 | 2 | 1 | -1786.0 | 0.022292642482093943 | AVLP | 3.073 |
| WED_pr02 | 13 | 6 | +1439.0 | -0.0341839785415688 | WED | 9.84 |
| AVLP/PVLP_pr01 | 3 | 0 | +13.2 | 0.002777483823708423 | AVLP | 3.073 |
| GNG_pr01 | 7 | 0 | -11.2 | 0.004877231807966574 | AVLP | 3.073 |
| IPS_pr02 | 2 | 2 | +6522.8 | 0.013760304459511182 | WED | 9.84 |
| B1 | 96 | 17 | +1247.3 | 0.008308704559226117 | WED | 9.84 |
| AVLP_pr22 | 15 | 0 | +5.3 | 0.008089703508626386 | AVLP | 3.073 |
| AVLP_pr23 | 1 | 0 | -560.0 | 0.01966926715730574 | AVLP | 3.073 |
| B2 | 6 | 2 | +2800.7 | 0.0054630381371085805 | SAD | 5.982 |
| IPS/WED_pr01 | 12 | 0 | -8.6 | 0.013160668336772187 | WED | 9.84 |
| PVLP_pr03 | 11 | 0 | +30.7 | 0.011397905556807243 | AVLP | 3.073 |
| AVLP_pr31 | 10 | 0 | -36.0 | 0.006571277032160265 | AVLP | 3.073 |
| AVLP_pr32 | 1 | 0 | +0.0 | 0.005573039555028382 | AVLP | 3.073 |
| SAD_pr02 | 6 | 1 | +325.2 | 0.004280148509787592 | SAD | 5.982 |
| AVLP_pr35 | 1 | 0 | +21.0 | 0.0012465492188357954 | PLP | 3.665 |
| AVLP_pr36 | 14 | 0 | -6.5 | 0.022479856351204926 | AVLP | 3.073 |

## Deviations and notes

- **Recorded file layout.** The file holds three concatenated 61-point traces (pulse, sine, noise) that share timestamps (61 unique of 183). The plan's "timestamp order" therefore interleaves them, and each window's baseline became the last pre-onset points of the three traces pooled. The frozen rule was applied as written. As a descriptive check (`scripts/diag_pacheco_layout.py`), the baseline taken from each trace's own 10 pre-onset points gives a negative share of 4.9% and C3 coefficients Pulse +0.482, Sine +0.382, White Noise +0.521 (span 0.139); no reading changes.
- A4: the inhibited input share h is computed over all FlyWire neurons (the plan does not restrict it).
- Check 0 ran `scripts/pa_analyze.py` unchanged; it also wrote `results/diag_pacheco/repro/results.json`.
- Baker statistics were not recomputed; only the `I_root` and `R` values of `results/baker/results.json` were used.

