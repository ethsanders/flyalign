> **Superseded.** This is an earlier draft, kept as a record. The paper is [`docs/manuscript.md`](manuscript.md); where the two differ, the manuscript is the current text.

# A cell-type reduction of a whole-brain fly model transfers between connectomes and predicts where their simulated responses differ


Ethan Sanders, School of Electrical and Computer Engineering, Georgia Institute of Technology, Atlanta, GA, USA

First full draft, 2026-12-03; the learned-map and stimulus-library analyses (now section 2 with Supplementary note
2, and section 5 with Supplementary note 5), Table 1 and the abstract updated 2026-12-04 from the widened-grid
and five-library studies; later on 2026-12-04, the olfactory section rewritten, the shuffle control (now section 3
and Supplementary note 3) added and
the rewrites listed under "Checks outstanding" carried out; then the change score (now section 4) added, the abstract,
introduction and discussion revised around the shuffle control and the change score, tests over single channels put
first in section 2, and the olfactory detail moved to Supplementary note 1; then the non-sensory-drive study (now
section 5 with Supplementary note 6) added, and the
corrections of a further audit made (item 9 under "Checks outstanding"); on 2026-12-06 the coarse corrections (now
section 3) carried into the abstract, introduction, Discussion and Limits (item 10); later on 2026-12-06 the title
reworded as the coarse plan requires, the abstract rewritten for a reader new to the project, and the corrections
of item 11 made. Later on 2026-12-06 the Results were regrouped from seventeen sections into six, with the detail
of several analyses moved to Supplementary notes 2 to 6 and the olfactory section merged into Supplementary note
1; section numbers in this note and under "Checks outstanding" are the new ones. Not for circulation. Built from `docs/claim.md` and
`docs/paper_skeleton.md`; every number is copied from the results document named in the comment under its
paragraph. `[CHECK: ...]` marks a number or statement that no results document supplies or on which two documents
differ.

On 2026-12-06 the left/right labels of 127 ascending-neuron types in the male connectome were found to be
opposite to FlyWire's (`docs/sidefix_results.md`); all analyses were rerun with the labels exchanged under a plan
frozen beforehand, and the numbers here are the rerun's. Every planned outcome is unchanged except one in the
stimulation study (Limits), where the prediction that stimulation beats all three controls now holds in 2 of 4 directions
instead of 0 of 4.

