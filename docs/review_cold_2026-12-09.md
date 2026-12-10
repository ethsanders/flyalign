# Referee report (cold read), 2026-12-09

Manuscript: "A cell-type reduction of a whole-brain fly model transfers between connectomes and predicts where their
simulated responses differ" (`docs/manuscript.md`, PDF built 2026-12-08 17:57, matches the markdown). I did not read
any earlier review. Line numbers refer to `docs/manuscript.md`. I checked numbers against `docs/*_results.md` and the
result JSON files; where a results document and its JSON disagree I say so.

## Summary

The author runs FlyWire v783 and the male CNS through the Shiu et al. (2024) LIF model, drives 25 touch and taste
channels, and asks whether the difference between the two simulated responses can be predicted from the cell-type
wiring. A threshold-linear propagation of rates through cell-type-level wiring ("the reduction", S-forward), fitted on
one connectome, predicts the other connectome's response on held-out channels (median r = 0.890 to 0.906 against a
no-correction baseline of 0.633 to 0.696 and a trial ceiling of about 0.99) about as well as the same reduction fitted
on the target. Run through the source's own wiring it does no better than no correction. A second predictor that adds
the reduction's predicted change to the source activity (W-diff) behaves similarly and was used for most of the
controls: wrong or shuffled wiring, coarse wiring summaries, matching confidence, hop distance, change scores,
reconstruction-only pairs (proofreading, synapse detector), weight calibration, other neuron-model classes and
metrics. A third connectome (BANC) and two comparisons with recordings did not pass. The work is unusually
transparent: plans are frozen, negative results are reported, and almost every number I checked matches a result file
(40 of 42; see the table). My concerns are about what the paper claims rather than whether it computed things
correctly. (i) After the revision the headline is about the reduction, but most of the supporting evidence was
gathered for W-diff. (ii) "Transfers with no measurable loss" and "two parameters" do not match the paper's own
numbers and methods, and the transfer itself is expected by construction. (iii) The primary statistical test was
adopted after the earlier results were known, is not applied to most of the "(planned, held)" statements, and is not
the test shown in the figures. (iv) Some comparisons that tell against the preferred predictor are left out. All of
this can be fixed, mostly with analyses of simulations that already exist and with rewording.

## Verdict

**Major revision.** The computations look sound and are honestly reported, and the controls are more thorough than is
usual for this kind of paper. But the title and abstract state the claim more strongly and more generally than the
evidence supports, and the inference is not applied consistently. I would expect to recommend acceptance once the
claims are matched to the evidence and the main controls are repeated for the headline predictor.

## Major issues

**M1. The headline predictor and the evidence behind most claims are different objects.**
The title, abstract (lines 10-15) and Discussion (lines 302-306) now centre on "the reduction" (S-forward). But
nearly every control and robustness analysis tested W-diff, not the reduction. That covers: wrong and permuted wiring
and the target's other side (section 3, `controls_results.md` K1), cell-type shuffles (`shuffle_results.md`), coarse
corrections (`coarse_results.md`), matching confidence (`matching_results.md`), the change score (`change_results.md`
C1 to C3), non-sensory drive, the synapse-detector D3/D4 tests, the calibration sweep, model classes, metrics, the five
further libraries and the BANC pairs. The abstract then attaches these W-diff results to the reduction: "The
prediction needs the right cell-type wiring, ... and picks out the cell types that change most" (line 14). Figure 1,
which its caption says shows "the three predictors", does not include the reduction at all. Figure 2 has no row for
the reduction fitted on the target, and none for the reduction run through the source's wiring, which are the two
numbers the headline rests on (Table 1). Figures, captions and text use four names for one predictor: "S-forward",
"stimulus-only predictor", "stimulus-only model" and "Stimulus and target wiring only".
*Fix:* Either (a) rerun, for the reduction, the controls that need no new simulation: other side, permutation,
shuffles, coarse, matching, change score, model classes, replibs, calibration and BANC. All of these are analyses of
existing spike counts. Or (b) rewrite every claim so that it names the predictor it was tested on, and keep the title
and abstract to what was shown for the reduction. Use one name for the reduction everywhere. Redraw Figure 1 to show
the reduction. Add the within-target and source-wiring rows to Figure 2.

