# Why the model inverts the Baker et al. 2022 ranking: exploratory diagnosis (results)

Plan: `docs/analysis_plan_diag_baker.md` (frozen in commit 2551b89 before any of these computations). Written by `scripts/bd_report.py` from `results/baker_diag/anatomy.json` (`scripts/bd_anatomy.py`, local CPU), `results/baker_diag/record.json` (`scripts/bd_record.py`, <cluster-login-host> CPU job) and `results/baker_diag/record_stats.json`.

**Exploratory diagnosis. No failed test is re-scored: P1, P2, S1 and S2 of `docs/baker_results.md` keep their verdicts (all did not hold).** Every correlation here is descriptive (Spearman; 95 % bootstrap interval over classes, 10,000 resamples; two-sided permutation p, 10,000 permutations).

**Multiplicity.** The plan has nine candidates and about forty statistics on 25 classes. Some SUPPORTED verdicts below could arise by chance, and the candidates share data, so their outcomes are not independent. No candidate is called *the explanation*: that word is reserved for a candidate confirmed by a conditional GPU re-simulation (G1, G2), and none was triggered. A SUPPORTED verdict means only that the result is *consistent with* the candidate. Any model change it suggests is a hypothesis that needs its own frozen plan and data not used to choose it.

## Step 0: reproduction gate

Local SHA-256 of the two Shiu v783 files equal those of the scored runs: True. Recomputed rho0 = -0.6771 (results.json -0.6771); largest difference in class net input 4.5e-13 synapses x Hz, in rate 0.0e+00, in anatomy share 0.0e+00. **Gate passed: True.**

Signs: of the 355 active presynaptic partners of the 25 classes, 21 (5.9 %) carry a sign in the Shiu file that differs from the sign implied by their annotation `top_nt` (gaba or glutamate negative). Presynaptic rows with mixed signs in the whole connectome: 0. Negative classes: 13; positive: 10.

## Summary of every check and variant

| check | what | statistic | outcome |
|---|---|---|---|
| 0 | reproduction gate | rho0 -0.6771 | **passed** |
| 1a | share of inhibitory input of the negative classes from `top_nt_conf` < 0.5 / < 0.7 | 0.002 / 0.643 | no verdict (input to the rule) |
| 1b (primary) | flip low-confidence (< 0.5) inhibitory inputs to excitatory | rho -0.666 [-0.86, -0.32], p = 0.0006, n = 25 | REFUTED |
| 1b (0.7) | the same at < 0.7 (secondary) | rho -0.195 [-0.59, +0.30], p = 0.344, n = 25 | NOT DECIDED |
| 1c (0.5) | flip every low-confidence (< 0.5) sign | rho -0.672 [-0.86, -0.33], p = 0.0004, n = 25 | REFUTED |
| 1c (0.7) | the same at < 0.7 (secondary) | rho -0.173 [-0.58, +0.32], p = 0.398, n = 25 | NOT DECIDED |
| 1d | literature `known_nt` where given | rho -0.677 [-0.86, -0.34], p = 0.0004, n = 25; signs changed 0 | REFUTED |
| 2 (rule) | readout: between-sign effect at the floor | r_rb +0.739; within negative -0.615; within positive +0.188 | REFUTED |
| 2a | classes below 1 Hz (0 Hz) among the 12 highest-R / 13 lowest-R | 11 (9) / 9 (8) | no verdict |
| 2b | Spearman(I, R) within classes below 1 Hz; within the 5 spiking | -0.730 [-0.89, -0.42], p = 0.0004, n = 20; +0.500 [-1.00, +1.00], p = 0.459, n = 5 | no verdict |
| 2d | rectified readout max(I, 0) | -0.542 [-0.77, -0.21], p = 0.0059, n = 25 | no verdict |
| 2e | subthreshold voltage = w_syn x tau x I (toy check, 3 levels) | ratios 1.009, 0.994, 0.998; threshold at I = 5091 | confirmed (within 5 %) |
| 2f | largest inhibitory input type of each negative class is itself recorded | 1 of 13 | no verdict |
| 3 (rule) | mapping: root-only / pure classes / name check | -0.653 (n 23) / -0.786 (n 8) / -0.677 (n 25) | REFUTED |
| 3d | leave-one-out range; removals needed for rho >= 0 | -0.745 to -0.639; 10 | no verdict |
| 4a | JO neurons driven / undriven | 358 / 733 | no verdict |
| 4 (rule) | stimulus: input within two steps from undriven JO | s_U +0.088; s_D +0.139; median u top 8 0.515 | REFUTED |
| 4d | zone balance: JO-A alone / JO-B alone | -0.119 / -0.567 | NOT DECIDED |
| 4d (sub) | JO-A input vs R pulse; JO-B input vs R sine | +0.165; -0.402 | no verdict |
| 4e | drive level: 20 Hz / 40 Hz (80 Hz is rho0) | +0.055 (7 classes at zero) / -0.439 | SUPPORTED |
| 5 (rule) | inhibition from a few inputs: median top-3-neuron share; rho after removing top 3 types | 0.971; -0.087 | NOT DECIDED |
| 5c (top 1) | remove the top inhibitory type (CB3911) | -0.430 [-0.75, -0.03], p = 0.0323, n = 25 | no verdict (enters G1 trigger) |
| 5d | wiring-only signed synapse balance | -0.144 [-0.48, +0.23], p = 0.491, n = 25 | no verdict |
| 6 (rule) | magnitude vs sign: E + H; H | +0.302; +0.402 | SUPPORTED |
| 6 (other) | abs(I); E; E/(E + H) | +0.174; +0.131; -0.498 | no verdict |
| 7 | glutamate treated as excitatory | rho -0.443 [-0.74, -0.02], p = 0.0255, n = 25; glutamatergic share of H 0.060 | NOT DECIDED |
| 8 (scale) | noise-normalised response z | -0.644 [-0.84, -0.31], p = 0.0011, n = 25 | REFUTED |
| 8 (offset) | offset / response, median in negative and in positive classes | +0.224 / +0.499 | REFUTED |
| 8c | share of fly x stimulus pairs with a significant dip (negative classes / positive / all) | 0.124 / 0.187 / 0.150 | no verdict |
| 8d | Spearman(I, O) | -0.248 [-0.64, +0.24], p = 0.223, n = 25 | no verdict |
| 9 | size: partial Spearman(I, R given total input); total input vs R | -0.678; -0.003 | REFUTED |
| G1 | sign re-simulation (trigger: a variant of 1b, 1c, 1d, 5c or 7 with rho >= 0) | triggered by: none | not triggered, not run |
| G2 | all JO driven (trigger: candidate 4 SUPPORTED or NOT DECIDED) | candidate 4: REFUTED | not triggered, not run |

