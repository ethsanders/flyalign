# Referee report (cold read), PLOS Computational Biology

Manuscript: "Differences in cell-type wiring predict how simulated responses differ between fly connectomes: tests in
three connectome pairs" (`docs/manuscript.md`, HEAD f1dc172; PDF `paper/manuscript.pdf`).
Reviewer stance: independent; earlier review files, the review-3 response and the campaign documents were not read.
Spot checks: generated reports in `docs/*_results.md`, `banc_diagnosis.md`, `repro_results.md`, `preregistration_table.md`,
and git history for eight plans (baker, depth, revision3, hemibrain, vnc, revision2_null, vision, pacheco).

## Recommendation: major revision

The work is unusually careful and candid. Plans are committed before results, negative results are reported, and
nearly every number I checked matches a generated report. What limits the paper is less its honesty than its framing.
The headline result is close to guaranteed by construction. The parts that are new and useful to the field (how far
simulated responses differ between current connectomes, and how much of that a change of synapse detector produces)
are not the parts the title and figures put first. Several statistical results the authors computed are missing from
the paper, most importantly the equivalence test. The supplementary record of the frozen plans is out of date.

## Summary of the claims

One LIF model (Shiu et al. 2024) is run on FlyWire and the male CNS. Matched cell types respond differently (r ≈
0.63–0.70, against a trial ceiling of 0.99). A threshold-linear cell-type reduction with three fitted scalars,
propagated through the target's wiring, predicts the target (0.89–0.91) as well as when it is fitted on the target.
With the source's wiring, or with wrong or coarse wiring, it does much worse. A detector-only change produces 0.29–0.41
of the between-connectome shortfall after calibration, and all of it without calibration. The result replicates in
the BANC/male nerve-cord pair. It holds with caveats in hemibrain/FlyWire, only in part in the BANC brain, and fails
for vision. Every test against recordings failed, and the Baker et al. 2022 ranking came out in the opposite order.

## Major issues