**M2. "Transfers ... with no measurable loss", "two parameters", and a title that leads with an expected result.**
(a) Line 11 says "transfers to the other with no measurable loss". Lines 113-115 then report that the loss "is
distinguishable from zero ... from FlyWire left to male left, where it is +0.014". `revision_results.md` gives
p = 0.004 for that, and the channel-set test also finds the transfer loss significant in both left directions
(p = 9e-07 and 2e-06). The loss is small, not unmeasurable. Write "loses at most 0.015".
(b) Lines 10, 108 and 302 say "two parameters". Line 74 and the Methods (line 410) fit three: a, theta and an input
gain. The results also depend on a theta grid, a number of passes and a calibration rule chosen earlier. Say "three
fitted scalars", or explain why the gain (0.99 in the controls study) is not counted.
(c) Lines 115-116 concede that transfer "is expected" because both simulations share one neuron model. If the
reduction approximates the model at r ≈ 0.89 on any connectome, then applied to connectome B it predicts B at about
0.89 and does better than assuming B equals A. In that sense the cross-connectome result follows from the
within-model one. The non-trivial findings are how good a cell-type threshold-linear approximation of this model is,
where it fails, and how large the reconstruction-driven part of the difference is. The title should lead with one of
those, not with transfer.

**M3. Statistical inference: the primary test was adopted post hoc, is applied selectively, and is not the test in
the figures.**
(a) The 25-channel Wilcoxon test (lines 80-83, 432-436) was frozen in `analysis_plan_revision.md` on 2026-12-08,
"prompted by" a review. By then the channel-set test, the single-stimulus tests and the stricter test on single-channel
stimuli were all known. The last of these fails for the headline W-diff against no correction from male left to
FlyWire left (+0.100, p = 0.012, 23 channels; `coarse_results.md`). Under the new test the same comparison gives
+0.210, p = 1e-07. Lines 128-130 report this, which is good, but the Statistics section does not say when or why the
primary test changed. *Fix:* say in Methods that the channel-level test became primary at revision, after the earlier
tests' results were known. Report both channel-level aggregations, over all stimuli containing a channel and over
single-channel stimuli only, for the headline comparisons.
(b) Lines 80-83 define "holds" by the 25-channel test. But most "(planned, held)" statements in sections 3 to 6 rest
on the channel-set test (93 to 98 overlapping sets) or on single-stimulus tests. The paper itself calls the latter
pseudoreplicated and "descriptive" (lines 256-257, 598). Section 6 nevertheless says "(planned, held)" for model
classes, which used single-stimulus tests (line 241; Supplementary note 2: "Tests in this note are over single stimuli
and descriptive"). *Fix:* apply the channel-level test to every planned prediction quoted in the text (analysis only),
or label each claim with its test and drop "held" where only a test the paper calls descriptive supports it.
(c) The figures use a different inference from the text. The Figure 2 caption reports channel-set tests and "95 %
bootstrap interval of the median over stimuli (2,000 resamples)". The Methods specify 10,000 resamples of channels
(line 436). *Fix:* use the primary test and the channel bootstrap in the captions.
(d) Effective sample size. The channels of a fold share one fit, mixtures share channels, and the four directions
reuse four simulations. For anything that depends on the fitted parameters there are 5 independent fits.
`W_diff_minus_r0_by_fold` exists in the results. Report per-fold signs (5 of 5) next to the channel test, and say
plainly that "all four directions" is not four replications.
(e) For the transfer loss the bootstrap interval [-0.000, +0.017] includes zero while the Wilcoxon test gives
p = 0.004 (line 113; `revision_results.md`). Explain the disagreement (a median bootstrap on 25 discrete values against
a test of the pseudo-median) or report a Hodges-Lehmann interval.

**M4. Comparisons that tell against W-diff, or limit the "difference" claim, are left out.**
(a) Change score. `change_results.md` reports "stimulus-only model minus source activity" at 0.778, 0.788, 0.797 and
0.786. That beats W-diff (0.759, 0.756, 0.830, 0.769) in 3 of 4 directions. Section 4 (lines 190-195) and Figure 4
show only the weaker "target minus source" version (0.672 to 0.751). The non-sensory note does report the analogous
comparison (line 626, "holds in 0 of 4 directions"). Report it for the main study as well.
(b) Lines 126-127 say W-diff "is not ahead of the reduction in any direction (-0.036 to -0.008): the source's
simulated activity adds nothing we could show". From FlyWire right to male right W-diff is significantly *worse*
(-0.036, 21 of 25 channels worse, p = 1e-05; `revision_results.md` R3). Say that adding the source's activity hurts
in one direction.
(c) Synapse-detector pair without calibration (lines 226-231). D3 also failed: from Princeton to Buhmann, W-diff
against no correction is +0.008 (p = 0.06) on the left and -0.007 on the right (`syndet_results.md`). Without
calibration, the wiring correction does not predict the detector change in that direction. Only the D4 outcome is
reported.
(d) Recordings (lines 271-277). The Pacheco plan's second prediction, V1 (the model's between-connectome difference
follows recorded between-fly variability), also failed, with the opposite sign (Spearman -0.580, n = 12). Anatomy
alone reaches +0.308 against the model's +0.366 on the size-controlled "where" test (`pacheco_results.md`). Both
belong in Limits.