## Details

**1. Transmitter signs.** Only 0.2 % of the inhibitory input of the negative classes comes from presynaptic neurons with confidence below 0.5, so flipping them barely moves rho. At the secondary threshold 0.7 the share is 64.3 % and rho rises to -0.195 but stays negative. Of the active partners, 25 have a literature `known_nt` of GABA and 8 of acetylcholine (322 none or ambiguous); none of them changes a sign.

**2. Readout.** The negative classes respond more than the positive ones (r_rb +0.739; median R 0.0197 against 0.0049), and within the negative classes the more inhibited respond more (-0.615 [-0.93, -0.10], p = 0.028, n = 13). That graded inversion among inhibited, silent classes is what the rule calls REFUTED: a floor or threshold readout cannot produce it. 2e: a non-spiking model neuron's mean depolarisation is w_syn x tau x I (toy check within 5 %: True), so a voltage readout ranks the silent classes exactly as net input does; no voltage simulation was run. The model has no spontaneous activity and no rebound mechanism (code), so it cannot represent disinhibition or rebound.

**3. Mapping.** Restricting to root-mapped neurons or to single-type classes leaves rho at -0.653 and -0.786. The name check (3c) could test nothing: none of the 25 class names or their Table S2 aliases occurs as a FlyWire `cell_type`, `hemibrain_type` or synonym (the only Baker 2022 synonym in the annotations, WV-WV, belongs to no recorded class), so 3c equals rho0. Leave-one-out rho stays between -0.745 and -0.639; 10 classes must be removed to reach rho >= 0 (WED-VLP, WED_pr01, AVLP_pr01, AVLP_pr02, A2, AVLP_pr23, AVLP_pr04, AVLP_pr05, WED_pr02, AVLP_pr36). Not checked (needs data): which neurons each split-GAL4 line labels, and which neurites were imaged.

