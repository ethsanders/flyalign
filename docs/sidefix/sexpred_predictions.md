# Pre-registered female-versus-male predictions: results

Plan: `docs/analysis_plan_sexpred.md` (frozen before the script saw real male activity). Written by `scripts/xa_sexpred_report.py` from `results/sexpred/results.json`. Simulated activity only: every number here is a prediction of the model run on two connectomes, not an observation in flies. d = ln((male rate + 1 Hz) / (female rate + 1 Hz)); rates are given for the two simulated instances (left stimulation / right stimulation).

**Outcome.** 1040 candidate (channel, cell type) pairs; **23 positive predictions** pass all six checks; 30 pairs (27 cell types) pass P1 to P4 but the cell type is silent for every channel in one connectome; 0 are cell-type-wide; 1 null prediction.

## Negative control (frozen rule)

The single-simulation screen (activity, P1, P5, P6, main library) applied to the female-versus-male pair and to two pairs of simulations of the same female brain, where no sex difference exists:

| pair | screen passes | channels |
|---|---|---|
| female against male (real) | 116 | 25 |
| female v630 against female v783 (reconstruction) | 0 | 24 |
| female, Princeton against Buhmann synapses (detector) | 150 | 25 |

**By the plan:** the female-versus-male count (116) is less than twice the larger control count (150). A single simulation pair does not separate the sex difference from a difference in synapse detector: changing the detector alone, in one female brain, produces as many twofold, channel-specific differences as changing the brain. The positives below rest on the checks that address this: the same sign with both connectomes on the same (Princeton) synapses (P2 d) and a difference more than twice the reconstruction and detector floors for the same pair (P3).

## Positive predictions

Ranked by the smallest |d| over the two main instances and the five further libraries ("conservative"). Fold = exp(|d|). "Wiring" is the sign and size of d predicted by W-diff from the female to the male wiring, fitted without the channel. "Inputs" are the three presynaptic cell types whose change in per-neuron weight, times their female rate, moves the drive most in the predicted direction (candidate mechanism, not tested).