**M5. The learned-map comparison is described inconsistently.**
(a) Line 133 says "no learned map gains more than 0.017 over no correction". Table 1 shows best learned maps 0.020,
0.051, 0.040 and 0.027 above no correction (for example FlyWire right -> male right: 0.684 against 0.633). The 0.017
is a median of paired differences (`learners_results.md`); the table shows differences of medians. Say which, in the
sentence.
(b) "Best learned map" is defined three ways. Table 1 uses the best of the widened-grid study, chosen on test stimuli.
Section 2 (lines 136-138) and Figure 6d use the main study's set. Figure 2 shows both. In male right -> FlyWire right
the main study's best map is the global gain, which equals no correction, so "beats the best learned map" there is
the no-correction test again. The same holds in all 16 model-class rows (Supplementary note 2). Fix one definition,
or state the repetition where it happens.
(c) Lines 135-136 concede that a map from source to target activity "has never seen the target units a new channel
drives". The comparison therefore cannot fail in the wiring model's favour by much. That is fine as a demonstration,
but it should not be counted as independent support for the reduction (it appears in the abstract, line 16).

**M6. What "accurate near the input" measures.**
Active units sit within three hops: the planned bin of four or more hops (`analysis_plan_revision.md` R4) never reaches
the 10-active-unit threshold and is silently missing from Table 2 and from `results/revision/results.json`. Most of
the Pearson score across about 2,000 units, about 90 % of them zero in both prediction and target, is set by the
loudest units one hop from the input. There, no correction already scores 0.73 (Table 2). "Fades beyond" (line 14)
rests on 16 to 34 stimuli per direction, and the reduction scores 0.826 at three hops in one direction. Removing the
100 loudest units leaves 32 to 51 of about 178 stimuli with a defined score (Supplementary note 2), so the loud-unit
robustness check is thin. The rate-network model class uses "the steady-state transfer function of the same neuron"
(line 454), which is close to the reduction's own assumption, so its success there is partly circular.
*Fix:* report the score with hop-1 units excluded (all units at two or more hops pooled) for the reduction and W-diff
under the primary test. Report what share of the across-unit variance hop-1 units carry. State that no stimulus
reaches the ≥4-hop bin. Present the rate-network result as a consistency check, not as robustness.

**M7. The third-connectome test does not evaluate the headline.**
The BANC analysis (lines 261-269, Figure 7a) reports W-diff against learned maps. It does not report the reduction,
its transfer loss, or reduction-through-source-wiring, which are exactly what the new title claims to generalise.
These need no new simulation. Without them the paper cannot say whether the reduction's transfer failed in BANC or only
W-diff's lead over learned maps did. Also state that the BANC test needed a FlyWire-derived sign rule that "makes the
three connectomes more alike in signed wiring than their published tables are" (line 268). That tilts the test
toward passing, so its failure weighs more.

