# Frozen analysis plans

Written by `scripts/prereg_table.py` from the git history. "Frozen in" is the first commit in which the plan file says it is frozen (the word "frozen", or an opening "Written <date>, before ..."); "first results document" is the first commit in which a results document names the plan; "frozen before it" checks that the first commit is an ancestor of the second. Addenda were frozen separately inside the same file, each before the analysis it governs. Analyses not governed by a plan are labelled exploratory in their own documents.

| plan | title | frozen in | date | addenda | first results document citing it | frozen before it |
|---|---|---|---|---|---|---|
| `analysis_plan.md` | Analysis plan: correction ladder between mirror twins (frozen before the mixture runs) | 3e4ccfb | 2026-12-01 |  | ladder_results.md (2026-12-01, 800b025) | yes |
| `analysis_plan_baker.md` | Plan: the model against recorded auditory responses of identified cell types (Baker et al. 2022) | b0282fd | 2026-12-08 |  | baker_results.md (2026-12-08, eec9c90) | yes |
| `analysis_plan_baker_inhibition.md` | Plan: does inhibition from three hub GABAergic types produce the inverted Baker ranking in the model? (confirmatory test of an in-model mechanism) | 9a23f35 | 2026-12-09 |  | baker_inhibition_results.md (2026-12-09, f8a9b0d) | yes |
| `analysis_plan_baselines.md` | Analysis plan: stronger learned baselines and a learning curve | 7e39b67 | 2026-12-01 |  | baselines_results.md (2026-12-01, a2644f0) | yes |
| `analysis_plan_calib.md` | Plan: how the main result depends on the male brain's weight scale | c64f389 | 2026-12-02 |  | calib_results.md (2026-12-03, 7935afa) | yes |
| `analysis_plan_central.md` | Analysis plan: central cell types as stimulus channels | 3b931b3 | 2026-12-04 |  | central_change_results.md (2026-12-04, 92bb3b7) | yes |
| `analysis_plan_change.md` | Analysis plan: predicted change against simulated change | 3515496 | 2026-12-04 |  | change_results.md (2026-12-04, 5d5d11b) | yes |
| `analysis_plan_coarse.md` | Analysis plan: coarse corrections against the full wiring correction | b00c913 | 2026-12-04 |  | coarse_results.md (2026-12-04, c298c21) | yes |
| `analysis_plan_controls.md` | Plan: controls for the two-animal result (FlyWire and male CNS) | 0e73bad | 2026-12-02 |  | controls_results.md (2026-12-02, c2a46e6) | yes |
| `analysis_plan_crossanimal.md` | Analysis plan: translation between two different animals (frozen before any cross-animal simulation) | 948af73 | 2026-12-01 |  | crossanimal_results.md (2026-12-01, f9a0acb) | yes |
| `analysis_plan_depth.md` | Analysis plan: a pre-registered test of depth (stream S1) | 3364dec | 2026-12-08 |  | depth_results.md (2026-12-09, 9de31e9) | yes |
| `analysis_plan_diag_baker.md` | Plan: why the model inverts the Baker et al. 2022 ranking (exploratory diagnosis) | 0832ef0 | 2026-12-09 |  | baker_diag_results.md (2026-12-09, 3408ebf) | yes |
| `analysis_plan_diag_pacheco.md` | Plan: why the Pacheco et al. 2021 checks failed (EXPLORATORY DIAGNOSIS) | b83566d | 2026-12-09 |  | diag_pacheco_results.md (2026-12-09, 54a8786) | yes |
| `analysis_plan_diag_vision.md` | Plan: why the vision comparisons failed (EXPLORATORY DIAGNOSIS) | b83566d | 2026-12-09 |  | diag_vision_results.md (2026-12-09, 54a8786) | yes |
| `analysis_plan_edgesplit.md` | Analysis plan: which connections exist, or how strong they are? (synapse-detector split) | 8000051 | 2026-12-08 |  | edgesplit_results.md (2026-12-08, 6059999) | yes |
| `analysis_plan_hemibrain.md` | Analysis plan: a same-sex pair, hemibrain (female) against FlyWire (female), central channels | 90f42cf | 2026-12-08 |  | hemibrain_results.md (2026-12-08, 429d663) | yes |
| `analysis_plan_learners.md` | Plan: learned maps with widened grids and clipped predictions (audit finding 7) | 9fec13b | 2026-12-03 |  | learners_results.md (2026-12-03, 602a989) | yes |
| `analysis_plan_matching.md` | Analysis plan: does matching error carry the gain? (cell-type matching test) | 9a8892e | 2026-12-07 |  | matching_results.md (2026-12-07, 0ba720e) | yes |
| `analysis_plan_metrics.md` | Analysis plan: does the result depend on the metric? | bb69a95 | 2026-12-01 |  | metrics_results.md (2026-12-01, 52ca55e) | yes |
| `analysis_plan_mismatch.md` | Analysis plan: does the wiring correction survive when the two animals do not share a neuron model? | 0b60ae4 | 2026-12-01 |  | mismatch_results.md (2026-12-01, 3d5abb1) | yes |
| `analysis_plan_modalities.md` | Plan: the two-connectome result on other senses (smell) | 80d9854 | 2026-12-02 |  | modalities_olfactory_results.md (2026-12-03, 63a4901) | yes |
| `analysis_plan_modelclass.md` | Analysis plan: does the result depend on the class of neuron model? | b20f5a5 | 2026-12-01 |  | modelclass_results.md (2026-12-01, ac39dbe) | yes |
| `analysis_plan_official_rerun.md` | Analysis plan: rerun of the two-animal study from the official male CNS files | ba7eced | 2026-12-01 |  | crossanimal_results.md (2026-12-01, ba7eced) | yes |
| `analysis_plan_pacheco.md` | Plan: the model against recorded auditory activity by neuropil (Pacheco et al. 2021) | 9af02c5 | 2026-12-02 |  | pacheco_results.md (2026-12-02, f90beee) | yes |
| `analysis_plan_recon.md` | Plan: a reconstruction-only pair (FlyWire v630 against v783) | 82d811a | 2026-12-02 |  | recon_results.md (2026-12-02, c07f837) | yes |
| `analysis_plan_recorded_al.md` | Analysis plan: connectome variation against recorded variation between flies, antennal lobe | 792dbda | 2026-12-01 |  | recorded_al_results.md (2026-12-01, f5463df) | yes |
| `analysis_plan_replib.md` | Plan: the main result on further stimulus libraries | 7d35b69 | 2026-12-03 |  | replib_results.md (2026-12-03, d6962b5) | yes |
| `analysis_plan_revision.md` | Analysis plan: revision analyses answering the cold review (R1 to R4) | 5bddbc4 | 2026-12-08 |  | revision_results.md (2026-12-08, d27f1d4) | yes |
| `analysis_plan_revision2_controls.md` | Analysis plan: the analysis-only controls repeated for the reduction (stream A1, campaign of 2026-12-09) | 735990b | 2026-12-08 |  | revision2_controls_results.md (2026-12-08, 1f8b1d7) | yes |
| `analysis_plan_revision2_null.md` | Analysis plan addendum: a stimulus-permutation null for the channel-level test (stream A2) | 2199cae | 2026-12-08 |  | revision2_stats_results.md (2026-12-08, 1a185e8) | yes |
| `analysis_plan_revision2_stats.md` | Analysis plan: revision 2, statistics (stream A2 of `docs/campaign_2026-12-09.md`) | 60824ab | 2026-12-08 |  | revision2_stats_results.md (2026-12-08, 1a185e8) | yes |
| `analysis_plan_revision3.md` | Analysis plan, revision 3: the permutation null for every cited prediction, an equivalence test for the transfer loss, and a master verdict table | 82f2e52 | 2026-12-08 |  | revision3_results.md (2026-12-08, 8f4d723) | yes |
| `analysis_plan_sexdiff_cases.md` | Analysis plan: case checks of the model's female-versus-male differences against recordings in both sexes (stream F) | 9f32f71 | 2026-12-08 |  | sexdiff_cases_results.md (2026-12-08, 87a70c7) | yes |
| `analysis_plan_sexpred.md` | Analysis plan: pre-registered predictions of female-versus-male response differences | bc3e9be | 2026-12-06 |  |  |  |
| `analysis_plan_shuffle.md` | Plan: cell-type matches shuffled between the two connectomes | 7bdc347 | 2026-12-04 |  | shuffle_results.md (2026-12-04, 614445c) | yes |
| `analysis_plan_sidefix.md` | Analysis plan: left/right labels of ascending neurons, and what they do to the main result | 49f545e | 2026-12-06 | 2 | sidefix_results.md (2026-12-06, f37da3f) | yes |
| `analysis_plan_state_sensitivity.md` | Analysis plan: second-state sensitivity of the primary brain pair (frozen 2026-12-09, before any computation) | 628304a | 2026-12-09 |  | state_sensitivity_results.md (2026-12-09, 525970a) | yes |
| `analysis_plan_stim.md` | Analysis plan: first open-loop stimulation rung (frozen before running) | 62885e6 | 2026-12-01 |  | stress_stim_results.md (2026-12-01, a8331fc) | yes |
| `analysis_plan_stress.md` | Analysis plan: trying to break the wiring-informed translation result (frozen before running) | a1e4b67 | 2026-12-01 |  | stress_stim_results.md (2026-12-01, a8331fc) | yes |
| `analysis_plan_syndet.md` | Plan: a synapse-detection pair on FlyWire v783 | 6ec1a2a | 2026-12-02 |  | syndet_results.md (2026-12-02, 90aacb5) | yes |
| `analysis_plan_threeanimal.md` | Analysis plan: three animals (FlyWire female, male CNS, BANC female) | 3eb8c3b | 2026-12-01 |  | threeanimal_results.md (2026-12-01, b8fc3da) | yes |
| `analysis_plan_threeanimal2.md` | Analysis plan: three animals, second attempt (FlyWire female, male CNS, BANC female) | fef3c10 | 2026-12-01 |  | threeanimal2_results.md (2026-12-01, 6efdc2f) | yes |
| `analysis_plan_threeanimal2_sensory.md` | Plan: corrected sensory grouping in the second three-animal analysis (post hoc) | 8794b75 | 2026-12-02 |  | threeanimal2_sensory_results.md (2026-12-02, bf63ce2) | yes |
| `analysis_plan_vision.md` | Analysis plan: the two-connectome result with photoreceptor channels (vision; campaign stream B) | 9276130 | 2026-12-08 |  | vision_results.md (2026-12-08, acb4f17) | yes |
| `analysis_plan_vnc.md` | Analysis plan: a second female-male pair, the ventral nerve cords of the male CNS and BANC (stream C) | 161026b | 2026-12-08 |  | vnc_results.md (2026-12-08, 72db30b) | yes |
| `analysis_plan_wiring.md` | Analysis plan: wiring-informed translation and synthetic individuals (frozen before running) | 1df202a | 2026-12-01 |  | wiring_results.md (2026-12-01, 144d08d) | yes |
| `analysis_plan_xstim.md` | Analysis plan: stimulation across animals | 8e5e35b | 2026-12-01 |  | xstim_results.md (2026-12-01, ac39dbe) | yes |
