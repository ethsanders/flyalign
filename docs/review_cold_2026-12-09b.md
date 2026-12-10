# Referee report (cold read), 2026-12-09

Manuscript: "Differences in cell-type wiring predict how fly connectomes differ in a whole-brain model: tests in three
connectome pairs" (`docs/manuscript.md`; built PDF `paper/manuscript.pdf`, 19:14 on 2026-12-08, matching the .md
from 19:13).

Reviewer stance: I read the manuscript cold and did not open any earlier review or campaign file. I checked claims
against the generated result reports in `docs/` and against the git history of the frozen plans. I changed no file
except this one.

## Recommendation: major revision

The work is careful, unusually open about failures, and most numbers I checked match the reports. The central
result holds up: a three-parameter threshold-linear rate model on cell-type wiring reproduces the Shiu et al. LIF
response in each connectome (r about 0.89 to 0.91). Its parameters are shared across connectomes, so the target's
wiring, not the source's, carries the prediction. But five things stand between the paper and acceptance:

- The abstract and title claim more independence and generality than the results support.
- One planned test against recordings that bears directly on the paper's question was left out of the paper.
- The switch to a new primary test after the fact is not carried through: many "(planned, held)" verdicts use
  older, unnamed tests.
- The new primary test is known to be liberal, yet it was checked against a null only for the headline comparisons.
- The preregistration table is out of date.

Several number-level inconsistencies also need fixing. The manuscript is too long for what it establishes.

## Major issues

**1. The title and abstract overstate independence and generality.**
- *Abstract, "replicates in a second, independent female-male pair".* The nerve-cord pair is not independent of
  the brain pair. It shares the male CNS dataset, the neuron model, the calibration rule, the analysis code and the
  predictors (the manuscript says so at line 305 and in the Discussion, line 420). It is a replication in a
  different neuropil with a different female dataset. Fix: delete "independent" and say "a second female-male pair
  that shares the male CNS".
- *Abstract, "transferred less reliably into BANC's brain".* This understates a failed replication:
  - The planned prediction that the wiring correction beats the best learned map failed in 2 of 4 directions in
    both BANC pairs, and still fails after a post hoc correction.
  - The reduction's transfer loss is over threshold in one direction of each BANC pair.
  - Into BANC's right side, the reduction is not ahead of the best learned map (p = 0.68 and 0.74).
  - The reduction fitted on BANC right itself scores only 0.538 and 0.544 within BANC right
    (`revision2_stats_results.md`, Part 3). So the reduction does not even describe that connectome-side well, and
    this is not stated anywhere.
  - Fix: write "did not replicate in a third connectome (BANC's brain), where the reduction also describes one side
    poorly within the connectome". Add the within-BANC-right score to Limits.
- *Abstract, hemibrain sentence.* The planned dry check of the change score failed, so the hemibrain change-score
  verdicts rest on a post hoc diagnostic. Fix: say "the level predictions held; the change-score results carry a
  failed dry check".
- *Title.* "how fly connectomes differ" reads as a claim about the connectomes. What is predicted is how their
  *simulated responses* differ, under one shared neuron model with a calibration that equalises input per neuron by
  construction. Fix, for example: "A cell-type rate reduction predicts how simulated responses differ between fly
  connectomes in a shared whole-brain model".
- *Abstract and Introduction framing.* The reduction uses no activity of the source on test stimuli. So "predicting
  the difference" is, mechanically, "a 3-scalar rate model of this LIF model, fitted on any connectome, reproduces
  the response of any other connectome from its wiring". The manuscript concedes this is expected (lines 126 to 127,
  402 to 403). Fix: state this plainly in the abstract's second sentence. Then present the difference-specific
  evidence (change score, wrong-wiring and shuffle controls) as what goes beyond it.

**2. A planned negative result against recordings is missing, and another is understated.** Section "Recorded
activity" (lines 344 to 350) and the Discussion (line 418, "The two planned comparisons with recordings did not
pass") report two tests. `pacheco_results.md` contains two more planned tests, and they are the ones closest to the
paper's question:
- V1: the model's between-connectome difference against recorded between-fly variability, Spearman -0.580,
  one-sided p = 0.98, n = 12.
- V2: the same with controls, -0.641, p = 0.98.