On 2026-12-08, after a cold review (`docs/review_cold_2026-12-08.md`), the revision analyses of
`docs/analysis_plan_revision.md` (results: `docs/revision_results.md`) and the synapse-detector split of
`docs/analysis_plan_edgesplit.md` (results: `docs/edgesplit_results.md`) were run. All planned predictions held, and
by the framing rule fixed in the revision plan the paper is now framed around the stimulus-only model (renamed "the
reduction"): fitted on one connectome it transfers to the other with no measurable loss, and the target's wiring is
what makes its prediction right. `docs/manuscript.md` was rewritten accordingly and is now the primary text; its new
numbers are traced to those two generated reports, which `scripts/check_manuscript_numbers.py` reads together with
this draft. The title and abstract below are the manuscript's; the body of this draft keeps the earlier framing and
the full detail.

## Abstract

Whole-brain models built on one connectome are now rerun on others, but it is unclear how much of a result depends on
which connectome was used. We ran FlyWire (female) and the male CNS through the same leaky integrate-and-fire model
(Shiu et al. 2024) and stimulated 25 touch and taste channels. Matched cell types respond differently: the two
connectomes' responses correlate at 0.63 to 0.70, against 0.99 between repeated trials. A threshold-linear reduction at
the level of cell types, with two parameters fitted on one connectome, transfers to the other with no measurable loss.
Given the other connectome's wiring it predicts that connectome's response on held-out channels (0.89 to 0.91) and the
difference between the two; given the first connectome's own wiring it does no better than assuming no difference.
The prediction needs the right cell-type wiring, is accurate one and two synapses from the input and fades beyond,
and picks out the cell types that change most. Changing only the synapse detector on the same neurons produces up to
two fifths of the between-connectome difference, and as much as a change of connectome if weights are not calibrated. Maps learned from paired
activity do not generalise to new channels. All activity is simulated; sex, individual and reconstruction are
confounded in the one pair tested, and tests with a third connectome and against recorded activity did not pass.

## Introduction

Electron-microscopy connectomes of the adult *Drosophila* brain now exist for several flies: FlyWire, a female brain
(Dorkenwald et al. 2024; Schlegel et al. 2024), the male CNS (Berg et al. 2026) and BANC, a female brain and nerve
cord (Bates, Phelps et al. 2026). A whole-brain leaky integrate-and-fire model built on FlyWire, with signs taken
from predicted transmitters and one free parameter, predicted the outcome of feeding and grooming experiments
(Shiu et al. 2024). The same model has since been run on other connectomes, in a preprint (Muñoz Arias 2026) and in
several public repositories.

Run through one model, two connectomes respond differently to the same stimulus. This paper asks one question about
that difference: can it be predicted from the difference in wiring at the level of cell types, for stimuli that
were not used to fit anything? The answer says how much of the model's between-connectome variation a coarse
description of the wiring carries, and which checks such a statement needs before it is relied on.

The question matters for anyone who runs a model on more than one connectome. Simulations built on FlyWire are
now used to propose circuit mechanisms and to choose neurons for experiments (Shiu et al. 2024), and each new
connectome invites the question of whether such a result carries over. Rerunning every study on every connectome
is possible but says nothing about why results differ. A prediction from wiring does: where it succeeds, a
difference between two connectome models is accounted for by the wiring at the level of cell types, and how a
result found in one should change in the other can be estimated from the wiring before it is rerun; where it
fails, the difference lies in
something the cell-type description leaves out, such as recurrence, reconstruction method or model parameters.
The same question will matter more when connectomes of several individuals of one sex exist and the variation
between flies, rather than between datasets, can be asked about. This paper cannot answer that question, for the
reasons below, but it builds and tests the comparisons it will need.

The question is about connectome datasets, not about individual flies. FlyWire and the male CNS differ in animal,
sex, imaging method, segmentation and synapse detection at once. Earlier work states this limit in its own words
(Muñoz Arias 2026; the protocol of Peng and Li) and shows that reconstruction choices alone change wiring by an
amount comparable to the smallest difference between flies in one circuit (Yad and Nabila 2026). Schlegel et al.
(2024) estimate that differences in edge weight of up to about 30 % may be technical noise. We
therefore write "connectomes" throughout, and we test two reconstruction-only pairs directly.

Four things here are not new. Running two connectomes through the Shiu et al. model has been done (Muñoz Arias
2026, who compares the two at the level of outcomes; several repositories). Rescaling one connectome model using
synapse counts of matched neurons in another has been done in an unreviewed repository whose manuscript we could
not obtain (Peng and Li); that work reports that much of its gain remains when the matches are shuffled, which
makes the same control necessary here. That reconstruction choices change model behaviour has been shown for trained
compass-circuit models, whose parameters do not carry between connectomes (Yad and Nabila 2026). In the antennal
lobe, wiring variation has been related to functional variation through a model before (Tobin et al. 2017; Churgin
et al. 2025). The closest work we know compares two connectome models by outcome (Muñoz Arias 2026) or rescales
one by the other's synapse counts (Peng and Li). In a limited search we found none that predicts one connectome
model's stimulus-specific activity from another's, or that compares such a prediction with maps learned from
paired activity. The search was one session and one full read of the three closest works; it was not a
systematic review, and such work may exist.

What this paper adds is a test on whole-population activity patterns with stimulus channels held out from fitting,
a comparison with maps learned from activity, controls on which wiring the prediction needs, two
reconstruction-only pairs, a sensitivity analysis of the one calibration parameter, and the negative results. One
of our findings has a known precedent: a map learned on a narrow stimulus set does not carry to other stimuli in
human imaging either (Haxby et al. 2011), so the weak generalisation of learned maps here is an expected effect of
a narrow training set and not a general statement about learned alignment.

In outline, the results are these. The wiring model predicts the second connectome's response on unseen channels
well above the assumption that matched cell types respond alike (sections 1 and 2), where learned maps gain little
(section 2). Three later analyses test whether that is a prediction of the difference, whether it uses the
specific wiring, and how much of it coarse properties of the wiring carry. Because the two connectomes' responses are already correlated, a high score on the whole response
does not show that the difference was predicted; scored on the change alone, with the source's activity regressed
out, the wiring model still predicts it, needs the target's wiring to do so, and is specific to the stimulus
(section 4). Because a correction of this kind could act through coarse normalisation, we shuffled which cell
type is which in the wiring given to the model; the gain is lost, also when the shuffle keeps cell class and size
(section 3). Corrections built only from coarse properties of the target keep less than half of the gain in every
direction, but rescaling to the target's input per cell type keeps 0.239 to 0.383 of it, and the planned prediction
that the full wiring beats both coarse corrections in all four directions failed in one (section 3). The same
analyses set the limits of the result. The source's simulated activity is not needed
(sections 2 and 4). A difference in summed synaptic input with no fitted parameter scores 0.520 to 0.577 on the
change where the full model scores 0.756 to 0.830, so much of what is predicted is a shallow consequence of the
wiring difference. With 37 non-sensory cell types driven in place of sensory neurons the predictions hold again, with a
gain over no correction of +0.047 to +0.071, about a third of the gain under sensory drive; forced firing of
these types is not a physiological stimulus, and they are one draw of 40 (section 5). The result depends
on a weight calibration (sections 5 and 6), it did not pass with a third connectome, and a comparison with
recorded auditory activity did not pass (Limits).

Two cautions frame everything below. A connectome often does not substantially constrain a recurrent network's dynamics when cell parameters
are unknown, unless some of its neurons are also recorded (Beiran and Litwin-Kumar 2025), and measured signal propagation in *C. elegans* departs from predictions
based on anatomy (Randi et al. 2023). The prediction studied here works in a setting where both connectomes share
one known neuron model. Every analysis followed a plan written and committed before the simulation or analysis it
describes; exploratory and post hoc analyses are labelled where they appear.

<!-- sources: related_work.md (sections A, B, C, D and "What this means for the claim"); related_work_closest.md (all three works; "What should change in how the claim is worded"); claim.md (Prior work); analysis_plan_shuffle.md (why: Peng and Li); change_results.md (change scores table), shuffle_results.md (H2) and coarse_results.md (outcome table: G1, G2 with fractions kept) for the outline paragraph -->

## Results

Notation used below. **r0**: the other connectome's activity, matched by cell type, with no correction. **W-diff**:
the wiring correction, r0 plus the difference between a cell-type-level forward model run through the target's
wiring and through the source's. **W-forward**: the forward model through the target's wiring alone. **S-forward**:
the same forward model driven by the nominal stimulus instead of the source's activity. Scores are Pearson
correlations across cell-type units between a prediction and the target's response, medians over stimuli. A
"direction" is a source and a target; the four primary directions are FlyWire left to male left, FlyWire right to
male right, and the two reverses, where left and right name the stimulated side. Unless stated otherwise a test is
a Wilcoxon signed-rank test over distinct channel sets (where a test over single channels exists it is given
first; see Methods, Statistics), a comparison "holds" in a direction when the median
difference is positive with p < 0.01, and a prediction holds when its comparison holds in all four primary
directions. The four directions reuse four simulations of one pair of connectomes and are not independent.

Some studies were planned before the test over channel sets was adopted, and their verdicts rest on a Wilcoxon
test over single stimuli, as their plans fixed: the secondary directions of section 2, the first learned-map study
(Supplementary note 2), the model-class, mismatched-model and metric studies (section 5 and Supplementary note 4),
and the three-connectome and stimulation studies under Limits. A test over single stimuli counts rate variants of
one channel set as independent, so its p-values are descriptive only. Each of these places says so, and the
verdicts are reported as their plans defined them.

Table 1. The main study on stimulus channels not used in fitting (25 touch and taste channels, 180 stimuli).

| source -> target | units | ceiling | r0 | best learned map | W-diff | W-forward | S-forward | W-diff, source's other side | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | 2260 | 0.993 | 0.691 | 0.711 (reduced-rank ridge, widened grid, clipped) | 0.881 | 0.880 | 0.898 | 0.687 | +0.155 | +0.139 |
| FlyWire right -> male right | 1619 | 0.989 | 0.633 | 0.684 (ridge, clipped) | 0.846 | 0.861 | 0.890 | 0.696 | +0.172 | +0.157 |
| male left -> FlyWire left | 2260 | 0.993 | 0.696 | 0.736 (ridge, widened grid, clipped) | 0.910 | 0.899 | 0.906 | 0.728 | +0.163 | +0.136 |
| male right -> FlyWire right | 1619 | 0.991 | 0.635 | 0.662 (gain per unit) | 0.878 | 0.887 | 0.891 | 0.693 | +0.195 | +0.173 |

The last two columns are medians over channel sets; all eight have p of 2e-12 or smaller. "Best learned map" is
the best, by its median on the test stimuli, of the learned maps that use activity alone in the widened-grid study
(section 2 and Supplementary note 2: five learners, each with its original grid, with clipped predictions, and
with a widened grid, and the main study's three). The hybrid that takes its inputs from the target's wiring is not
among them, as that study's plan fixed; in the fourth direction it scores higher than they do, 0.679, and W-diff
is ahead of it by +0.167. Against the best of the main study's own learned maps the last column reads +0.145,
+0.165, +0.150 and +0.195.

Bootstrap 95 % intervals of these medians (descriptive; 10,000 resamples over channel sets; `scripts/xa_headline_ci.py`):
W-diff minus r0 0.133 to 0.178, 0.164 to 0.198, 0.143 to 0.186 and 0.174 to 0.237 in the order of the table; W-diff minus
the main study's best learned map 0.128 to 0.172, 0.143 to 0.176, 0.130 to 0.167 and 0.174 to 0.237. Over the 21 to 23
single channels, the lower ends against r0 are 0.048 to 0.135.

<!-- sources: controls_results.md (medians table; K0 and K1 table); learners_results.md (x1: "W-diff against the best learned map" table, medians, differences and p-values); results/crossanimal_official/results.json (across_primary noise_ceiling.new) -->

### 1. Two connectomes in one model respond differently to the same stimuli

FlyWire v783 and the male CNS (brain only, weights calibrated as described in Methods) were each stimulated on the
left and on the right with the same 180 stimuli built from 25 touch and taste channels. With cell types matched and
no correction, one connectome's response predicts the other's at 0.691, 0.633, 0.696 and 0.635 in the four primary
directions, where the target's two trials agree with each other at 0.989 to 0.993. Between the two sides of one
connectome the same score is 0.814 in FlyWire and 0.762 to 0.767 in the male CNS, so the two connectomes differ
from each other more than the two halves of either do (planned prediction P1, held). This is Figure 1.

This shows that there is a difference to predict. It does not say what the difference is a difference of: animal,
sex, imaging and reconstruction all change together between the two datasets (section 6 takes up
reconstruction).

<!-- sources: results/crossanimal_official/results.json (across_primary noise_ceiling.new and new_channels r0_anatomical medians; within_animal new_channels r0_anatomical medians); official_rerun_results.md (R2 table, P1) -->

### 2. A wiring model fitted on one connectome predicts the other on unseen channels; maps learned from paired activity do not

The wiring correction uses the source's activity, the cell-type-level wiring of both connectomes and a
threshold-linear transfer function with two parameters fitted on the source alone. It uses no activity of the
target. Tested on channels that were in no fitting stimulus, it scores 0.881, 0.846, 0.910 and 0.878 (Table 1,
Figure 2). Over single channels (the stimuli that drive one channel alone, averaged per channel; 23, 21, 23 and
21 channels have a defined score) it is ahead of no correction by a median of +0.122, +0.144, +0.100 and +0.180,
with p = 5e-05, 3e-06, 0.012 and 1e-05; 19 to 20 channels are better and 1 to 4 worse. The gain is positive in
all four directions and below p = 0.01 in three of them; from male left to FlyWire left p = 0.012, so by the rule
used here it does not hold over single channels in that direction. This test was part of the
original plan, as a check on the planned test over single stimuli, with no threshold of its own. Over channel sets, the test the later plans made primary, it is ahead by +0.155, +0.172, +0.163
and +0.195, with p of 5e-13 or smaller in each direction (planned, K0 held; between 85 and 92 of 93 to 95 channel
sets better). At the level of single stimuli, which counts rate variants of one channel set as separate and is
therefore descriptive only, the correction is better than r0 in 153 to 158 stimuli and worse in 5 to 15.

The same holds in the secondary directions. Across connectomes with opposite sides W-diff scores 0.810 to 0.914
against r0 0.668 to 0.684; over 22 to 23 single channels the median gain is +0.084 to +0.155, p from 2e-07 to
9e-04. Between the two sides of one connectome it scores 0.892 to 0.934 against 0.762 to 0.814; over 21 to 22
single channels the median gain is +0.036 to +0.079, p from 2e-06 to 0.004. No test over channel sets was
computed for these eight directions. Prediction P5, for the male CNS, held; its planned test is over single
stimuli and descriptive. A gap to the ceiling remains: 0.85 to 0.91 against 0.99. The forward model is coarse,
and, as shown at the end of this section, it predicts as well or slightly better without the source's activity,
which changes what the result may be called.

<!-- sources: controls_results.md (K0 table); results/crossanimal_official/results.json (new_channels of all three blocks: W_diff median, n_better, n_worse; r0_anatomical median; noise_ceiling.new); official_rerun_results.md (R2 table P3, P5); results/crossanimal_official/results.json (channel_level of the twelve pairs: n_channels, median_gain, wilcoxon_p) -->

A learned map sees the two connectomes' responses to the same stimuli and is fitted to turn one into the other. On
reserved mixtures of channels it was fitted on, the ridge map of the main study reaches 0.969 to 0.984, well above
the wiring correction's 0.828 to 0.903 there (W-diff is behind by 0.052 to 0.097). On channels it was not fitted
on, the same ridge map scores 0.435 to 0.614, below no correction. Because that ridge map was tuned by a
cross-validation that mixes channels, two further planned studies tuned learners by leaving whole channel folds
out, at up to four times the paired data of the main study; the second, made after an independent audit, also
clipped predictions to the range of rates the model can produce and widened each tuning grid by a rule fixed in
advance (Supplementary note 2 gives both studies, including two predictions of the first that failed).

All four predictions of the widened-grid study held. The wiring correction beats the best learned map of any
variant in all four directions, by +0.136 to +0.173 over channel sets at the main study's size (prediction L1) and
by +0.137 to +0.178 at four times the data (L2). No learned map that uses activity alone gains a quarter of what
the wiring correction gains over no correction (L3): the largest gain is +0.017 over channel sets, 0.10 of the
wiring correction's +0.163 in the same direction. The wiring correction also beats a hybrid that learns its
weights from paired activity but takes its inputs from the target's wiring, in all four directions at both sizes
(L4). As scores, the best learned map reaches a median of 0.662 to 0.736 at the main study's size where no
correction gives 0.633 to 0.696 and the wiring correction 0.846 to 0.910. No test over single channels was
computed for any comparison with a learned map on this score, so these comparisons rest on channel sets, which
share channels; the one comparison with learned maps that has such a test is on the change score of section 4.

What this does not show: that learned maps cannot generalise across stimuli. Six learners, two sizes and 25
channels of two senses are a narrow test, and widening a grid shows that these learners were not held back by
their grids, not that no learned map could do better. The widened learners were run on the main study's
simulations only; in the later sections, "the best learned map" means the best of the main study's set. Elsewhere,
models trained on large, naturalistic stimulus sets predict responses to new stimuli (Feilong et al. 2023; Wang et al. 2025).
The supported statement is the measured one: on these channels, with up to four times the paired data, these maps
gain at most 0.017 where the wiring correction gains +0.155 to +0.195 (medians over channel sets).

<!-- sources: results/crossanimal_official/results.json (across_primary known_channels: r3_ridge_identity and W_diff medians, W_diff_vs_best_learned.median_gain; new_channels r3_ridge_identity median); learners_results.md (verdict table; "Size of the learned gain"; x1 and x4 median tables, "W-diff against the best learned map" tables and "Gain over no correction" tables; Limits); controls_results.md (K0 table); audit_2026-12-02.md (finding 7); related_work.md (section D) -->

**The first connectome's activity is not needed.** A predictor that never sees the source's response to the test
stimulus, only the nominal stimulus, the target's wiring and the transfer function fitted on the source, scores
0.898, 0.890, 0.906 and 0.891. The wiring correction does not beat it: over channel sets the difference is -0.000,
-0.025, -0.001 and -0.010, negative in all four directions (0 of 4 hold; no prediction had been made). In one
direction the stimulus-only predictor is significantly ahead of the wiring correction: FlyWire right to male right
(-0.025, p = 2e-05, the wiring correction better in 30 and worse in 64 of 94 channel sets). From male right to
FlyWire right it is ahead by 0.010 with p = 0.02 (40 and 56 of 96), not significant at 0.01. On the left side the
two do not differ (-0.000 and -0.001, p = 0.2 and 0.5). With eleven drive computations, a variant the plan had us
report, the differences are +0.011, -0.034, -0.002 and -0.007 with p = 0.9, 4e-08, 0.4 and 0.2, so the one
significant lead, FlyWire right to male right, is kept under that variant too. The stimulus-only predictor is itself ahead of no correction by +0.176 to +0.243.

The consequence was fixed in the plan before the number existed: the text may not say that one connectome's
activity is translated into the other's. What the evidence supports is that the wiring difference between the two
connectomes predicts the difference in their simulated activity on unseen stimuli, given the stimulus. This is the
framing of the paper, and it is why the title speaks of wiring differences predicting activity differences.

<!-- sources: controls_results.md (medians table S-forward column; K2 and K3 table incl. the 11-pass column; K3 statement); analysis_plan_controls.md (K3 consequence; "also reported": eleven drive computations) -->

### 3. The prediction needs the right wiring, assigned by cell type

The first version of this study had two controls that could not fail, as the independent audit found: giving the
correction the source's own wiring returns r0 by construction, and permuting every cell type scrambles the sensory
rows as well. A planned controls study replaced them (Figure 3).

Given the wiring of the source connectome's other side in place of the target's (a real wiring, but of the same
brain as the source, not of a third fly), the correction scores 0.687, 0.696, 0.728 and 0.693 (no correction: 0.691, 0.633, 0.696, 0.635, so close to the
uncorrected level from FlyWire left to male left and above it in the other three directions, a difference we did not
test); the true target's wiring is
better by +0.128 to +0.166 over channel sets in all four directions. Given the target's wiring with eligible
non-sensory cell types permuted among themselves and sensory types left in place, it scores 0.298 to 0.357; the
true target is better by +0.452 to +0.526 (prediction K1, held on both counts). The forward model alone shows the
same dependence: through the target's wiring it scores 0.861 to 0.899, through the source's own wiring 0.617 to
0.714, a difference of +0.160 to +0.230 (prediction K2, held). Reported without a prediction: given the wiring of
the target connectome's other side, the correction scores 0.701 to 0.827, between the two; the correct side is
better by +0.059 to +0.126. So part of what the correction uses is specific to the connectome and part to the side.

All tests in these controls are over channel sets; no test over single channels was computed for these
comparisons on this score. The comparison with the source's other side was tested over single channels on the
change score (section 4, prediction C2, held): the true target's wiring is ahead by a median of +0.367 to +0.456
over 22 to 25 channels (p of 3e-05 or smaller) and by +0.354 to +0.549 over channel sets.

<!-- sources: controls_results.md (medians table; K0 and K1 table; K2 and K3 table; verdicts; limits); change_results.md (tests table, C2); audit_2026-12-02.md (finding 1) -->

The closest prior work rescales one connectome's inputs by the synapse counts of matched neurons in another and
reports that much of the gain in agreement remains when the matches are shuffled (0.77 against 0.89; Peng and
Li). Part of that correction's effect is therefore normalisation as such and not the specific matching. A planned
analysis on the main study's simulations repeated our permutation with 20 seeds and with shuffles that keep coarse
properties of a cell type: among all 6,949 eligible types (level A), only among types of the same FlyWire cell
class (level B), and only among types of the same class and size bin (level C); a partial level D shuffles a random
10, 25 or 50 % of the types (Supplementary note 3 gives the design). Sensory types stay in place, and the target's
activity and the scoring keep the true matching.

Both predictions held. H1: at levels A, B and C the true target beats the shuffled target over channel sets in
all four directions for every seed (20 of 20 seeds in each direction at each level). H2: at level C the shuffled
correction keeps less than half of the true gain over no correction in every direction. The fraction kept is
-1.824, -1.226, -2.023 and -1.206, negative because the shuffled correction is worse than no correction. As
scores (medians over seeds, four directions), the shuffled correction reaches 0.311 to 0.355 at level A, 0.322 to
0.376 at level B and 0.306 to 0.339 at level C, where no correction gives 0.633 to 0.696 and the true target
0.846 to 0.910. In none of the 20 seeds, at any of the three levels and in any direction, does the shuffled
correction beat no correction. Keeping class and size rescues nothing: level C scores like level A. The loss is
graded (level D): with 10 % of the types shuffled the correction keeps 0.742 to 0.879 of the true gain, with 25 %
0.437 to 0.625, and with 50 % -0.298 to 0.153, about the level of no correction.

H1 alone is weak: in a dry run on target responses reassigned to other stimuli, the code still reported the true
target ahead of the shuffled one, so the comparison that carries weight is level C with the fraction of the gain
kept. And a relabelled wiring is a wrong wiring, not a missing one. The shuffle shows that the gain needs the right
assignment of wiring to cell types beyond class and size; it does not measure what a correction built only from
coarse properties would achieve (Supplementary note 3 lists the cautions in full).

<!-- sources: shuffle_results.md (header: eligible types, strata; outcome table H1, H2; scores table; gain table incl. fraction kept, seeds; limits); analysis_plan_shuffle.md (why: Peng and Li 0.77 against 0.89; levels and seeds; predictions; dry run) -->

To measure what coarse properties alone give, we built two corrections that hand W-diff the source's wiring
rescaled with coarse quantities of the target (`coarse_results.md`; plan frozen first, after a dry run). "Input
totals" scales every cell type's incoming weights by one factor so that its unsigned input per neuron equals the
target's; it keeps the source's partners and their proportions. "Class-and-size blocks" scales every connection by
the target-over-source ratio of input summed over blocks of cell class, size bin and frame half (116 strata per
half).

G2 held: neither coarse correction keeps half of the gain in any direction. Input totals scores 0.711 to 0.784 where
no correction scores 0.633 to 0.696 and the full correction 0.846 to 0.910, and keeps 0.239 to 0.383 of the gain;
class-and-size blocks scores 0.642 to 0.737 and keeps -0.085 to 0.116. G1 did not hold as planned. The full correction
beats class-and-size blocks in 4 of 4 directions and input totals in 3 of 4. In male left to FlyWire left the full
correction is ahead of input totals by +0.102 over channel sets (p = 3.2e-10) but by +0.031 over single channels with
p = 0.111 (23 channels), which does not meet the rule that both levels must hold. The plan reported the change
scores without a prediction, so the following is descriptive: on the change score the full correction is ahead of
both coarse corrections in 4 of 4 directions at both levels (0.756 to 0.830 against 0.359 to 0.481 for input totals
and 0.071 to 0.264 for blocks).

So how much input each cell type receives carries part of the result, roughly a quarter to two fifths of the gain, and
in one direction the full wiring is not shown at the single-channel level to add to it on the whole response. By
the plan, the claim that wiring specific to cell types matters beyond input totals is limited to the three
directions where G1 held against input totals. Input
totals alone beat no correction in 2 of 4 directions; class-and-size blocks in 0 of 4. These are two constructions
of "coarse" among many, on the main study's library only, and both start from the source's own cell-type wiring.
All the controls in this section use the same forward model as the predictor they test. They show what the
prediction depends on, not that the model is right about brains.

A further planned test (`docs/analysis_plan_matching.md`, frozen before it ran; `docs/matching_results.md`) asked
whether the gain comes from cell types whose matching between the connectomes is doubtful. It scored only the 2,524
types whose neuron counts agree within a factor 0.8 to 1.25 on both sides, that receive at least 20 synapses per
neuron, whose wiring agrees at or above the median (0.6996) and that are not side-ambiguous. On these types the
wiring model is ahead of no correction by +0.128 to +0.153 and of the best learned map by +0.117 to +0.153 over channel
sets (p of 7.1e-11 or smaller), in all four directions, and keeps 0.74 to 0.90 of the gain over all units; all three
planned predictions held. On the remaining types the gain is larger (+0.159 to +0.335). Doubtful matches between the
connectomes therefore do not produce the result; the test bounds this one source of error and says nothing about
whether the model is right about brains.

<!-- sources: coarse_results.md (outcome table G1, G2 with fractions kept; scores table; tests table rows G1, coarse minus no correction, change score; limits; deviations: none); analysis_plan_coarse.md (constructions; dry run); controls_results.md (limits) -->

### 4. The wiring model predicts the difference itself, stimulus by stimulus

Every score above is a correlation with the target's whole response, and the two connectomes' responses are already
correlated at 0.633 to 0.696 with no correction. A predictor could therefore score well without predicting how the
target differs from the source. This section scores the predicted change directly (Figure 4; `change_results.md`; plan frozen
first, after three dry runs on target responses reassigned to other stimuli).

The change score is a partial correlation given the source. For each test stimulus the source's activity is
regressed out, over units, of both the predicted change (prediction minus the source activity the predictor saw)
and the target's simulated activity; the score is the correlation of what remains. The predictor sees one source
trial and the other source trial is the one regressed out of the target. The plain correlation between predicted
change and target minus source was the first version of this score and was dropped before the plan was frozen: on
dry-run data, "every unit moves towards zero", which knows nothing about the target, scored 0.63 to 0.77 on it. A
comparison counts as holding in a direction only if it holds over channel sets and also over single channels (22 to
25 channels), each with a positive median and p < 0.01.

All three predictions held in 4 of 4 directions. The change predicted by W-diff scores 0.756 to 0.830 against a
ceiling of 0.971 to 0.977 (C1). With the wiring of the source's other side given as if it were the target's, it
scores 0.151 to 0.389; the difference is +0.354 to +0.549 over channel sets (C2). The predicted change is specific
to the stimulus: scored against the target's responses to other stimuli of the same fold, with the source held
fixed, it reaches 0.202 to 0.213, and the share of those other stimuli placed below the right one, minus one half,
is +0.469 to +0.493 of a possible +0.5 (C3). On the dry-run data W-diff scored -0.002 to +0.006 and none of the
three held.

The rows for which no prediction was made say what kind of result this is. The two learned maps with frozen grids
score 0.090 to 0.259. The difference in summed synaptic input between the two wirings, with no transfer function
and no fitted parameter, scores 0.520 to 0.577, and the full W-diff is ahead of it by +0.157 to +0.256 over channel
sets. W-diff with no extra passes scores 0.632 to 0.712, and the two extra passes account for +0.076 to +0.116 of
that lead (W-diff against W-diff with no extra passes). The rest was not tested; as a difference of medians, W-diff
with no extra passes is above summed input by 0.094 to 0.157 (descriptive). The stimulus-only model, target wiring minus source wiring, which uses no simulated activity of the test
stimulus, scores 0.672 to 0.751; W-diff is ahead of it in 2 of 4 directions (+0.084 and +0.086) and not shown to be
ahead in the other two (+0.034 and +0.034 over channel sets, p = 0.019 and 0.021 over single channels). Against the
stimulus-only model minus the source activity W-diff is ahead in 0 of 4 directions. That predictor computes its
prediction without the source's response to the test stimulus and uses that response only as the baseline it
subtracts to form a change; it scores 0.778 to 0.797 on the change, above
W-diff's median in 3 of 4 directions (W-diff: 0.759, 0.756, 0.830 and 0.769). It is not significantly ahead of
W-diff in any direction: it is ahead only from FlyWire right to male right (-0.015 over channel sets, p = 0.014;
-0.007 over single channels, p = 0.235). W-diff is ahead of it over channel sets from male left to FlyWire left
(+0.023, p = 0.009) but not over single channels (+0.015, p = 0.524), so by the rule of this section that
comparison does not hold; in the other two directions neither level reaches p < 0.01. So, as section 2 found for the whole response, the source's simulated
activity is not needed to predict the change, and a large part of the predicted change is already in a one-step
difference of summed input.

This analysis shares the main study's pair of connectomes, four simulations and 25 channels; channel sets share
channels, and channels of one fold share a fit. Regressing the source out removes only its linear part; C2 and C3
compare predictors or targets that share whatever remains. The change score is undefined for a stimulus when the
predicted change is constant or a multiple of the source activity: that is so for 2 to 15 stimuli per direction
for W-diff and the other wiring-based rows, and for 11 to 23 for the two learned maps, so the rows are not
medians over exactly the same stimuli. The learned maps here are the frozen-grid ones, not those of the
widened-grid study. The one comparison of W-diff with learned maps that has a test over single channels is on this
score, for which no prediction was made: W-diff is ahead of the two frozen-grid maps by a median of +0.391 to
+0.654 over 20 to 21 single channels (p of 7e-05 or smaller) and by +0.480 to +0.659 over channel sets.

<!-- sources: change_results.md (outcome table; change scores table; undefined-score line; tests table, incl. W-diff minus learned gain per unit, minus learned ridge map; limits; deviations: none); analysis_plan_change.md (change score; why not the plain correlation; dry runs 1 to 3) -->

### 5. The result survives changes to the analysed cells, the neuron model, the stimuli and the calibration

About 50 of some 2,000 analysed units are active per stimulus, and the audit asked whether the score rests on
units one synapse from the stimulated neurons. Restricted to cell types that receive no direct synapse from any
stimulated group in either connectome (1,424 of 2,260 units on the left, 959 of 1,619 on the right), no correction
scores 0.156 to 0.317 and the wiring correction 0.611 to 0.843. Over channel sets it is ahead of no correction by
+0.214 to +0.343 and of the best learned map by +0.172 to +0.402, in all four directions (prediction K4, held).
The restriction removes direct targets only; units two synapses from the stimulated neurons remain.

<!-- sources: controls_results.md (K4 table; limits); claim.md (referee objection 8: about 50 of some 2,000 units active per stimulus); audit_2026-12-02.md (finding 5) -->

The same channel stimulates different numbers of neurons in the two connectomes, and only the wiring-based
predictors are told. The source-to-target ratio lies between 0.8 and 1.25 for 15 of 25 channels on the left and 12
of 25 on the right. Across single-channel stimuli the gain of the correction is not reliably related to how
unequal the counts are (Spearman -0.474 to +0.259, p from 0.02 to 0.8). On the stimuli whose channels all have a
ratio in that range (71 on the left, 42 on the right), the correction is ahead of no correction by +0.108 to
+0.204 over 21 to 34 channel sets, in all four directions. No prediction had been made for this analysis; a
simulation with equalised counts was to follow only if it had failed. An exploratory split, not part of any plan,
attributes 60 to 87 % of the correction's gain in the primary directions to pattern and 6 to 32 % to overall size.

<!-- sources: controls_results.md (K5 table and sentence under it); official_rerun_results.md (exploratory size versus pattern, official files, the four primary rows) -->

Three planned studies changed the neuron model, the source files of the male connectome and the metric
(Supplementary note 4); the tests of the model-class, mismatched-model and metric studies are over single stimuli,
as their plans fixed, and their p-values are descriptive only. With both connectomes rerun in three other classes
of neuron model (heterogeneous cell types, with two schemes for drawing its parameters; conductance-based synapses;
a rate network) and the predictor not told the class, the wiring correction beats no correction and the main
study's learned maps on new channels in all four primary directions in every class and under both schemes
(predictions MC1 to MC3, held; Figure 5). It scores 0.702 to 0.788 with the parameters drawn independently in each
connectome and 0.875 to 0.927 with conductance-based synapses; all classes are point neurons on the same wiring with
the same sign rule. With only the male CNS changed and the predictor not told, the correction still beats no
correction in all four directions in both variants (prediction M1, held), though two of the three predictions of
that study failed in one variant each. Rebuilt from the official files, which differ from the third-party build
used first in 763 connections, the male CNS changed no spike count in any stimulus compared (predictions R1 and R2,
held). Under Pearson correlation of log(1 + rate), and with the 20 or the 100 loudest units of each stimulus
removed, the correction is ahead of both no correction and the best learned map in 4 of 4 directions. Two planned
comparisons under other metrics failed: under Spearman rank correlation the correction is worse than no correction
from FlyWire left to male left (-0.075, p = 2e-04), and under a median absolute log error, which we found after the
run to be ill-defined as we wrote it, the prediction that it beats the best learned map held in 0 of 4 directions
(Limits).

<!-- sources: modelclass_results.md (summary table; "What this does and does not show"); official_rerun_results.md (R1 table; mismatch table; R2 table M1 to M3); metrics_results.md (outcome table; four per-direction tables; M4 paragraph) -->

All analyses of sections 1 to 4 and 6, and the checks above on units without direct input and on stimulated-neuron
counts, rest on one library of 180 stimuli. Five further libraries built from the same 25 channels with new seeds,
which changes the assignment of channels to folds, the mixtures and the rates, gave the same result (planned;
Figure 5d; Supplementary note 5): in five of five libraries the wiring correction beat no correction and the best
learned map in all four directions (N1), and the gain needed the target's wiring (N2). Across the five, no
correction scores 0.629 to 0.724 and the wiring correction 0.844 to 0.914. These libraries share the channels, the
connectomes, the model and the calibration with the original; they are not independent confirmations of it.

<!-- sources: replib_results.md (N1, N2 statements; table rows of the five new libraries; limits); analysis_plan_replib.md (seeds, what changes between libraries, N1, N2) -->

All stimuli above drive touch and taste neurons, and section 4 shows that much of the predicted change is already
in a one-step difference of summed input. To ask whether the result is confined to the first steps after sensory
input, we repeated the study with 37 non-sensory cell types as stimulus channels, their neurons driven exactly as
sensory channels are and never read out (planned; Supplementary note 6). The three planned predictions held in 4 of
4 directions. With no correction the two connectomes already agree better than under sensory drive, 0.784 to 0.806,
and W-diff scores 0.838 to 0.885: a gain of +0.047 to +0.071 over channel sets (Z0), about a third of the gain under
sensory drive (+0.155 to +0.195). The gain needs the target's wiring (Z1), and on the change score W-diff reaches
0.628 to 0.755 and the predicted change is specific to the stimulus (Z2). On the whole response, W-diff does not
beat the stimulus-only predictor in any direction. Forcing these neurons to fire as Poisson inputs is not a
physiological stimulus, the pilot keeps the channels that do not ignite the model, and this is one draw of 40
types.

<!-- sources: central_results.md (verdicts; medians table: r0, W-diff, S-forward; K0 and K1 table; K2 and K3 table); central_change_results.md (outcome; change scores table); analysis_plan_central.md (limits); results/central/library.json (the 37 channels); controls_results.md (K0 gain +0.155 to +0.195) -->

Last, the male CNS has more detected synapses per neuron than FlyWire, and one scalar fixed from wiring alone
(0.5583) multiplies its weights. Rerun with that scalar multiplied by 0.5 to 2.0 (planned; Supplementary note 5),
the correction beats no correction in all four directions at 0.7, 0.85, 1.2 and 1.4 times the calibrated scale when
the wiring model is told the scale in use (prediction C1, held), and at 0.5 times as well; when the wiring model
keeps the calibrated scale whatever was simulated, it still does so with the scale wrong by 15 or 20 % (prediction
C2, held) and at 1.4 times. The lead over the best learned map is the fragile part: at 1.4 times it holds in 2 of 4
directions in the first reading and in 0 of 4 in the second. Above the calibrated scale the male CNS starts to enter
the runaway state the guard detects (45 and 23 of 180 stimuli at 1.4 times, 168 and 143 at 2.0 times). So the
result does not need the male CNS at exactly the calibrated scale, and a calibration error of 15 to 20 % does not
remove it. Scales from 0.5 to 2.0 times the calibrated value were tested: the gain over no correction holds from 0.5
to 1.4, the lead over the learned maps is lost at 1.4, and at 2.0 the model leaves the regime in which it can be
analysed. 0.5 is the lowest value tested, not a bound.

<!-- sources: calib_results.md (both tables, C1 and C2 statements, limits); official_rerun_results.md (calibration scalar) -->

### 6. Part of the difference between the connectomes comes from synapse detection, almost none from proofreading

FlyWire v630 and v783 are the same brain and the same synapse detection at two stages of proofreading. Simulated
with the same model and stimuli and compared without any correction, v630 predicts v783 at 0.993 (left) and 0.992
(right), which is the trial-to-trial ceiling of v783 (0.993 and 0.991). On the same units and stimuli the male CNS
predicts v783 at 0.709 and 0.659. The difference over channel sets is +0.271 and +0.332 (p of 1e-15 or smaller;
planned prediction, held). Proofreading alone produces 0.026 and 0.030 of the between-connectome shortfall
(Figure 6). The comparison runs on fewer cell types than the main study (5,556 of 6,949, 1,390 and 936 units, 169
stimuli) because cell types are annotated for v783 neuron IDs only, so 21,180 v630 neurons have none; that gap
counts against the prediction. Eleven stimuli containing one channel were not run in v630. The pair bounds
proofreading only: both versions use the same synapse detector.

<!-- sources: recon_results.md (neuron and type counts; table; stimuli line; limits) -->

A second pair changes the synapse detector. The FlyWire file the model ships with is exactly the Buhmann synapse
table (Buhmann et al. 2021) with no minimum count (15,091,983 connected pairs, 54,492,922 synapses). We built a second FlyWire from the
Princeton synapses (Yu et al. 2025) on the same 138,639 neurons by the same rule (19,770,562 pairs, 76,923,585 synapses), keeping
neurons, cell types, sides, signs and stimulated neurons, and gave it the weight calibration the male CNS gets
(scale 0.7284). This was the primary analysis of a plan frozen after a look at the two tables' structure and before
any simulation of the second build.

The Princeton build predicts the Buhmann build at 0.925 (left) and 0.848 (right) without correction, where the male
CNS predicts it at 0.693 and 0.634 and the ceiling is 0.993 and 0.991. A detector change therefore moves simulated
activity less than a change of connectome (+0.189 and +0.233 over channel sets; prediction D1, held), but it is not
small: its shortfall is 0.292 and 0.408 of the between-connectome one (Figure 6). The wiring correction predicts
what the detector change does, in both directions on both sides, by +0.018 to +0.078 over no correction
(prediction D3, held). And the main result does not depend on the detector: with the Princeton build on the FlyWire
side the correction scores 0.833, 0.923, 0.759 and 0.902 against 0.751, 0.750, 0.630 and 0.628 for no correction and
0.751, 0.778, 0.658 and 0.647 for the best learned map, and is ahead of both in all four directions (prediction D4,
held). The stimulus-only predictor scores 0.885, 0.913, 0.857 and 0.900 here, above the correction in two of the
four directions, from FlyWire to the male CNS on both sides, and below it in the other two (0.913 against 0.923
and 0.900 against 0.902; no test was computed for this comparison).

Without the calibration the detector comparison changes; the gain over no correction remains. In the planned secondary analysis the Princeton build was run at
scale 1. It then predicts the Buhmann build at 0.737 and 0.640, not distinguishable from what the male CNS scores
on the same units (0.697 and 0.642; differences +0.004 and -0.004, p = 0.8 and 1); the correction predicts the
detector change in one direction only on each side; and with the male CNS calibrated to that build the correction
scores 0.651, 0.758, 0.570 and 0.767, still ahead of no correction in all four directions but ahead of the best
learned map at p < 0.01 in one of four (male CNS left to FlyWire left, +0.084, p = 0.006; p = 0.02, 0.4 and 0.02
in the other three). In those uncalibrated runs 5 stimuli per side trip the guard in the
Princeton build and 43 and 17 in the male CNS. A change of synapse detector on the same neurons, left uncalibrated, is
enough to produce a between-connectome-sized difference in this model (the two builds differ in which connections
exist as well as in how many synapses they have; we did not separate the two), and the calibration rule is a condition of
the result (section 5). This pair has two detectors on one brain; what each filters internally is not documented;
there is no minimum synapse count on either side; and the male CNS has a third detector of its own. Imaging,
segmentation, animal and sex remain inseparable.

<!-- sources: syndet_results.md (the two connectomes; weight scales; simulation table; primary D1 table, D3, D4 table; secondary D1 table, D3, D4 table; limits); analysis_plan_syndet.md (what had been seen) -->

## Limits and negative results

**A third connectome and recorded activity.** A first planned attempt with a third connectome (BANC) was not
testable: under the wiring-only calibration (scalar
2.0857) BANC enters the runaway state for most single-channel stimuli and 4 of 14 candidate channels survived the
pilot where the plan required 10. A second plan fixed in advance an ordered list of rules to try and let a pilot
choose; the first rule passed (transmitter sign by cell type taken from FlyWire in the other two connectomes; 13
channels, 156 stimuli). The tests of both plans are over single stimuli and their p-values are descriptive.
Under it the FlyWire and male CNS pair passes again on this second stimulus set (W-diff
0.769 to 0.901 against r0 0.523 to 0.626, ahead of no correction and of the best learned map in 4 of 4
directions). The pairs with BANC do not: FlyWire with BANC, W-diff 0.364 to 0.781 against r0 0.349 to 0.381, ahead
of no correction in 4 of 4 directions and of the best learned map in 2 of 4; male CNS with BANC, 0.282 to 0.601
against 0.306 to 0.369, 3 of 4 and 2 of 4 (Figure 7a). By the plan's rule the result is not shown in a second pair of
connectomes. An audit then found an error in our analysis that handicapped the wiring correction in pairs with
BANC (sensory neurons were stimulated by channel name but grouped by exact cell type). With that corrected, post
hoc, the correction rises to 0.495 to 0.781 and 0.337 to 0.644 and beats no correction in 4 of 4 directions in
both pairs, but still beats the best learned map in only 2 of 4 in each. The negative result stands. BANC's two
sides also agree with each other far less than the other connectomes' do (r0 0.395 to 0.406 against 0.736 to
0.795), BANC has incomplete optic lobes and far fewer detected synapses per connection, and the sign rule makes
the three connectomes more alike in signed wiring than their published tables are. The controls reported as held
in that study are the two that cannot fail (Results, section 3).

<!-- sources: threeanimal_results.md (outcome; table of calibration scalars); threeanimal2_results.md (outcome table; verdict; regime rules; within-connectome rows of the three pair tables; "What this does and does not show"); threeanimal2_sensory_results.md (summary table; outcome; limits); audit_2026-12-02.md (findings 1 and 2) -->

No fly has both a connectome and recorded activity, so nothing here tests the claim against animals. Two planned
analyses touch recordings. The model, driven through the sound-receptor neurons of Johnston's organ, was compared by
neuropil with the auditory regions recorded by Pacheco et al. (2021) in 33 flies. Model and recording agree on where
activity is across 36 neuropils (Spearman +0.514; Figure 7c), but with neuropil size controlled the partial correlation is
+0.366 with one-sided p = 0.015, short of the 0.01 fixed in the plan; the prediction did not hold. Anatomy alone, a
count of weight within two synaptic steps, gives +0.308, and the simulation is not shown to add to it (+0.212,
p = 0.11). The model's difference between the two connectomes does not follow the recorded variability between
flies (-0.580 and -0.641, 12 neuropils). Descriptively, the model's response stays within a few hundred neurons near
the periphery (491 of 138,639 FlyWire neurons fire at 1 Hz or more), while the recordings show auditory regions
across most of the brain, including neuropils where the model is silent.

In the antennal lobe, the spread of a glomerulus's wiring across the three connectomes was compared with the
spread of its recorded response between 69 flies (Churgin et al. 2025). Over 17 glomeruli the rank correlation is
0.352, one-sided p = 0.083: no relation detected. The design calculation, made for 20 glomeruli where the test had
17, gave 29 to 54 % power for a true rank relation of 0.7, so the outcome is uninformative. Of four planned secondary variants one is positive (0.494,
p = 0.023) and one negative (-0.486); none replaces the primary test.

<!-- sources: pacheco_results.md (verdict table; "reported next to them"; stimulated-neuron line; "By the plan"); claim.md (33 flies; descriptive paragraph); recorded_al_results.md (outcome; table of tests) -->

**Stimulation across connectomes.** We asked whether a stimulation pattern chosen from the wiring difference could
make one connectome respond more like the other (planned; constant drive on up to 20 cell-type groups, dose rule
fixed in advance; paired tests over single stimuli, as the plan fixed, so descriptive). On the units that receive no drive in any condition, which was the primary outcome, it does
not: agreement is 0.255 to 0.407 without stimulation and changes by -0.013 to +0.019 with it; the prediction that
it improves held in 1 of 4 directions and the prediction that it beats all three controls in 2 of 4. That second
verdict changed with the side relabelling: under the original male side labels it held in 0 of 4. It now holds from
FlyWire to the male CNS on both sides because the controls lose more there, not because the wiring-chosen pattern
gains: on the left it does not improve on no stimulation (+0.014, p = 0.06). On all units agreement rises from 0.633
to 0.692 up to 0.836 to 0.873, but that is the stimulated cells themselves, and a control given the wrong wiring
gains almost as much (the wiring-chosen pattern is ahead of it by 0.022 to 0.052). An oracle that uses the
stimulated connectome's own response does no better on undriven units (-0.013 to +0.020).
The wiring difference predicts the activity difference; it did not tell us how to remove it. The actuator is also
one no experiment has: current added to every non-sensory neuron of a cell type.

<!-- sources: xstim_results.md (outcome; primary and secondary tables; "Reading the two outcomes together"; "What this does and does not show") -->

**Touch and taste only.** The sensory stimuli are touch and taste channels only: 25 channels in the main study.
Section 5 drives 37 non-sensory cell types directly; that is forced firing, not a sensory stimulus, and its gain
is about a third as large. No visual stimulus was tested: no photoreceptor channel was driven. About ten of the 37
non-sensory types are optic-lobe or visual projection types, so visual circuits enter only through forced firing
of those types. The 763 connections corrected in the official male files are mostly in the optic lobe, so the
agreement between the two builds of the male connectome is not known to hold there.

Smell was not tested. We planned to repeat the main study and its controls on smell, with one channel per type of
olfactory receptor neuron: 51 types have at least five neurons per side in both connectomes. (The remaining senses
together have 7 such channels, too few for a study, and were left out; vision is among them.) As in the main
study, the receptor neurons of a channel are driven directly at a fixed rate, with no model of odours or
receptors, and a pilot stimulates each channel alone at 100 Hz and drops it if it trips the ignition guard in any
of the four instances. The plan fixed that with fewer than ten surviving channels the study is not testable. One
of 51 survived (ORN_DA3). No library was simulated, none of the planned predictions was tested, and no comparison
between the two connectomes was computed on any olfactory simulation. The table gives the number of channels, of
51, that tripped the guard (single channels, 0.5 s, two trials). The first row is the planned pilot; the lower
rates are exploratory and were run after the outcome was known.

| rate (Hz) | FlyWire left | FlyWire right | male left | male right | channels tripping it in no instance |
|---|---|---|---|---|---|
| 100 | 47 | 47 | 46 | 49 | 1 |
| 50 | 40 | 42 | 43 | 50 | 1 |
| 25 | 31 | 34 | 34 | 45 | 5 |
| 12.5 | 17 | 17 | 25 | 37 | 12 |
| 6.25 | 11 | 12 | 14 | 22 | 27 |

Lowering the rate leaves more channels under the guard, but at no rate does one of them stay under it in all four
instances with at least ten other neurons firing in each, so no lower-rate study was proposed. Supplementary note 1
pools what is known about the runaway state, with the reservations (0.5 s runs, two trials, and the sign and wiring
changes tried in FlyWire only). The claim is therefore about touch and taste stimuli. The restriction
follows from how this model behaves. It is not evidence about smell in the fly, and it is not evidence that the
wiring model would fail on olfactory responses if the model produced graded ones.

<!-- sources: modalities_olfactory_results.md (outcome; pilot table; lower-rate table; Reading); analysis_plan_modalities.md (channel counts by class, testability rule, pilot, limits known in advance) -->

**Conditions of the model and the data.** The weight calibration is a condition. Without the weight calibration of
the Princeton build, a change of synapse detector on fixed neurons is as large as the between-connectome
difference, and the correction no longer beats the best learned map in every direction (Results, section 6). The
rule we use is computed from wiring alone. Others have set the male CNS weight differently: an independent
wiring-only estimate gives 0.1594 mV per synapse against our 0.154 mV (Peng and Li), an activity criterion gives
0.18 mV (Muñoz Arias 2026). The sensitivity analysis covers a range around our value (Results, section 5), not
other rules.

<!-- sources: syndet_results.md (secondary); claim.md (0.275 x 0.558 = 0.154 mV); related_work_closest.md and citation_check.md (Peng and Li: S2B 0.773 shuffled, 0.891 full, 0.60 primary; 0.1594 mV; Muñoz Arias: 0.18 mV) -->

The same wiring generates the activity and enters the prediction, all of it in one model family with shared
parameters. The mismatched-model and model-class tests bound this circularity and do not remove it: every class is
a point-neuron network on the same wiring with the same sign rule. The transmitter signs themselves carry errors
(Eckstein et al. 2024 report about 94 % correct per neuron; a public issue on the model's repository traces a
runaway state to sign errors), and the male CNS and FlyWire signs come from different pipelines. Cell-type matching
between the two connectomes is taken from the male CNS annotations and was not checked by us, except for side: the
left/right labels of 127 ascending-neuron types were found opposite to FlyWire's and exchanged before the rerun
(Methods); the same rule exchanged BANC's labels for 75 types, 71 of them ascending, in the three-connectome
analyses. The rule uses a correlation margin fixed in the plan, and after relabelling 22 male CNS types still match better
with left and right exchanged; they were left as annotated. The main result rests
on one pair of connectomes and four simulated instances; the four directions are not independent, and the
within-connectome comparisons reuse the same simulations.

<!-- sources: modelclass_results.md ("What this does and does not show"); related_work.md (section B: Eckstein et al., issue 11); claim.md (referee objections 2 and 9); controls_results.md (limits) -->

**Planned predictions that failed.** One concerns coarse properties (Results, section 3). The full wiring correction
was to beat both coarse corrections in all four directions, over channel sets and over single channels. Against
input totals per cell type it did so in 3 of 4: in male left to FlyWire left it is ahead by +0.102 over channel sets
but by +0.031 over single channels, with p = 0.111. Input totals alone keep 0.239 to 0.383 of the gain. The plan
fixed the consequence in advance: "G1 fails: the full wiring is not shown to add to that coarse correction; the
title's "cell-type wiring differences" is not supported beyond it and is reworded." The title was reworded as the
plan requires; it no longer names cell-type wiring. We limit the claim that wiring beyond input totals matters to
the 3 of 4 directions in which G1 held on the whole response; on the change score, for which the plan made no
prediction, the full correction is ahead of input totals in 4 of 4 (descriptive). The two coarse corrections are
two constructions among many, and both start from the source's own cell-type wiring.

<!-- sources: coarse_results.md (outcome table; tests table, row G1 full minus input totals, row full minus input totals, change score; "By the plan"; limits); analysis_plan_coarse.md ("Scores and tests": change scores reported without a prediction; "What each outcome means": G1 fails, quoted in full) -->

Two planned comparisons under other metrics failed (Results, section 5, and Supplementary note 4; tests over single
stimuli, descriptive). Under rank correlation the correction is worse than no correction in one of the four primary
directions (-0.075, p = 2e-04) and in one direction between the two sides of FlyWire (-0.090, p = 3e-11). Under
the planned median absolute log error, where lower is better, the correction beats no correction in 4 of 4
directions (0.452 to 0.696 against 1.464 to 1.574) and the prediction that it beats the best learned map failed
in 4 of 4 (the learned map scores 0.003 to 0.037; median differences of -0.416 to -0.649). The plan fixed that
such a failure is reported next to the main result with the same prominence. We consider the metric ill-defined
as we wrote it, for the reason given in Supplementary note 4, which we found only after the run; a corrected
version favours the correction over both in 4 of 4 directions but is post hoc. The result with the 100 loudest
units removed rests on 32 to 51 stimuli per direction. Every predictor here is fitted by least squares on rates, so
all are tuned towards the main metric (Pearson correlation of rates); a predictor fitted under another metric might
rank differently.

<!-- sources: metrics_results.md (outcome table; four per-direction tables; within-one-animal table; M4 paragraph; limits: fitted by least squares on rates); analysis_plan_metrics.md (consequences: Q2 failing while Q1 holds) -->

## Discussion

In the Shiu et al. model, how FlyWire and the male CNS differ in their response to an unseen touch or taste
stimulus can in large part be predicted from how their wiring differs at the level of cell types. Assuming matched
cell types respond alike leaves a pattern correlation of 0.63 to 0.70; a threshold-linear forward model with two
fitted parameters, given the other connectome's cell-type wiring, reaches 0.85 to 0.91; the model's own
trial-to-trial agreement is 0.99. Scored on the change alone, the same model reaches 0.756 to 0.830 against a
ceiling of 0.971 to 0.977 (section 4). Given the wiring of the source's other side in place of the target's, the
prediction scores 0.687 to 0.728 on the whole response, close to the uncorrected level from FlyWire left to male
left (0.687 against 0.691) and above it in the other three directions (0.696, 0.728 and 0.693 against 0.633, 0.696
and 0.635; a difference we did not test), and well below the true target's
wiring in all four directions (section 3). The prediction survives removal of the units next to the stimulated
neurons and holds in other point-neuron model classes on the same wiring.

All of this is simulated, and that is the main limit. No fly has both a connectome and recorded activity. The two
planned comparisons with recordings did not pass: the model's auditory response by neuropil fell short of the
planned threshold once neuropil size was controlled, and the spread of antennal-lobe wiring across connectomes was
not related to the spread of recorded odour responses between flies, in a test with low power. There is one pair of
connectomes, in which sex, individual and reconstruction pipeline are confounded, and the attempt to repeat the
result with a third connectome (BANC) did not pass (Limits). What is shown is a property of this model on these
two wirings; whether real activity differences follow wiring differences in the same way is untested.

A sceptical reader should take two further things from the Results. First, the source's activity adds nothing we could
show. A predictor computed from the stimulus and the target's wiring, without the first connectome's response to
the test stimulus, is not beaten by the wiring correction in any direction on either score. On the whole response
it never sees that response; it scores 0.890 to 0.906 where the correction scores 0.846 to 0.910, and it is
significantly ahead in one direction (FlyWire right to male right, by 0.025, p = 2e-05; from male right to
FlyWire right it is ahead by 0.010, p = 0.02; section 2). On the change the source's response enters it only as the baseline subtracted to form the
predicted change (the stimulus-only model minus the source activity); it scores 0.778 to 0.797 where the correction
scores 0.756 to 0.830, and neither is significantly ahead of the other in any direction by the rule of section 4
(its only lead, -0.015 over channel sets from FlyWire right to male right, has p = 0.014; the correction's lead of +0.023 over channel sets,
p = 0.009, is not seen over single channels, p = 0.524). A difference in summed input
with no transfer function and no fitted parameter already scores 0.520 to 0.577 on the change. The result can
therefore be read this way: this model's response to these stimuli is close to a thresholded linear function of
cell-type input weights, and the two wirings differ enough for that to matter. Second, part of
the gain is coarse: how much input each cell type receives carries about a quarter to two fifths of it, and wiring
specific to cell types beyond that is shown in 3 of 4 directions on the whole response (section 3; taken up below).

Section 4 gives the phrase "predicts activity differences" a testable content. With the source's activity
regressed out of both sides, the change the wiring model predicts correlates with the target's simulated activity;
it does so with the target's wiring and much less with the wiring of the source's other side (0.151 to 0.389); and
it fits the stimulus it was computed for better than other stimuli of the same fold (0.202 to 0.213 against
those). All three were predictions and held over channel sets and over single channels in all four directions.
The phrase does not mean three other things. It does not mean that activity is translated from one connectome to
the other: as set out above, a predictor that sees only the stimulus and the target's wiring does as well, and on
the change score the stimulus-only model scores 0.672 to 0.751, the wiring correction is ahead of it in two of
four directions only, and it is ahead of the stimulus-only model minus the source's activity in none. We had begun
with the translation framing and changed it when a control planned for that purpose came out this way. It does
not mean that the whole difference is predicted: a gap to the ceiling remains on both scores, and regressing the
source out removes only its linear part. And it is not a statement about flies. The "difference" is between two
datasets run through one model with shared parameters.

Much of what is predicted is shallow. The difference in summed synaptic input between the two wirings, one step
from the source's activity with no transfer function and no fitted parameter, already scores 0.520 to 0.577 on the
change. The full wiring correction is ahead of it by +0.157 to +0.256 over channel sets (tested), and of that lead
the two further propagation passes account for +0.076 to +0.116 (tested, the full correction against the
correction with no extra passes). With no extra passes the wiring correction scores 0.632 to 0.712 on the change
and 0.796 to 0.866 on the whole response, where the full correction scores 0.846 to 0.910 and no correction 0.633
to 0.696. So most of the gain over no correction is there after one step of propagation from the source's
activity, a shallow and largely feedforward computation, and what the further passes add is smaller. This fits the
regime the test stimuli put the model in. About 50 of some 2,000 units are active per stimulus, and for sound the
model's response stays within a few hundred neurons near the periphery.

The result is weakest where the evidence points to more than a shallow step. On units with no direct input from
the stimulated neurons the correction scores 0.611 to 0.843, lower than on all units, although its gain over no
correction holds there; units two synapses from the stimulated neurons remain in that set. As the male CNS
approaches the runaway state the scores fall: 0.797 to 0.843 at 1.2 times the calibrated weight scale and 0.629 to
0.773 at 1.4 times. For olfactory input, where the model ignites, nothing could be tested. Section 5 moves the input
away from the sensory periphery by driving non-sensory cell types. The predictions hold there, with a gain over no
correction of +0.047 to +0.071, about a third of the +0.155 to +0.195 under sensory drive, and the shallow pattern
repeats: summed input with no fitted parameter scores 0.376 to 0.452 on the change and the correction with no
extra passes 0.599 to 0.699, where the full correction scores 0.628 to 0.755. That study has its own limits.
Forced firing of these types is not a physiological stimulus, the types are one draw of 40 from the 241 eligible
ones, the pilot keeps the channels that do not ignite the model, which selects for weak or local effects, and the
uncorrected agreement is higher there (0.784 to 0.806). It changes where the input enters; it does not vary
recurrence. No study here varies the amount of recurrence directly, so the statement that the result weakens with
depth is a reading of where the scores fall and not a tested prediction. It is also why the result should not be
read as a claim that a cell-type forward model captures the dynamics of this network.

Is the correction more than coarse normalisation? A related analysis found that a similar correction keeps much of
its effect when cell-type matches are shuffled (Peng and Li), which would make it normalisation as such. The
shuffle control of section 3 speaks against that reading for ours. When the wiring given to the model has its cell
types relabelled within the same cell class and size bin, the correction scores 0.306 to 0.339, below no correction
(0.633 to 0.696), in every one of 20 seeds and in all four directions, and it keeps none of the gain. The loss is
graded: with 10 % of types shuffled 0.742 to 0.879 of the gain is kept, with 50 % -0.298 to 0.153. The caveats
matter. A relabelled wiring is a wrong wiring, not a missing one, so the analysis shows that a wrong assignment of
wiring to cell types hurts and that the gain needs the right assignment beyond class and size; it does not measure
what a correction built only from coarse properties would achieve. The coarse corrections of section 3 measure it,
each giving the model the source's wiring rescaled to coarse quantities of the target. What held: neither keeps
half of the gain in any direction; scaling by blocks of cell class and size keeps -0.085 to 0.116 and is not shown
to beat no correction in any direction. What failed: the planned prediction that the full correction beats both
coarse corrections in all four directions held in 7 of 8 comparisons. Against scaling each cell type's input to
the target's total, which keeps 0.239 to 0.383 of the gain, the full correction is ahead over channel sets in male
left to FlyWire left (+0.102) but not shown ahead over single channels (+0.031, p = 0.111). On the change score,
for which no prediction was made, the full correction is ahead of both in all four directions (descriptive). The
answer is therefore partial: the correction is mostly not coarse normalisation in the sense of these two
constructions, but how much input each cell type receives carries part of it, about a quarter to two fifths of the
gain. The comparison of true against shuffled wiring is weak taken alone, because in the dry run it favoured the
true wiring even against responses reassigned to other stimuli. The strata use FlyWire's class annotation and
neuron counts only, and the analysis was run on the main study's library alone. Coarse normalisation is still a
condition of the result: the weight calibration is one scalar per connectome, and in the uncalibrated runs the
correction is ahead of the best learned map in one of four directions only (section 6).

The learned maps tell a narrower story than "learning fails". Fitted on a channel, they reproduce the other
connectome's response to mixtures of that channel almost to the ceiling, better than the wiring model. On channels
they were not fitted on they add at most 0.017, with tuning grids widened by a rule fixed in advance and up to four
times the paired data (the perceptron's searches often ended at a preset bound while still improving slightly).
On the change score the two frozen-grid maps reach 0.090 to 0.259. With 25 channels of two senses this is the
narrow-training-set effect known from hyperalignment (Haxby et al. 2011), and models trained on large, naturalistic
stimulus sets do predict responses to new stimuli (Feilong et al. 2023; Wang et al. 2025). What the comparison shows is that the wiring carries
information about unseen channels that paired activity on other channels does not. The comparisons with learned
maps on the whole response were tested over channel sets only.

What differs between the two connectomes cannot be separated with existing data. Two reconstruction-only pairs
narrow it. Proofreading stage contributes almost nothing. The synapse detector alone produces 0.29 and 0.41 of the
between-connectome shortfall once weights are calibrated, and as much as a change of connectome when they are not. That
last result is the one we would stress to anyone comparing connectome models: an overall difference in detected
synapses, left uncorrected, looks like a difference between brains. It agrees with the report that detector
differences rival between-fly differences in a compass circuit (Yad and Nabila 2026). The wiring model also predicts
part of the effect of a detector change (gains of +0.018 to +0.078, with calibration only), which fits reading the result
as "wiring differences, whatever their origin, predict activity differences in this model".

The other limits are substantial. The same wiring generates and predicts the activity. The main result, the
shuffle and the change score all rest on one pair of connectomes, four simulations and 25 channels, and the
non-sensory-type study (section 5) on the same pair. With a third connectome the result did not pass: the
correction beat the best learned map in only 2 of 4 directions in each pair with BANC, before and after a post
hoc correction of our analysis. Stimulation chosen from the wiring did not bring one
connectome's undriven cells closer to the other's. Where the model could be set against recordings, at the level
of neuropils and for sound, its placement of activity was not supported beyond neuropil size at the threshold we
had fixed, and its response stayed near the periphery while recorded responses were widespread. A connectome alone
often does not substantially constrain dynamics when cell parameters are unknown (Beiran and Litwin-Kumar 2025), and measured signal
propagation in *C. elegans* departs from anatomy-based predictions (Randi et al. 2023). Nothing here predicts anything for an individual fly.

Three uses follow from the Results, each within the limits above. First, a modeller who moves a result from
FlyWire to the male CNS, or the reverse, can predict much of how the simulated response will change from the two
wirings at the level of cell types, with two parameters fitted on the source connectome alone, and can see which
cell types the prediction says will change. Part of that prediction comes from how much input each cell type
receives and not from which partners provide it (section 3). Where the prediction fails, as for smell and for
the third connectome, that failure is itself a warning that the result does not transfer for reasons the wiring
model does not capture. Second, the reconstruction pairs give practical guidance on which build to simulate:
proofreading stage changed the model's response hardly at all (v630 predicts v783 at the trial-to-trial
ceiling), while a change of synapse detector moved it by a large fraction of the difference between connectomes
(section 6), and the weight calibration has a range within which the result holds (section 5). Third, the
checks used here can be reused by anyone who claims that two connectome models differ in function: test on stimuli
held out from all fitting, score the difference itself and not only the whole response, compare with maps learned
from paired activity, and give the model wrong and coarse versions of the wiring. In our hands each of these checks
changed what we could claim. FlyWire and the male CNS also differ in sex, so the wiring model gives, for each
stimulus channel, a prediction of how a female and a male connectome differ in the model's response. These are
predictions about connectome models, with sex confounded with individual and reconstruction; whether any of them
holds in flies is an experimental question that this paper does not address.

What would change the picture: recorded activity from flies that also have connectomes; a second pair of
connectomes in which the result passes or clearly fails; sensory stimuli beyond touch and taste (section 5
drives non-sensory cell types directly, which is not a sensory stimulus, and is one draw of types); a study that
varies the amount of recurrence, or a model regime in which activity spreads further, so that the contribution
of recurrence can be measured; coarse corrections other than the two of section 3, in particular ones that do
not start from the source's own cell-type wiring; learned maps of kinds other than the six learners tried here, or trained on stimulus sets
richer than 25 channels of two senses; and a version of the model in which olfactory input gives graded
responses (Supplementary note 1).

<!-- sources: Table 1, Results sections 2 to 6 and Supplementary notes 1 to 6 above with their sources; coarse_results.md (outcome table G1, G2 with fractions kept; scores table; tests table rows G1, coarse minus no correction, change score) and claim.md (Coarse corrections: about a quarter to two fifths; 3 of 4 and 4 of 4) for the coarse-correction sentences; controls_results.md (medians table: S-forward, W-diff with the source's other side); central_results.md (K0 table) and central_change_results.md (change scores table) for the non-sensory-drive sentences; results/central/driven_types.json (n_eligible 241); threeanimal2_results.md and threeanimal2_sensory_results.md (2 of 4 against the best learned map); change_results.md (change scores table; tests table: C1 to C3, W-diff minus difference in summed input, minus no extra passes, minus stimulus-only change, minus stimulus-only model minus source activity; limits); official_rerun_results.md (controls and secondary predictors table: W-diff, 0 extra passes); shuffle_results.md (scores table; gain table; H2); analysis_plan_shuffle.md (dry run); controls_results.md (K3, K4); calib_results.md (scores at 1.2 and 1.4 times); pacheco_results.md and claim.md (response near the periphery; about 50 of some 2,000 units); related_work_closest.md (Peng and Li, caution 5; Yad and Nabila headline numbers); related_work.md (sections B, C, D) -->

## Methods

### Model and simulators

The neuron and synapse model is the leaky integrate-and-fire model of Shiu et al. (2024) with its published
parameters, applied unchanged to every connectome: the weight of a connection is its synapse count times a weight
per synapse (0.275 mV in FlyWire) times the sign of the presynaptic neuron; the threshold is -45 mV, the membrane
time constant 20 ms, the refractory period 2.2 ms and the synaptic delay 1.8 ms; resting and reset potential are
both -52 mV, the synaptic time constant is 5 ms and the integration step 0.1 ms (the defaults of
`src/flyalign/params.py`, which are those of the published model; the `params` entry of the simulations' meta
files records the values used, except in the first stimulation and synthetic studies, which predate it). The model has no intrinsic noise: all
randomness is the Poisson input. Stimulated sensory neurons act as relays (68.75 mV per input event, no refractory
period).

Two simulators were used. A NumPy re-implementation reproduces the reference Brian2 code spike for spike on two
whole-brain input rasters (13,975 of 13,975 and 10,091 of 10,091 spikes). A GPU implementation with integer
delivery reproduces the NumPy one: over the whole library of the main study and both mismatch variants, 1,010
stimuli were compared and none differed. Each model class of Results section 5 (Supplementary note 4) was tested against a dense
implementation written from its equations, and the standard model run through that code path reproduced the main
study's spike counts in all four instances.

<!-- sources: phase0_report.md (summary; findings 1, 3, 4); analysis_plan_mismatch.md (threshold, membrane time constant); analysis_plan_modelclass.md (delay; tests); claim.md and related_work_closest.md (0.275 mV); official_rerun_results.md (runner check); modelclass_results.md (anchor) -->

### Connectomes and builds

- **FlyWire v783**, from the files released with the model (Shiu et al. 2024 used v630; the released repository now
  ships v783), cell types and sides from Schlegel et al. (2024):
  138,639 neurons, 15,091,983 connected pairs, 54,492,922 synapses. This file equals the Buhmann synapse table
  with no minimum count. Signs as released (from predicted transmitters).
- **Male CNS v1.0**, from the official flat files, nerve-cord neurons removed: 146,221 neurons, 21,884,935
  connections, 101,220,515 synapses. GABA, glutamate and histamine inhibitory, everything else excitatory.
  The official-file loader (`Brain.malecns_official`) applies this rule to the `consensus_nt` column of
  `body-neurotransmitters-male-cns-v1.0.feather`; a neuron with no entry counts as excitatory. Others report that
  male CNS results depend on which transmitter column is used.
- **Weight calibration (wiring only).** One scalar multiplies a connectome's weights: the median, over cell types
  shared with FlyWire, of FlyWire's mean input synapses per neuron divided by the connectome's own. For the male
  CNS: 0.5583 over 6,949 types (interquartile range of the per-type ratio 0.42 to 0.70). No activity is used.
- **Side labels of ascending types (relabelling).** For the 132 cell types whose input pattern matches FlyWire only
  with left and right exchanged (127 of them ascending; correlation margin fixed in `docs/analysis_plan_sidefix.md`),
  the male side labels are exchanged; this uses wiring only, no activity (`docs/sidefix_results.md`). The same rule
  was applied to BANC for the three-connectome analyses (75 types flagged, 71 of them ascending;
  `results/sideflip_banc/results.json`).
- **FlyWire v630**: 127,400 neurons, weight scale 1; 106,220 neuron IDs are shared with v783.
- **FlyWire v783 with Princeton synapses**: rows between the model's neurons, autapses dropped, counts summed over
  neuropils, every pair kept. Of the presynaptic neurons, 138,001 keep the sign they have in the released file and
  615 without output there take the Princeton transmitter label. Calibrated to the released FlyWire: 0.7284.
- **BANC v888** (limits only): 124,943 neurons, 7,972,989 connections, 22,639,184 synapses; calibration 2.0857.
- An **instance** is a connectome and a stimulated side: FlyWire left, FlyWire right, male left, male right.

<!-- sources: syndet_results.md (the two connectomes; weight scales); official_rerun_results.md (what was run); analysis_plan_crossanimal.md (brains; calibration; interquartile range); recon_results.md (neurons); analysis_plan_syndet.md (build rule); threeanimal_results.md (BANC row) -->

### Stimulus library and folds

Candidate channels are sensory cell types of the FlyWire classes gustatory or mechanosensory with at least five
neurons on each side in both connectomes, cell types whose name contains "unclear" excluded: 26 candidates. In a pilot every candidate was stimulated alone at 100 Hz
for 0.5 s, twice, in all four instances, and a channel was dropped if it tripped the ignition guard in any
instance; one was (LB1e, male left), leaving 25. The library is a fixed function of the channel list and a seed:
channels are shuffled into five folds; per fold, every channel alone twice and 26 mixtures of two or three
channels of that fold, with rates drawn uniformly from 20 to 100 Hz per channel; the last six mixtures of each
fold are reserved. That gives 180 stimuli, each 0.5 s, two trials with independent Poisson input.

**Ignition guard.** The model has a known runaway state. A trial is stopped when it produces more than 2,000 plus
twice the number of stimulated neurons spikes in any 10 ms window, and a stimulus that trips the guard in any
instance of a comparison is excluded from that comparison and counted. In the main study 2 and 1 of 180 stimuli
tripped it in the male left and right instances and none in FlyWire.

**Tests.** New-channel test (primary): for each fold, everything fitted is fitted on the non-reserved stimuli of
the other four folds and tested on every stimulus of the left-out fold, so no channel of a test stimulus was seen
in fitting. Known-channel test: fit on all non-reserved stimuli, test on the reserved mixtures.

<!-- sources: analysis_plan_crossanimal.md (stimuli; comparisons); official_rerun_results.md (pilot rule; guard counts); syndet_results.md (simulation table: FlyWire guard counts) -->

### Units and metric

A unit is the mean firing rate of a cell type on the stimulated side or on the other side. Cell types are eligible
if they have at least one non-sensory neuron on each side in both connectomes (6,949 types). Analysed units are
groups with no sensory neuron in either connectome that are active in the source or the target for at least one
analysed stimulus: 2,260 for the left pair and 1,619 for the right. The metric is the Pearson correlation across
units between a prediction and each trial of the target, averaged over the target's trials; the ceiling is the
correlation between the target's two trials; summaries are medians over stimuli.

<!-- sources: analysis_plan_crossanimal.md (units and metric); official_rerun_results.md (eligible cell types; units) -->

### Predictors and the transfer function

Group-level wiring: S[p, q] is the signed synapse count from cell-type group p to group q, sensory groups
included, times the connectome's weight scale. The expected drive onto group q is d(q) = sum over p of
S[p, q] r(p) / n(q), with r(p) the mean rate of group p and n(q) the number of neurons in q. The transfer function
is f(d) = a max(d - theta, 0); a and theta are fitted by least squares on the source connectome's own drive and
response, on fitting stimuli only. The grid of theta is 0 and the 5th, 10th, ..., 95th percentiles of the positive
drives (20 values); for each theta, a is the least-squares slope. These two numbers, fitted once per fold, are the
only parameters of the wiring model.

- **r0**: the source's activity, matched by cell type.
- **W-diff**: max(x + f(d_target) - f(d_source), 0), where x is the source's activity and the two drives are
  computed from x through the target's and the source's wiring; two further propagation passes with the sensory
  groups held at their driven rates (three drive computations in all). The number of passes was selected in an
  earlier within-FlyWire study and fixed thereafter. It uses no activity of the target.
- **W-forward**: f of the drive through the target's wiring, without anchoring on x.
- **S-forward**: stimulated groups held at the nominal rate (rate times the number of stimulated neurons of that
  type and side in the target, over group size, times one gain fitted on the source); every other group starts at
  zero; the same transfer function and number of drive computations as W-forward.
- **Learned maps**: a global gain, a gain per unit and a ridge map anchored at the identity, tuned by
  cross-validation inside the fitting stimuli (the main study); and, tuned by leaving whole channel folds out,
  ridge, reduced-rank ridge, Gaussian-kernel ridge on log(1 + rate) and a one-hidden-layer perceptron, plus a
  hybrid ridge whose inputs are chosen from the target's wiring. Grids were fixed before fitting. In the
  widened-grid study the same learners, and a gain per unit tuned by channel folds, were refitted with predictions
  clipped to 0 to 454.5 Hz (the highest rate the refractory period allows) and each grid extended, at most six
  steps per side, while its edge still gained more than 0.001 in the inner cross-validation; the rule, the step
  sizes and the bounds were fixed before fitting.
- **Wiring controls**: the target's wiring replaced by the source connectome's other side mirrored into the frame,
  by a permutation of the target's eligible non-sensory types with sensory types in place, or by the target's
  other side.

<!-- sources: analysis_plan_wiring.md (group-level anatomy; predictors; fitting); analysis_plan_crossanimal.md (predictors); analysis_plan_controls.md (K1, K3); analysis_plan_baselines.md (learners); analysis_plan_learners.md (clipping, widening rule); learners_results.md (header) -->

### Statistics

The primary test, used for every comparison from the controls study on, averages the per-stimulus difference
between two predictors within each distinct channel set (stimuli that share fold and channels and differ only in
rates) and applies a Wilcoxon signed-rank test over channel sets. A comparison holds in a direction when the
median is positive and p < 0.01 (two-sided test; the sign is read from the median); a prediction holds when it
does so in all four primary directions, which are reported separately and never pooled. No correction for
multiple comparisons is applied: each plan fixed a small number of named predictions in advance, each must hold in
four directions at p < 0.01, and the remaining comparisons are reported as descriptive. The first studies were planned with a test over single stimuli; the audit
pointed out that this treats rate variants of one channel set as independent, so stimulus-level p-values are given
as descriptive only. Channel sets are not independent of each other either: 93 to 98 sets per direction are built from 25
channels and a channel appears in several of them, so where a test over single channels exists (the stimuli that
drive one channel alone, averaged per channel, 20 to 25 channels) it is reported first and the test over channel
sets second. Single channels are not fully independent either: the channels of one fold share a fit, since
everything tested on a fold is fitted once on the other four. Such a test exists for the wiring correction
against no correction (section 2), for every comparison of section 4, whose plan required both levels, and for
the change-score comparisons of non-sensory drive (section 5 and Supplementary note 6; 32 to 33 non-sensory
channels). It does not exist for the comparisons with learned maps in section 2, for the wiring controls of
section 3, or for the whole-response comparisons of non-sensory drive, which rest on channel sets.

<!-- sources: analysis_plan_controls.md (statistic); audit_2026-12-02.md (finding 6); analysis_plan_change.md (both levels required); change_results.md (limits: channels of one fold share a fit); central_results.md (every test over channel sets); central_change_results.md (tests table, channel counts); controls_results.md (channel sets per direction); results/crossanimal_official/results.json (channel_level) -->

### Reconstruction pairs, weight scale, model classes

*Proofreading pair.* FlyWire v630 simulated with the official library (stimuli containing one channel with too few
typed neurons in v630 left out); units restricted to types with readout neurons on both sides in v630; a v630
group is the mean over neurons that kept their ID.

*Synapse-detection pair.* Three new sets of simulations (Princeton build calibrated, Princeton build at scale 1,
male CNS calibrated to the latter) with the official library. Before anything else was read, the analysis had to
reproduce the controls study on the released FlyWire and its male CNS, and did.

*Weight scale.* Twelve simulations of the male CNS at six multipliers of its calibrated scale; a multiplier is
testable in a reading if at least 90 of 180 stimuli remain in every direction.

*Model classes.* Heterogeneous cell types: two log-normal factors per cell type (median 1, log-standard-deviation
0.25) on the distance from rest to threshold and on the membrane time constant, shared between connectomes or
drawn independently. Conductance-based synapses: reversal potentials 0 mV and -80 mV. Rate network: rate dynamics
through the steady-state transfer function of the same neuron. Constants were fixed before running and each class
was run once.

*Mismatch.* Male CNS only: threshold gap raised by 25 %, or weights multiplied by 1.25 with a membrane time
constant of 16 ms.

<!-- sources: analysis_plan_recon.md; recon_results.md; analysis_plan_syndet.md; syndet_results.md (check); analysis_plan_calib.md; analysis_plan_modelclass.md; analysis_plan_mismatch.md -->

### How the work was planned and checked

Each study has a plan that states its question, what had already been seen, the simulations, the analysis, the
predictions and what each outcome would mean. The plan was committed to the repository before the simulation or
analysis it describes; Supplementary Table 1 (`docs/preregistration_table.md`, generated from the git history) lists
the 30 plans with the commit and date of each freeze and checks, for the 28 with a results document, that the
freeze commit precedes the first commit of a results document that cites the plan (it does in all 28). Deviations are listed at the end of each results document, and anything computed beyond a
plan is labelled post hoc or exploratory there and here. Results documents are generated by scripts from result
files. Several analyses begin with a check that they reproduce an earlier analysis to four decimals before
anything new is read.

After the main results existed, a separate reader was given the analysis code without our conclusions and asked
for reasons the headline comparison could be wrong or unfair. It found no path by which the target's activity on
held-out channels reaches the wiring correction and no leakage across channel folds. It found that the two
original controls could not fail; that nothing showed what the source's activity adds beyond the stimulus; that
the same channel stimulates different numbers of neurons in the two connectomes; that the score may rest on few
units near the periphery; that the stimulus-level p-values were pseudoreplicated; that the learned-map grids sit
at their regularised edge; and an error in the three-connectome analysis. The controls of Results section 3, the
stimulus-only predictor of section 2, the checks of section 5 on units without direct input and on
stimulated-neuron counts, the change of primary statistic, the post hoc three-connectome correction and the
widened-grid study (Supplementary note 2) are the responses.

One plan omitted something it should have contained. The plan for the olfactory study did not name the runaway
state as the expected obstacle, although the project's first study had recorded that 50 of 53 olfactory stimuli
ended in it. That record was on file and was not recalled when the plan was written; the note written before the
exploratory lower-rate runs lacked it as well and was amended after them (Supplementary note 1).

<!-- sources: audit_2026-12-02.md (sound; findings 1 to 7; what changes now); analysis_plan_controls.md (why); analysis_plan_learners.md (why); modalities_olfactory_results.md (Reading, first item); exploratory_olfactory_dose.md (added after the run) -->

## Data and code availability

**Connectomes and annotations.** FlyWire v783 as distributed with the Shiu et al. model
(github.com/philshiu/Drosophila_brain_model, commit 91bdd1e, 2024-09-14); FlyWire cell types and sides from
github.com/flyconnectome/flywire_annotations (commit a83b277, 2026-09-29); the male CNS v1.0 official flat files
(connectome weights and body annotations at minimum confidence 0.5, body neurotransmitters; Berg et al. 2026);
BANC release 888 (edge list and metadata; Bates, Phelps et al. 2026); the Princeton synapse table for FlyWire v783
(`connections_princeton_no_threshold.csv.gz`, FlyWire Codex storage, `codex/data/fafb/783/`; Yu et al. 2025). All were downloaded on 2026-12-01; the code records each input file's SHA-256 in every result file.
No connectome data are redistributed with the code.

**Recordings.** Median auditory responses of Pacheco et al. (2021) and the antennal-lobe responses of Churgin et
al. (2025), as published by the authors.

**Code.** All simulation and analysis code, the frozen analysis plans with their commit history, and every result
file named in the text are in the project repository [repository address and commit to be added on release].
Simulations ran on NVIDIA L40S GPUs with PyTorch 2.15.0 (CUDA 13.2), Python 3.13.18, NumPy 2.5.3 and SciPy 1.18.1;
the reference simulator is Brian2 2.11.0, against which the PyTorch simulator matches spike for spike on CPU.
Exact package versions are in `requirements-lock.txt`.

**Author contributions.** E.S. is the sole author: he designed the study, ran the simulations and analyses, and wrote
the paper. **Competing interests.** None. **Funding.** This work received no specific funding. Simulations were run on
computing resources of the Georgia Institute of Technology.

**Use of AI tools.** An AI assistant (Claude, Anthropic) was used throughout: to write and run the analysis code,
operate the computing cluster, check references and draft and edit the text. Each analysis plan was frozen in the
repository before its analysis ran, and every number in the paper is generated from, or checked against, a result
file in the repository. The author directed the project and takes responsibility for its content.

## Supplementary note 1: olfactory ignition

There is no result on this paper's question for smell: the planned olfactory study was not testable (Limits,
"Touch and taste only"), because driving olfactory receptor neurons puts this model into a runaway state. This note
pools what is known about that state, with all reservations. Only the pilot at 100 Hz was planned; everything else
is exploratory and tests no prediction. No comparison between the two connectomes was computed on any olfactory
simulation.

*The state.* It was reported before us (issue 11 of the model's repository) and is not specific to smell: in our
first study of FlyWire, 50 of 53 olfactory stimuli at 100 Hz ended in it, as did all hygrosensory and
thermosensory stimuli and one gustatory one. In the planned pilot (51 olfactory channels, each alone at 100 Hz,
0.5 s, two trials) the guard stopped 47 and 47 channels in FlyWire (left, right) and 46 and 49 in the male CNS,
at a median of 40 and 50 ms after onset; 43 were stopped in all four instances and one (ORN_DA3) in none. In the
main study it stops 2 and 1 of 180 touch and taste stimuli in the male CNS and none in FlyWire. The male CNS has
its own transmitter predictions and its calibrated weight scale, so the behaviour does not belong to the FlyWire
files alone.

*The active set (FlyWire, first study).* In the stimuli that ended in the runaway state about 8,000 neurons were
active, among them about 3,300 of 5,177 Kenyon cells, and the active sets after two different triggers had a
Jaccard index of 0.96. That is our only comparison of set identity: two triggers, in FlyWire. For the male CNS
we have counts of active neurons only; whether its active set is the same from channel to channel, or matches
FlyWire's, was not computed.

*With the guard ten times higher (exploratory; left side of each connectome).* No trial was stopped. Activity
then averages 4,399 (FlyWire) and 3,770 (male CNS) spikes per 10 ms over the run, and the median number of
neurons firing other than the stimulated ones is 8,375 and 7,875, close to the largest of any channel (8,435 and
8,121). These are totals over a run. No time course was examined, so we can say that activity stayed under the
raised guard for 0.5 s, not that it levels off.

*Which cells fire (exploratory; spikes up to the stop in the planned pilot, summed over trials and stopped
channels).* By cell type the most spikes come from the Kenyon cell types KCg-m and KCab and the antennal-lobe
local neuron type lLN1_bc, followed by lLN2 types, in FlyWire; in the male CNS the order is KCg-m, lLN1_bc,
lLN2P_b, lLN2X12, KCab. By FlyWire cell class, ranked by spikes, the largest group in FlyWire is neurons with
no class annotation. On the left side, and with both sides summed, it is followed by Kenyon cells, antennal-lobe
local neurons, antennal-lobe projection neurons and lateral-horn local neurons; on the right side antennal-lobe
local neurons come before Kenyon cells and the rest of the order is the same. A median of 2,555 to 3,430 other neurons had fired by the stop (range over the four
instances). These counts show which cells have fired most by the stop, not which cells start the runaway.

*Lower rates (exploratory; 50, 25, 12.5 and 6.25 Hz, 0.5 s, two trials; table under Limits).* Fewer channels are
stopped as the rate falls, and a channel that stays under the guard mostly evokes little downstream: the median
number of other neurons firing is 11.5 to 49 over the four instances at 100 Hz and 0 to 8 at the lower rates. At
none of the five rates does a channel stay under the guard in all four instances with at least ten other neurons
firing in each. This looks all or none, with three reservations. The runs last 0.5 s and have two trials. Four
cases under the guard do show a sizeable response: 92 other neurons (ORN_DC4, male right, 100 Hz), 85 (ORN_V,
FlyWire left, 25 Hz), 818 (ORN_VM6v, FlyWire left, 12.5 Hz) and 473 (ORN_DC4, FlyWire right, 6.25 Hz). And a
channel that is not stopped at a low rate may only be slow: at 50, 25 and 6.25 Hz the latest stops fall in the
last 10 ms of the run, and in an earlier sweep of ten channels in FlyWire (0.5 s, one trial) the stops at 5 and
10 Hz came 70 to 370 ms after onset.

*What was changed, and where.* In FlyWire only (100 Hz, 0.5 s, one trial per case): making the two il3LN6 neurons
inhibitory, the correction proposed in issue 11, stops the runaway from one taste channel (LB3b) but from none of
five olfactory, one hygrosensory and one thermosensory probe stimuli; literature signs for all 2,890 neurons
whose label contradicts the released file do not stop it for these seven either; and removing all synapses onto
sensory neurons does not prevent it. In both connectomes we varied the stimulation rate and the guard. No change
of sign or wiring was tested in the male CNS, and in neither connectome other weights or forms of olfactory input
or runs longer than 0.5 s at the lower rates.

*Candidate mechanisms (hypotheses; none was implemented or tested here).* A reader who knows the fly's olfactory
system will expect several things that this model lacks and that could limit the drive receptor neurons deliver.
(a) Short-term depression at the synapses from receptor neurons to projection neurons; the model's synapses have
fixed weights. (b) Presynaptic inhibition of receptor-neuron terminals by local neurons; in the model an
inhibitory synapse acts on the postsynaptic membrane potential only, and stimulated receptor neurons are driven
as relays (Methods). (c) Feedback inhibition of Kenyon cells by APL, a non-spiking neuron; the model has only
spiking point neurons with one threshold. (d) The weight per synapse is one number for the whole brain, set by
Shiu et al. so that sugar input at 100 Hz gives about 80 % of the maximal firing of the motor neuron MN9; nothing
ties it to the olfactory pathway. `[CHECK: references for (a) to (c); none is in this draft's reading list.]`
The sign tests above make the known sign errors an unlikely sole cause in FlyWire. They say nothing on
(a) to (d).

*What would make smell testable.* Most olfactory receptor neurons project to the antennal lobes of both sides
`[CHECK: reference; not verified by us in either connectome]`, so driving the left or the right neurons of one type
is nearly the same stimulus, and left and right would not be distinct stimuli for smell even in a model that
responded in a graded way. A test would need a model version, fixed under a new
frozen plan before any comparison between connectomes, in which single olfactory channels evoke graded,
channel-specific activity under the guard in all four instances for at least ten channels; a design that does not
rely on left and right; and runs long enough to show a stable response. Nothing here says that the wiring model
fails for smell: it was not asked, and it is not built to predict a state that looks alike whichever channel is
driven. Nothing here is a finding about olfaction in the fly either.

<!-- sources: modalities_olfactory_results.md (outcome; pilot table and the line under it; "What had fired at 100 Hz" table; lower-rate table; guard table; Reading); results/modalities_olfactory/pilot_look.json (spikes_by_class, spikes_by_cell_type; medians of other neurons for channels not stopped: 14.5, 11.5, 19, 49); results/modalities_olfactory_dose/r*/pilot_look.json (items: the four cases under the guard with 50 or more other neurons; latest stop per rate); results/twins/ignition_sweep.json and scripts/ignition_sweep.py (ten channels, 0.5 s, one trial; stops at 5 and 10 Hz at steps 700 to 3,700 of 0.1 ms); results/twins/sign_probe.json and scripts/sign_probe.py (variants of 2 and 2,890 neurons; 100 Hz, 0.5 s); ladder_results.md (sign-correction robustness); study_design.md (50 of 53 olfactory, all hygro- and thermosensory, one gustatory; about 8,000 active neurons, about 3,300 of 5,177 Kenyon cells; Jaccard 0.96; synapses onto sensory neurons removed, stated there with no result file); exploratory_olfactory_dose.md (written before the run); related_work.md (section B: Shiu et al. free parameter; issue 11); official_rerun_results.md (guard trips in the main study); syndet_results.md (FlyWire guard counts) -->

## Supplementary note 2: maps learned from paired activity

This note gives the two learned-map studies summarised in Results section 2. The ridge map of the main study was
tuned by a cross-validation that mixes channels, so a separate planned study tuned five learners by leaving whole
channel folds out, at a quarter to four times the paired data of the main study (about 30
to 480 fitting stimuli). The tests and differences of that study are over single test stimuli (paired medians
over stimuli), as its plan fixed, so its p-values and verdicts are descriptive; the test over channel sets came
with the later studies. Ridge and kernel ridge then beat no correction on new channels in three or more
directions at some size, and reduced-rank ridge in at most two, by small amounts: the largest gain of any of them at
any size is 0.015. More data does not close the distance to the
wiring correction: for the best learner the wiring correction is ahead by +0.147 to +0.209 at the main study's
size and by +0.143 to +0.193 at four times that (prediction B3, held in 4 of 4 directions); the closest any learner
comes at any size is 0.130. A hybrid that learns its weights from paired activity but takes its inputs from the
target's wiring beats no correction in 3 of 4 directions and stays behind the wiring correction in all four
(prediction B4, held). Over channel sets, the wiring correction is ahead of the best learned map by +0.145 to
+0.195 in the four directions (K0, held), where "best" is picked by its score on the test stimuli, which favours
the learned maps. No test over single channels was computed for any comparison with a learned map on this score,
here or in the widened-grid study below, so these comparisons rest on channel sets, which share channels. The one
comparison with learned maps that has such a test is on the change score of Results section 4, for which no
prediction was made: there W-diff is ahead of the two frozen-grid maps by a median of +0.391 to +0.654 over 20 to
21 single channels (p of 7e-05 or smaller) and by +0.480 to +0.659 over channel sets.

Two planned predictions of that study failed and are reported as they came out. B2, that no learner would beat no
correction in three or more directions, failed: two learners do, ridge and kernel ridge, by the small amounts above. B1, that the wiring
correction beats every learner at every size, failed formally in 4 of 100 comparisons, all of them the planned
multilayer perceptron in one direction. That network had a preprocessing defect of ours (it gives a defined score
for 9 to 34 of the test stimuli). With a corrected version, written after the result was seen and therefore post
hoc, the wiring correction is ahead by 0.204 to 0.240 at four times the data, and that network beats no correction
in at most one direction at one size.

The independent audit then found two ways in which that comparison could have been unfair to the learned maps:
the channel-fold learners mostly sat at the most regularised end of their tuning grids, and ridge predictions were
not clipped at zero as the wiring correction's are. A further planned study removed both. Six learners (gain per
unit tuned by channel folds, which is new in this study, ridge, reduced-rank ridge, kernel ridge, the corrected
perceptron and the wiring-masked hybrid) were fitted on the same simulations at the main study's size and at four times the paired data, with predictions clipped to
the range of rates the model can produce (0 to 454.5 Hz) and each grid widened, by a rule fixed in advance, for as
long as its edge still gained more than 0.001 in the inner cross-validation. The analysis first reproduced the
earlier numbers to four decimals. Every search ended inside its grid, on a plateau or at a bound set in the plan.

All four predictions of that study held. The wiring correction beats the best learned map of any variant in all
four directions, by +0.136 to +0.173 over channel sets at the main study's size (prediction L1) and by +0.137 to
+0.178 at four times the data (L2). No learned map that uses activity alone gains a quarter of what the wiring
correction gains over no correction (L3): the largest gain is +0.017 over channel sets, 0.10 of the wiring
correction's +0.163 in the same direction, for ridge with the widened grid at the main study's size, male left to
FlyWire left (+0.017 is also the largest paired median over stimuli, for ridge with the frozen grid, clipped, at four
times the data, FlyWire right to male right). The wiring correction also beats the hybrid in all four
directions at both sizes (L4). As scores, the best learned map reaches a median of 0.662 to 0.736 at the main
study's size where no correction gives 0.633 to 0.696 and the wiring correction 0.846 to 0.910. Two things the
audit suspected were right in kind: widening did move the selected setting in many searches (11 of 40 for ridge,
30 of 40 for the perceptron's width), and clipping lifts the main study's own ridge map from 0.435 to 0.614 to
0.551 to 0.642. Neither changes the comparison. With widened grids the learners that use activity alone do beat
no correction, in 28 of 40 learner, direction and size cases, by these small amounts.

<!-- sources: official_rerun_results.md (known-channel table; new-channel table r3 column); baselines_results.md (outcome, verdict table, learning curves incl. "W-diff minus it at x4", B3 in detail, defined scores, corrected MLP table; fitting stimuli per size); controls_results.md (K0 table); audit_2026-12-02.md (finding 7); learners_results.md ("Size of the learned gain": +0.017; header; verdict table; "Size of the learned gain"; x1 and x4 median tables, "W-diff against the best learned map" tables and "Gain over no correction" tables; "Where the searches ended"; Limits); results/learners/pair_*.json (gain_over_r0 "holds" for the five activity-only learners with widened grids, two sizes, four directions: 28 of 40; checked 2026-12-06); change_results.md (tests table: W-diff minus learned gain per unit, minus learned ridge map); related_work.md (section D) -->

## Supplementary note 3: the cell-type shuffle

This note gives the design, the full results and the cautions of the shuffle control summarised in Results
section 3. The closest prior work rescales one connectome's inputs by the synapse counts of matched neurons in
another and reports that much of the gain in agreement remains when the matches are shuffled (Spearman agreement 0.77 with shuffled matches against
0.89 with the true ones, from 0.60 without rescaling; Peng and Li). Part of that correction's effect is therefore normalisation as such and not the specific matching.
Results section 3 contains one such shuffle of ours (the restricted permutation), with one seed. A planned analysis
on the main study's simulations repeated it
with more seeds and with shuffles that keep coarse properties of a cell type. In each, the target's wiring is
given to the wiring correction with its eligible cell types relabelled by a permutation; sensory types stay in
place, and the target's activity and the scoring keep the true matching. Three levels were run with seeds 1 to
20 each. Level A permutes all 6,949 eligible types among themselves. Level B permutes only among types of the
same FlyWire cell class (39 strata). Level C permutes only among types of the same class and the same size bin,
by the number of FlyWire neurons of the type (1 to 2, 3 to 6, 7 to 20, 21 or more; 86 strata). A stratum with a
single type cannot be permuted (6 such strata at level B, 18 at level C). A shuffle moves a median of 0.994 and
0.988 of the eligible types at levels B and C. Those single types are 6 and 18 of 6,949, fewer than the share
left in place, so most of the types that stay are ones a permutation happens to map to themselves. A partial
level D permutes a random 10, 25 or 50 % of the eligible types and
leaves the rest in place, with seeds 1 to 10 for each fraction; it is descriptive only. The analysis first
reproduced the restricted permutation of Results section 3 (seed 11) to four decimals.

Both predictions held. H1: at levels A, B and C the true target beats the shuffled target over channel sets in
all four directions for every seed (20 of 20 seeds in each direction at each level). H2: at level C the shuffled
correction keeps less than half of the true gain over no correction in every direction. The fraction kept is
-1.824, -1.226, -2.023 and -1.206, negative because the shuffled correction is worse than no correction. As
scores (medians over seeds, four directions), the shuffled correction reaches 0.311 to 0.355 at level A, 0.322 to
0.376 at level B and 0.306 to 0.339 at level C, where no correction gives 0.633 to 0.696 and the true target
0.846 to 0.910. Over channel sets the level C correction is behind no correction by 0.211 to 0.329, where the
true one is ahead by +0.155 to +0.195. In none of the 20 seeds, at any of the three levels and in any direction,
does the shuffled correction beat no correction. Keeping class and size rescues nothing: level C scores like
level A.

The loss is graded (level D). With 10 % of the types shuffled the correction scores 0.812 to 0.871 and keeps
0.742 to 0.879 of the true gain. With 25 % it scores 0.740 to 0.787 and keeps 0.437 to 0.625. With 50 % it
scores 0.632 to 0.647 and keeps -0.298 to 0.153, about the level of no correction; it then beats no correction
in 0, 0, 0 and 4 of 10 seeds. The true target beats the partly shuffled one in 10 of 10 seeds in every direction
and fraction but one (9 of 10, male right to FlyWire right at 10 %).

Four cautions. First, H1 alone is weak. In the dry run made before the plan was frozen, the target's responses
were reassigned to other stimuli, so that no real score existed, and the code still reported the true target
ahead of the shuffled one: a shuffled wiring can simply give a worse pattern against any response of the target.
The comparison that carries weight is level C with the fraction of the gain kept, and level D shows how fast the
gain falls as matches are broken. Second, a relabelled wiring is a wrong wiring, not a missing one. The
correction is then computed from the connections of other cell types, which is why scores fall below no
correction and not to it. The analysis shows that the gain needs the right assignment of wiring to cell types
beyond class and size; it does not measure what a correction built only from coarse properties would achieve,
which the coarse corrections of Results section 3 do.
Third, the strata use FlyWire's class annotation and FlyWire neuron counts only; other definitions of the coarse
properties to keep, such as input counts or neuropil, were not tried, and shuffling which unit is scored against
which is a different control that was not run. Fourth, this is the same pair of connectomes, the same four
simulations and the same 25 channels as the main study, and channel sets share channels.

<!-- sources: shuffle_results.md (header: eligible types, strata; reproduction check; outcome table H1, H2; scores table; gain table incl. fraction kept, seeds, share of types moved; limits; deviations: none); analysis_plan_shuffle.md (why: Peng and Li 0.77 against 0.89; levels, size bins and seeds; predictions; limits stated in advance; dry run) -->

## Supplementary note 4: neuron-model classes, mismatched models, the official male files and other metrics

This note gives the studies summarised in the third paragraph of Results section 5. The tests of the model-class,
mismatched-model and metric studies below are over single stimuli, as their plans fixed, and their p-values are
descriptive only (see the notation at the start of Results); the verdicts are given as the plans defined them.

**Model classes (planned; Figure 5).** Both connectomes were rerun in three other classes of neuron model
(heterogeneous cell types, conductance-based synapses, a rate network), the first with two schemes for drawing
its parameters, while the predictor stayed as it was and was not told the class. The wiring correction beats no
correction and the main study's learned maps on new channels in all four primary directions in every class and
under both schemes (predictions MC1 to MC3, held):
0.801 to 0.831 with cell-type parameters drawn at random and shared between the connectomes, 0.702 to 0.788 with
the parameters drawn independently in each connectome, 0.875 to 0.927 with conductance-based synapses, and 0.846
to 0.930 in a rate network (on the 15 of 26 channels that survived that class's pilot). As predicted, the score is
lower with unmatched parameters than with matched ones in 4 of 4 directions. Limits stated with the result: all
classes are point neurons on the same wiring with the same sign rule; the rate network is the easy case, as the
plan said in advance; each class was run once; and the learners tuned by channel folds (Supplementary note 2) were
not run in these classes. The comparison with learned maps (MC2) adds little to the comparison with no correction
(MC1) here. In all 16 class and direction rows the best of the main study's learned maps on new channels is the
global gain, which cannot change a correlation, and its gain over no correction is +0.000.

**Mismatched models (planned; tests over single stimuli, descriptive).** With only the male CNS changed and the predictor not told, the correction still
beats no correction in all four directions in both variants (prediction M1, held). With the male threshold gap
raised by 25 % it scores 0.853 to 0.917. With male weights multiplied by 1.25 and the membrane time constant
shortened to 16 ms it falls to 0.639 to 0.733 against r0 of 0.429 to 0.518, and 41 and 26 of 180 stimuli trip the
ignition guard. Two of the three predictions failed in one variant each: the correction was not lower than in the
matched study under the first variant (M2), and the learned ridge map on known channels did not stay above 0.9
under the second (M3).

**The male connectome from the official files (planned).** The male CNS first came from a third-party build that
differed from the official files in 763 connections. Rebuilt from the official files and rerun, no spike count
changed in any stimulus compared, the calibration scalar was unchanged at 0.5583, and the largest change of any
median was 0.0000 (predictions R1 and R2 of that plan, held). An exploratory look explains why: the corrected
connections either have silent presynaptic neurons or end on stimulated sensory neurons. That is a statement about
these 25 channels; most corrected connections are in the optic lobe.

**Metrics (planned; tests over single stimuli, descriptive).** The plan required the analysis to reproduce the
main metric first. It does so only approximately: the medians differ from the main analysis by up to 0.0073,
because this analysis does not apply the main one's noise-ceiling filter and so includes 1 to 5 more stimuli per
pair. Under Pearson correlation of log(1 + rate), the
correction scores 0.713 to 0.781 against
0.538 to 0.589 for no correction and is ahead of both no correction and the best learned map in 4 of 4 directions.
With the 20 loudest units of each stimulus removed it scores 0.531 to 0.619 against 0.218 to 0.315, and with the
100 loudest removed 0.271 to 0.428 against 0.042 to 0.182, again ahead of both in 4 of 4. Fewer stimuli have a
defined score once units are removed: 105 to 134 per direction with 20 removed and 32 to 51 with 100 removed, so
the last comparison rests on a fraction of the library. Under Spearman rank
correlation it is ahead of the best learned map in 4 of 4 directions, but the prediction that it beats no
correction failed (3 of 4). From FlyWire left to male left it is worse than no correction, not merely level with
it: 0.397 against 0.464, a median paired difference of -0.075, better in 59 stimuli and worse in 115, p = 2e-04.
That is one of the four primary directions. Between the two sides of FlyWire, reported without a prediction, the
same happens from left to right (0.413 against 0.576, -0.090, p = 3e-11) and the correction is not ahead from
right to left (+0.014, p = 0.3); between the two sides of the male CNS it is ahead (+0.026 and +0.032).
The fourth planned metric, a median absolute log error, gave a split verdict: the correction beats no correction
in 4 of 4 directions, and the prediction that it beats the best learned map failed, holding in 0 of 4 (median
differences of -0.416 to -0.649, the learned map better). That metric was ill-defined as we wrote it. It takes each predictor's median
over the units active in the prediction or in the target, and the learned maps give a small non-zero value to
almost every unit, so they are scored mostly on units that are silent in the target. We found this only after
the run, so the failed verdict stands as the planned outcome and we do not regard it as informative. A corrected
version on the units active in the target, post hoc, favours the correction over both in 4 of 4. The
agreement between the two connectomes is carried by few units, and the claim names its metric for that reason.

<!-- sources: modelclass_results.md (summary table; per-class tables: "best = r1" in 16 of 16 primary rows, "best learned gain: new" column; per-class notes; "What this does and does not show"); ladder_results.md (a global gain cannot change the metric); official_rerun_results.md (outcome; R1 table; spike table; "Why none"; guard counts; R2 table M1 to M3); results/crossanimal_official_mismatch_A/results.json and results/crossanimal_official_mismatch_B/results.json (across_primary new_channels W_diff and r0_anatomical medians); metrics_results.md (outcome table; reproduction check; four per-direction tables and the "stimuli with a defined score" lines; within-one-animal table; M4 paragraph; deviations); results/metrics/summary.json (reproduces_main_metric: false) -->

## Supplementary note 5: further stimulus libraries and the weight-scale calibration

**Stimulus libraries (planned).** All analyses of Results sections 1 to 4 and 6, and the checks of section 5 on
units without direct input, on stimulated-neuron counts and on the weight-scale calibration, rest on one library of
180 stimuli. To see whether the result depends on that draw, we built
five further libraries from the same 25 channels with new seeds, which changes the assignment of channels to
folds, the mixtures and the rates, and repeated the main study and its controls on each. The plan was frozen
before the libraries were built and asked two things of every library: that the wiring correction beat no
correction and the best learned map in all four directions (N1), and that the gain need the target's wiring, in
the sense of Results section 3 (N2).

Both held in five of five libraries. Across the five, no correction scores 0.629 to 0.724 and the wiring
correction 0.844 to 0.914; over channel sets the wiring correction is ahead of no correction by +0.146 to +0.214
and of the best learned map by +0.130 to +0.190, in 4 of 4 directions in every library. Given the source
connectome's other side instead of the target's wiring it scores 0.664 to 0.730, and with the restricted
permutation 0.245 to 0.409; the true target is better in 4 of 4 directions in every library. The forward model
needs the target's wiring (K2) and the result holds for units with no direct input (K4) in 4 of 4 directions in
every library. The stimulus-only predictor scores 0.889 to 0.919, as in Results section 2. Between 0 and 2 of 180
stimuli per instance tripped the guard. The original library gave 0.633 to 0.696 and 0.846 to 0.910 (Table 1).

These libraries share the channels, the connectomes, the model and the calibration with the original. They show
that the result is not a property of one draw of folds, mixtures and rates; they are not independent
confirmations of it. The learned maps here are the main study's set, not the widened ones of Supplementary note 2.

<!-- sources: replib_results.md (N1, N2 statements; table rows of the five new libraries; "Over the 6 libraries" line; limits; deviations: none); analysis_plan_replib.md (seeds, what changes between libraries, N1, N2) -->

**Weight-scale calibration (planned).** The male CNS has more detected synapses per neuron than FlyWire, and one
scalar fixed from wiring alone (0.5583, the median over shared cell types of FlyWire's mean input synapses over the
male's) multiplies its weights. To see how much the result depends on that number, the male CNS was rerun
with the scalar multiplied by 0.5, 0.7, 0.85, 1.2, 1.4 and 2.0 (planned), and analysed in two ways.

*The wiring model is told the scale in use.* The correction beats no correction in all four directions at 0.7,
0.85, 1.2 and 1.4 times the calibrated scale (prediction C1, held), with gains over channel sets of +0.122 to
+0.258, +0.138 to +0.232, +0.141 to +0.206 and +0.096 to +0.206. It does so at 0.5 times as well (+0.130 to
+0.327; outside the prediction). Against the best learned map it holds in 4 of 4 directions from 0.5 to 1.2 times
and in 2 of 4 at 1.4 times (-0.005 to +0.184).

*The wiring model keeps the calibrated scale whatever was simulated.* With the scale wrong by 15 or 20 % (0.85 and
1.2 times) the correction still beats no correction in all four directions (prediction C2, held; +0.158 to +0.225
and +0.117 to +0.189) and the best learned map in all four. At 1.4 times it beats no correction in 4 of 4 (+0.087
to +0.139) and the best learned map in 0 of 4.

The upper end is set by the model, not by the predictor. Above the calibrated scale the male CNS starts to enter
the runaway state the guard detects: 11 and 11 of 180 stimuli (left, right) at 1.2 times, 45 and 23 at 1.4 times,
168 and 143 at 2.0 times. At 2.0 times the analysis rests on 12 to 37 stimuli per direction, below the plan's rule
that a multiplier is testable only if at least 90 of the 180 stimuli remain in every direction, so it is not counted
(analysed anyway, the correction scores 0.547 to 0.943 and is ahead of no correction in 2 of 4 directions in the
informed reading and 0 of 4 in the nominal one). Scores fall with it: the
correction scores 0.846 to 0.910 at the calibrated scale, 0.797 to 0.843 at 1.2 times and 0.629 to 0.773 at 1.4
times (informed reading). At every testable multiplier, in both readings, the true target's wiring beats the
source's other side in 4 of 4 directions; at 2.0 times, which is not counted, it does so in 3 of 4 (informed) and 0
of 4 (nominal).

So the result does not need the male CNS at exactly the calibrated scale, and a calibration error of 15 to 20 %
does not remove it. Of the scales tested (0.5 to 2.0 times the calibrated value), the lead over the learned maps
holds from 0.5 to 1.2 and is lost at 1.4, and a common scale alone is not enough (in the
uncalibrated runs of Results section 6 the male CNS was calibrated to the Princeton build, and the lead over learned
maps was still lost); beyond about 1.4 times the model itself leaves the regime in which it can be read. Only the
overall scale of one connectome was varied.

<!-- sources: calib_results.md (both tables, C1 and C2 statements, limits); official_rerun_results.md (calibration scalar); analysis_plan_calib.md (testability rule) -->

## Supplementary note 6: driving non-sensory cell types

This note gives the study summarised in the fifth paragraph of Results section 5. All stimuli of the main study
drive touch and taste neurons, and Results section 4 shows that much of the predicted change is already
in a one-step difference of summed input. To ask whether the result is confined to the first steps after sensory
input, we repeated the study with non-sensory cell types as stimulus channels (`central_results.md`,
`central_change_results.md`; plan frozen before the types were drawn; the plan calls them central). A type was
eligible if in both connectomes it has no sensory neuron, at least five neurons per side, and only net excitatory
neurons; 241 types qualified, 40 were drawn with a fixed seed, and 37 survived the pilot (three tripped the ignition
guard in at least one instance). The 37 are a mix: about ten optic-lobe and visual projection types (for example
LC10b, MLt6 and TmY31), eleven central-complex types, three ascending neurons, two dopaminergic PAM types, an
olfactory projection neuron type (DA2_lPN), a Kenyon cell type (KCapbp-ap1), and lateral-horn and other types.
Their neurons were driven exactly as sensory channels are and were never read out. The library, model,
calibration and analysis are those of the main study: 204 stimuli per instance, 2,107 and 2,127 units.

The three planned predictions held in 4 of 4 directions. With no correction the two connectomes already agree
better than under sensory drive, 0.784 to 0.806, and W-diff scores 0.838 to 0.885: a gain of +0.047 to +0.071 over
channel sets, and +0.045 to +0.069 over the best learned map (Z0). The gain needs the target's wiring: +0.042 to
+0.061 over the wiring of the source's other side and +0.128 to +0.207 over the restricted permutation (Z1). On the
change score of Results section 4, W-diff reaches 0.628 to 0.755 (ceiling 0.967 to 0.970) against 0.119 to 0.207
with the source's other side wiring, and the predicted change is specific to the stimulus (specificity +0.465 to
+0.487 of a possible +0.5), each over channel sets and over single channels (Z2). With target responses reassigned
to other stimuli none of the three change predictions held.

The descriptive rows repeat the pattern of Results section 4. The two learned maps score 0.005 to 0.114 on the
change. The difference in summed input with no fitted parameter scores 0.376 to 0.452, W-diff with no extra passes
0.599 to 0.699, and the stimulus-only change 0.564 to 0.678. Against the stimulus-only model minus the source
activity (0.532 to 0.611) W-diff is ahead over channel sets in three directions but over single channels in none,
so that comparison holds in 0 of 4. On the whole response, W-diff does not beat the stimulus-only predictor in any
direction: W-diff scores 0.838 to 0.885 and the stimulus-only predictor 0.834 to 0.853, and the differences over
channel sets (+0.002 to +0.018 in favour of W-diff) are not significant. On units with no direct input from any
driven type (785 and 800 units) W-diff beats no correction by +0.021 to +0.087; that restriction removes direct
targets only, and units two synapses from the driven types remain.

Limits. Forcing these neurons to fire as Poisson inputs is not a physiological stimulus. Purely excitatory types
with at least five neurons per side are not a random sample of non-sensory types, and the pilot keeps the channels
that do not ignite the model, which, as the plan said in advance, "selects for weak or local effects". The gain is about a third of the gain under sensory drive (+0.155 to +0.195). The
uncorrected agreement is also higher here (0.784 to 0.806 against 0.633 to 0.696); we did not test whether one
explains the other. Driving non-sensory types moves the input away from the sensory periphery, but nothing here
varies the amount of recurrence. The tests of Z0 and Z1 are over channel sets only; those of Z2 are over channel
sets and over single channels (32 to 33 channels). The change score is undefined for 11 to 14 stimuli per
direction for W-diff and for 27 to 38 for the learned maps. This is one draw of 40 types, one library, and the
same pair of connectomes.

<!-- sources: central_results.md (verdicts; medians table: r0, W-diff, S-forward; K0 and K1 table; K2 and K3 table: W-diff minus S-forward; K4 table); central_change_results.md (outcome; change scores table; undefined-score line; tests table: C1 to C3 rows with channel counts, W-diff minus (stimulus-only model minus source activity)); analysis_plan_central.md (eligibility rule, seed, dry check; limits: "selects for weak or local effects"); central_results.md (limits: K4 excludes direct targets only); results/central/driven_types.json (n_eligible 241; types and their FlyWire class: CX 11, AN 3, DAN 2, ALPN 1, Kenyon_Cell 1, optic-lobe classes for MLt6, MLt7, Sm26 and TmY31; the other visual types by name); results/central/library.json (the 37 channels; LHPV5a1, SMP568 and lLN2X12 dropped); pilot outcome (40 candidates, 3 dropped, 37 channels, 204 mixtures); controls_results.md (K0 gain +0.155 to +0.195) -->

## Figures

Figures 1 to 7 exist as files in `docs/figures/` (.pdf; .png for 2 to 7). Figure 1 (`fig1_schema.pdf`) is drawn from
`paper/fig1_schema.tex`; Figures 2 to 7 (`fig2_main`, `fig3_controls`, `fig4_change`, `fig5_robustness`,
`fig6_reconstruction`, `fig7_limits`) are written by `scripts/make_figures.py` from the result files, with full
captions in `docs/figures/captions.md` (every number in a caption is read from a result file by the script). The
list below is the plan the figures were made to, in the original numbering (the change score figure, now 4, was
added later; robustness, reconstruction and limits are now 5, 6 and 7).

1. **The question.** Two connectomes, one model, the same stimulus, different responses; the three kinds of
   predictor (matched cell types, a learned map, the wiring forward model). *Caption stub:* scatter of unit
   responses in the two connectomes for one example stimulus; schematic of r0, a learned map and W-diff.
2. **Main result.** Per direction, scores on unseen channels for r0, the learned maps, W-diff and the
   stimulus-only predictor, with the trial-to-trial ceiling. *Caption stub:* medians over stimuli; differences
   tested over channel sets; data of Table 1.
3. **Controls.** The true target's wiring against the source's other side, the restricted permutation and the
   target's other side; units with and without direct input from stimulated groups. *Caption stub:* K1, K2 and K4
   of the controls study.
4. **Robustness.** Model classes, metrics and the weight-scale curve in both readings, with guard trips.
   *Caption stub:* W-diff and r0 per class and per metric; differences of W-diff from r0 and from the best learned map against the multiplier of
   the male weight scale, with guard trips; the five further libraries (panel d).
5. **Reconstruction.** v630 against v783 and Princeton against Buhmann synapses next to the between-connectome
   difference, calibrated and uncalibrated. *Caption stub:* uncorrected agreement with FlyWire v783 for each
   comparison and the ceiling.
6. **Limits.** The pairs with BANC; the model against recorded auditory activity by neuropil. *Caption stub:*
   W-diff, r0 and best learned map per direction for the three pairs; model share of weight on active neurons
   against recorded auditory regions per neuropil.

## References, with how far each was read

The formal reference list, each entry verified against a public bibliographic source (Crossref, PubMed, arXiv, eLife),
is `docs/references.md` (36 entries, 2026-12-07); the table below records how far each work was read.

Status as recorded in `docs/related_work.md`, `docs/related_work_closest.md`, `docs/recorded_activity_datasets.md`
and `docs/synapse_detector_pair_sources.md`. "Summary" means only a search-result summary was seen. Entries not
read in full are to be read before submission.

| Work | Status |
|---|---|
| Shiu et al. 2024, Nature 634:210-219 | full text read; parameters and the 80 % rule checked (2026-12-07, `docs/citation_check.md`) |
| Dorkenwald et al. 2024, Nature 634:124-138 | full text read for the cited claims (2026-12-07, `docs/citation_check.md`) |
| Schlegel et al. 2024, Nature 634:139-152 | read |
| Berg et al. 2026, Cell, doi 10.1016/j.cell.2026.08.015 | journal version: summary; preprint: first part read |
| Bates, Phelps et al. 2026, Nature 656:957-970 | full text read for the cited claims (2026-12-07, `docs/citation_check.md`) |
| Yad and Nabila 2026, arXiv 2610.29205 (preprint) | full text read |
| Muñoz Arias 2026, arXiv 2611.31644 (preprint) | full text read; figures by caption only |
| Peng and Li, repository github.com/ParaRose/drosophila-feeding-model-data (unreviewed) | supplements, protocol and parts of the code read; manuscript not obtained |
| Tobin, Wilson and Lee 2017, eLife 6:e24838 | summary |
| Churgin et al. 2025, eLife 12:RP90511 | read |
| Haxby et al. 2011, Neuron 72:404-416 | read |
| Feilong et al. 2023, Imaging Neuroscience | summary |
| Wang et al. 2025, Nature 640:470-477 | read |
| Beiran and Litwin-Kumar 2025, Nature Neuroscience 28:2561-2574 | journal record read; content from summary |
| Randi et al. 2023, Nature 623:406-414 | full text read for the cited claim (2026-12-07, `docs/citation_check.md`) |
| Eckstein et al. 2024, Cell | summary |
| Issue 11, github.com/philshiu/Drosophila_brain_model | read |
| Pacheco, Thiberge, Pnevmatikakis and Murthy 2021, Nat. Neurosci. 24:93 | full text read for methods; data file read for structure, then analysed under the plan |
| Yu, Bae, Matsliah et al. 2025, bioRxiv 10.1101/2025.07.11.664377 (Princeton synapses) | not read |
| Buhmann et al. 2021, Nat. Methods 18:771-774 (synapse detection) | full reference verified against Crossref (`docs/references.md`); paper not read |

## Checks outstanding (collected from the text; items 7 and 8 updated after the revision around the shuffle control and the change score (sections 3 and 4); item 9 added after the non-sensory-drive study (section 5); items 5, 7 and 8 updated and item 10 added after the coarse corrections (section 3); item 11 added in a later round on 2026-12-06)

1. Methods, model: resting and reset potential, synaptic time constant and integration step are in no results
   document.
2. Methods, connectomes: resolved (the official-file loader uses `consensus_nt`; stated in Methods).
3. References: full reference for Buhmann et al. 2021.
4. Results section 2 and Supplementary note 2 (learned maps): resolved 2026-12-04. The 0.23 in `claim.md` was wrong and is corrected there; the headline
   figures for learned maps now come from `learners_results.md` (largest gain +0.017; smallest lead +0.136, the
   latter also checked over every learned variant in `results/learners/pair_*.json`). The 0.015 of the earlier
   study is in a result file but not printed by `baselines_results.md`.
5. Sections 5 and 6 and Supplementary notes 4 to 6 compare against the best of the main study's learned maps; the
   widened learners were run on the main study's simulations only. The shuffle control (section 3, Supplementary
   note 3) was run on the main study's library and simulations only, not on the five further libraries (section 5,
   Supplementary note 5), and makes no comparison with learned maps. The change score (section 4) was run on the
   same library and simulations only, and its learned maps are the two with frozen grids. The coarse corrections
   (section 3) were run on the same library and simulations only and make no comparison with learned maps.
6. The whole draft has been spot-checked against its sources, not read line by line.
7. From the number-by-number check of 2026-12-04 (two independent readers, about 570 values; the mismatches they
   found are corrected above). The rewrites that check asked for were made later on 2026-12-04, each against its
   results document:
   - Done. Tests over single stimuli are named in the notation and labelled descriptive where they occur: the
     secondary directions of section 2, the first learned-map study (Supplementary note 2), the model-class,
     mismatched-model and metric studies (section 5, Supplementary note 4), the three-connectome and stimulation studies under Limits.
   - Done. Supplementary note 4 (metrics): the planned verdict of M4 (failed, 0 of 4 against the best learned map) is stated with the
     reason it is not informative; under Spearman, W-diff is stated as worse than no correction in one direction
     (-0.075, p = 2e-04 over stimuli); "four classes" now reads three classes, one with two parameter schemes
     (also in the abstract).
   - Done. Section 2 and the Discussion: the stimulus-only predictor is significantly ahead of W-diff in one
     direction after relabelling (two under the original side labels), with the numbers.
   - Done. Methods: the candidate-channel rule excludes names containing "unclear".
   - Done. Introduction: the 30 % figure no longer says "between brains". Discussion: the Randi et al. sentence
     now says what the abstract says and that only the abstract was read.
   - Open. "Every analysis followed a plan committed before" still has no commit hashes as its source. The
     documents give a hash for some plans only (crossanimal 948af73, wiring 1df202a, the first ladder 3e4ccfb,
     stress a1e4b67, stimulation 62885e6); the others must be taken from the repository history.
   - Done. The shuffle control (section 3, Supplementary note 3) written from `shuffle_results.md` and
     `analysis_plan_shuffle.md`. The abstract, the introduction and the Discussion now use it, with its caveats.
   - Done. The olfactory section (now in Supplementary note 1) and the Limits paragraph on smell rewritten against
     `modalities_olfactory_results.md`.
   - Done. The guard is 2,000 spikes plus twice the number of driven neurons, per 10 ms (`scripts/gpu_run.py`).
     The other wording in `modalities_olfactory_results.md` and `exploratory_olfactory_dose.md` was loose and is
     corrected there.
   - Open. The shuffle control and coarse corrections (section 3), the change score (section 4), non-sensory drive
     (section 5, Supplementary note 6), Supplementary notes 1 and 3, the rewritten abstract, introduction and Discussion,
     the channel-level numbers added to sections 2 and 3, and the labels added for stimulus-level tests have
     not had the independent number-by-number check the rest of the draft had. An audit of the change score and
     non-sensory drive,
     the abstract and the Discussion was made and answered (item 9), but it was not a check of every number.
     Figures and captions do not yet show the shuffle control, the change score, non-sensory drive or the coarse
     corrections. See item 10 for the coarse corrections.
   - Done. The olfactory section was cut to 40 lines (it has since been merged into Supplementary note 1); the per-cell-type detail, the four cases under the guard, the
     rate-by-rate detail and the candidate mechanisms are in Supplementary note 1, placed before "Figures".
   - Done, after an audit of those rewrites. The olfactory section is now a note that pools the evidence on the runaway
     state with its reservations; the plan, the outcome and the rate table are under Limits; the sentence on the
     plan's omission is in Methods. Section 2 (stimulus-only predictor), Supplementary notes 3 to 5, the abstract and Limits (metrics) carry the
     caveats that audit asked for.
   - Open, Supplementary note 1. No reference is given for the candidate mechanisms (tag in the
     note) or for bilateral projection of olfactory receptor neurons (tag in Supplementary note 1; `[CHECK]` in the text). That removing synapses onto sensory neurons does not
     prevent the runaway state rests on one sentence of `study_design.md`; no result file was found. That
     document counts 58 of 110 igniting stimuli, while the classes it lists give 56 (50 olfactory, 4 hygrosensory
     and 1 thermosensory in `results/twins/pilot.json`, 1 gustatory); the draft uses the per-class statements
     only. It also says "within 1 s", while `scripts/twin_pilot.py` runs 2,000 steps; the draft gives no duration
     for that study.
8. Referee objections (both readers raised the first two), and what remains of each:
   - Answered. Section 4 (`change_results.md`) scores the predicted change against the simulated change, C1 to C3
     held, and the abstract, the introduction and the Discussion now state it with what it does not mean. The
     Discussion also states the sceptical reading: a predictor that never sees the source's activity is not
     beaten on either score.
   - Partly answered. Section 4 requires every comparison to hold over single channels as well as channel sets.
     Section 2 now leads with the test over single channels for the wiring correction against no correction, in
     the primary and secondary directions (`results/crossanimal_official/results.json`, `channel_level`), and
     Methods ("Statistics") says why. Still open: no test over single channels exists in any result file for the
     wiring correction against the learned maps (section 2 and Supplementary note 2: K0 against the best learned map, B3, B4, L1 to L4, the
     learned maps against no correction) or for the wiring controls on the whole-response score (section 3: the
     true target against the source's other side, the restricted permutation and the target's other side; K2).
     Both sections say so and point to the channel-level tests on the change score. Computing them is a new
     analysis and needs a plan. The stimulus-only predictor (section 2), the shuffle control (section 3), the checks of section 5 and the
     reconstruction pairs (section 6) also rest on channel sets only.
   - Answered in the text. The Discussion says that much of what is predicted is a shallow, largely feedforward
     difference (summed input with no fitted parameter 0.520 to 0.577 and no extra passes 0.632 to 0.712 on the
     change score; no extra passes 0.796 to 0.866 on the whole response) and that the result is weakest where
     more than a shallow step is involved. Still open: recurrence was not varied directly, so that last
     statement is a reading and not a test (section 5 drives central types but does not vary recurrence).
   - Answered in part. Section 3 builds two corrections from coarse properties only (input totals per cell type;
     class-and-size blocks). Neither keeps half of the gain (G2 held), but the full correction beats input totals
     in 3 of 4 directions only (G1 did not hold). Abstract, introduction, Discussion and Limits now say so. Still
     open: other constructions of a coarse correction, in particular ones that do not start from the source's
     own wiring.
9. From the audit made after the non-sensory-drive study (section 5, Supplementary note 6) was added. Each item was checked against its source before the change.
   - Done. Non-sensory drive (Supplementary note 6): the two ranges on the whole response were attached to the wrong predictors. W-diff scores
     0.838 to 0.885 and the stimulus-only predictor 0.834 to 0.853 (`central_results.md`, medians table). The
     sentence that the gain is smaller "because" the uncorrected agreement is higher is now an observation.
   - Done. The control of sections 3 and 4 is called the wiring of the source's other side everywhere, not
     "another real brain's wiring" (abstract, section 3, Discussion). The Discussion now says, as section 3
     does, that it scores above no correction in three of four directions (after relabelling; on the right side
     under the original labels) and that this was not tested.
   - Done. Supplementary note 1: the class order holds for FlyWire left and for both sides summed; on FlyWire
     right ALLN precedes Kenyon cells (`results/modalities_olfactory/pilot_look.json`, `spikes_by_class`).
   - Done. Non-sensory drive is in the abstract, the outline of the introduction, the Discussion and the Limits paragraph on
     touch and taste, with its limits. "What would change the picture" no longer lists it as undone without comment.
   - Done. Section 4 states that the stimulus-only model minus the source activity scores 0.778 to 0.797 on
     the change, above W-diff's median in 3 of 4 directions, and is ahead over channel sets in one (-0.015,
     p = 0.002; not over single channels, p = 0.147). After relabelling it is significantly ahead in none (largest
     lead -0.015, p = 0.014); section 4 and the Discussion say so. Supplementary note 6 gives the same row for central types.
   - Done. The abstract gives the rank-correlation result (-0.075 in one primary direction) and says that the
     result did not pass with a third connectome, as Limits does.
   - Done. Limits restored: channels of one fold share a fit (Methods, Statistics, and section 4); the counts
     of stimuli with an undefined change score (section 4, Supplementary note 6); all predictors are fitted by least squares
     on rates (Limits, metrics); the single-channel tests of non-sensory drive are named in Statistics.
   - Done. Introduction: the statement that no such work was found is hedged and says what the closest work
     did. Discussion: "richer stimulus sets than the six tried here" corrected (six is the number of learners).
   - Done. Discussion: a paragraph "What a sceptical reader should take from this" added, from numbers already
     in the Results.
   - Open. `central_change_results.md` repeats the limits line of `change_results.md` ("25 touch and taste
     channels"), which is wrong for the 37 central channels; the report script writes it. The draft does not use
     that line.
   - Open. The comparison of the source's other side with no correction (section 3; above it in three of four
     directions) is still untested. No test over single channels exists for Z0 and Z1 of non-sensory drive. Whether the higher uncorrected
     agreement under central drive explains the smaller gain was not tested.