**4. Stimulus.** 358 JO neurons (JO-A, JO-B) are driven, 733 are not (sub-classes auditory, grooming, wind_gravity). Input from undriven JO does not track the response (s_U +0.088 [-0.30, +0.50], p = 0.672, n = 25). The JO-B-only run alone reproduces most of the inversion (-0.567 [-0.83, -0.21], p = 0.0039, n = 25); the JO-A-only run does not (-0.119 [-0.51, +0.37], p = 0.565, n = 25). At 20 Hz drive rho is +0.055 [-0.34, +0.44], p = 0.791, n = 25 with 7 classes at zero input; at 40 Hz -0.439 [-0.74, -0.01], p = 0.0293, n = 25. The drive-level sub-result is SUPPORTED by its rule, but at 20 Hz the input is nearly zero for many classes (more ties), so it says that rho falls as the drive rises (20, 40, 80 Hz), not that a lower rate would fit.

**5. Inhibition dominance.** In the median negative class the top 3 presynaptic neurons carry 97.1 % of the inhibitory input. A few GABAergic types dominate:
- CB3911: summed inhibitory contribution 4146 synapses x Hz, reaches 8 of the negative classes
- AN_multi_33: summed inhibitory contribution 4038 synapses x Hz, reaches 1 of the negative classes
- CB3882: summed inhibitory contribution 3954 synapses x Hz, reaches 6 of the negative classes
- CB3876: summed inhibitory contribution 2375 synapses x Hz, reaches 2 of the negative classes
- CB0466: summed inhibitory contribution 1967 synapses x Hz, reaches 6 of the negative classes

Removing CB3911 alone gives rho -0.430; removing the top 3 types gives -0.087 (not >= 0, so NOT DECIDED by the rule). Per negative class, top inhibitory types (type, share of H, transmitter, mean confidence, mean rate in Hz, minimum hops from driven JO):

| class | top-3-neuron share | neurons for 80 % | GABA / glutamate share of H | top types |
|---|---|---|---|---|
| AVLP_pr01 | 0.999 | 1 | 1.00 / 0.00 | CB3911 0.97 gaba 0.80 56.0 Hz hop 1; CB3882 0.03 gaba 0.67 49.5 Hz hop 1; CB2228 0.00 gaba 0.65 0.8 Hz hop 2 |
| AVLP_pr04 | 0.998 | 2 | 1.00 / 0.00 | CB0534 0.99 gaba 0.78 15.2 Hz hop 2; PVLP010 0.00 glutamate 0.55 1.0 Hz hop 2; CB3491 0.00 gaba 0.69 1.0 Hz hop 2 |
| AVLP_pr05 | 0.775 | 4 | 0.46 / 0.54 | WED119 0.53 glutamate 0.71 9.0 Hz hop 2; CB3911 0.25 gaba 0.80 56.0 Hz hop 1; CB0534 0.08 gaba 0.79 10.5 Hz hop 2 |
| AVLP_pr02 | 0.990 | 1 | 0.99 / 0.01 | CB3911 0.96 gaba 0.80 56.0 Hz hop 1; CB2364 0.01 gaba 0.80 0.5 Hz hop 1; PVLP010 0.01 glutamate 0.55 1.0 Hz hop 2 |
| WED-VLP | 0.993 | 2 | 1.00 / 0.00 | CB3911 0.60 gaba 0.80 56.0 Hz hop 1; CB3882 0.38 gaba 0.67 49.5 Hz hop 1; CB0466 0.01 gaba 0.78 22.8 Hz hop 1 |
| WED_pr01 | 0.750 | 4 | 0.38 / 0.62 | WED119 0.61 glutamate 0.71 9.0 Hz hop 2; CB0466 0.15 gaba 0.78 22.8 Hz hop 1; SAD013 0.13 gaba 0.71 18.0 Hz hop 1 |
| AVLP_pr11 | 1.000 | 1 | 1.00 / 0.00 | CB0534 1.00 gaba 0.77 20.0 Hz hop 2 |
| A2 | 0.971 | 2 | 1.00 / 0.00 | AN_multi_33 0.77 gaba 0.65 24.0 Hz hop 1; CB3876 0.20 gaba 0.65 57.5 Hz hop 1; CB3882 0.01 gaba 0.67 49.5 Hz hop 1 |
| GNG_pr01 | 0.902 | 2 | 1.00 / 0.00 | CB0534 0.45 gaba 0.78 15.2 Hz hop 2; CB0104 0.42 gaba 0.74 28.5 Hz hop 1; CB0466 0.06 gaba 0.80 20.0 Hz hop 1 |
| AVLP_pr23 | 0.759 | 4 | 1.00 / 0.00 | CB3882 0.49 gaba 0.67 49.5 Hz hop 1; CB0466 0.16 gaba 0.78 22.8 Hz hop 1; CB3876 0.15 gaba 0.65 57.5 Hz hop 1 |
| IPS/WED_pr01 | 0.898 | 3 | 0.23 / 0.77 | WED119 0.77 glutamate 0.71 9.0 Hz hop 2; CB3911 0.13 gaba 0.80 56.0 Hz hop 1; CB0033 0.06 gaba 0.88 25.5 Hz hop 1 |
| AVLP_pr31 | 1.000 | 1 | 1.00 / 0.00 | CB3911 0.87 gaba 0.80 56.0 Hz hop 1; CB3882 0.13 gaba 0.67 49.5 Hz hop 1 |
| AVLP_pr36 | 0.486 | 8 | 0.94 / 0.06 | CB3491 0.34 gaba 0.69 10.1 Hz hop 2; SAD013 0.24 gaba 0.71 18.0 Hz hop 1; CB0466 0.17 gaba 0.78 22.8 Hz hop 1 |

