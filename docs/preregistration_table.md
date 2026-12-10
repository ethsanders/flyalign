# Frozen analysis plans

Written by `scripts/prereg_table.py` from the git history. "Frozen in" is the first commit in which the plan file says it is frozen (the word "frozen", or an opening "Written <date>, before ..."); "first results document" is the first commit in which a results document names the plan; "frozen before it" checks that the first commit is an ancestor of the second. Addenda were frozen separately inside the same file, each before the analysis it governs. Analyses not governed by a plan are labelled exploratory in their own documents.

| plan | title | frozen in | date | addenda | first results document citing it | frozen before it |
|---|---|---|---|---|---|---|
| `analysis_plan.md` | Analysis plan: correction ladder between mirror twins (frozen before the mixture runs) | 7f22c01 | 2026-12-01 |  | ladder_results.md (2026-12-01, 02282a3) | yes |
| `analysis_plan_baker.md` | Plan: the model against recorded auditory responses of identified cell types (Baker et al. 2022) | 2d3b581 | 2026-12-08 |  | baker_results.md (2026-12-08, 8ee065e) | yes |
| `analysis_plan_baker_inhibition.md` | Plan: does inhibition from three hub GABAergic types produce the inverted Baker ranking in the model? (confirmatory test of an in-model mechanism) | ba74487 | 2026-12-09 |  | baker_inhibition_results.md (2026-12-09, fa85b6d) | yes |
| `analysis_plan_baselines.md` | Analysis plan: stronger learned baselines and a learning curve | c60c0e6 | 2026-12-01 |  | baselines_results.md (2026-12-01, cea7082) | yes |
| `analysis_plan_calib.md` | Plan: how the main result depends on the male brain's weight scale | b3f55f7 | 2026-12-02 |  | calib_results.md (2026-12-03, 5fb7b53) | yes |
| `analysis_plan_central.md` | Analysis plan: central cell types as stimulus channels | bc6a3ba | 2026-12-04 |  | central_change_results.md (2026-12-04, e3fb4bc) | yes |
| `analysis_plan_change.md` | Analysis plan: predicted change against simulated change | 548300d | 2026-12-04 |  | change_results.md (2026-12-04, 6be2bf6) | yes |
| `analysis_plan_coarse.md` | Analysis plan: coarse corrections against the full wiring correction | fc25bbd | 2026-12-04 |  | coarse_results.md (2026-12-04, dfbcf94) | yes |
| `analysis_plan_controls.md` | Plan: controls for the two-animal result (FlyWire and male CNS) | 88316e9 | 2026-12-02 |  | controls_results.md (2026-12-02, 86cda0f) | yes |
| `analysis_plan_crossanimal.md` | Analysis plan: translation between two different animals (frozen before any cross-animal simulation) | 4def5e3 | 2026-12-01 |  | crossanimal_results.md (2026-12-01, 9e272ca) | yes |
| `analysis_plan_depth.md` | Analysis plan: a pre-registered test of depth (stream S1) | 1412bdd | 2026-12-08 |  | depth_results.md (2026-12-09, 2c37cb0) | yes |
| `analysis_plan_diag_baker.md` | Plan: why the model inverts the Baker et al. 2022 ranking (exploratory diagnosis) | 2551b89 | 2026-12-09 |  | baker_diag_results.md (2026-12-09, 98edbdb) | yes |
| `analysis_plan_diag_pacheco.md` | Plan: why the Pacheco et al. 2021 checks failed (EXPLORATORY DIAGNOSIS) | d38915d | 2026-12-09 |  | diag_pacheco_results.md (2026-12-09, 1a2e827) | yes |
| `analysis_plan_diag_vision.md` | Plan: why the vision comparisons failed (EXPLORATORY DIAGNOSIS) | d38915d | 2026-12-09 |  | diag_vision_results.md (2026-12-09, 1a2e827) | yes |
| `analysis_plan_edgesplit.md` | Analysis plan: which connections exist, or how strong they are? (synapse-detector split) | 756bd2d | 2026-12-08 |  | edgesplit_results.md (2026-12-08, af6f9cb) | yes |
| `analysis_plan_hemibrain.md` | Analysis plan: a same-sex pair, hemibrain (female) against FlyWire (female), central channels | 07ecce4 | 2026-12-08 |  | hemibrain_results.md (2026-12-08, 548555a) | yes |
| `analysis_plan_learners.md` | Plan: learned maps with widened grids and clipped predictions (audit finding 7) | b28f5e9 | 2026-12-03 |  | learners_results.md (2026-12-03, 1cf203c) | yes |
| `analysis_plan_matching.md` | Analysis plan: does matching error carry the gain? (cell-type matching test) | a7603d1 | 2026-12-07 |  | matching_results.md (2026-12-07, 3c2e88c) | yes |
| `analysis_plan_metrics.md` | Analysis plan: does the result depend on the metric? | 9165ee6 | 2026-12-01 |  | metrics_results.md (2026-12-01, bf29dc7) | yes |
| `analysis_plan_mismatch.md` | Analysis plan: does the wiring correction survive when the two animals do not share a neuron model? | 1f920b1 | 2026-12-01 |  | mismatch_results.md (2026-12-01, 23ee7c0) | yes |
| `analysis_plan_modalities.md` | Plan: the two-connectome result on other senses (smell) | fe6e934 | 2026-12-02 |  | modalities_olfactory_results.md (2026-12-03, 3097c8c) | yes |
| `analysis_plan_modelclass.md` | Analysis plan: does the result depend on the class of neuron model? | 941b254 | 2026-12-01 |  | modelclass_results.md (2026-12-01, cefea38) | yes |
| `analysis_plan_official_rerun.md` | Analysis plan: rerun of the two-animal study from the official male CNS files | 0765874 | 2026-12-01 |  | crossanimal_results.md (2026-12-01, 0765874) | yes |
| `analysis_plan_pacheco.md` | Plan: the model against recorded auditory activity by neuropil (Pacheco et al. 2021) | 81d51a2 | 2026-12-02 |  | pacheco_results.md (2026-12-02, 30955b6) | yes |
| `analysis_plan_recon.md` | Plan: a reconstruction-only pair (FlyWire v630 against v783) | 7e5429d | 2026-12-02 |  | recon_results.md (2026-12-02, 7d81a92) | yes |
| `analysis_plan_recorded_al.md` | Analysis plan: connectome variation against recorded variation between flies, antennal lobe | 45c16c5 | 2026-12-01 |  | recorded_al_results.md (2026-12-01, aac4844) | yes |
| `analysis_plan_replib.md` | Plan: the main result on further stimulus libraries | 4161687 | 2026-12-03 |  | replib_results.md (2026-12-03, 392ee12) | yes |
| `analysis_plan_revision.md` | Analysis plan: revision analyses answering the cold review (R1 to R4) | 8572362 | 2026-12-08 |  | revision_results.md (2026-12-08, 83b9edb) | yes |
| `analysis_plan_revision2_controls.md` | Analysis plan: the analysis-only controls repeated for the reduction (stream A1, campaign of 2026-12-09) | 1340941 | 2026-12-08 |  | revision2_controls_results.md (2026-12-08, a7ce36a) | yes |
| `analysis_plan_revision2_null.md` | Analysis plan addendum: a stimulus-permutation null for the channel-level test (stream A2) | 8b45442 | 2026-12-08 |  | revision2_stats_results.md (2026-12-08, a044bd7) | yes |
| `analysis_plan_revision2_stats.md` | Analysis plan: revision 2, statistics (stream A2 of the campaign of 2026-12-09) | 6a1ddbb | 2026-12-08 |  | revision2_stats_results.md (2026-12-08, a044bd7) | yes |
| `analysis_plan_revision3.md` | Analysis plan, revision 3: the permutation null for every cited prediction, an equivalence test for the transfer loss, and a master verdict table | 1ef930d | 2026-12-08 |  | revision3_results.md (2026-12-08, 033108b) | yes |
| `analysis_plan_sexdiff_cases.md` | Analysis plan: case checks of the model's female-versus-male differences against recordings in both sexes (stream F) | 409ddbc | 2026-12-08 |  | sexdiff_cases_results.md (2026-12-08, 8173af7) | yes |
| `analysis_plan_sexpred.md` | Analysis plan: pre-registered predictions of female-versus-male response differences | 0ec03ce | 2026-12-06 |  |  |  |
| `analysis_plan_shuffle.md` | Plan: cell-type matches shuffled between the two connectomes | 0ab4741 | 2026-12-04 |  | shuffle_results.md (2026-12-04, a3869a2) | yes |
| `analysis_plan_sidefix.md` | Analysis plan: left/right labels of ascending neurons, and what they do to the main result | 38d6ad9 | 2026-12-06 | 2 | sidefix_results.md (2026-12-06, 8f14bc1) | yes |
| `analysis_plan_state_sensitivity.md` | Analysis plan: second-state sensitivity of the primary brain pair (frozen 2026-12-09, before any computation) | c656f17 | 2026-12-09 |  | state_sensitivity_results.md (2026-12-09, 6f178ef) | yes |
| `analysis_plan_stim.md` | Analysis plan: first open-loop stimulation rung (frozen before running) | 5bfe443 | 2026-12-01 |  | stress_stim_results.md (2026-12-01, b56ff2a) | yes |
| `analysis_plan_stress.md` | Analysis plan: trying to break the wiring-informed translation result (frozen before running) | a7bb92f | 2026-12-01 |  | stress_stim_results.md (2026-12-01, b56ff2a) | yes |
| `analysis_plan_syndet.md` | Plan: a synapse-detection pair on FlyWire v783 | 40a06d2 | 2026-12-02 |  | syndet_results.md (2026-12-02, bfe961a) | yes |
| `analysis_plan_threeanimal.md` | Analysis plan: three animals (FlyWire female, male CNS, BANC female) | 6172763 | 2026-12-01 |  | threeanimal_results.md (2026-12-01, 728dc8b) | yes |
| `analysis_plan_threeanimal2.md` | Analysis plan: three animals, second attempt (FlyWire female, male CNS, BANC female) | ac66f96 | 2026-12-01 |  | threeanimal2_results.md (2026-12-01, d5fa3a9) | yes |
| `analysis_plan_threeanimal2_sensory.md` | Plan: corrected sensory grouping in the second three-animal analysis (post hoc) | 213a658 | 2026-12-02 |  | threeanimal2_sensory_results.md (2026-12-02, 1ecf0d7) | yes |
| `analysis_plan_vision.md` | Analysis plan: the two-connectome result with photoreceptor channels (vision; campaign stream B) | 78df38b | 2026-12-08 |  | vision_results.md (2026-12-08, 2b231bf) | yes |
| `analysis_plan_vnc.md` | Analysis plan: a second female-male pair, the ventral nerve cords of the male CNS and BANC (stream C) | a93e8e9 | 2026-12-08 |  | vnc_results.md (2026-12-08, 6ccc978) | yes |
| `analysis_plan_wiring.md` | Analysis plan: wiring-informed translation and synthetic individuals (frozen before running) | fcf5342 | 2026-12-01 |  | wiring_results.md (2026-12-01, 6d0e461) | yes |
| `analysis_plan_xstim.md` | Analysis plan: stimulation across animals | 2649fba | 2026-12-01 |  | xstim_results.md (2026-12-01, cefea38) | yes |