| # | channel | cell type | direction | d (L / R) | female Hz | male Hz | d, five libraries | floor | wiring d | conservative fold | inputs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | BM_InOm | DNge067 (stimulated side) | female higher | -4.111 / -2.079 | 60 / 59 | 0 / 6.5 | -4.304 to -1.858 | 0.294 | -0.805 / -0.783 | 6.4 | BM_InOm (stimulated side), AN_GNG_SAD_2 (stimulated side), AN_GNG_40 (stimulated side) |
| 2 | BM_InOm | PVLP022 (stimulated side) | female higher | -1.633 / -1.753 | 31 / 36.5 | 5.25 / 5.5 | -2.918 to -1.498 | 0.113 | -0.539 / -1.448 | 4.5 | PVLP076 (stimulated side), AN_GNG_SAD_2 (stimulated side), DNge132 (stimulated side) |
| 3 | dorsal_tpGRN | CB2065 (stimulated side) | male higher | 2.546 / 2.565 | 0 / 0 | 11.75 / 12 | 1.447 to 2.862 | 0.318 | 2.196 / 2.366 | 4.3 | dorsal_tpGRN (stimulated side), CB0499 (stimulated side), CB0212 (stimulated side) |
| 4 | BM_Vib | CB0516 (stimulated side) | female higher | -1.441 / -3.287 | 64.5 / 52.5 | 14.5 / 1 | -3.839 to -1.508 | 0.358 | -0.606 / -0.593 | 4.2 | BM_Vib (stimulated side), DNge056 (other side), CB0516 (other side) |
| 5 | BM_vOcci_vPoOr | DNg59 (stimulated side) | female higher | -2.251 / -2.485 | 8.5 / 11 | 0 / 0 | -3.219 to -1.386 | 0.423 | -0.914 / -0.665 | 4.0 | BM_vOcci_vPoOr (stimulated side), DNg85 (stimulated side), CB1475 (stimulated side) |
| 6 | JO-ED2_a | DNbe001 (stimulated side) | female higher | -2.398 / -2.674 | 15.5 / 13.5 | 0.5 / 0 | -2.708 to -1.281 | 0.658 | -0.335 / -0.256 | 3.6 | CB0478 (stimulated side), DNpe014 (stimulated side), PS221 (stimulated side) |
| 7 | BM_InOm | PVLP019 (stimulated side) | female higher | -1.264 / -1.639 | 45 / 50.5 | 12 / 9 | -3.584 to -1.053 | 0.073 | -0.633 / -1.927 | 2.9 | PVLP076 (stimulated side), AN_AVLP_GNG_17 (stimulated side), AN_AVLP_GNG_4 (stimulated side) |
| 8 | BM_InOm | WED069 (stimulated side) | female higher | -1.271 / -1.81 | 40 / 26.5 | 10.5 / 3.5 | -3.277 to -1.0 | 0.435 | -0.635 / -1.489 | 2.7 | AN_multi_60 (stimulated side), AN_LH_AVLP_1 (stimulated side), WED104 (stimulated side) |
| 9 | BM_InOm | AVLP340 (stimulated side) | female higher | -1.115 / -1.099 | 93.5 / 89 | 30 / 29 | -1.646 to -0.893 | 0.178 | -2.802 / -4.5 | 2.4 | AN_AVLP_GNG_18 (stimulated side), AN_AVLP_GNG_17 (stimulated side), AN_AVLP_GNG_4 (stimulated side) |
| 10 | BM_Vib | AVLP340 (stimulated side) | female higher | -0.949 / -0.956 | 30 / 25 | 11 / 9 | -1.718 to -0.842 | 0.311 | -0.688 / -0.601 | 2.3 | AN_AVLP_GNG_17 (stimulated side), AN_AVLP_GNG_18 (stimulated side), AN_LH_AVLP_1 (stimulated side) |
| 11 | BM_Vib | AN_AVLP_GNG_4 (stimulated side) | female higher | -0.88 / -0.823 | 40 / 19.5 | 16 / 8 | -1.792 to -0.865 | 0.347 | -0.493 / -0.321 | 2.3 | BM_Vib (stimulated side), DNg85 (stimulated side), DNge104 (other side) |
| 12 | BM_Vib | DNg87 (stimulated side) | male higher | 2.14 / 2.526 | 0 / 0 | 7.5 / 11.5 | 0.788 to 2.251 | 0.916 | 0.074 / 0.677 | 2.2 | CB0443 (stimulated side), CB0496 (stimulated side), DNge056 (other side) |
| 13 | BM_Vib | CB0109 (stimulated side) | female higher | -1.363 / -0.819 | 63.5 / 45.5 | 15.5 / 19.5 | -2.686 to -0.726 | 0.221 | -0.531 / -0.344 | 2.1 | BM_Vib (stimulated side), DNg84 (stimulated side), DNg15 (other side) |
| 14 | BM_Vib | AVLP080 (stimulated side) | female higher | -0.949 / -0.956 | 30 / 25 | 11 / 9 | -1.718 to -0.693 | 0.283 | -0.672 / -0.477 | 2.0 | AVLP340 (stimulated side), PVLP076 (stimulated side), AN_LH_AVLP_1 (stimulated side) |
| 15 | BM_vOcci_vPoOr | LHAD1g1 (stimulated side) | female higher | -2.639 / -0.693 | 13 / 12 | 0 / 5.5 | -3.35 to -0.838 | 0.279 | -0.667 / -0.174 | 2.0 | AVLP340 (stimulated side), AN_AVLP_GNG_18 (stimulated side), AVLP370b (stimulated side) |
| 16 | BM_InOm | AN_AVLP_GNG_18 (stimulated side) | female higher | -1.297 / -0.804 | 85 / 85 | 22.5 / 37.5 | -3.951 to -0.659 | 0.185 | -1.184 / -1.23 | 1.9 | BM_InOm (stimulated side), DNge104 (other side), AN_GNG_5 (stimulated side) |
| 17 | BM_InOm | LHAD1g1 (stimulated side) | female higher | -0.828 / -0.86 | 86 / 77 | 37 / 32 | -1.562 to -0.658 | 0.103 | -0.976 / -3.391 | 1.9 | AVLP340 (stimulated side), AVLP370b (stimulated side), AVLP370a (stimulated side) |
| 18 | BM_InOm | AVLP077 (stimulated side) | female higher | -0.961 / -1.368 | 16 / 26.5 | 5.5 / 6 | -2.752 to -0.642 | 0.085 | -0.412 / -0.794 | 1.9 | AVLP538 (stimulated side), PVLP076 (stimulated side), AVLP370a (stimulated side) |
| 19 | BM_InOm | AN_AVLP_GNG_4 (stimulated side) | female higher | -0.783 / -1.414 | 127 / 110 | 57.5 / 26 | -2.309 to -0.613 | 0.065 | -1.946 / -3.057 | 1.8 | BM_InOm (stimulated side), AN_GNG_5 (stimulated side), DNge104 (other side) |
| 20 | BM_InOm | AVLP201 (stimulated side) | female higher | -0.983 / -0.693 | 68.5 / 61 | 25 / 30 | -2.159 to -0.599 | 0.261 | -0.664 / -2.698 | 1.8 | AN_AVLP_GNG_9 (stimulated side), AN_AVLP_GNG_17 (stimulated side), AN_AVLP_GNG_8 (stimulated side) |
| 21 | BM_InOm | AVLP080 (stimulated side) | female higher | -0.927 / -1.15 | 90 / 89 | 35 / 27.5 | -1.684 to -0.587 | 0.115 | -1.522 / -4.5 | 1.8 | AVLP340 (stimulated side), PVLP076 (stimulated side), AVLP370a (stimulated side) |
| 22 | BM_Vib | AVLP077 (stimulated side) | female higher | -2.015 / -1.792 | 6.5 / 8 | 0 / 0.5 | -2.079 to 0.0 | 0.288 | -0.19 / -0.028 | 1.0 | AVLP538 (stimulated side), PVLP076 (stimulated side), AVLP340 (stimulated side) |
| 23 | dorsal_tpGRN | CB0542 (stimulated side) | male higher | 1.253 / 1.946 | 0 / 0 | 2.5 / 6 | 0.0 to 2.351 | 0.405 | 0.987 / 1.326 | 1.0 | CB0499 (stimulated side), CB0408 (other side), CB0812 (stimulated side) |

