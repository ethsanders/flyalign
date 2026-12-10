# Why the vision comparisons failed: exploratory diagnosis, results

Plan: `docs/analysis_plan_diag_vision.md` (frozen in commit d38915d before any computation). Written by `scripts/diag_report.py` from `results/diag_vision/results.json` (`scripts/diag_vision.py`, run on <cluster-login-host>, CPU, with `FLYALIGN_VIS_DRA=1`, `FLYALIGN_SENSORY_SIGN=1`, `FLYALIGN_XA_RES=results/vision/rule1`). **Exploratory diagnosis, not a test. No failed test is re-scored: the verdicts of `docs/vision_results.md` stand.** With this many checks and thresholds, some "supports" readings are expected by chance alone; none was corrected for multiplicity. A supported cause is written "consistent with"; a cause would be called confirmed only after a conditional GPU resimulation supports it.

**Check 0 (reproduction):** passed: the instrumented rerun of `scripts/vision_analyze.py` equals `results/vision/results.json` in every value to 4 decimals (0 differences).

## Summary: every check and variant

| check | hypothesis or variant | numbers | reading (rules fixed in the plan) |
|---|---|---|---|
| 0 | reproduction of the committed analysis | 0 differences | passed |
| E1 | per-direction failure pattern | tabulated below (F = negative V2 to V8 channel means per cell) | tabulation, no reading |
| E2a | sign rule mis-applied | flywire: 10582 neurons, 56386 outgoing connections, 0 not positive, meta match True; male: 6006 neurons, 74324 outgoing connections, 0 not positive, meta match True | refutes |
| E2b | downstream sign disagreement makes the failures | 176 of 7175 types disagree in sign; Spearman(D1, F_side) over 6 side cells -0.118 | refutes |
| E2b variant | two-step exposure D2 | left R1-6 0.0629; left R7 0.0648; left R8 0.0226; right R1-6 0.096; right R7 0.0855; right R8 0.0301 | descriptive |
| E2c | the biologically wrong (excitatory) photoreceptor sign | needs a model with resting activity; flipped share flywire 0.3195, male 1.0 | not decidable without a model change |
| E3a | dorsal-rim grouping causes the R7/R8 failures | committed negative R7/R8 channel means 7, positive without the split 2; new negatives 0 | refutes |
| E3-GPU | conditional GPU run (if E3a supports or does not decide) | condition not met (E3a refutes); not run | not run |
| E3b | dorsal-rim-like neurons inside the male R7/R8 channel | left R7_unclear n=165 DRA share 0.0022; left R8_unclear n=188 DRA share 0.0005; left R7d n=40 DRA share 0.2576; left R8d n=35 DRA share 0.2135; right R7_unclear n=239 DRA share 0.0028; right R8_unclear n=254 DRA share 0.0002; right R7d n=42 DRA share 0.2528; right R8d n=41 DRA share 0.239 | refutes |
| E4 floor | too few active units where comparisons fail | Spearman(median active target units, F) -0.478 | does not decide |
| E4 counts | unequal photoreceptor counts make the failures | Spearman(abs log driven ratio, F) -0.095 | refutes |
| E4 undefined | dropping constant predictions biases channel means | negative channel means turning positive with undefined = 0: 0 | refutes |
| E4-GPU | conditional GPU run (if count asymmetry supports) | condition not met (count asymmetry refutes); not run | not run |

## What the diagnosis says (plain reading of the rules)

- Supported: none. Refuted: E2a, E2b, E3a, E3b, E4 counts, E4 undefined. Not decided: E4 floor. No conditional GPU run was due (E3a refutes; count asymmetry refutes).
- Where the failures sit (E1): negative channel means occur in flywire_left -> male_left, R1-6 (2), male_left -> flywire_left, R7 (2), male_left -> flywire_left, R8 (3), flywire_right -> male_right, R7 (1), flywire_right -> male_right, R8 (1); male right -> FlyWire right has none. Most are in the two left directions, and most of those in male left -> FlyWire left through R7 and R8.
- **No planned candidate explains them.** The sign rule was applied as intended in both connectomes (E2a); sign disagreement downstream (mainly Dm9 and Lai) does not track the failures (E2b, -0.118); the dorsal-rim grouping changes 2 of 7 negative R7/R8 means (E3a), and the male's unlabelled R7/R8 send almost nothing to dorsal-rim types (E3b); photoreceptor count ratios do not track the failures (E4, -0.095); undefined scores change no sign.
- Closest to a cause, but **not decided** by the rule: the floor. The cells with two or more failures all have fewer active target units than the median cell (9.75); male left -> FlyWire left R8 and R7 have medians of 2 and 5 active units in FlyWire left; but the Spearman coefficient over the 12 cells is -0.478, short of the -0.5 the rule needs.
- Whether the biologically wrong (excitatory) photoreceptor sign is the cause cannot be decided in this model (E2c): it has no resting activity, so inhibitory drive gives no response; a test needs a model change and its own plan.

