# Pre-registered female-versus-male predictions: results

Plan: `docs/analysis_plan_sexpred.md` (frozen before the script saw real male activity). Written by `scripts/xa_sexpred_report.py` from `results/sexpred/results.json`. Simulated activity only: every number here is a prediction of the model run on two connectomes, not an observation in flies. d = ln((male rate + 1 Hz) / (female rate + 1 Hz)); rates are given for the two simulated instances (left stimulation / right stimulation).

**Outcome.** 1055 candidate (channel, cell type) pairs; **19 positive predictions** pass all six checks; 59 pairs (44 cell types) pass P1 to P4 but the cell type is silent for every channel in one connectome; 0 are cell-type-wide; 1 null prediction.

## Negative control (frozen rule)

The single-simulation screen (activity, P1, P5, P6, main library) applied to the female-versus-male pair and to two pairs of simulations of the same female brain, where no sex difference exists:

| pair | screen passes | channels |
|---|---|---|
| female against male (real) | 110 | 25 |
| female v630 against female v783 (reconstruction) | 0 | 24 |
| female, Princeton against Buhmann synapses (detector) | 150 | 25 |

**By the plan:** the female-versus-male count (110) is less than twice the larger control count (150). A single simulation pair does not separate the sex difference from a difference in synapse detector: changing the detector alone, in one female brain, produces as many twofold, channel-specific differences as changing the brain. The positives below rest on the checks that address this: the same sign with both connectomes on the same (Princeton) synapses (P2 d) and a difference more than twice the reconstruction and detector floors for the same pair (P3).

## Positive predictions

Ranked by the smallest |d| over the two main instances and the five further libraries ("conservative"). Fold = exp(|d|). "Wiring" is the sign and size of d predicted by W-diff from the female to the male wiring, fitted without the channel. "Inputs" are the three presynaptic cell types whose change in per-neuron weight, times their female rate, moves the drive most in the predicted direction (candidate mechanism, not tested).

