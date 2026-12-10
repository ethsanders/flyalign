# Analysis plan, revision 3: the permutation null for every cited prediction, an equivalence test for the transfer loss, and a master verdict table

**FROZEN 2026-12-09.** Committed alone, before any number below was computed. Analysis only: no simulation, no refit
that changes a prediction. Answers major issues 3 and 4 of the referee report of 2026-12-09
(`docs/review_cold_2026-12-09b.md`).

## Question

1. The channel-level test (median over channels of the per-channel mean difference, two-sided Wilcoxon over channels,
   p < 0.01) can pass on data with the target's responses reassigned to other stimuli (nerve-cord dry run). The
   within-fold stimulus-permutation null of `docs/analysis_plan_revision2_null.md` was applied only to six or seven
   headline comparisons per pair. Which of the other planned predictions that the manuscript cites still hold when the
   same null is applied to them?
2. "Transfer loss below 0.03" is an equivalence claim judged on a point estimate. Does it hold as an equivalence test?
3. For every planned prediction the manuscript cites: what is its verdict under the original planned test, the
   channel-level test, the permutation null and the equivalence test, and in how many directions does it hold?

Nothing here rewrites an earlier verdict. The new verdicts are reported next to the old ones.

## Source list: the cited planned predictions

Manuscript at commit 1c3b85a (`docs/manuscript.md`). `grep -n "(planned" docs/manuscript.md` returns 23 lines: 117, 126,
133, 135, 139, 149, 160, 163, 170, 210, 224, 233, 241, 242, 243, 245, 259, 268, 271, 340, 369, 724, 725. The grep
finds no line in section 7 (nerve cord) or section 8 (hemibrain), whose planned verdicts are written as "All eight
planned predictions held" (line 293) and "all as planned" (lines 316 to 318). Because task (a) names those two pairs,
the table adds every sentence of Results sections 1 to 8 that states the verdict of a planned prediction without the
parenthesis: lines 171 (coarse, failed), 180 (matching), 182 to 188 (the controls repeated for the reduction), 212
(hops), 220 (change score), 225 (non-sensory channels), 293 (nerve cord), 316 to 319 and 324 (hemibrain). Lines 725 to
727 (two failed predictions of the first learner study) are in the same paragraph as line 724 and are added. Planned
verdicts in Limits other than lines 340 and 369 (vision, recordings) are not in the table.