10. After the coarse corrections (section 3) were added (2026-12-06).
   - Done. The coarse corrections checked against `coarse_results.md` and `results/coarse/results.json`; every number matched.
     The p-value of +0.102 is now given as 3.2e-10, as in the results document.
   - Done. The coarse corrections are in the abstract, the outline of the introduction, the Discussion (the sceptical-reader
     paragraph and the paragraph on coarse normalisation) and a paragraph on coarse properties under Limits, each
     with the failure of G1 in male left to FlyWire left. The statements that no correction built only from
     coarse properties was made are removed from the Discussion ("What would change the picture") and from item 8.
   - Done. The abstract was tightened to make room (no limit dropped); the range +0.047 to +0.071 for central
     drive now appears in the introduction, section 5, Supplementary note 6 and the Discussion only, and the abstract says "about a
     third of the gain".
   - Done (item 11). The plan says that if G1 fails the title is reworded; the title was first kept, by the
     decision recorded in `claim.md` ("Coarse corrections"), and has now been reworded as the plan requires.
     `claim.md` still records the earlier decision and should be brought into line.
   - Open. Non-sensory drive, the coarse corrections and the edits of 2026-12-06 (abstract, introduction, Discussion, Limits) have not
     had an independent number-by-number check.
11. A further round on 2026-12-06, each item checked against its source before the change.
   - Done. Title reworded to "Wiring differences predict simulated activity differences between two fly
     connectomes", as `analysis_plan_coarse.md` ("What each outcome means") requires when G1 fails. Limits
     (planned predictions that failed) quotes that rule in full and no longer says the title was kept. Statements that claim
     wiring specific to cell types beyond input totals are limited to the 3 of 4 directions where G1 held (section
     3, Limits, Discussion), and the introduction's "why the question matters" paragraph and "What the result is
     useful for" no longer imply that the prediction rests on specific cell-type connections.
   - Done. The tested row "W-diff minus difference in summed input" (+0.157 to +0.256) compares the full W-diff,
     extra passes included, with summed input; it was described as the gain of the two fitted parameters, which
     double counted the extra passes (+0.076 to +0.116). Corrected in section 4 and the Discussion. The medians of
     W-diff with no extra passes minus summed input (0.094 to 0.157, from the change scores table) are given in
     section 4 only, as descriptive differences of medians.
   - Done. The change-score comparisons of the full correction with the coarse corrections are labelled
     descriptive wherever they appear (section 3, Limits, Discussion); the plan reported change scores without a
     prediction. The section's title then said "keep less than half of the gain"; the coarse corrections are now part of section 3.
   - Done. The driven types of non-sensory drive are called non-sensory, not central (title, text, abstract,
     introduction, Discussion, Limits, Statistics); Supplementary note 6 states the mix from `results/central/driven_types.json` and
     `library.json`; the Limits paragraph on touch and taste now says that no visual stimulus was tested but about ten driven types
     are optic-lobe or visual projection types. The 37-channel mix uses FlyWire class where the file gives one and
     type names otherwise (LC, LPTe, MeTu); "about ten" is a count by name.
   - Done. Limits restored in non-sensory drive (section 5, Supplementary note 6) and the Discussion: the pilot "selects for weak or local effects"
     (`analysis_plan_central.md`); the restriction to units with no direct input removes direct targets only, so
     units two synapses away remain (`central_results.md`, limits).
   - Done. The Discussion and section 4 say that the stimulus-only model minus the source activity uses the
     source's response only as the baseline subtracted, instead of saying that it never sees it.
   - Done. Abstract rewritten for a reader new to the project (stimulus and scores defined, one number per claim,
     limits in two sentences). Dropped from it, and kept in the Results and Limits: the source's-other-side and
     learned-map change scores, the summed-input score, the input-totals fraction, wiring-chosen stimulation, the
     rank-correlation result (-0.075) and the error-metric result.
   - Open. The two paragraphs added on 2026-12-06, "why the question matters" (Introduction, third paragraph) and
     "What the result is useful for" (Discussion), have not had an independent check; nor has this round's
     abstract.