Both point the wrong way. They appear in no part of the manuscript. The same report also gives the planned anatomy
baseline: neuropil anatomy alone reaches +0.308 (p = 0.036) on the size-controlled "where" test, against the
model's +0.366. So the model adds little beyond anatomy, and the paper reports only the model's +0.514 without the
size control.

Fix:
- Report V1 and V2 with their values in Limits.
- Change "two planned comparisons" to "four planned tests (P1, V1, V2 of the auditory study; P1 of the
  antennal-lobe study), none of which held; two pointed the wrong way".
- Give the anatomy baseline beside +0.366.
- For the antennal-lobe test, state the effect size behind the "29 to 54 % power": a true rho of 0.7 with 20
  glomeruli.

**3. The post hoc switch of the primary test is not carried through the text or the figures.**
- The *Terms* paragraph (lines 88 to 93) defines "holds" by the channel-level Wilcoxon. It says this became primary
  at the revision of 2026-12-08, and that "Where the Results quote an earlier study, its own test is named".
- That promise is not kept. Most "(planned, held)" labels in sections 3 to 6 name no test, for example lines 158,
  168, 178, 231, 239 to 241, 266 and 269. These verdicts come from the channel-set or single-stimulus tests of the
  original plans.
- Figure captions 3, 5 and 6 still report "tests over channel sets" (in the .tex: "Planned tests over channel
  sets"; "Tests are over channel sets"). The Figure 4 caption requires "channel sets and single channels".
- Methods (lines 556 to 559) says 143 retested cases that held originally fail at channel level, and 52 flip the
  other way (`revision2_stats_results.md`, tally: 5190 cases). The reader is never told which manuscript claims
  are among them.
- One example is given (line 140, p = 0.012). Others touch quoted claims: the calibration sweep (69 flips to fail),
  the five libraries (7), metrics (5) and stimulation (4).

Fix:
- (a) Add one supplementary master table: every planned prediction quoted in the paper, with its verdict under the
  original test, under the channel-level test, and under the permutation null where applied.
- (b) In the text, replace every bare "(planned, held)" with "(planned; held by [channel-set / channel-level]
  test)".
- (c) Regenerate the figure captions under the primary test, or label the caption's test explicitly as the
  original one.
- (d) Name the manuscript claims that flip at channel level.

**4. The primary test is known to be liberal, and it was checked against a null only for the headlines.**
- The nerve-cord dry run (`vnc_results.md`, "What the dry run means") shows the channel-level Wilcoxon reaching
  p < 0.01 on data with target responses reassigned, in 3 to 4 of 4 directions for most predictions. The hemibrain
  dry check failed for the same reason.
- The permutation null added afterwards was applied only to six or seven headline comparisons per pair. The
  analysis was otherwise sound: the plan was frozen after the nerve-cord finding (commit 8b45442, 18:37, after
  6ccc978 at 18:35), and the brain and cord pairs exceed all 1,000 permutations.
- Every other "held" verdict that uses the channel-level test still rests on a test shown to pass on null data.
  That covers the 44 of 45 controls repeated for the reduction, the hemibrain Z and C predictions, the BANC
  reduction comparisons, the hop-2 test and the edge-split tests.
- Three further problems:
  - (i) The within-fold null medians are large: +0.07 to +0.10 for W-diff minus no correction, against observed
    +0.17 to +0.23. So a sizeable part of each headline effect is a pattern shared across the stimuli of a fold,
    not a stimulus-specific one. The paper should report the observed median minus the null median, not only
    "exceeds".
  - (ii) "Transfer loss below 0.03" is an equivalence claim judged on a point estimate. It should be an equivalence
    test, for example the upper 95 % bound of the channel-bootstrap interval below 0.03. The bounds already exist
    and would pass in the main pair (largest upper bound +0.017).
  - (iii) The four directions reuse four simulations, so "all four directions" is a conjunction of strongly
    dependent tests and less stringent than it sounds. The fold (five per direction) is the unit of independent fit.
- Fix:
  - Apply the channel-disjoint null to every planned prediction quoted in the paper; it is cheap, since it is
    analysis-only. Otherwise downgrade the verdicts that lack it to "descriptive".
  - Report null-subtracted effects.
  - Recast transfer loss as an interval-based equivalence test.
  - State the dependence among directions in the Terms paragraph, not only in Methods.
  - Explain in Methods why the per-comparison alpha of 0.01 with no multiplicity correction is acceptable. Roughly
    60 named predictions appear in the paper.