| row | lines | cited claim (short) | plan; prediction ids | result file | how the null is obtained |
|---|---|---|---|---|---|
| M1 | 117 | the connectomes differ more than the two sides of either | `analysis_plan_revision.md` T1 | `results/revision/results.json` | not a paired test (different unit sets): null not applicable |
| M2 | 126 | transfer loss below 0.03 | revision R1a | `results/revision/results.json` | threshold criterion: equivalence test (part B) instead |
| M3 | 133 | reduction, target wiring beats source wiring | revision R1b | same | engine G, stage `revision` |
| M4 | 135 | reduction beats its linear version | revision R2 | same | G, `revision` |
| M5 | 139 | W-diff beats no correction | revision (K0 of rv_analyze) | same | G, `revision` |
| M6 | 149 | learned maps gain little on new channels (widened grids, 4x data) | `analysis_plan_learners.md` L1, L2, L3 | `results/learners/pair_*.json` | G, `learners` for L1, L2; L3 is a ratio threshold: not applicable |
| M7 | 160 | target wiring beats the source's other side and the restricted permutation | `analysis_plan_controls.md` K1a, K1b | `results/controls/results.json` | G, `controls` |
| M8 | 163 | the true wiring beats every shuffle; shuffled keeps less than half | `analysis_plan_shuffle.md` H1, H2 | `results/shuffle/results.json` | G, `shuffle` for H1; H2 threshold: not applicable |
| M9 | 170 to 172 | coarse corrections keep less than half (held); full wiring beats both (failed) | `analysis_plan_coarse.md` G2, G1 | `results/coarse/results.json` | G, `coarse` for G1; G2 threshold: not applicable |
| M10 | 180 | the reliably matched types keep the result | `analysis_plan_matching.md` MT1, MT2, MT3 | `results/matching/results.json` | G, `matching` for MT1, MT2; MT3 ratio: not applicable |
| M11 | 182 to 188 | the controls repeated for the reduction hold | `analysis_plan_revision2_controls.md` Q* | `results/revision2_controls/` | G, stages `r2c_*` (level comparisons); change scores of the reduction: not recovered |
| M12 | 208 to 210 | units without direct input: W-diff beats no correction and the best learned map | controls K4 | `results/controls/results.json` | G, `controls` |
| M13 | 212 | hops >= 2: the reduction (H1) and W-diff (H2) beat no correction | `analysis_plan_revision2_stats.md` H1, H2 | `results/revision2_stats/results.json` (part4) | unit set depends on the stimulus: not recovered |
| M14 | 217 to 221 | change score: above zero, needs the target's wiring, specific to the stimulus | `analysis_plan_change.md` C1, C2, C3 | `results/change/results.json` | engine C for C1, C2; C3 is itself a reassignment test: not applicable |
| M15 | 224 to 226 | non-sensory channels: three planned predictions held | `analysis_plan_central.md` Z0, Z1, Z2 | `results/central/` | G, `central` for Z0, Z1; C for Z2 (C1, C2 parts) |
| M16 | 233 | v630 predicts v783 better than the male CNS does | `analysis_plan_recon.md` R1 | `results/recon/results.json` | G, `recon` |
| M17 | 241 | a detector change moves activity less than a connectome change | `analysis_plan_syndet.md` D1 | `results/syndet/results.json` | G, `syndet` |
| M18 | 242 | W-diff predicts what the detector change does | syndet D3 | same | G, `syndet` |
| M19 | 243 | with the Princeton build the main result holds | syndet D4 | same | G, `syndet` |
| M20 | 245 to 251 | hybrids (descriptive); W-diff predicts each half | `analysis_plan_edgesplit.md` | `results/edgesplit/results.json` | G, `edgesplit` |
| M21 | 259 to 260 | W-diff beats no correction across the calibration sweep, informed and nominal | `analysis_plan_calib.md` C1, C2 | `results/calib/` | G, `calib` |
| M22 | 268 | in every model class W-diff beats no correction and the learned maps | `analysis_plan_modelclass.md` MC1, MC2 | `results/modelclass_*/results.json` | G, `modelclass` |
| M23 | 271 | five further libraries: same result | `analysis_plan_replib.md` N1, N2 | `results/replib/` | G, `replib` |
| M24 | 293 | nerve cord: all eight planned predictions held | `analysis_plan_vnc.md` V1 to V8 | `results/vnc/results.json` | G, `vnc` for V1, V2, V4, V5, V8; C for V6, V7; V3: equivalence test |
| M25 | 316 to 319 | hemibrain: W-diff beats no correction and the best learned map, needs the target's wiring, predicts the change; transfer loss failed in one direction | `analysis_plan_hemibrain.md` Z0a, Z0b, Z1a, Z1b, R1a, R1b, C1, C2a, C2b, C3 | `results/hemibrain/analysis/results.json` | G, `hemibrain` for Z and R1b; C for C1, C2a, C2b; R1a: equivalence test; C3 not applicable |
| M26 | 324 | hemibrain: the planned dry check of the change score failed | hemibrain, checks | `results/hemibrain/analysis_dry` | a check, not a prediction: reported as cited |
| M27 | 340 to 343 | BANC library: the reduction with the target's wiring beats the source's; transfer loss over threshold in one direction per BANC pair | revision2_stats B-R1a, B-R1b | `results/revision2_stats/results.json` (part3) | BANC is outside the three pairs: null not computed; equivalence test reported for B-R1a |
| M28 | 369 | stimulation (descriptive) | `analysis_plan_xstim.md` X1 to X3 | `results/xstim` | not a score of a prediction against a target: not applicable |
| M29 | 724 | first learner study: W-diff ahead of the best learner at 1x and 4x | `analysis_plan_baselines.md` B1 (best learner), B3 | `results/baselines/pair_*.json` | G, `baselines` |
| M30 | 725 | the hybrid stays behind W-diff | baselines B4 | same | G, `baselines` |
| M31 | 725 to 727 | failed: no learner beats no correction (B2); W-diff beats every learner at every size (B1) | baselines B2, B1 | same | B2 is a prediction of no gain: not applicable; B1 G, `baselines` |

## Part A. The within-fold permutation null, extended