## Details

### E1 and E4. Per cell

| direction | channel | F | V2 to V8 channel means | driven, source | driven, target | median active units, source | median active units, target | target units silent on all | undefined scores (of 28) |
|---|---|---|---|---|---|---|---|---|---|
| flywire_left -> male_left | R8 | 0 | V2 +0.413 V3 +0.650 V4 +0.481 V5 +0.195 V6 +0.898 V7 +0.034 V8 +0.074 | 623 | 590 | 2.0 | 13.0 | 0.7 | r0_anatomical 2, K1b_restricted_permutation 7, r1_global_gain 2, r2_gain_per_unit 2, r3_ridge_identity 2, ridge_cf 2, S_within_source 2 |
| flywire_left -> male_left | R7 | 0 | V2 +0.803 V3 +0.861 V4 +0.861 V5 +0.545 V6 +0.789 V7 +0.258 V8 +0.059 | 629 | 568 | 5.0 | 15.5 | 0.5714 | r0_anatomical 3, S_within_target 2, K1b_restricted_permutation 4, r1_global_gain 3, r2_gain_per_unit 3, r3_ridge_identity 3, ridge_cf 3, S_within_source 3 |
| flywire_left -> male_left | R1-6 | 2 | V2 -0.526 V3 +0.148 V4 +0.148 V5 +0.099 V6 +0.518 V7 +0.177 V8 -0.765 | 4044 | 1112 | 17.0 | 9.5 | 0.8571 | S_forward 25, S_within_target 12, S_source_wiring_on_target 1, S_within_source 1 |
| male_left -> flywire_left | R8 | 3 | V2 +0.409 V3 -0.079 V4 -0.555 V5 +0.062 V6 -0.152 V7 +0.397 V8 +0.201 | 590 | 623 | 13.0 | 2.0 | 0.9143 | r0_anatomical 2, W_diff 8, S_forward 2, S_within_target 2, S_source_wiring_on_target 2, linear_2 2, K1a_source_other_side 2, K1b_restricted_permutation 8, r1_global_gain 2, r2_gain_per_unit 2, r3_ridge_identity 2, ridge_cf 2, kernel_ridge 2 |
| male_left -> flywire_left | R7 | 2 | V2 +0.593 V3 +0.083 V4 +0.080 V5 -0.042 V6 +0.090 V7 -0.159 V8 +0.209 | 568 | 629 | 15.5 | 5.0 | 0.8571 | r0_anatomical 3, W_diff 3, S_forward 3, S_within_target 3, S_source_wiring_on_target 3, linear_2 3, K1a_source_other_side 3, K1b_restricted_permutation 3, r1_global_gain 3, r2_gain_per_unit 3, r3_ridge_identity 3, ridge_cf 3, kernel_ridge 3, S_within_source 2 |
| male_left -> flywire_left | R1-6 | 0 | V2 +0.234 V3 +0.266 V4 +0.266 V5 +0.191 V6 +0.712 V7 +0.103 V8 +0.218 | 1112 | 4044 | 9.5 | 17.0 | 0.7143 | S_within_target 1, S_source_wiring_on_target 12, S_within_source 12 |
| flywire_right -> male_right | R8 | 1 | V2 +0.055 V3 +0.227 V4 +0.064 V5 +0.640 V6 +0.686 V7 +0.976 V8 -0.023 | 614 | 663 | 3.0 | 6.0 | 0.7532 | K1b_restricted_permutation 3 |
| flywire_right -> male_right | R7 | 1 | V2 +0.606 V3 +0.460 V4 +0.376 V5 +0.470 V6 +0.675 V7 +1.023 V8 -0.013 | 630 | 650 | 7.0 | 18.5 | 0.5844 | none |
| flywire_right -> male_right | R1-6 | 0 | V2 +0.006 V3 +0.022 V4 +0.022 V5 +0.217 V6 +0.328 V7 +1.065 V8 +0.005 | 3888 | 2265 | 19.0 | 10.0 | 0.8312 | S_forward 2, S_within_target 2 |
| male_right -> flywire_right | R8 | 0 | V2 +0.234 V3 +0.141 V4 +0.141 V5 +0.090 V6 +0.444 V7 +0.235 V8 +0.149 | 663 | 614 | 6.0 | 3.0 | 0.8571 | W_diff 6, K1b_restricted_permutation 8 |
| male_right -> flywire_right | R7 | 0 | V2 +0.454 V3 +0.039 V4 +0.039 V5 +0.143 V6 +0.119 V7 +0.197 V8 +0.229 | 650 | 630 | 18.5 | 7.0 | 0.7922 | none |
| male_right -> flywire_right | R1-6 | 0 | V2 +0.031 V3 +0.137 V4 +0.137 V5 +0.183 V6 +0.545 V7 +0.873 V8 +0.250 | 2265 | 3888 | 10.0 | 19.0 | 0.6883 | S_source_wiring_on_target 2, S_within_source 2 |