**5. Preregistration: the table is stale and the timestamps cannot be checked.**
- Methods (line 578) and Supplementary Table 1 say "32 plans … all 31 with a results document" were frozen before
  results. `docs/` holds 39 plan files.
- The table omits seven plans the paper relies on: `analysis_plan_vnc.md`, `analysis_plan_hemibrain.md`,
  `analysis_plan_vision.md`, `analysis_plan_sexdiff_cases.md`, `analysis_plan_revision2_stats.md`,
  `analysis_plan_revision2_controls.md` and `analysis_plan_revision2_null.md`.
- I spot-checked six plans and each was committed before its results:
  - vnc a93e8e9 at 18:26, before results at 18:35;
  - hemibrain 07ecce4 at 18:27, before 548555a at 18:54;
  - revision2_controls 1340941 at 18:32, before a7ce36a at 19:09;
  - revision2_null 8b45442 at 18:37, before a044bd7 at 19:12;
  - vision 78df38b at 18:19, before 2b231bf at 18:37;
  - revision 8572362 at 17:43, before 83b9edb at 17:49.
- A stale commit deleted the hemibrain plan, and a later commit restored it. The restored file is byte-identical to
  the frozen one.
- The freeze times are local, self-attested git timestamps in an unpublished repository. The Code section reads
  "[repository address and commit to be added on release]".
- The headline predictor also changed at the revision, from the wiring correction to the reduction. The reduction
  was always a computed comparator, so this is defensible, but it is a post hoc change of emphasis and should be
  stated as such.
- Fix:
  - Regenerate Supplementary Table 1 (39 plans).
  - Deposit the full repository with history at a DOI archive (Zenodo or Software Heritage) before acceptance, and
    give the address.
  - Say in Methods that freeze times are git commit times.
  - Add one sentence in the Terms paragraph: "the reduction was a planned comparator in the earlier studies and
    became the lead predictor at the revision".

**6. Several numbers are wrong or contradict each other.**
- *Section 8, line 318.* "the reduction fitted on FlyWire does (0.796 to 0.837)". In `hemibrain_results.md`, the
  FlyWire-fitted reduction scored on the hemibrain is 0.837 and 0.824. The value 0.796 is the
  *hemibrain*-fitted reduction scored on FlyWire left. Fix: "0.824 to 0.837".
- *Vision, line 375.* "with every failure in one direction" is false. Per `vision_results.md`:
  - V2 fails FlyWire left to male left;
  - V3 to V7 fail male left to FlyWire left;
  - V8 fails FlyWire left to male left and FlyWire right to male right.

  Some failures are large: on the R1-6 channel, V2 is -0.526 and V8 is -0.765. Fix: list the failures by direction.
- *Change score: text against Figure 4.* Line 143 says "in the change score neither is ahead", and
  `revision2_stats_results.md` A1 agrees: -0.019 to +0.022, none holding. The Figure 4 caption says "W-diff minus
  the reduction (S-forward) change +0.034 to +0.086 (2 of 4)", and quotes the reduction at 0.672 to 0.751.
  `revision2_controls_results.md` gives two reduction change scores: 0.778 to 0.797 ("minus source") and 0.672 to
  0.751 ("referenced to source"). The caption and the text use different definitions and reach opposite
  conclusions. Fix: define both in Methods, use one in the text and caption, and report the other.
- *Spearman values.* The same quantity is 0.403 in the text (line 278; `revision_results.md`) and 0.397 in
  Supplementary note 2 (`metrics_results.md`, built before the side relabelling). Fix: use one value, or label the
  older one.
- *Line 133.* "a purely linear propagation of this kind loses a third or more of the gain". That holds for the
  3-computation linear model. Against the best linear model (two computations), the loss is 20 % in FlyWire left to
  male left (gain 0.165 against 0.207) and 32 to 43 % elsewhere. Fix: "loses a fifth to two fifths".
- *Discussion, line 427.* "about a third to two fifths" against reported shares of 0.292 and 0.408. Fix: "between
  three tenths and two fifths".
- *Section 1, line 115, "(planned, held)".* This compares medians over different unit sets: 1,002 and 2,199 units
  between sides, against 1,619 and 2,260 between connectomes. The stats report (T1) says it is not a paired test.
  Fix: say so, or recompute on a common unit set.