**Rule, seeds and draw: those of `docs/analysis_plan_revision2_null.md`, unchanged.** Predictions and fits are held
fixed (nothing is refitted, the best learned map is the one chosen on the real scores). Within each test fold the
target's simulated responses (both trials) are reassigned among the analysed stimuli of that fold by a uniform random
permutation; every per-stimulus score of a comparison is recomputed against the reassigned target, the per-stimulus
difference is formed, and the channel median is computed as the original channel-level test (aggregation (a):
per-channel mean over all analysed stimuli containing the channel, median over channels). 1,000 permutations per
direction. Generator: `numpy.random.default_rng([20261209, i])`, permutations drawn in the order permutation, then fold
ascending, exactly as `scripts/r2n_null.py`; i is the index of the direction in the pair's primary order (brain pair:
FlyWire left to male left, FlyWire right to male right, male left to FlyWire left, male right to FlyWire right; nerve
cord: as `r2n_null.py`; hemibrain: the `PRIMARY` order of `scripts/hb_analyze.py`). Other directions (other pairs in
the hemibrain study, sides of the reconstruction and detector pairs, learner pairs, a direction label not in a primary
list) use i = 1000 + (CRC-32 of the direction label) mod 1,000,000. The same permutation is used for every comparison
of a direction within one analysis run. If the scores of a comparison in a fold cover only part of that fold's
analysed stimuli, those stimuli are permuted among themselves with `default_rng([20261209, i, fold, n])` (reported).