Wiring alone (5d, no rates): -0.144 [-0.48, +0.23], p = 0.491, n = 25.

**6. Magnitude versus sign.** The responsive classes are reached by the stimulus in the model: inhibitory input H correlates positively with R (+0.402 [-0.01, +0.69], p = 0.046, n = 25), total input E + H weakly (+0.302 [-0.09, +0.61], p = 0.14, n = 25), and the excitatory fraction negatively (-0.498 [-0.85, -0.09], p = 0.0184, n = 23). SUPPORTED by the rule: consistent with the model driving the right classes with the wrong sign or E/I balance.

**7. Glutamate convention.** Glutamate carries 6.0 % of the inhibitory input of the negative classes (GABA 94.0 %). Treating it as excitatory gives rho -0.443.

**8. Recordings.** Recorded R reproduced from the file: True; frames {'n': 300, 'first_stimulus': 84, 'last_stimulus': 169, 'baseline': 84, 'offset_window': [170, 211], 'offset_frames': 42}. Noise-normalised response against net input: -0.644 [-0.84, -0.31], p = 0.0011, n = 25. Offset response against net input: -0.248 [-0.64, +0.24], p = 0.223, n = 25. Median offset / response: +0.224 in negative classes, +0.499 in positive classes. Significant dips during the stimulus: 12.4 % of fly x stimulus pairs in the negative classes, 18.7 % in the positive classes.

**9. Size.** Total input does not track R (-0.003 [-0.39, +0.40], p = 0.991, n = 25); controlling for it leaves the inversion (-0.678).

## Per class

