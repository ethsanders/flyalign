# Female-versus-male predictions against the side labels that remain ambiguous (exploratory, post hoc)

Written by `scripts/xa_sexpred_ambig.py` from `results/sexpred/results.json` (relabelled run) and `results/sideflip_wiring_matched/results.json` (22 male cell types that still match FlyWire better with left and right exchanged after the relabelling of `docs/analysis_plan_sidefix.md`). Not part of a frozen plan.

| # | channel | cell type | female Hz | male Hz | ambiguous: the cell type | ambiguous: among its three main inputs |
|---|---|---|---|---|---|---|
| 1 | BM_InOm | DNge067 (stimulated side) | 60 / 59 | 0 / 6.5 |  |  |
| 2 | BM_InOm | PVLP022 (stimulated side) | 31 / 36.5 | 5.25 / 5.5 |  |  |
| 3 | dorsal_tpGRN | CB2065 (stimulated side) | 0 / 0 | 11.75 / 12 |  |  |
| 4 | BM_Vib | CB0516 (stimulated side) | 64.5 / 52.5 | 14.5 / 1 |  |  |
| 5 | BM_vOcci_vPoOr | DNg59 (stimulated side) | 8.5 / 11 | 0 / 0 |  |  |
| 6 | JO-ED2_a | DNbe001 (stimulated side) | 15.5 / 13.5 | 0.5 / 0 |  |  |
| 7 | BM_InOm | PVLP019 (stimulated side) | 45 / 50.5 | 12 / 9 |  |  |
| 8 | BM_InOm | WED069 (stimulated side) | 40 / 26.5 | 10.5 / 3.5 |  |  |
| 9 | BM_InOm | AVLP340 (stimulated side) | 93.5 / 89 | 30 / 29 |  |  |
| 10 | BM_Vib | AVLP340 (stimulated side) | 30 / 25 | 11 / 9 |  |  |
| 11 | BM_Vib | AN_AVLP_GNG_4 (stimulated side) | 40 / 19.5 | 16 / 8 |  |  |
| 12 | BM_Vib | DNg87 (stimulated side) | 0 / 0 | 7.5 / 11.5 |  |  |
| 13 | BM_Vib | CB0109 (stimulated side) | 63.5 / 45.5 | 15.5 / 19.5 |  |  |
| 14 | BM_Vib | AVLP080 (stimulated side) | 30 / 25 | 11 / 9 |  |  |
| 15 | BM_vOcci_vPoOr | LHAD1g1 (stimulated side) | 13 / 12 | 0 / 5.5 |  |  |
| 16 | BM_InOm | AN_AVLP_GNG_18 (stimulated side) | 85 / 85 | 22.5 / 37.5 |  |  |
| 17 | BM_InOm | LHAD1g1 (stimulated side) | 86 / 77 | 37 / 32 |  |  |
| 18 | BM_InOm | AVLP077 (stimulated side) | 16 / 26.5 | 5.5 / 6 |  |  |
| 19 | BM_InOm | AN_AVLP_GNG_4 (stimulated side) | 127 / 110 | 57.5 / 26 |  |  |
| 20 | BM_InOm | AVLP201 (stimulated side) | 68.5 / 61 | 25 / 30 |  | AN_AVLP_GNG_8 |
| 21 | BM_InOm | AVLP080 (stimulated side) | 90 / 89 | 35 / 27.5 |  |  |
| 22 | BM_Vib | AVLP077 (stimulated side) | 6.5 / 8 | 0 / 0.5 |  |  |
| 23 | dorsal_tpGRN | CB0542 (stimulated side) | 0 / 0 | 2.5 / 6 |  |  |

**23 positives: 0 are themselves an ambiguous type; 1 list an ambiguous type among their three main inputs.** Of the 27 cell types still silent in one connectome, 3 are ambiguous types.

Reading: after the relabelling the positives no longer rest on cell types that were silent only because of their side label; the ones listed above with an ambiguous input should be checked by hand before they are offered for an experiment.

## Ambiguous inputs in detail

- #20 AVLP201 (stimulated side) (BM_InOm): AN_AVLP_GNG_8 is main input 3 of 3; neurons left/right FlyWire 1/1, male 2/1; input match as labelled 0.291, exchanged 0.633.

These predictions are offered with lower confidence: part of the wiring difference behind them may be a side-label or matching error in one input type.