**7. Positioning, novelty and length.**
- *Novelty.* The core finding is expected from theory, as the Discussion itself argues (Trousdale, Grytskyy,
  Ostojic and Brunel). It is that an LN rate model approximates a sparse LIF network and transfers when the neuron
  model and the input scale are shared. For PLOS Computational Biology, the novel and useful contributions are
  these:
  - (a) Simulated responses of matched cell types differ substantially between current connectomes (0.63 to 0.70).
  - (b) A change of synapse detector alone produces three tenths to two fifths of that difference after
    calibration, and all of it without calibration, mostly through the weights of shared connections.
  - (c) A reusable validation protocol.
- These deserve the lead. At present they sit in section 5 and the last Discussion paragraph.
- *Missing literature.* Statistical comparison of paired connectomes is missing, for example Pedigo et al. 2023,
  eLife, on testing bilateral symmetry of the larval connectome. So is any comparison to simply rerunning the model
  on each connectome, which is what a modeller would do. Say why a prediction is useful when both connectomes can
  simply be simulated: cost is negligible here, so the value is interpretive, and that should be argued.
- *Length.* The main text runs to about 9,000 words, with 8 results sections, an 8-part Limits section and 4
  supplementary notes. Most sentences carry a range and a verdict, which makes the paper hard to read.
- Fix, move to the supplement:
  - section 6 (robustness, except one summary sentence);
  - the mismatch and model-class detail;
  - the olfactory and stimulation paragraphs;
  - the recorded sex-difference wiring observation;
  - the hemibrain dry-check narrative;
  - the learned-map tuning history.
- Fix, add and condense:
  - Replace the scattered verdicts with the master table of issue 3.
  - Keep the main text to sections 1, 2, a condensed 3, 4, 5 and 7, with BANC and recordings in Limits.
  - Use one name per predictor in text and figures: "reduction" or "S-forward", not both.

## Minor issues

1. Abstract: "three scalars" ignores the calibration scalar, which the result depends on (section 5), and the
   pass number and theta grid, which were chosen in earlier studies. Say "three fitted scalars, given a
   wiring-based weight calibration".
2. Line 140: with the switch, the single-channel test (p = 0.012) is called "the test used first". The original
   plan's primary test was over channel sets. Name it accurately.
3. Line 141: "male right to FlyWire right" W-diff minus reduction is -0.031, p = 0.011. This is borderline and
   should be reported, since the text calls it indistinguishable.
4. Section 4, line 204: "keeps most of its accuracy (0.618 to 0.846)" at two hops. 0.618 against about 0.90 at one
   hop is not "most". Say "falls to 0.62 to 0.85".
5. Section 4: the three-hop reduction range (-0.011 to 0.826) spans almost everything, driven by one direction with
   34 stimuli. Say so rather than "weak in most directions".
6. Pearson across about 2,000 units, of which 88 to 94 % are zero in both prediction and target: add the Pearson
   score restricted to units active in either, as was done for Spearman.
7. When the best learned map is the global gain (male right to FlyWire right in the main set, and all 16 model-class
   rows), "beats the best learned map" equals "beats no correction". Flag this in the text, not only in
   Supplementary note 2.
8. "Recorded sex differences" (lines 356 to 360): `sexdiff_cases_results.md` notes the verdict would be "disagrees"
   under the reversed cluster assignment, and the paper says Kohl et al.'s full text was not checked. Check it, or
   drop the paragraph. As written it is a coin-flip presented as agreement.
9. Line 377: "All 26 touch and taste candidate channels are excitatory … (at most 0.037 …)". This comes from an
   exploratory result file (`results/channel_sign_check.json`, commit c88b601) with no generated report. Label it
   exploratory and cite the file.
10. Line 458: "a GPU implementation reproduces the NumPy one (1,010 stimuli compared, none differed)". I could not
    find this in any results report. Cite the validation output.
11. Hemibrain: say that the hemibrain library drives 34 *central* types, so it is not comparable to the touch and
    taste result in stimulus regime. The "same-sex pair is no guarantee" conclusion is confounded by truncation, as
    stated; keep it brief.
12. Figure order: in `manuscript.tex`, the float for Figure 6 is placed before Figure 5.
13. Supplementary note 1: "beat no correction in 28 of 40 … cases". I could not locate 28 of 40 in
    `learners_results.md`. Cite where it comes from.
14. Supplementary note 3 says 204 stimuli per instance. `central_results.md` tables show 137 analysed per
    direction. Say how many were analysed and why the rest were dropped.