| class | R | net input I | E | H | rate (Hz) | I at 20 Hz | I at 40 Hz | z | offset O | dip share |
|---|---|---|---|---|---|---|---|---|---|---|
| AVLP_pr02 | 0.131 | -114.0 | 13.7 | 127.7 | 0.00 | -4.4 | -51.4 | 6.94 | 0.143 | 0.25 |
| WED-VLP | 0.074 | -2087.0 | 413.0 | 2500.0 | 0.00 | 26.0 | -788.3 | 25.97 | 0.011 | 0.00 |
| AVLP_pr01 | 0.069 | -1033.5 | 1022.3 | 2055.8 | 0.04 | 146.9 | -347.4 | 6.73 | 0.080 | 0.08 |
| WED_pr01 | 0.029 | -1038.6 | 511.8 | 1550.3 | 0.00 | 1.0 | -99.0 | 7.00 | 0.029 | 0.22 |
| AVLP_pr36 | 0.022 | -6.5 | 12.7 | 19.2 | 0.00 | 0.9 | 2.0 | 10.47 | -0.000 | 0.00 |
| A2 | 0.022 | -1786.0 | 3366.8 | 5152.8 | 0.50 | 819.8 | 303.2 | 6.98 | -0.001 | 0.22 |
| AVLP_pr23 | 0.020 | -560.0 | 4558.5 | 5118.5 | 0.00 | 598.0 | 502.5 | 10.30 | -0.002 | 0.00 |
| AVLP_pr05 | 0.020 | -18.9 | 29.1 | 47.9 | 0.00 | -0.4 | -5.8 | 9.10 | 0.004 | 0.17 |
| AVLP_pr04 | 0.018 | -12.8 | 262.2 | 275.0 | 0.00 | 0.0 | 4.5 | 5.90 | 0.012 | 0.08 |
| IPS_pr02 | 0.014 | 6522.8 | 6972.2 | 449.5 | 18.25 | 1235.0 | 2373.8 | 5.19 | 0.007 | 0.00 |
| IPS/WED_pr01 | 0.013 | -8.6 | 27.6 | 36.2 | 0.00 | -0.2 | -2.6 | 5.22 | 0.006 | 0.08 |
| PVLP_pr03 | 0.011 | 30.7 | 33.8 | 3.1 | 0.00 | 0.0 | 3.1 | 5.13 | 0.006 | 0.00 |
| AVLP_pr12 | 0.009 | 0.0 | 0.0 | -0.0 | 0.00 | 0.0 | 0.0 | 4.81 | 0.002 | 0.00 |
| B1 | 0.008 | 1247.3 | 2255.6 | 1008.3 | 2.74 | 535.5 | 920.1 | 4.92 | 0.002 | 0.07 |
| AVLP_pr22 | 0.008 | 5.3 | 5.7 | 0.4 | 0.00 | 0.3 | 2.0 | 3.41 | -0.000 | 0.00 |
| AVLP_pr31 | 0.007 | -36.1 | 2.5 | 38.6 | 0.00 | -1.2 | -16.3 | 3.52 | -0.000 | 0.00 |
| AVLP_pr32 | 0.006 | 0.0 | 0.0 | -0.0 | 0.00 | 0.0 | 0.0 | 2.85 | -0.000 | 0.00 |
| B2 | 0.005 | 2800.7 | 2878.9 | 78.2 | 5.17 | 655.0 | 1395.6 | 2.68 | 0.001 | 0.00 |
| GNG_pr01 | 0.005 | -11.2 | 36.7 | 47.9 | 0.00 | -1.0 | 6.9 | 2.11 | 0.001 | 0.00 |
| SAD_pr02 | 0.004 | 325.2 | 1007.5 | 682.3 | 0.25 | 136.3 | 223.9 | 2.27 | 0.003 | 0.00 |
| AVLP/PVLP_pr01 | 0.003 | 13.2 | 13.2 | -0.0 | 0.00 | 0.0 | 5.8 | 1.19 | 0.003 | 0.08 |
| AVLP_pr11 | 0.003 | -10.8 | 1.2 | 12.0 | 0.00 | 0.0 | -0.6 | 0.46 | 0.002 | 0.50 |
| IPS_pr01 | 0.002 | 801.8 | 1048.6 | 246.9 | 3.14 | 239.3 | 484.6 | 0.47 | -0.001 | 0.50 |
| AVLP_pr35 | 0.001 | 21.0 | 24.5 | 3.5 | 0.00 | 0.0 | 1.0 | 0.80 | 0.001 | 0.42 |
| WED_pr02 | -0.034 | 1439.0 | 3255.7 | 1816.6 | 3.65 | 111.7 | 559.9 | -3.37 | -0.029 | 0.80 |

## What the outcomes say together (no new rule)

- SUPPORTED: 4 drive level, 6
- NOT DECIDED: 4 zone balance, 5, 7
- REFUTED: 1b (primary), 2, 3, 4, 8 scale, 8 offset, 9

The Baker verdicts stand. No conditional GPU re-simulation was triggered, so no candidate is confirmed as the explanation; the supported ones are consistent with the data, and some may be chance findings.

## Deviations from the plan

- 2e: the toy check ran 2.0 s and averaged the voltage over 0.1 to 2.0 s, to keep the onset edge (about t_mbr + tau = 25 ms) out of a check of the steady-state relation; three levels as planned (two excitatory, one inhibitory), 20 presynaptic neurons each at 20 Hz.
- 3c: the Table S2 aliases were read from the supplement text on <cluster-login-host> (`~/bk_work/s1.txt`) and written into `bd_anatomy.py`. Because FlyWire carries none of the names, 3c tested nothing; its rho equals rho0. It still enters the candidate-3 rule as written.
- 1d: `known_nt` strings were parsed as: the set of classical transmitters named (entries ending in '-negative' and neuropeptides ignored); used only when exactly one is named; gaba and glutamate negative, all else positive (the model's convention).
- 1c and 1d were judged with the 1a low-confidence share at 0.5, as the plan's rule names; the 0.7 variants are secondary.
- G2: its trigger names candidate 4's verdict, which is the rule on 4b and 4c (REFUTED); the separately named sub-results (zone balance, drive level) were not read as triggers.