**1. The central "prediction" mostly follows from how the study is built. The contribution should be reframed around
what is not guaranteed.** (Title, Abstract lines 11–15, Results §2–3, Discussion lines 302–311.)
The target's activity is produced by the LIF network on the target's wiring. The reduction is a mean-field rate
description of the same network on the same wiring, so the following outcomes are all expected:
- the reduction predicts the target when given the target's wiring;
- the reduction fitted on either connectome works equally well;
- wrong, shuffled or permuted wiring does worse.
The shuffled and permuted controls score 0.30–0.36, far below no correction. They are straw controls, and "true
wiring beats them" adds little. The authors concede that the transfer is expected (lines 13, 49–50). They then rest
the paper's distinctive claim on "the prediction needs the right wiring", which is the same tautology one step removed.
The interpretive value claimed in the Discussion (lines 50–51, 325–330: the reduction "attributes a response
difference to parts of the wiring") is asserted but never demonstrated. No analysis attributes a specific response
difference to a specific wiring difference beyond the top-20 overlap and the detector hybrids.
*Fix:*
(a) Lead with the empirical findings that are not guaranteed:
   - the size of the between-connectome discrepancy in a widely reused model, in two female–male pairs;
   - the decomposition into proofreading (nil), detector (0.29–0.41 calibrated, ≈1.0 uncalibrated) and the rest;
   - the dependence on one calibration scalar.
   Present the reduction as a validated surrogate of the Shiu model, which is useful in itself, not as evidence that
   "wiring predicts differences".
(b) Either show the attribution claim on at least one worked case (e.g. the predicted top-changing cell types traced
   to the specific edges or input totals that drive them, checked by an edge-ablation simulation), or remove it.
(c) Retitle along the lines of "How much do simulated responses differ between fly connectomes, and why: …".
   Alternatively, add "in one spiking model" to the current title and drop "predict" as the headline verb.

**2. The accuracy comes from units one synapse from the input. The abstract does not say so.** (Abstract; §4,
Table 2; lines 154–163.)
Hop-1 units carry 0.868–0.924 of the target variance (`revision2_stats_results.md` Part 4). At two synapses the
scores fall to 0.618–0.846. The dedicated depth study could not test three or four synapses
(`depth_results.md`: 10–12 channels at hop 3, below the 15 required; none at hop ≥ 4). At hop 3 the reduction gives
constant predictions for 42–96 stimuli per direction, which the manuscript does not mention. Of the units, 0.88–0.94
are tied at zero, so the Pearson pattern score largely rewards getting the active set near the input right.
*Fix:* State in the abstract that accuracy is established only within two synapses of the stimulated cell types, and
that it falls from about 0.9 at one synapse to 0.62–0.85 at two. Report the hop-3 constant-prediction counts.

**3. The equivalence test exists but is not reported, and the transfer claim rests on a point threshold.** (Abstract
"as well as when fitted there"; §2 lines 104–107; §8 line 232; Methods Statistics.)
"Transfer loss below 0.03" is a threshold on a median, not an equivalence test. `revision3_results.md` (frozen plan
1ef930d) ran TOST, margin ±0.03 at α = 0.01. Results:
- brain pair: 4/4;
- nerve cords: 4/4;
- hemibrain: 0/4, not "one of four";
- BANC library: FlyWire–BANC 1/4 and male–BANC 2/4.
None of this appears in the manuscript, and the Statistics section never mentions an equivalence test.
*Fix:* Report the TOST in §2, §7, §8 and the BANC paragraph. Add it to Methods. Rephrase the hemibrain result.
In two hemibrain directions the source-fitted reduction is better than the target-fitted one by about 0.09. That is
not a transfer "failure", but it is not equivalence either, and it shows the target-fitted reference is poor there.

**4. The primary predictor and the primary test were both changed after the results were known. The abstract and
the Statistics section should say so plainly.** (Lines 67–77, 428–439, 441–448.)
- The frozen lead predictor was the wiring correction (W-diff). The reduction became the lead "at the revision of
  2026-12-08". The reduction is significantly better than W-diff in one brain direction and in all four nerve-cord
  directions.
- The primary test changed from tests over channel sets or stimuli to a channel-level Wilcoxon.
- The nerve-cord dry run then showed that the channel-level Wilcoxon passes on reassigned data, and the hemibrain
  planned dry check failed.
- The permutation null that now guards the headline was frozen after the nerve-cord results (plan 8b45442, 18:37,
  after vnc results 6ccc978, 18:35) and applied to them post hoc.
All of this is disclosed piecemeal. Taken together, the decision rule behind the headline was fixed after the data.
The hemibrain plan also said the change analysis is "not reported until the cause is understood"
(`hemibrain_results.md`), and §8 reports it.
*Fix:* Add a short "Deviations from the frozen plans" paragraph to Methods that lists these changes together. Report
the originally planned primary outcome (W-diff, channel-set test) next to the revised one in Table 1. Say in §8 that
the change results are reported against that plan's own rule.

**5. Effect sizes are not adjusted for the null that guards them, and one null validity check is unexplained.**
(§2–3, §7; Methods "Permutation null".)
The within-fold null has a large positive centre. For W-diff against no correction the null median is +0.073 to
+0.090 against a real +0.170 to +0.232 (`revision3_results.md`), so roughly half of each quoted channel median would
appear with the target responses shuffled within fold. The report calls the null "conservative", but a reader will
take the raw medians as effect sizes. The revision-3 identity-permutation check also shows a largest per-stimulus
deviation of 7.1e-02 between recomputed and captured scores. An identity permutation should reproduce scores exactly,
and the paper does not mention or explain this.
*Fix:* Report null-subtracted (or channel-disjoint-null) effects next to the headline medians. Explain the 0.071
identity deviation, or fix it.

**6. The record of the frozen plans is incomplete, and what "frozen before" means needs to be stated.**
(Supplementary Table 1; Methods lines 477–480.)
- Supplementary Table 1 lists 39 plans. It omits `analysis_plan_baker.md`, `analysis_plan_depth.md` and
  `analysis_plan_revision3.md`, which govern results in §4, §8 and the recordings paragraph. `docs/` holds 42 plans.
- The text says "for all 31 with a results document". The table itself has 38 rows with a results document.
- The freeze evidence is commit order in a private repository. For the nerve-cord, hemibrain and vision studies the
  plan commit precedes a single commit holding simulations, dry run, analysis and report by 9, 16 and 18 minutes. The
  result files hold no timestamp or code hash, so "frozen before the stimulus library was simulated" cannot be checked
  by a reader.
*Fix:* Regenerate the table and the counts. State that freeze times are commit times and that pilots and wiring
censuses preceded several freezes, as several reports note. Write the plan's commit hash into every result file, or
deposit the plans with a third-party timestamp (OSF) at release.

**7. The figures follow the demoted predictor, and the replication pairs have no figure.** (Figures 3–6 and captions.)
Figures 3, 4, 5 and 6 report W-diff, and Figures 3 and 6 use the superseded channel-set tests. The text's lead
predictor (the reduction) and its primary test appear only in Figure 2. The nerve-cord pair, the hemibrain pair, the
depth study and the Baker test, which carry the replication and the main negative result, have no figure. Fig 7c gives
the unplanned uncontrolled Spearman (+0.514) the most visual weight. The text does the same (line 263).
*Fix:* Redraw Figures 3–6 for the reduction, or both predictors, under the channel-level test. Add a replication
figure (brain, nerve cord, hemibrain, BANC brain side by side) and a recordings figure that includes Baker (−0.677).
Lead the Pacheco sentence with the planned statistic.

## Minor issues

1. Line 260: the recordings count says "eight planned tests" but omits Pacheco P2 (+0.212, p = 0.11), which the
   next sentence quotes. There are nine, none held, and five point the wrong way.
2. Line 272: "143 female flies". The 25 compared classes use 111 flies (`baker_results.md`); 143 is the whole
   pulse-sine-noise file.
3. Line 255: the BANC assembly is said to be "mostly of the central complex". Central-complex classes are 489 of 1,318
   assembly neurons (37 %), and 557 are unlabelled (`banc_diagnosis.md` §3). Say "largely central-brain, the largest
   labelled group central complex".
4. Line 252: "0.538 and 0.5439": use the same precision (0.538 and 0.544).
5. Lines 111–112: the reduction is compared with the three-computation linear version (0.753–0.827). The best linear
   version (two computations, 0.799–0.856, Supp. note 2) is the fairer comparator, and the gap shrinks to about
   0.04–0.09. Give it in the main text.
6. Lines 267–268: the power figure is for 20 glomeruli, but the test used 17. State the power at 17.
7. Lines 176–178: the proofreading "share" of 0.026–0.030 is at the noise floor. Relative to the ceiling it is
   0.000–0.001 (`recon_results.md`), and that is the figure to give. Likewise the detector share relative to the
   ceiling is 0.25–0.36, and the abstract's "three tenths to two fifths" should say which is meant.
8. Lines 185–186: "W-diff predicts what the detector change does" is true, but the gains are small (+0.018 in the
   Princeton→Buhmann direction on both sides; `syndet_results.md`). Quantify them.
9. Lines 453–454: a 0.09 shift in a median from a near-tie runner-up threshold means θ is poorly identified. Say so
   when describing "three fitted scalars".
10. Line 504: simulations also ran on H200 (official rerun) and A100 (nerve cord), not only L40S.
11. Data availability lacks the Baker et al. recordings (doi 10.34770/7zem-x425), hemibrain v1.2 and the BANC
    nerve-cord files. A repository address "to be added" does not meet PLOS CB's policy at submission.
12. Line 359: the calibration IQR (0.42–0.70) appears only in a plan (`analysis_plan_crossanimal.md`), not in a
    generated result. Cite a result file.
13. Line 280: FlyWire photoreceptors are not uniformly excitatory. R7 output is 64–70 % inhibitory in FlyWire
    (`vision_results.md`), so "opposite signs" overstates the contrast.
14. Figure 2 caption: transfer loss is reported as "holding … in 1 of 4", which inverts its meaning. Drop it or
    relabel it. The captions of Figures 2, 5 and 7 are long lists of numbers. Move those to tables.
15. Terminology alternates between the reduction, S-forward and the stimulus-only model, and between the wiring
    correction and W-diff. Use one name each in text and figures.
16. PLOS CB requires an Author Summary, and there is none.
17. Learned maps cannot, by construction, generalise to channels whose target units they never saw (line 123).
    "Beats the best learned map" is therefore a weak comparison, and it should not be listed among the paper's
    validations.
18. The plain-text tags "(planned, held)" and "(descriptive)" after nearly every number make the text read like a lab
    notebook. A per-section verdict table would be easier to read.
19. Positioning: cite Brunel/Ostojic-style mean-field reductions in the Introduction, not only the Discussion, so the
    reader knows from the start that transfer is expected. The novelty statement (lines 45–47) is narrow, and the
    three closest works are an unreviewed repository and two preprints that I could not verify offline.

## Number check (manuscript against generated reports)

| # | manuscript (line) | value | source | match |
|---|---|---|---|---|
| 1 | Table 1, all 28 cells | 0.691…0.913 | revision_results.md R1/R3 | yes |
| 2 | 106 transfer loss | −0.015 to +0.012; FWL→ML +0.014 distinguishable | revision_results.md R1 (p = 0.004) | yes |
| 3 | 110 source wiring / gain | 0.618–0.698; +0.197 to +0.254 | revision_results.md | yes |
| 4 | 111 linear / lead | 0.753–0.827; +0.056 to +0.154 | revision_results.md R2 | yes (weaker linear variant, minor 5) |
| 5 | 114–118 W-diff gains, p | +0.170 to +0.232; −0.036 p = 1e-05; −0.031 p = 0.011 | revision_results.md R3 | yes (0.011 vs report 0.01, rounding) |
| 6 | 124 vs learned | +0.162 to +0.206 | revision_results.md R3 | yes |
| 7 | 97 between sides | 0.814; 0.762–0.767 | crossanimal_results.md | yes |
| 8 | 129–131 controls | 0.687–0.728; 0.298–0.357; 0.306–0.339 | controls_results.md, shuffle_results.md | yes |
| 9 | 133 input totals | 0.239–0.383; p = 0.111 | coarse_results.md G1/G2 | yes |
| 10 | 136 reliable matches | 2,524; 0.74–0.90 | matching_results.md | yes |
| 11 | Table 2 (all cells) | hops 1–3 | revision_results.md R4 | yes |
| 12 | 157 hop share; ≥ 2 hops | 0.868–0.924; +0.281 to +0.491 | revision2_stats Part 4 | yes |
| 13 | 160–163 depth | ≥ 105 stimuli, 10–12 channels; +0.387; +0.002 | depth_results.md D1 | yes |
| 14 | 166–171 change | 0.964–1.000; 0.600–0.750; 0.756–0.830; 0.971–0.977; 0.151–0.389; 0.202–0.213; 0.520–0.577 | revision_results.md R4; change_results.md | yes |
| 15 | 177 recon | 0.993/0.992; 0.709/0.659; 0.026/0.030 | recon_results.md | yes |
| 16 | 183–184 syndet | 0.925/0.848; 0.693/0.634; 0.292/0.408 | syndet_results.md | yes |
| 17 | 187–188 hybrids | 0.869–1.002; 0.505–0.559 | edgesplit_results.md | yes |
| 18 | 191–192 uncalibrated | 0.737/0.640; 0.697/0.642 | syndet_results.md secondary | yes |
| 19 | 204 rank metric | 0.403 vs 0.464 | revision_results.md | yes |
| 20 | 209–218 nerve cords | 24,154/25,252; 53 ch, 236 stim; 0.613–0.630; 0.991–0.993; 0.884–0.921; 0.885–0.927; 0.625–0.676; +0.169–0.245; +0.175–0.217; 0.769–0.797; 0.118–0.270; −0.072 to −0.011 | vnc_results.md | yes |
| 21 | 219–222 dry run / null | ≤ 0.070 vs 0.169–0.639; all 1,000 perms | vnc_results.md; revision3_results.md (perm p 0.001) | yes |
| 22 | 228–234 hemibrain | 34 types, 879 units, 190 stim; 0.740–0.838 vs 0.501–0.554; +0.050; 0.686; 0.824–0.837; 0.759–0.779 | hemibrain_results.md | yes |
| 23 | 239 dry disjoint | ≤ 0.051 vs ≥ 0.528 | hemibrain_results.md | yes |
| 24 | 232 transfer failed "one of four" | 1/4 by plan | hemibrain_results.md R1a; TOST 0/4 in revision3_results.md | matches plan; TOST not reported (major 3) |
| 25 | 250–252 BANC | +0.123 to +0.343; ≤ +0.035; p 0.68/0.74; 0.538/0.5439 | revision2_stats Part 3 | yes (precision, minor 4) |
| 26 | 255–257 BANC diagnosis | 2,000–3,000 neurons; 0.852 / 0.381 | banc_diagnosis.md | numbers yes; "mostly central complex" no (minor 3) |
| 27 | 263–266 Pacheco | +0.514; +0.366 p 0.015; +0.308; +0.212 p 0.11; −0.580; −0.641; n = 12 | pacheco_results.md | yes |
| 28 | 267 AL | 17 glomeruli, 0.352, p 0.083; 29–54 % | recorded_al_results.md | yes (power at 20 not 17) |
| 29 | 260 "eight planned tests" | 8 | pacheco + recorded_al + baker | no: nine, with P2 |
| 30 | 271–276 Baker | 25 types; −0.677; −0.691; +0.178 p 0.21 | baker_results.md | yes |
| 31 | 272 "143 female flies" | 143 | baker_results.md (111 used), plan (143 in file) | no, misleading |
| 32 | 348 GPU check | 1,010 stimuli, none differ | official_rerun_results.md | yes |
| 33 | 357–359 calibration | 0.5583 over 6,949 types | official_rerun_results.md | yes |
| 34 | 359 IQR 0.42–0.70 | | only in analysis_plan_crossanimal.md | not found in a result file |
| 35 | 365–368 scales | 0.7284; 2.0857; 1.4308; 84.5 % / 91.3 % | syndet_results.md; banc_diagnosis/plans; vnc_results.md | yes (2.0857 found in plans and diagnosis) |
| 36 | 384 guard trips | 2 and 1 | recon/syndet tables (maleB 2/1) | yes |
| 37 | 453–454 repro | 10/32, 34/40, 72/120; ≤ 0.0901 | repro_results.md | yes |
| 38 | 457–458 sensitivity | 5190; 143; 52 | revision2_stats_results.md tally | yes |
| 39 | 478–480 plans | 39 plans; "all 31 with a results document" | git / docs: 42 plans; table has 38 with results | no (major 6) |
| 40 | Supp. note 2 linear | 0.799–0.856 | revision_results.md R2 (1 extra pass) | yes |
| 41 | Supp. note 4 | 0.784–0.806; 0.838–0.885 | central_results.md | yes |
| 42 | Supp. note 6 DA1 | 24.57–27.06 | sexdiff_cases_results.md | yes |
| 43 | 504 hardware | L40S | official_rerun (H200), vnc (A100) | incomplete (minor 10) |

Numbers I could not locate in a generated report: the calibration IQR 0.42–0.70 (plan only); "15 of 26 channels" for
the rate network (modelclass_results.md gives 15 channels but not "of 26" explicitly; claim.md has it).

## Plans checked against git (plan commit, then first results commit)

| plan | frozen | first results | order |
|---|---|---|---|
| baker | 2d3b581 12-08 23:22 | 8ee065e 23:44 | plan first; not in Supp. Table 1 |
| depth | 1412bdd 12-08 23:15 | 2c37cb0 12-09 00:42 | plan first; not in Supp. Table 1 |
| revision3 | 1ef930d 12-08 19:35 | 033108b 23:20 | plan first; not in Supp. Table 1 |
| hemibrain | 07ecce4 18:27 | sims 1d4a282 18:43; results 548555a 18:54 | plan first; plan deleted and restored byte-identical (disclosed) |
| vnc | a93e8e9 18:26 | 6ccc978 18:35 (simulations and results in one commit) | plan first by 9 min |
| revision2_null | 8b45442 18:37 | a044bd7 19:12 | plan after vnc results (post hoc for vnc, as disclosed) |
| vision | 78df38b 18:19 | 2b231bf 18:37 | plan first |
| pacheco | 81d51a2 12-02 11:33 | 30955b6 11:39 | plan first |

In every case the plan was committed before its results. Commit order cannot show that the simulations were run
after the freeze (major 6).