| # | channel | cell type | direction | d (L / R) | female Hz | male Hz | d, five libraries | floor | wiring d | conservative fold | inputs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | BM_InOm | DNge067 (stimulated side) | female higher | -4.111 / -2.079 | 60 / 59 | 0 / 6.5 | -4.304 to -1.858 | 0.294 | -0.803 / -0.575 | 6.4 | BM_InOm (stimulated side), AN_GNG_SAD_2 (stimulated side), AN_GNG_40 (stimulated side) |
| 2 | BM_InOm | PVLP022 (stimulated side) | female higher | -1.633 / -1.753 | 31 / 36.5 | 5.25 / 5.5 | -2.918 to -1.498 | 0.113 | -0.535 / -0.858 | 4.5 | PVLP076 (stimulated side), AN_GNG_SAD_2 (stimulated side), DNge132 (stimulated side) |
| 3 | dorsal_tpGRN | CB2065 (stimulated side) | male higher | 2.546 / 2.565 | 0 / 0 | 11.75 / 12 | 1.447 to 2.862 | 0.318 | 2.196 / 2.366 | 4.3 | dorsal_tpGRN (stimulated side), CB0499 (stimulated side), CB0212 (stimulated side) |
| 4 | BM_Vib | CB0516 (stimulated side) | female higher | -1.441 / -3.287 | 64.5 / 52.5 | 14.5 / 1 | -3.839 to -1.508 | 0.358 | -0.606 / -0.599 | 4.2 | BM_Vib (stimulated side), DNge056 (other side), CB0516 (other side) |
| 5 | BM_vOcci_vPoOr | DNg59 (stimulated side) | female higher | -2.251 / -2.485 | 8.5 / 11 | 0 / 0 | -3.219 to -1.386 | 0.423 | -0.921 / -0.667 | 4.0 | BM_vOcci_vPoOr (stimulated side), DNg85 (stimulated side), CB1475 (stimulated side) |
| 6 | JO-ED2_a | DNbe001 (stimulated side) | female higher | -2.398 / -2.674 | 15.5 / 13.5 | 0.5 / 0 | -2.708 to -1.281 | 0.658 | -0.335 / -0.256 | 3.6 | CB0478 (stimulated side), DNpe014 (stimulated side), PS221 (stimulated side) |
| 7 | BM_InOm | PVLP019 (stimulated side) | female higher | -1.264 / -1.639 | 45 / 50.5 | 12 / 9 | -3.584 to -1.053 | 0.073 | -0.737 / -1.099 | 2.9 | AN_AVLP_GNG_17 (stimulated side), AN_AVLP_GNG_4 (stimulated side), PVLP076 (stimulated side) |
| 8 | BM_InOm | WED069 (stimulated side) | female higher | -1.271 / -1.81 | 40 / 26.5 | 10.5 / 3.5 | -3.277 to -1.0 | 0.435 | -0.622 / -0.501 | 2.7 | AN_AVLP_GNG_4 (stimulated side), AN_multi_60 (stimulated side), AN_multi_62 (stimulated side) |
| 9 | BM_InOm | AVLP340 (stimulated side) | female higher | -1.115 / -1.099 | 93.5 / 89 | 30 / 29 | -1.646 to -0.893 | 0.178 | -3.902 / -4.5 | 2.4 | AN_AVLP_GNG_18 (stimulated side), AN_AVLP_GNG_17 (stimulated side), AN_AVLP_GNG_4 (stimulated side) |
| 10 | BM_Vib | AVLP340 (stimulated side) | female higher | -0.949 / -0.956 | 30 / 25 | 11 / 9 | -1.718 to -0.842 | 0.311 | -0.708 / -0.868 | 2.3 | AN_AVLP_GNG_17 (stimulated side), AN_AVLP_GNG_18 (stimulated side), AN_AVLP_GNG_4 (stimulated side) |
| 11 | BM_Vib | CB0109 (stimulated side) | female higher | -1.363 / -0.819 | 63.5 / 45.5 | 15.5 / 19.5 | -2.686 to -0.726 | 0.221 | -0.559 / -0.362 | 2.1 | BM_Vib (stimulated side), AN_multi_62 (stimulated side), DNg84 (stimulated side) |
| 12 | BM_Vib | AVLP080 (stimulated side) | female higher | -0.949 / -0.956 | 30 / 25 | 11 / 9 | -1.718 to -0.693 | 0.283 | -0.634 / -0.608 | 2.0 | AVLP340 (stimulated side), PVLP076 (stimulated side), AN_LH_AVLP_1 (stimulated side) |
| 13 | BM_vOcci_vPoOr | LHAD1g1 (stimulated side) | female higher | -2.639 / -0.693 | 13 / 12 | 0 / 5.5 | -3.35 to -0.838 | 0.279 | -0.762 / -0.321 | 2.0 | AN_AVLP_GNG_18 (stimulated side), AVLP340 (stimulated side), AN_AVLP_GNG_17 (stimulated side) |
| 14 | BM_InOm | LHAD1g1 (stimulated side) | female higher | -0.828 / -0.86 | 86 / 77 | 37 / 32 | -1.562 to -0.658 | 0.103 | -0.782 / -1.219 | 1.9 | AN_AVLP_GNG_17 (stimulated side), AN_AVLP_GNG_4 (stimulated side), AN_AVLP_GNG_18 (stimulated side) |
| 15 | BM_InOm | AVLP077 (stimulated side) | female higher | -0.961 / -1.368 | 16 / 26.5 | 5.5 / 6 | -2.752 to -0.642 | 0.085 | -0.454 / -0.841 | 1.9 | AVLP538 (stimulated side), PVLP076 (stimulated side), AVLP370a (stimulated side) |
| 16 | BM_InOm | AVLP201 (stimulated side) | female higher | -0.983 / -0.693 | 68.5 / 61 | 25 / 30 | -2.159 to -0.599 | 0.261 | -0.715 / -1.298 | 1.8 | AN_AVLP_GNG_18 (stimulated side), AN_multi_62 (stimulated side), AN_AVLP_GNG_17 (stimulated side) |
| 17 | BM_InOm | AVLP080 (stimulated side) | female higher | -0.927 / -1.15 | 90 / 89 | 35 / 27.5 | -1.684 to -0.587 | 0.115 | -1.525 / -4.5 | 1.8 | AVLP340 (stimulated side), PVLP076 (stimulated side), AVLP370a (stimulated side) |
| 18 | BM_Vib | AVLP077 (stimulated side) | female higher | -2.015 / -1.792 | 6.5 / 8 | 0 / 0.5 | -2.079 to 0.0 | 0.288 | -0.168 / -0.063 | 1.0 | AVLP538 (stimulated side), PVLP076 (stimulated side), AVLP340 (stimulated side) |
| 19 | dorsal_tpGRN | CB0542 (stimulated side) | male higher | 1.253 / 1.946 | 0 / 0 | 2.5 / 6 | 0.0 to 2.351 | 0.405 | 0.987 / 1.326 | 1.0 | CB0499 (stimulated side), CB0408 (other side), CB0812 (stimulated side) |

By channel: BM_InOm 9, BM_Vib 5, dorsal_tpGRN 2, BM_vOcci_vPoOr 2, JO-ED2_a 1. By direction: female higher 17, male higher 2. The predictions are not independent: several cell types downstream of one channel share inputs, and the same cell type can appear for two channels.