By channel: BM_InOm 11, BM_Vib 7, dorsal_tpGRN 2, BM_vOcci_vPoOr 2, JO-ED2_a 1. By direction: female higher 20, male higher 3. The predictions are not independent: several cell types downstream of one channel share inputs, and the same cell type can appear for two channels.

**Dependence on the silent cell types.** 2 of the 23 positives (#5, #20) list among their three main inputs a cell type that is silent in one connectome (next section). Those positives are downstream of the same open question about matching, and stand or fall with it. The rest do not depend on it through their main inputs.

## Silent in one connectome (not predictions until matching is checked)

30 pairs, 27 cell types: the cell type passes P1 to P4 but fires below 2 Hz for every channel in one connectome (18 silent in the male, 12 silent in the female). 9 of the 27 cell types (10 of the 30 pairs) are ascending neurons (AN_*). FlyWire is a brain-only volume and the male CNS includes the ventral nerve cord, so ascending neurons are reconstructed differently in the two; a cell type that a stimulus drives at 50 to 130 Hz in one brain and never in the other is first a question about the match, then possibly about sex. Before any of these is offered as a prediction, the per-neuron input to the cell type from the stimulated channel should be compared in the two connectomes by hand.

| channel | cell type | female Hz | male Hz |
|---|---|---|---|
| BM_InOm | AN_AVLP_SAD_1 (other side) | 0 / 0 | 82 / 53.5 |
| BM_Taste | AN_GNG_199 (stimulated side) | 0 / 0 | 27.5 / 34 |
| BM_Taste | CB0913 (stimulated side) | 0 / 0 | 27 / 34 |
| JO-ED2_a | cM01b (other side) | 12.5 / 14 | 0 / 0 |
| BM_Taste | CB0157 (stimulated side) | 0.5 / 0 | 36 / 36 |
| BM_InOm | AN_AVLP_GNG_8 (stimulated side) | 40.5 / 27.5 | 0 / 0 |
| BM_InOm | AN_AVLP_9 (stimulated side) | 0 / 0 | 47.5 / 30.5 |
| BM_InOm | CL248 (stimulated side) | 28.5 / 25 | 0 / 0 |
| BM_InOm | CB2281 (stimulated side) | 22 / 19.5 | 0 / 0 |
| BM_vOcci_vPoOr | DNp55 (stimulated side) | 11.5 / 21.5 | 0 / 0 |
| JO-ED2_a | DNp19 (other side) | 5.5 / 11 | 0 / 0 |
| BM_InOm | CL053 (stimulated side) | 15.5 / 21.5 | 0 / 0 |
| BM_InOm | DNpe052 (stimulated side) | 0 / 0 | 14 / 15.5 |
| JO-ED2_a | CB2263 (stimulated side) | 3.6 / 8.17 | 0 / 0 |
| BM_InOm | AN_GNG_SAD_11 (stimulated side) | 0 / 0 | 24 / 23 |
| BM_InOm | CL319 (stimulated side) | 15.5 / 11.5 | 0 / 0 |
| BM_InOm | DNge119 (stimulated side) | 18 / 22 | 0 / 0 |
| BM_InOm | DNp55 (stimulated side) | 7.5 / 36.5 | 0 / 0 |
| BM_Vib | DNge128 (stimulated side) | 48 / 17.5 | 1.5 / 1.5 |
| BM_vOcci_vPoOr | CB1475 (stimulated side) | 23.5 / 25 | 1.75 / 4.75 |
| ... | 10 more in `results/sexpred/results.json` | | |

## Null predictions

| channel | cell type | female Hz | male Hz | d (L / R) |
|---|---|---|---|---|
| TPMN1 | CB2242 (stimulated side) | 42.67 / 67.2 | 39.5 / 63.17 | -0.075 / -0.061 |

Only 1 candidate met the null rule. The rule asks for agreement within 25 % in both instances, in 80 % of five further libraries and a floor below ln 1.5; with differences between the connectomes as widespread as the screen counts show, almost no strongly driven cell type is that stable. An experiment therefore has few model-certified controls; a laboratory would use its own (for example a cell type with no predicted difference of any size).

## Each check alone (real run)

| check | pairs passing |
|---|---|
| P1 | 618 |
| P2_replib | 716 |
| P2_modelclass | 260 |
| P2_calib | 512 |
| P2_same_detector | 693 |
| P3_floor | 364 |
| P4_wiring | 511 |
| P5_channel_specific | 618 |
| P6_responds_in_both | 415 |

## Dry run (reassigned male responses)

With the frozen criteria the reassigned run gave 29 positives and 43 silent-in-one pairs, against 23 and 30 on real data. As the plan records, reassignment creates differences rather than removing them, so this is not a false-positive rate; that more positives survive on reassigned data than on real data says that the checks do not select for a stimulus-matched difference beyond what a selective response in one brain and a weak response in the other already gives. What the positives add over such a pattern is that they hold across libraries, model classes, weight scales and a common synapse detector, exceed the reconstruction floors, and agree in sign with the wiring prediction.

## Limits

- Simulated rates, not calcium signals; Poisson drive of sensory neurons at a fixed rate, not real touch or taste.
- One female and one male connectome: sex is confounded with individual, reconstruction pipeline and volume (brain-only against whole CNS). The floors measure two of those factors in one female brain only.
- The thresholds are choices fixed in the plan, not derived. The count of positives is not a count of independent findings.
- Whether driver lines exist for these cell types is not checked here.

## Deviations from the plan

- None.