## Minor issues

1. Lines 16 and 325-326, and the definition of "share". The synapse-detector share (0.292, 0.408) is
(1 - score)/(1 - male score). Relative to the ceiling it is 0.252 and 0.361 (`syndet_results.md`). The edge-split
shares (line 221) are ceiling-relative. The proofreading share "0.026 and 0.030" (line 207) is 0.000 and 0.001
relative to the ceiling (`recon_results.md`): v630 sits at the trial ceiling, so the non-zero share is trial noise.
Use one definition. With the ceiling-relative one, "a quarter to a third" replaces "a third to two fifths".
2. Line 75: "the figures label it S-forward". None of them does (see M1).
3. Lines 103-106. The within-connectome side comparison (0.814 FlyWire on 1,002 units; 0.762 to 0.767 male on 2,199
units) uses different unit sets from the cross-connectome scores (2,260 and 1,619 units). Correlations over different
unit sets are not directly comparable. Figure 7b, on the 13-channel library, reverses the order (FlyWire 0.736 to
0.750, male 0.784 to 0.795). Restrict both to common units, or say the comparison is indicative.
4. Table 1: add a transfer-loss column. Readers will subtract the medians (FlyWire left -> male left
0.913 - 0.898 = 0.015) and not get the +0.012 in the text, which is a median of per-stimulus differences.
5. Lines 155-159 and 129: "single channels" and "single-channel stimuli" (the earlier test, on stimuli containing one
channel) sit next to "the 25 channels" (the primary test). Rename the earlier one "single-channel-stimulus test"
everywhere.
6. Line 179: "About 50 of some 2,000 analysed units are active per stimulus." I could not find this number in any
result file. It conflicts with Table 2, where the median active units at hops 1 and 2 alone sum to about 80 to 100,
and with R4, where 0.877 to 0.939 of units are zero in both prediction and target, leaving about 100 to 280 non-zero.
Give the source or correct it.
7. Lines 197-200: name the "three planned predictions" (C1 to C3 of `central_change_results.md`). Supplementary note 3
says the reduction's "differences from the wiring correction (+0.002 to +0.018)". The differences of medians in
`central_results.md` are -0.004 to +0.051. State which statistic, and the sign convention.
8. Figure order: Figure 6 is cited (line 206) before Figure 5 (line 242).
9. Line 253 against line 608: the same Spearman score for FlyWire left -> male left is 0.403 (revision study) and
0.397 (metrics study). Reconcile, or say why they differ.
10. Line 255: "The reversal is a property of the ties, not of the prediction." The zeros come from the prediction's
own rectification, and restricting to units non-zero in the prediction conditions on the predictor (post hoc). Tone
this down to "is driven by units tied at zero".
11. Lines 276-277: the 29 to 54 % power was computed for 20 glomeruli; the test had 17
(`recorded_al_results.md`). Say so; the power is lower.
12. Line 381: say what rates the single-channel stimuli use (drawn from 20 to 100 Hz like the mixtures, per
`build_library`).
13. Line 409 is one 70-word sentence that defines the headline predictor. Move the reduction's definition first and
give it its own short paragraph and equation.
14. Supplementary Table 1 and lines 462-463. For `analysis_plan_official_rerun.md` the "frozen in" and "first results"
commits are the same (0765874), and that commit's change to `crossanimal_results.md` records a defect, not the rerun's
results. `scripts/prereg_table.py` uses `git merge-base --is-ancestor`, which is true for the same commit, and takes
the first results document that mentions the plan's name. Require strict precedence, and point to the document that
reports the plan's outcome.
15. `docs/mismatch_results.md` still shows the prebuilt-brain numbers (for example 0.848). Supplementary note 2's
0.853 to 0.917 and 0.639 to 0.733 can be verified only in `results/crossanimal_official_mismatch_*/results.json`.
Regenerate the document.
16. `results/crossanimal_official/results.json` is now byte-identical to `crossanimal_official_sidefix/results.json`.
The "published" column of `sidefix_results.md` can be reproduced only from `results/published_soma_labels/`. Say this
in the data availability section.
17. Side relabelling (lines 366-370) uses agreement with FlyWire's wiring to relabel the male CNS. It raised
no-correction agreement (0.591 to 0.683 before, 0.633 to 0.696 after; `sidefix_results.md`). Mention that the baseline
itself moved, so readers do not compare against old numbers.
18. Line 486: repository address and commit are missing. Required for review.
19. Lines 27 and 293: Muñoz Arias 2026 (arXiv 2611.31644), Peng and Li (repository, "manuscript not located") and Yad
and Nabila 2026 are unreviewed. One of the paper's comparisons (other choices of male weight) rests on them. Mark them
as unreviewed wherever they are used, not only in the reference list.
20. The Figure 2 caption still frames the stimulus-only predictor as a side result ("reported without a prediction,
and W-diff beats it in 0 of 4"). After the revision it is the headline. Rewrite the captions to the new framing.

## Positioning and missing literature

The paper places the reduction against Ostojic and Brunel (2011) and Pospisil et al. (2024). That framing is too thin
for a result that is, at heart, about how well a cell-type threshold-linear mean-field reproduces a sparse spiking
network. Discuss at least:
- Rate and mean-field reductions of spiking networks: Wilson and Cowan (1972); Brunel (2000, J. Comput. Neurosci.);
  linear-response theory of recurrent spiking networks (Trousdale et al. 2012, PLoS Comput. Biol.; Grytskyy et al. 2013,
  Front. Comput. Neurosci.).
- Threshold-linear networks: Hahnloser et al. (2000, Nature); Ahmadian, Rubin and Miller (2013, Neural Comput.). The
  finding that rectification matters (R2) is expected in this regime and should be framed that way.
- Connectome-constrained modelling and its limits: Litwin-Kumar and Turaga (2019, Curr. Opin. Neurobiol.); Kakaria and
  de Bivort (2017, Front. Behav. Neurosci.).
- Comparisons across connectomes of one species (larval left/right and across individuals): Eichler et al. (2017,
  Nature); Gerhard et al. (2017, eLife). These bear on the side-versus-connectome comparison of section 1.
- Alignment of neural population activity across sessions and animals: Gallego et al. (2020, Nat. Neurosci.), next to
  Safaie et al. and Haxby et al.

The intro's "We know of no work that tests ..." (line 55) is fair as stated. The Discussion should say plainly that
the contribution is a validated coarse-graining of one published model across connectome datasets, not a statement
about fly brains. Lines 308-316 go most of the way.

## What a sceptical expert would attack first

1. "Of course it transfers: same neuron model, same reduction" (M2c). The paper concedes this but still leads with it.
2. The headline predictor changed at revision, and most robustness evidence belongs to the previous predictor (M1).
3. The primary test was chosen after a stricter test failed in one direction (M3a).
4. The correlation is dominated by a few dozen loud units one synapse from the input, where no correction is already
   0.73 (M6).
5. Weight calibration and male side relabelling both move the male CNS towards FlyWire using wiring, and the results
   depend on calibration (section 5; M4c; minor 17).
6. The one attempt to generalise (BANC) failed, and was not even evaluated for the headline predictor (M7).

## Number spot-check

Source paths are relative to the repository root. "Yes" means the number in the manuscript equals the one in the source
at the stated precision.

| # | claim (manuscript) | location | source | match |
|---|---|---|---|---|
| 1 | no correction 0.63 to 0.70 / 0.633 to 0.696 | abstract, l.103 | docs/revision_results.md R1; results/revision/results.json | yes |
| 2 | ceiling 0.989 to 0.993 | l.103, Table 1 | results/crossanimal_official/results.json noise_ceiling.new | yes |
| 3 | reduction fitted on target 0.913/0.887/0.893/0.885 | Table 1 | results/revision/results.json S_within_target | yes |
| 4 | reduction across 0.898/0.890/0.906/0.891 | Table 1, l.111 | same | yes |
| 5 | transfer loss -0.015 to +0.012 | l.113 | results/revision/results.json R1a | yes |
| 6 | transfer loss +0.014, significant FL->ML only | l.114-115 | docs/revision_results.md (p = 0.004; ML->FL p = 0.02) | yes |
| 7 | reduction, source wiring 0.618 to 0.698 | l.119 | docs/revision_results.md R1 | yes |
| 8 | R1b +0.197 to +0.254 | l.120 | docs/revision_results.md R1b | yes |
| 9 | linear 0.753 to 0.827; best 0.799 to 0.856 | l.120-121 | results/revision/results.json linear_2, linear_1 | yes |
| 10 | reduction minus linear +0.056 to +0.154 | l.121-122 | docs/revision_results.md R2 | yes |
| 11 | W-diff 0.846 to 0.910; minus no correction +0.170 to +0.232 | l.125-126 | docs/revision_results.md R3 | yes |
| 12 | W-diff minus reduction -0.036 to -0.008 | l.127 | docs/revision_results.md R3 | yes (FR->MR significant, see M4b) |
| 13 | single-channel-stimulus test p = 0.012 ML->FL | l.130 | docs/coarse_results.md tests table | yes |
| 14 | known channels 0.969 to 0.984 | l.133 | docs/baselines_results.md l.88 | yes |
| 15 | no learned map gains more than 0.017 | l.133 | docs/learners_results.md | yes as a median of differences; conflicts with Table 1 (M5a) |
| 16 | W-diff minus best learned +0.162 to +0.206; +0.136 to +0.173 | l.137-138 | docs/revision_results.md R3; docs/learners_results.md | yes |
| 17 | other side of source 0.687 to 0.728; permutation 0.298 to 0.357; target's other side 0.701 to 0.827 | l.143-146 | docs/controls_results.md | yes |
| 18 | shuffle within class and size 0.306 to 0.339; 10 % keeps 0.742 to 0.879 | l.147-149 | docs/shuffle_results.md | yes |
| 19 | input totals keep 0.239 to 0.383; blocks -0.085 to 0.116; p = 0.111 | l.155-157 | docs/coarse_results.md | yes |
| 20 | 2,524 types; +0.128 to +0.153; +0.117 to +0.153; 0.74 to 0.90 | l.161-164 | docs/matching_results.md | yes |
| 21 | Table 2, all 15 ranges | l.175-177 | results/revision/results.json R4.distance.any | yes |
| 22 | about 50 of some 2,000 units active per stimulus | l.179 | not found; conflicts with Table 2 and R4 tie fractions | no |
| 23 | sign right 0.964 to 1.000; top-20 0.600 to 0.750; chance about 0.01 | l.188-190 | docs/revision_results.md R4 | yes |
| 24 | change score 0.756 to 0.830; ceiling 0.971 to 0.977; other side 0.151 to 0.389; other stimuli 0.202 to 0.213; summed input 0.520 to 0.577; one pass 0.632 to 0.712 | l.191-195 | docs/change_results.md | yes |
| 25 | non-sensory no correction 0.784 to 0.806; W-diff 0.838 to 0.885 | l.199 | docs/central_results.md | yes |
| 26 | v630 0.993/0.992; male 0.709/0.659; share 0.026/0.030 | l.205-207 | docs/recon_results.md | yes (ceiling-relative 0.000/0.001, minor 1) |
| 27 | Princeton 0.925/0.848; male 0.693/0.634; share 0.292/0.408 | l.212-214 | docs/syndet_results.md | yes |
| 28 | weights only 0.869 to 1.002; connections only 0.505 to 0.559; +0.011 to +0.069 | l.221-224 | docs/edgesplit_results.md | yes |
| 29 | uncalibrated 0.737/0.640 against 0.697/0.642 | l.227 | docs/syndet_results.md secondary | yes |
| 30 | calibration 0.5583 over 6,949 types, IQR 0.42 to 0.70 | l.229, l.365 | results/crossanimal_official/results.json calibration | yes |
| 31 | 45 and 23 of 180 excluded at 1.4 times | l.234-235 | docs/calib_results.md | yes |
| 32 | 763 connections; no spike count changed | l.246-247 | docs/official_rerun_results.md | yes |
| 33 | 132 types (127 ascending); 22 still flipped; 75 BANC types | l.247, 295, 368 | docs/sidefix_results.md; results/sideflip_banc/results.json | yes |
| 34 | Spearman 0.403 against 0.464; tied 0.877 to 0.939; non-zero 0.442 to 0.579 against 0.279 to 0.390 | l.253-255 | docs/revision_results.md | yes (0.397 in Supp. note 2, minor 9) |
| 35 | Pacheco 33 flies, 36 neuropils, +0.514, +0.366, p = 0.015 | l.273-274 | docs/pacheco_results.md; results/pacheco/results.json; docs/recorded_activity_datasets.md | yes |
| 36 | AL 69 flies, 17 glomeruli, 0.352, p = 0.083, power 29 to 54 % | l.275-277 | docs/recorded_al_results.md | yes (power is for 20 glomeruli) |
| 37 | stimulation 0.255 to 0.407; -0.013 to +0.019 | l.280-281 | docs/xstim_results.md | yes |
| 38 | olfactory table, rows 100 Hz and 25 Hz | l.642-644 | docs/modalities_olfactory_results.md | yes |
| 39 | mismatch A 0.853 to 0.917; B 0.639 to 0.733 against 0.429 to 0.518; 41 and 26 | Supp. note 2 | results/crossanimal_official_mismatch_{A,B}/results.json | yes (docs/mismatch_results.md stale) |
| 40 | non-sensory: 204 stimuli; 37 of 40; 2,107/2,127 units; +0.045 to +0.069; +0.042 to +0.061; +0.128 to +0.207; change 0.628 to 0.755; 0.119 to 0.207; +0.465 to +0.487; reduction 0.834 to 0.853 | Supp. note 3 | results/central/library.json; docs/central_results.md; docs/central_change_results.md | yes |
| 41 | rate network on 15 of 26 channels | Supp. note 2 | results/modelclass_rate/library.json | yes |
| 42 | ridge clipping 0.435 to 0.614 -> 0.551 to 0.642; Fig. 4e -2.02 to -1.21 | Supp. note 1; Fig. 4 caption | docs/learners_results.md; docs/shuffle_results.md | yes |

40 of 42 match exactly. One (row 22) has no source and conflicts with other numbers. One (row 15) matches its source
but is stated in a way that contradicts Table 1.

## Ranked fixes

1. Repeat the analysis-only controls for the reduction, or rescope every claim to the predictor it was tested on;
   redraw Figure 1 and add the within-target and source-wiring rows to Figure 2 (M1).
2. Retitle around what is non-trivial. Replace "no measurable loss" with "at most 0.015" and "two parameters" with
   "three fitted scalars" (M2).
3. Disclose that the channel-level test became primary at revision; apply it to every quoted planned prediction or
   label the test used; use it in the figure captions; report both channel aggregations and per-fold signs (M3).
4. Report the omitted adverse comparisons: the change score of the reduction minus source activity, W-diff
   significantly behind the reduction in FR->MR, D3 failing without calibration, Pacheco V1 and anatomy alone (M4).
5. Evaluate the reduction and its transfer loss on the existing BANC simulations (M7).
6. Fix the learned-map description: one definition of "best", difference of medians against median difference, and
   note where the best map equals no correction (M5).
7. Add the hop analysis excluding hop-1 units; state the missing ≥4-hop bin; reframe the rate network as a
   consistency check (M6).
8. Harmonise "share of shortfall" definitions and the resulting abstract wording (minor 1).
9. Correct or source "about 50 of some 2,000 units" (minor 6); reconcile 0.403 and 0.397 (minor 9); figure order
   (minor 8).
10. Repository hygiene: preregistration-table strictness, stale `mismatch_results.md`, the overwritten published
    results file, the repository address (minor 14 to 16, 18).
11. Add the missing literature on mean-field, linear-response and threshold-linear reductions, and on cross-individual
    connectome comparison.