**Dependence on the silent cell types.** 11 of the 19 positives (#1, #2, #5, #7, #8, #9, #10, #11, #13, #14, #16) list among their three main inputs a cell type that is silent in one connectome (next section). Those positives are downstream of the same open question about matching, and stand or fall with it. The rest do not depend on it through their main inputs.

## Silent in one connectome (not predictions until matching is checked)

59 pairs, 44 cell types: the cell type passes P1 to P4 but fires below 2 Hz for every channel in one connectome (32 silent in the male, 27 silent in the female). 26 of the 44 cell types (39 of the 59 pairs) are ascending neurons (AN_*). FlyWire is a brain-only volume and the male CNS includes the ventral nerve cord, so ascending neurons are reconstructed differently in the two; a cell type that a stimulus drives at 50 to 130 Hz in one brain and never in the other is first a question about the match, then possibly about sex. Before any of these is offered as a prediction, the per-neuron input to the cell type from the stimulated channel should be compared in the two connectomes by hand.

| channel | cell type | female Hz | male Hz |
|---|---|---|---|
| BM_InOm | AN_AVLP_GNG_4 (stimulated side) | 127 / 110 | 0 / 0 |
| BM_InOm | AN_GNG_SAD_2 (stimulated side) | 126 / 117 | 0 / 0 |
| BM_InOm | AN_AVLP_GNG_18 (stimulated side) | 85 / 85 | 0 / 0 |
| BM_InOm | AN_GNG_73 (other side) | 0 / 0 | 91.5 / 67 |
| BM_InOm | AN_multi_62 (stimulated side) | 67 / 49.5 | 0 / 0 |
| BM_InOm | AN_GNG_40 (stimulated side) | 85 / 62 | 0 / 0 |
| BM_InOm | AN_GNG_65 (stimulated side) | 83.5 / 60.5 | 0 / 0 |
| BM_InOm | AN_AVLP_GNG_17 (other side) | 0 / 0 | 89.5 / 56.5 |
| BM_InOm | AN_GNG_SAD_2 (other side) | 0 / 0 | 86 / 50.5 |
| BM_Vib | AN_GNG_40 (stimulated side) | 45.5 / 39 | 0 / 0 |
| BM_InOm | AN_AVLP_SAD_1 (other side) | 0 / 0 | 82 / 53.5 |
| BM_InOm | AN_multi_62 (other side) | 0 / 0 | 40 / 37.5 |
| BM_vOcci_vPoOr | AN_AVLP_GNG_18 (stimulated side) | 29.5 / 28 | 0 / 0 |
| BM_InOm | AN_multi_68 (stimulated side) | 56 / 52.5 | 0 / 0 |
| BM_InOm | AN_AVLP_PVLP_4 (other side) | 0 / 0 | 58 / 45.5 |
| BM_Vib | AN_multi_62 (stimulated side) | 46.5 / 28 | 0 / 0 |
| BM_Taste | AN_GNG_199 (stimulated side) | 0 / 0 | 27.5 / 34 |
| BM_Taste | CB0913 (stimulated side) | 0 / 0 | 27 / 34 |
| JO-ED2_a | cM01b (other side) | 12.5 / 14 | 0 / 0 |
| BM_Taste | CB0157 (stimulated side) | 0.5 / 0 | 36 / 36 |
| ... | 39 more in `results/sexpred/results.json` | | |

## Null predictions

| channel | cell type | female Hz | male Hz | d (L / R) |
|---|---|---|---|---|
| TPMN1 | CB2242 (stimulated side) | 42.67 / 67.2 | 39.5 / 63.17 | -0.075 / -0.061 |

Only 1 candidate met the null rule. The rule asks for agreement within 25 % in both instances, in 80 % of five further libraries and a floor below ln 1.5; with differences between the connectomes as widespread as the screen counts show, almost no strongly driven cell type is that stable. An experiment therefore has few model-certified controls; a laboratory would use its own (for example a cell type with no predicted difference of any size).

## Each check alone (real run)

| check | pairs passing |
|---|---|
| P1 | 653 |
| P2_replib | 741 |
| P2_modelclass | 284 |
| P2_calib | 539 |
| P2_same_detector | 715 |
| P3_floor | 392 |
| P4_wiring | 549 |
| P5_channel_specific | 653 |
| P6_responds_in_both | 390 |

## Dry run (reassigned male responses)

With the frozen criteria the reassigned run gave 29 positives and 43 silent-in-one pairs, against 19 and 59 on real data. As the plan records, reassignment creates differences rather than removing them, so this is not a false-positive rate; that more positives survive on reassigned data than on real data says that the checks do not select for a stimulus-matched difference beyond what a selective response in one brain and a weak response in the other already gives. What the positives add over such a pattern is that they hold across libraries, model classes, weight scales and a common synapse detector, exceed the reconstruction floors, and agree in sign with the wiring prediction.

## Limits

- Simulated rates, not calcium signals; Poisson drive of sensory neurons at a fixed rate, not real touch or taste.
- One female and one male connectome: sex is confounded with individual, reconstruction pipeline and volume (brain-only against whole CNS). The floors measure two of those factors in one female brain only.
- The thresholds are choices fixed in the plan, not derived. The count of positives is not a count of independent findings.
- Whether driver lines exist for these cell types is not checked here.

## Deviations from the plan

- None.