**A comparison holds under the null** in a direction (or seed, multiplier, variant) when its real channel median is
positive, its channel-level Wilcoxon p < 0.01, and the real channel median is above the 99th percentile of the null
channel medians. **A prediction holds under the null** when this holds in every case its plan requires (all four
directions; every seed, level, multiplier or class it names). Reported for every comparison: real channel median and
p, null median, 95th and 99th percentiles, permutation p = (1 + #{null >= real}) / 1,001, and the null-subtracted effect
(real median minus null median; review issue 4(i)).

Predictions whose planned outcome is "no difference" or "less than a fraction" (H2, G2, MT3, L3, B2, R1a) and the
specificity test C3 (itself a comparison against other stimuli of the fold) are not tested against the null: marked
"not applicable".

**Descriptive extra (as in the revision-2 addendum).** The channel-disjoint null: each analysed stimulus is scored
against the target response of a stimulus drawn uniformly (with replacement) from the analysed stimuli of its fold
that share no channel with it; seed 20261210, same generator indexing. Where a stimulus has no such partner in its fold,
the disjoint null is not computed for that comparison (the engines below hold within-fold scores only). Reported, not
used for a verdict.

### Engine G (generic): level scores of every planned test, recomputed by the original code

Every level score in the original analyses is `flyalign.translate.primary(P, Ytr)` (Pearson correlation of a
prediction with each target trial, averaged over trials), called per test fold. The original analysis scripts are
rerun unchanged with a capture hook (`scripts/r3_hook/`): it keeps the revision-2 capture of the per-stimulus
difference vector behind every Wilcoxon test (`scripts/r2s_hook/`), and in addition records, for each call of
`primary` made from an analysis script on a test fold, the stimuli scored, the predictor name and the full matrix of
scores of every prediction of the fold against every target response of the fold (the diagonal is the real score). A
captured difference vector is **recovered** when, in each fold, it equals the difference of the scores of two
recorded calls on the same target (or one call, for a score tested against zero) to 1e-9. Its null is then read off
the recorded matrices, with the permutations above. A vector that does not decompose this way (change scores,
metrics other than `primary`, scores on stimulus-dependent unit sets) is listed as not recovered.

Stages (the commands of `scripts/r2s_capture.sh`, plus the nerve cord, the hemibrain and the controls repeated for
the reduction): `revision`, `controls`, `shuffle`, `coarse`, `matching`, `change`, `central`, `recon`, `syndet`,
`edgesplit`, `calib`, `modelclass`, `replib`, `learners`, `baselines`, `vnc` (`scripts/vnc_analyze.py`), `hemibrain`
(`scripts/hb_analyze.py`), `r2c_main`, `r2c_replib`, `r2c_calib`, `r2c_modelclass`, `r2c_central`, `r2c_syndet`
(`scripts/r2c_analyze.py --study ...`), and `vision` (`scripts/vision_analyze.py`, for the equivalence test only). The
result files the reruns rewrite are compared with the committed ones and then restored; they are not committed.

### Engine C (change score): explicit, as `scripts/r2n_null.py`

The change score (partial correlation given the source) residualises the target on the source trial of the stimulus
being predicted, so it cannot be read off engine G. Engine C follows `r2n_null.py` (same loading, folds, units, fits,
residualisation, permutations): for each fold it computes the change score of every predicted change of the fold
against the residualised target of every stimulus of the fold, then applies the permutations. Comparisons: C1, the
W-diff change score (tested against zero); C2, the change score with the target's wiring minus with the source's other
side. Pairs: brain (`results/crossanimal_official`), non-sensory channels (`results/central`), nerve cord
(`results/vnc`), hemibrain (`results/hemibrain`, where C2 is C2a, restricted permutation, and C2b, the third animal's
wiring, as `hb_analyze.py`).

### Validity checks (a comparison or engine that fails is reported as such and not interpreted)

1. Identity permutation: every recovered or recomputed per-stimulus score is reproduced to 1e-9.
2. Real channel medians reproduce the channel-level medians already reported: `results/revision2_stats/results.json`
   part 1 (a) for the brain-pair studies, `results/vnc/results.json` and `results/hemibrain/analysis/results.json`
   channel-level tests, to 1e-4.
3. Same permutations: for the headline comparisons of the brain and nerve-cord pairs (R1b, W-diff minus no
   correction, W-diff minus the best learned map, the reduction minus linear_2, the reduction minus no correction), the
   null medians and 99th percentiles of engine G, and for C2 of engine C, reproduce `results/revision2_stats/null_brain.json`
   and `null_vnc.json` to 1e-4.

## Part B. Transfer loss as an equivalence test

Stated before computing. For each pair and direction, the per-stimulus transfer loss is the reduction fitted on the
target minus the reduction fitted on the source, both scored on the target (the vector behind the original
channel-level test of the loss). Its channel values are the per-channel means over all analysed stimuli containing the
channel (aggregation (a)). **Two one-sided tests** over the channel values, margin 0.03, alpha 0.01 each: one-sample t
tests of H01: mean <= -0.03 against mean > -0.03, and H02: mean >= +0.03 against mean < +0.03. **Equivalence is shown
in a direction when both p < 0.01** (equivalently, the 98 % t interval of the channel mean lies inside (-0.03, +0.03)).
It holds for a pair when it holds in all four directions. Reported with it: the channel mean, the 98 % interval, both
p values, and descriptively the same two one-sided tests by Wilcoxon signed-rank on the shifted channel values and the
upper 95 % bound of the channel-bootstrap interval of the median (as the referee suggested).

Pairs and directions: brain (four primary directions, `revision` stage), nerve cord (four, `vnc`), hemibrain (four
primary, `hemibrain`); reported in the same table but not part of the three pairs: the three pairs of the BANC library
(per-stimulus scores of `results/revision2_stats/explicit_banc_*.npz`, aggregated over that library's channels) and the
vision pair (`vision` stage), where the loss vector is recovered.

## Part C. The master verdict table

One row per prediction of the source list (each row of the table above split into its named predictions). Columns:

- **original planned test**: the verdict by the test the plan fixed (channel sets, single stimuli, single channels,
  or the channel-level test for plans frozen after 2026-12-08), from the study's result file (via
  `results/revision2_stats/results.json` part 1 where it re-reads them);
- **channel-level test**: the verdict by the channel-level test (a), from revision-2 part 1, or the study's own
  channel-level test (nerve cord, hemibrain, revision-2 plans);
- **permutation null**: the verdict by the rule of part A, "not applicable" or "not recovered" as listed;
- **equivalence** (transfer-loss rows only): part B;
- **directions holding**: cases holding of cases required, under each test.

A cited claim **changes verdict** when any of the new columns differs from the original planned verdict. The report
lists every such claim plainly, and every cited prediction left without a null ("not recovered" or "not
applicable"), which by review issue 4 is to be called descriptive.

## Outputs

- `scripts/r3_hook/sitecustomize.py`, `scripts/r3_capture.sh` -> `results/revision3/capture/<stage>/` (cluster only;
  large, not committed);
- `scripts/r3_null.py` -> `results/revision3/null_generic.json` (engine G, part B);
- `scripts/r3_change_null.py` -> `results/revision3/null_change_<pair>.json` (engine C);
- `scripts/r3_report.py` -> `docs/revision3_results.md` (master table, null results, equivalence results, list of
  changed verdicts). Every number in the report is generated from these JSON files.

## Compute

<cluster-login-host> only, Slurm on `nvidia-l40s` (CPU, no GPU), in a separate working copy `~/fa_R3` on this branch; a hard
`timeout` on every remote command and a `-t` limit on every job; nothing heavy on the login node.

## What would make part of this untestable

A stage that fails to rerun or whose rerun does not reproduce its committed result file; a validity check above that
fails. Each is reported for the rows it affects; no row is dropped.