15. References: Peng and Li is a GitHub dataset ("manuscript not located"). Muñoz Arias and Yad and Nabila are
    preprints. That is fine, but the novelty claim ("We know of no work…") should acknowledge that the comparison
    is with unreviewed work.
16. The trial-to-trial "ceiling" (0.99) is a Poisson-input ceiling of a noiseless model, not a biological one. Say
    so once.
17. Line 17: "the main comparisons exceed a stimulus-permutation null" should say which comparisons (six per pair)
    and that the null was added after the nerve-cord dry run.

## Numbers checked

Verdicts: ✓ matches the report; ✗ wrong or inconsistent; ? not found in any report.

| manuscript location | claim | source | verdict |
|---|---|---|---|
| Abstract, §1 | no correction 0.633 to 0.696; ceiling 0.989 to 0.993 | revision_results R1; Table 1 | ✓ |
| §1 | between sides 0.814; 0.762 to 0.767 | crossanimal / official_rerun | ✓ (different unit sets; see M6) |
| Table 1 | all 28 cells of the four rows | revision_results R1, learners_results | ✓ |
| §2 | within source 0.885 to 0.913; across 0.890 to 0.906; transfer loss -0.015 to +0.012 | revision_results | ✓ |
| §2 | transfer loss +0.014 distinguishable only FlyWire L to male L (p = 0.004) | revision_results | ✓ |
| §2 | +0.197 to +0.254 (R1b) | revision_results | ✓ |
| §2 | linear 0.753 to 0.827; 0.799 to 0.856; +0.056 to +0.154 | revision_results R2 | ✓ |
| §2 | "loses a third or more" | computed from R2 | ✗ (20 % in one direction against best linear) |
| §2 | W-diff 0.846 to 0.910; +0.170 to +0.232; -0.036 to -0.008; p = 1e-05 | revision_results R3 | ✓ |
| §2 | single-channel p = 0.012 | revision2_stats T5a (b) | ✓ |
| §2 | 0.969 to 0.984 known channels | crossanimal / official_rerun | ✓ |
| §2 | learned gain at most 0.017 | learners_results | ✓ |
| §2 | +0.162 to +0.206; +0.136 to +0.173 | revision_results R3; learners_results | ✓ |
| §3 | 0.687 to 0.728; 0.298 to 0.357; 0.701 to 0.827 | controls_results (via Fig 3 caption) | ✓ |
| §3 | shuffles 0.306 to 0.339; 0.742 to 0.879 at 10 % | shuffle_results | ✓ (found) |
| §3 | input totals 0.239 to 0.383; blocks -0.085 to 0.116; p = 0.111 | coarse_results | ✓ (found) |
| §3 | 2,524 types; +0.128 to +0.153; +0.117 to +0.153; 0.74 to 0.90 | matching_results | ✓ |
| §3 | reduction controls: input totals up to 0.47; one secondary failure (D4 secondary, 2 of 4) | revision2_controls | ✓ (44 held, 1 failed) |
| Table 2 | all hop rows | revision_results R4 | ✓ |
| §4 | 0.611 to 0.843 against 0.156 to 0.317 | controls_results | ✓ |
| §4 | hop-1 share 0.868 to 0.924; reduction +0.281 to +0.491 at 2 or more hops | revision2_stats Part 4 | ✓ |
| §4 | sign right 0.964 to 1.000; top-20 0.600 to 0.750; chance about 0.01 | revision_results R4 | ✓ |
| §4 | change 0.756 to 0.830; ceiling 0.971 to 0.977; 0.151 to 0.389; 0.202 to 0.213; 0.520 to 0.577; 0.632 to 0.712 | change_results | ✓ (found) |
| §4 | non-sensory 0.784 to 0.806; 0.838 to 0.885 | central_results | ✓ |
| §5 | v630 0.993, 0.992; male 0.709, 0.659; 0.026, 0.030 | recon_results | ✓ |
| §5 | Princeton 0.925, 0.848; male 0.693, 0.634; 0.292, 0.408 | syndet_results | ✓ |
| §5 | edge split 0.869 to 1.002; 0.505 to 0.559; +0.011 to +0.069 | edgesplit_results | ✓ |
| §5 | uncalibrated 0.737, 0.640 against 0.697, 0.642 | syndet_results | ✓ |
| §5 | 45 and 23 of 180 excluded at 1.4 | calib_results | ✓ |
| §6, Supp 2 | mismatch A 0.853 to 0.917; B 0.639 to 0.733 against 0.429 to 0.518; 41, 26 tripped | revision2_controls; mismatch_results | ✓ |
| §6 | Spearman 0.403 against 0.464; 0.877 to 0.939; 0.442 to 0.579 against 0.279 to 0.390 | revision_results R4 | ✓ |
| Supp 2 | Spearman 0.397 | metrics_results | ✗ (inconsistent with 0.403 in §6) |
| §7 | 24,154 and 25,252; 84.5 %, 91.3 %; 1.4308; 53 channels; 236 stimuli | vnc_results | ✓ |
| §7 | 0.613 to 0.630; 0.991 to 0.993; 0.895 to 0.896; 0.749 to 0.756 | vnc_results | ✓ |
| §7 | 0.884 to 0.921; 0.885 to 0.927; 0.625 to 0.676; 0.241 to 0.287 | vnc_results | ✓ |
| §7 | 0.169 to 0.245; 0.175 to 0.217; 0.769 to 0.797; 0.118 to 0.270; 0.978 to 0.980; -0.072 to -0.011 | vnc_results | ✓ |
| §7 | dry medians up to 0.070 against 0.169 to 0.639 | vnc_results | ✓ |
| §7 | every headline comparison exceeds all 1,000 permutations | revision2_stats addendum | ✓ (perm p = 0.001 in all rows) |
| §8 | 34 channels, 879 units, 190 stimuli | hemibrain_results | ✓ |
| §8 | W-diff 0.740 to 0.838; no correction 0.501 to 0.554; +0.050; 0.686 | hemibrain_results | ✓ |
| §8 | FlyWire-fitted reduction on hemibrain 0.796 to 0.837 | hemibrain_results | ✗ (0.824 to 0.837) |
| §8 | 0.759 to 0.779; dry medians up to 0.051 against 0.528 | hemibrain_results | ✓ |
| Limits, BANC | +0.123 to +0.343; up to +0.035; -0.116 and +0.121, p = 0.68 and 0.74 | revision2_stats Part 3 | ✓ |
| Limits, recordings | +0.514; +0.366, p = 0.015; 0.352, p = 0.083; 29 to 54 % | pacheco_results; recorded_al_results | ✓ (V1, V2 and the anatomy baseline omitted; M2) |
| Limits, sex diff | 24.57 to 27.06; 2.83 to 3.00; 0.00 to 0.50 | sexdiff_cases_results | ✓ |
| Limits, vision | V1 4/4; others 3/4; V8 2/4 | vision_results | ✓ (but "every failure in one direction" ✗) |
| Limits, vision | inhibitory share at most 0.037 | results/channel_sign_check.json (no report) | ? |
| Limits, stimulation | 0.255 to 0.407; -0.013 to +0.019 | xstim_results | ✓ (found) |
| Methods | 0.5583; 6,949 types; 0.7284; 2.0857; 132/127 types; 75 BANC; 763 connections | official_rerun, syndet, threeanimal2, sidefix | ✓ |
| Methods | 5190 cases; 143 and 52 flips | revision2_stats tally | ✓ |
| Methods | 1,010 stimuli GPU check | none found | ? |
| Methods / Supp T1 | 32 plans; 31 with results | preregistration_table.md | ✗ (stale; 39 plans; 7 used plans missing) |
| Fig 4 caption | W-diff minus reduction change +0.034 to +0.086 (2 of 4) | revision2_stats A1 (-0.019 to +0.022, 0 of 4) | ✗ (definition conflict; M6) |
| Supp 1 | 0.435 to 0.614 becomes 0.551 to 0.642; 11 of 40; 30 of 40; 4 of 100 | learners_results; baselines_results | ✓ |
| Supp 1 | 28 of 40 | not located | ? |
| Supp 1 | +0.147 to +0.209; +0.143 to +0.193; 0.204 to 0.240 | baselines_results | ✓ (found) |
| Supp 3 | +0.045 to +0.069; 0.628 to 0.755; +0.465 to +0.487; 0.834 to 0.853 | central_results | ✓ (found); 204 against 137 stimuli unexplained |

Plan-before-results spot checks (git): vnc, hemibrain (deleted then restored byte-identical), vision, revision,
revision2_controls and revision2_null were all committed before their results. Of these, only the revision2_null
plan changed after freezing: a disclosed descriptive addendum, 8d2f894, committed before computing.