### E2b. Downstream sign disagreement per side and channel

| side | channel | F (both directions) | D1 | D2 | share on types not in both | largest disagreeing targets |
|---|---|---|---|---|---|---|
| left | R1-6 | 2 | 0.0501 | 0.0629 | 0.0058 | Lai 0.0384, T1 0.0117 |
| left | R7 | 2 | 0.0811 | 0.0648 | 0.0774 | Dm9 0.0789, T1 0.0013, Lai 0.0005, Sm19 0.0003, TmY14 0.0001 |
| left | R8 | 3 | 0.162 | 0.0226 | 0.1363 | Dm9 0.1589, T1 0.0026, TmY14 0.0004, Lai 0.0001 |
| right | R1-6 | 0 | 0.1205 | 0.096 | 0.0065 | Lai 0.107, T1 0.0135 |
| right | R7 | 1 | 0.1392 | 0.0855 | 0.0659 | Dm9 0.1367, Lai 0.0012, T1 0.0011, Sm19 0.0003, TmY14 0.0 |
| right | R8 | 1 | 0.2327 | 0.0301 | 0.1204 | Dm9 0.2304, T1 0.0021, TmY14 0.0003, Sm19 0.0, Lai 0.0 |

Types present in both connectomes: 7175; with opposite majority output sign: 176.

### E3. Dorsal rim

| direction | comparison | channel | committed mean | without split |
|---|---|---|---|---|
| male_left -> flywire_left | V7 | R7 | -0.1591 | 0.0376 |
| flywire_right -> male_right | V8 | R1-6 | 0.0054 | -0.0254 |
| flywire_right -> male_right | V8 | R8 | -0.0227 | 0.006 |

| group | neurons | share of output onto DRA types |
|---|---|---|
| male left R7_unclear | 165 | 0.0022 |
| male left R8_unclear | 188 | 0.0005 |
| male left R7d | 40 | 0.2576 |
| male left R8d | 35 | 0.2135 |
| male left R7p/R7y | 403 | 0.0001 |
| male left R8p/R8y | 402 | 0.0001 |
| flywire left R7 | 629 | 0.0081 |
| flywire left R8 | 623 | 0.0004 |
| flywire left R7_DRA | 39 | 0.264 |
| flywire left R8_DRA | 39 | 0.1734 |
| male right R7_unclear | 239 | 0.0028 |
| male right R8_unclear | 254 | 0.0002 |
| male right R7d | 42 | 0.2528 |
| male right R8d | 41 | 0.239 |
| male right R7p/R7y | 411 | 0.0012 |
| male right R8p/R8y | 409 | 0.0001 |
| flywire right R7 | 630 | 0.0063 |
| flywire right R8 | 614 | 0.0 |
| flywire right R7_DRA | 38 | 0.2704 |
| flywire right R8_DRA | 38 | 0.1969 |

## Deviations and notes

- `scripts/diag_vision.py` first failed on a variable-name clash after check 0 (a boolean reused the name of the reference results); fixed in 8d6de1d without changing any computation, then rerun.
- E3b compares R7_unclear with R7d and R8_unclear with R8d (the plan says "R7d/R8d").
- E3a uses the existing no-split analysis (`results/repro/cluster_a/vis_nodra.json`); no simulation drove the dorsal-rim neurons.

