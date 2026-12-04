# Cell-type wiring differences predict simulated activity differences between fly connectomes

Authors: [to be set by Ethan]

First full draft, 2026-12-03; sections 3 and 13, Table 1 and the abstract updated 2026-12-04 from the widened-grid
and five-library studies. Not for circulation. Built from `docs/claim.md` and `docs/paper_skeleton.md`; every
number is copied from the results document named in the comment under its paragraph. `[CHECK: ...]` marks a number
or statement that no results document supplies or on which two documents differ. `[SMELL: ...]` marks the place the
olfactory study will be written into.

## Abstract

Whole-brain connectomes now exist for more than one adult fly. We ran two of them, FlyWire (female) and the male
CNS, through the same leaky integrate-and-fire model and asked whether the difference between their simulated
responses can be predicted from the difference between their wiring. Assuming that matched cell types respond alike
predicts one connectome's response from the other's at a median pattern correlation of 0.59 to 0.68, against a
trial-to-trial ceiling of 0.99. A two-parameter forward model at the level of cell types, fitted on one connectome
and given the other's wiring, reaches 0.84 to 0.91 on stimulus channels it was never fitted on. The gain needs the
right wiring (another real brain's wiring gives 0.66 to 0.69). It holds for cells with no direct input from the
stimulated neurons, in four classes of neuron model, after a change of synapse detector, and on five further
stimulus libraries, and it does not need the first connectome's activity. Maps learned from the two connectomes'
paired activity gain little on unseen channels: with tuning grids widened by a rule fixed in advance, the largest
gain of any of them is 0.033, at most 0.16 of the wiring model's gain, and the best of them reaches a median score
of 0.66 to 0.72 where the wiring model reaches 0.84 to 0.91. The result depends on a weight calibration computed from wiring alone, and it concerns simulated activity
only: with a third connectome it is mixed, stimulation chosen from wiring did not help, and a comparison with
recorded auditory activity did not pass the threshold fixed in advance.

<!-- sources: official_rerun_results.md (new-channel table: r0, ceiling, W-diff); controls_results.md (medians table: source's other side; K3, K4); modelclass_results.md (summary table); syndet_results.md (D4); learners_results.md (verdict table: largest gain +0.033, fraction 0.16; x1 "best learned map" table: medians 0.658 to 0.716); replib_results.md (N1, N2); calib_results.md; threeanimal2_results.md; xstim_results.md; pacheco_results.md -->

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

The question is about connectome datasets, not about individual flies. FlyWire and the male CNS differ in animal,
sex, imaging method, segmentation and synapse detection at once. Earlier work states this limit in its own words
(Muñoz Arias 2026; the protocol of Peng and Li) and shows that reconstruction choices alone change wiring by an
amount comparable to the smallest difference between flies in one circuit (Yad and Nabila 2026). Schlegel et al.
(2024) estimate that edge-weight differences of up to about 30 % between brains may be technical noise. We
therefore write "connectomes" throughout, and we test two reconstruction-only pairs directly.

Four things here are not new. Running two connectomes through the Shiu et al. model has been done (Muñoz Arias
2026, who compares the two at the level of outcomes; several repositories). Rescaling one connectome model using
synapse counts of matched neurons in another has been done in an unreviewed repository whose manuscript we could
not obtain (Peng and Li). That reconstruction choices change model behaviour has been shown for trained
compass-circuit models, whose parameters do not carry between connectomes (Yad and Nabila 2026). In the antennal
lobe, wiring variation has been related to functional variation through a model before (Tobin et al. 2017; Churgin
et al. 2025). We found no work that predicts one connectome model's stimulus-specific activity from another's, or
that compares such a prediction with maps learned from paired activity. That search was one session and one full
read of the three closest works; it was not a systematic review.

What this paper adds is a test on whole-population activity patterns with stimulus channels held out from fitting,
a comparison with maps learned from activity, controls on which wiring the prediction needs, two
reconstruction-only pairs, a sensitivity analysis of the one calibration parameter, and the negative results. One
of our findings has a known precedent: a map learned on a narrow stimulus set does not carry to other stimuli in
human imaging either (Haxby et al. 2011), so the weak generalisation of learned maps here is an expected effect of
a narrow training set and not a general statement about learned alignment.

Two cautions frame everything below. A connectome does not fix a network's dynamics when cell parameters are
unknown (Beiran and Litwin-Kumar 2025), and measured signal propagation in *C. elegans* departs from predictions
based on anatomy (Randi et al. 2023). The prediction studied here works in a setting where both connectomes share
one known neuron model. Every analysis followed a plan written and committed before the simulation or analysis it
describes; exploratory and post hoc analyses are labelled where they appear.

<!-- sources: related_work.md (sections A, B, C, D and "What this means for the claim"); related_work_closest.md (all three works; "What should change in how the claim is worded"); claim.md (Prior work) -->

## Results

Notation used below. **r0**: the other connectome's activity, matched by cell type, with no correction. **W-diff**:
the wiring correction, r0 plus the difference between a cell-type-level forward model run through the target's
wiring and through the source's. **W-forward**: the forward model through the target's wiring alone. **S-forward**:
the same forward model driven by the nominal stimulus instead of the source's activity. Scores are Pearson
correlations across cell-type units between a prediction and the target's response, medians over stimuli. A
"direction" is a source and a target; the four primary directions are FlyWire left to male left, FlyWire right to
male right, and the two reverses, where left and right name the stimulated side. Unless stated otherwise a test is
a Wilcoxon signed-rank test over distinct channel sets, a comparison "holds" in a direction when the median
difference is positive with p < 0.01, and a prediction holds when its comparison holds in all four primary
directions. The four directions reuse four simulations of one pair of connectomes and are not independent.

Table 1. The main study on stimulus channels not used in fitting (25 touch and taste channels, 180 stimuli).

| source -> target | units | ceiling | r0 | best learned map | W-diff | W-forward | S-forward | W-diff, source's other side | W-diff minus r0 | W-diff minus best learned |
|---|---|---|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | 2273 | 0.993 | 0.677 | 0.700 (ridge, widened grid, clipped) | 0.874 | 0.880 | 0.898 | 0.670 | +0.168 | +0.135 |
| FlyWire right -> male right | 1631 | 0.989 | 0.591 | 0.659 (kernel ridge) | 0.841 | 0.860 | 0.890 | 0.657 | +0.206 | +0.185 |
| male left -> FlyWire left | 2273 | 0.993 | 0.683 | 0.716 (ridge, clipped) | 0.908 | 0.899 | 0.905 | 0.688 | +0.171 | +0.150 |
| male right -> FlyWire right | 1631 | 0.991 | 0.591 | 0.658 (gain per unit) | 0.868 | 0.886 | 0.891 | 0.677 | +0.223 | +0.204 |

The last two columns are medians over channel sets; all eight have p of 9e-13 or smaller. "Best learned map" is
the best, by its median on the test stimuli, of the learned maps that use activity alone in the widened-grid study
of section 3 (five learners, each with its original grid, with clipped predictions, and with a widened grid, and
the main study's three). The hybrid that takes its inputs from the target's wiring is not among them, as that
study's plan fixed; in the fourth direction it scores higher than they do, 0.678, and W-diff is ahead of it by
+0.164. Against the best of the main study's own learned maps the last column reads +0.157, +0.185, +0.166 and
+0.201.

<!-- sources: controls_results.md (medians table; K0 and K1 table); learners_results.md (x1: "W-diff against the best learned map" table, medians, differences and p-values); official_rerun_results.md (new-channel table, ceiling column) -->

### 1. Two connectomes in one model respond differently to the same stimuli

FlyWire v783 and the male CNS (brain only, weights calibrated as described in Methods) were each stimulated on the
left and on the right with the same 180 stimuli built from 25 touch and taste channels. With cell types matched and
no correction, one connectome's response predicts the other's at 0.677, 0.591, 0.683 and 0.591 in the four primary
directions, where the target's two trials agree with each other at 0.989 to 0.993. Between the two sides of one
connectome the same score is 0.814 in FlyWire and 0.762 to 0.767 in the male CNS, so the two connectomes differ
from each other more than the two halves of either do (planned prediction P1, held). This is Figure 1.

This shows that there is a difference to predict. It does not say what the difference is a difference of: animal,
sex, imaging and reconstruction all change together between the two datasets (sections 9 and 10 take up
reconstruction).

<!-- sources: official_rerun_results.md (new-channel table: primary and within-animal rows; R2 table, P1) -->

### 2. A cell-type-level forward model fitted on one connectome predicts the other on unseen channels

The wiring correction uses the source's activity, the cell-type-level wiring of both connectomes and a
threshold-linear transfer function with two parameters fitted on the source alone. It uses no activity of the
target. Tested on channels that were in no fitting stimulus, it scores 0.874, 0.841, 0.908 and 0.868 (Table 1,
Figure 2). Over channel sets it is ahead of no correction by +0.168, +0.206, +0.171 and +0.223, with p of 2e-13 or
smaller in each direction (planned, K0 held; between 85 and 91 of 93 to 95 channel sets better). At the level of
single stimuli, which counts rate variants of one channel set as separate and is therefore descriptive only, the
correction is better than r0 in 153 to 161 stimuli and worse in 4 to 12. The original plan also asked for a test
over single channels; it gives 19 to 20 channels better and 1 to 4 worse, p from 2e-06 to 0.009.

The same holds in the secondary directions: across connectomes with opposite sides, W-diff 0.806 to 0.913 against
r0 0.649 to 0.654; between the two sides of one connectome, 0.892 to 0.934 against 0.762 to 0.814 (planned
prediction P5 for the male CNS, held).

A gap to the ceiling remains: 0.84 to 0.91 against 0.99. The forward model is coarse, and section 5 shows that it
predicts as well or slightly better without the source's activity, which changes what the result may be called.

<!-- sources: controls_results.md (K0 table); official_rerun_results.md (new-channel table, all three blocks; R2 table P3, P5) -->

### 3. Maps learned from paired activity gain little on unseen channels

A learned map sees the two connectomes' responses to the same stimuli and is fitted to turn one into the other. On
reserved mixtures of channels it was fitted on, the ridge map of the main study reaches 0.969 to 0.984, well above
the wiring correction's 0.828 to 0.902 there (W-diff is behind by 0.051 to 0.106). On channels it was not fitted
on, the same ridge map scores 0.418 to 0.594, below no correction.

Because that ridge map was tuned by a cross-validation that mixes channels, a separate planned study tuned five
learners by leaving whole channel folds out, at a quarter to four times the paired data of the main study (about 30
to 480 fitting stimuli). Ridge, reduced-rank ridge and kernel ridge then beat no correction on new channels, by
small amounts: the largest gain of any of them at any size is 0.019. More data does not close the distance to the
wiring correction: for the best learner the wiring correction is ahead by +0.164 to +0.207 at the main study's
size and by +0.150 to +0.216 at four times that (prediction B3, held in 4 of 4 directions); the closest any learner
comes at any size is 0.147. A hybrid that learns its weights from paired activity but takes its inputs from the
target's wiring beats no correction in 3 of 4 directions and stays behind the wiring correction in all four
(prediction B4, held). Over channel sets, the wiring correction is ahead of the best learned map by +0.157 to
+0.201 in the four directions (K0, held), where "best" is picked by its score on the test stimuli, which favours
the learned maps.

Two planned predictions of that study failed and are reported as they came out. B2, that no learner would beat no
correction in three or more directions, failed: three learners do, by the small amounts above. B1, that the wiring
correction beats every learner at every size, failed formally in 4 of 100 comparisons, all of them the planned
multilayer perceptron in one direction. That network had a preprocessing defect of ours (it gives a defined score
for 9 to 28 of the test stimuli). With a corrected version, written after the result was seen and therefore post
hoc, the wiring correction is ahead by 0.222 to 0.256 at four times the data, and that network beats no correction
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
four directions, by +0.135 to +0.204 over channel sets at the main study's size (prediction L1) and by +0.142 to
+0.203 at four times the data (L2). No learned map that uses activity alone gains a quarter of what the wiring
correction gains over no correction (L3): the largest gain is +0.033 over channel sets (+0.032 as the paired
median over stimuli), 0.16 of the wiring correction's +0.207 in the same direction, for ridge with the widened
grid at four times the data, FlyWire right to male right. The wiring correction also beats the hybrid in all four
directions at both sizes (L4). As scores, the best learned map reaches a median of 0.658 to 0.716 at the main
study's size where no correction gives 0.591 to 0.683 and the wiring correction 0.841 to 0.908. Two things the
audit suspected were right in kind: widening did move the selected setting in many searches (11 of 40 for ridge,
34 of 40 for the perceptron's width), and clipping lifts the main study's own ridge map from 0.418 to 0.594 to
0.547 to 0.635. Neither changes the comparison. With widened grids the learners that use activity alone do beat
no correction, in 30 of 40 learner, direction and size cases, by these small amounts.

What this does not show: that learned maps cannot generalise across stimuli. Six learners, two sizes and 25
channels of two senses are a narrow test, and widening a grid shows that these learners were not held back by
their grids, not that no learned map could do better. The widened learners were run on the main study's
simulations only; in the later sections, "the best learned map" means the best of the main study's set. Elsewhere,
learned alignment reaches new stimuli when the training stimuli are rich (Feilong et al. 2023; Wang et al. 2025).
The supported statement is the measured one: on these channels, with up to four times the paired data, these maps
gain at most 0.033 where the wiring correction gains +0.166 to +0.223 (medians over channel sets).

<!-- sources: official_rerun_results.md (known-channel table; new-channel table r3 column); baselines_results.md (outcome, verdict table, learning curves incl. "W-diff minus it at x4", B3 in detail, defined scores, corrected MLP table; fitting stimuli per size); results/baselines/pair_flywire_right__male_right.json (ridge_cf at x2: median gain 0.019, the largest over activity-only learners, sizes and directions); controls_results.md (K0 table); audit_2026-12-02.md (finding 7); learners_results.md (header; verdict table; "Size of the learned gain"; x1 and x4 median tables, "W-diff against the best learned map" tables and "Gain over no correction" tables; "Where the searches ended"; Limits); results/learners/pair_*.json (gain_over_r0, widened activity-only learners holding: 30 of 40); related_work.md (section D) -->

### 4. The gain needs the right connectome's wiring

The first version of this study had two controls that could not fail, as the independent audit found: giving the
correction the source's own wiring returns r0 by construction, and permuting every cell type scrambles the sensory
rows as well. A planned controls study replaced them (Figure 3).

Given another real brain's wiring in place of the target's, namely the source connectome's other side, the
correction scores 0.670, 0.657, 0.688 and 0.677 (no correction: 0.677, 0.591, 0.683, 0.591, so at the uncorrected
level on the left side and above it on the right, a difference we did not test); the true target's wiring is
better by +0.159 to +0.196 over channel sets in all four directions. Given the target's wiring with eligible
non-sensory cell types permuted among themselves and sensory types left in place, it scores 0.256 to 0.352; the
true target is better by +0.459 to +0.549 (prediction K1, held on both counts). The forward model alone shows the
same dependence: through the target's wiring it scores 0.860 to 0.899, through the source's own wiring 0.576 to
0.695, a difference of +0.169 to +0.255 (prediction K2, held).

Reported without a prediction: given the wiring of the target connectome's other side, the correction scores 0.691
to 0.827, between the two; the correct side is better by +0.060 to +0.124. So part of what the correction uses is
specific to the connectome and part to the side.

These controls use the same forward model as the predictor they test. They show what the prediction depends on,
not that the model is right about brains.

<!-- sources: controls_results.md (medians table; K0 and K1 table; K2 and K3 table; verdicts; limits); audit_2026-12-02.md (finding 1) -->

### 5. The first connectome's activity is not needed

A predictor that never sees the source's response to the test stimulus, only the nominal stimulus, the target's
wiring and the transfer function fitted on the source, scores 0.898, 0.890, 0.905 and 0.891. The wiring correction
does not beat it: over channel sets the difference is -0.001, -0.025, -0.001 and -0.009, negative in all four
directions (0 of 4 hold; no prediction had been made). The stimulus-only predictor is itself ahead of no
correction by +0.189 to +0.276.

The consequence was fixed in the plan before the number existed: the text may not say that one connectome's
activity is translated into the other's. What the evidence supports is that the wiring difference between the two
connectomes predicts the difference in their simulated activity on unseen stimuli, given the stimulus. This is the
framing of the paper, and it is why the title speaks of wiring differences predicting activity differences.

<!-- sources: controls_results.md (medians table S-forward column; K2 and K3 table; K3 statement); analysis_plan_controls.md (K3 consequence) -->

### 6. The result holds beyond the cells next to the stimulated neurons

About 50 of some 2,000 analysed units are active per stimulus, and the audit asked whether the score rests on
units one synapse from the stimulated neurons. Restricted to cell types that receive no direct synapse from any
stimulated group in either connectome (1,424 of 2,273 units on the left, 959 of 1,631 on the right), no correction
scores 0.156 to 0.313 and the wiring correction 0.608 to 0.842. Over channel sets it is ahead of no correction by
+0.221 to +0.347 and of the best learned map by +0.180 to +0.402, in all four directions (prediction K4, held).

The restriction removes direct targets only; units two synapses from the stimulated neurons remain.

<!-- sources: controls_results.md (K4 table; limits); claim.md (referee objection 8: about 50 of some 2,000 units active per stimulus); audit_2026-12-02.md (finding 5) -->

### 7. It holds across neuron-model classes, a rebuild of the male connectome, and metrics

**Model classes (planned; Figure 4).** Both connectomes were rerun in four other classes of neuron model while the
predictor stayed as it was and was not told the class. The wiring correction beats no correction and the main
study's learned maps on new channels in all four primary directions in every class (predictions MC1 to MC3, held):
0.802 to 0.832 with cell-type parameters drawn at random and shared between the connectomes, 0.699 to 0.787 with
the parameters drawn independently in each connectome, 0.869 to 0.925 with conductance-based synapses, and 0.851
to 0.923 in a rate network (on the 15 of 26 channels that survived that class's pilot). As predicted, the score is
lower with unmatched parameters than with matched ones in 4 of 4 directions. Limits stated with the result: all
classes are point neurons on the same wiring with the same sign rule; the rate network is the easy case, as the
plan said in advance; and the learners tuned by channel folds (section 3) were not run in these classes.

**Mismatched models (planned).** With only the male CNS changed and the predictor not told, the correction still
beats no correction in all four directions in both variants (prediction M1, held). With the male threshold gap
raised by 25 % it scores 0.848 to 0.915. With male weights multiplied by 1.25 and the membrane time constant
shortened to 16 ms it falls to 0.624 to 0.733 against r0 of 0.428 to 0.516, and 41 and 26 of 180 stimuli trip the
ignition guard. Two of the three predictions failed in one variant each: the correction was not lower than in the
matched study under the first variant (M2), and the learned ridge map on known channels did not stay above 0.9
under the second (M3).

**The male connectome from the official files (planned).** The male CNS first came from a third-party build that
differed from the official files in 763 connections. Rebuilt from the official files and rerun, no spike count
changed in any stimulus compared, the calibration scalar was unchanged at 0.5583, and the largest change of any
median was 0.0000 (predictions R1 and R2 of that plan, held). An exploratory look explains why: the corrected
connections either have silent presynaptic neurons or end on stimulated sensory neurons. That is a statement about
these 25 channels; most corrected connections are in the optic lobe.

**Metrics (planned).** Under Pearson correlation of log(1 + rate), the correction scores 0.709 to 0.771 against
0.513 to 0.568 for no correction and is ahead of both no correction and the best learned map in 4 of 4 directions.
With the 20 loudest units of each stimulus removed it scores 0.504 to 0.605 against 0.185 to 0.289, and with the
100 loudest removed 0.254 to 0.428 against 0.033 to 0.134, again ahead of both in 4 of 4. Under Spearman rank
correlation it is ahead of the best learned map in 4 of 4 directions but ahead of no correction in only 3 of 4:
from FlyWire left to male left it scores 0.395 against 0.448. The fourth planned metric, a median absolute log
error, was ill-defined as we wrote it (it scores each predictor on a different set of units); its planned verdict
is reported and is not informative, and a corrected version, post hoc, favours the correction in 4 of 4. The
agreement between the two connectomes is carried by few units, and the claim names its metric for that reason.

<!-- sources: modelclass_results.md (summary table; per-class notes; "What this does and does not show"); official_rerun_results.md (outcome; R1 table; spike table; "Why none"; mismatch table; guard counts; R2 table M1 to M3); metrics_results.md (outcome table; four per-direction tables; M4 paragraph) -->

### 8. It is not carried by unequal numbers of stimulated neurons

The same channel stimulates different numbers of neurons in the two connectomes, and only the wiring-based
predictors are told. The source-to-target ratio lies between 0.8 and 1.25 for 15 of 25 channels on the left and 12
of 25 on the right. Across single-channel stimuli the gain of the correction is not reliably related to how
unequal the counts are (Spearman -0.320 to +0.384, p from 0.07 to 0.8). On the stimuli whose channels all have a
ratio in that range (71 on the left, 42 on the right), the correction is ahead of no correction by +0.108 to
+0.279 over 21 to 34 channel sets, in all four directions. No prediction had been made for this analysis; a
simulation with equalised counts was to follow only if it had failed.

An exploratory split, not part of any plan, attributes 62 to 89 % of the correction's gain in the primary
directions to pattern and 6 to 27 % to overall size.

<!-- sources: controls_results.md (K5 table and sentence under it); official_rerun_results.md (exploratory size versus pattern, official files, the four primary rows) -->

### 9. Proofreading stage does not produce the difference

FlyWire v630 and v783 are the same brain and the same synapse detection at two stages of proofreading. Simulated
with the same model and stimuli and compared without any correction, v630 predicts v783 at 0.993 (left) and 0.992
(right), which is the trial-to-trial ceiling of v783 (0.993 and 0.991). On the same units and stimuli the male CNS
predicts v783 at 0.704 and 0.626. The difference over channel sets is +0.283 and +0.370 (p of 1e-15 or smaller;
planned prediction, held). Proofreading alone produces 0.024 and 0.029 of the between-connectome shortfall
(Figure 5).

The comparison runs on fewer cell types than the main study (5,556 of 6,949, 1,399 and 943 units, 169 stimuli)
because cell types are annotated for v783 neuron IDs only, so 21,180 v630 neurons have none; that gap counts
against the prediction. Eleven stimuli containing one channel were not run in v630. The pair bounds proofreading
only: both versions use the same synapse detector.

<!-- sources: recon_results.md (neuron and type counts; table; stimuli line; limits) -->

### 10. Synapse detection is part of the difference, not all of it, and the result survives a change of detector under the weight calibration

The FlyWire file the model ships with is exactly the Buhmann synapse table with no minimum count (15,091,983
connected pairs, 54,492,922 synapses). We built a second FlyWire from the Princeton synapses on the same 138,639
neurons by the same rule (19,770,562 pairs, 76,923,585 synapses), keeping neurons, cell types, sides, signs and
stimulated neurons, and gave it the weight calibration the male CNS gets (scale 0.7284). This was the primary
analysis of a plan frozen after a look at the two tables' structure and before any simulation of the second build.

*How large is a detector change?* The Princeton build predicts the Buhmann build at 0.925 (left) and 0.848 (right)
without correction, where the male CNS predicts it at 0.678 and 0.592 and the ceiling is 0.993 and 0.991. A
detector change moves simulated activity less than a change of connectome (+0.197 and +0.263 over channel sets;
prediction D1, held), but it is not small: its shortfall is 0.281 and 0.360 of the between-connectome one
(Figure 5).

*Does the wiring correction predict what the detector change does?* Yes, in both directions on both sides, by
+0.018 to +0.078 over no correction (prediction D3, held).

*Does the main result depend on the detector?* With the Princeton build on the FlyWire side the correction scores
0.819, 0.923, 0.744 and 0.899 against 0.732, 0.729, 0.607 and 0.603 for no correction and 0.746, 0.768, 0.654 and
0.646 for the best learned map, and is ahead of both in all four directions (prediction D4, held). The
stimulus-only predictor scores 0.885, 0.913, 0.856 and 0.900 here, above the correction in three of the four
directions.

*Without the calibration none of this holds.* In the planned secondary analysis the Princeton build was run at
scale 1. It then predicts the Buhmann build at 0.737 and 0.640, not distinguishable from what the male CNS scores
on the same units (0.684 and 0.592; differences +0.016 and +0.029, p = 0.5 and 0.4); the correction predicts the
detector change in one direction only on each side; and with the male CNS calibrated to that build the correction
scores 0.646, 0.760, 0.566 and 0.759, still ahead of no correction in all four directions but ahead of the best
learned map at p < 0.01 in two of four. In those uncalibrated runs 5 stimuli per side trip the guard in the
Princeton build and 43 and 17 in the male CNS. A change of synapse detector on the same neurons, left uncalibrated, is
enough to produce a between-connectome-sized difference in this model (the two builds differ in which connections
exist as well as in how many synapses they have; we did not separate the two), and the calibration rule is a condition of
the result (section 11).

Limits: two detectors on one brain; what each filters internally is not documented; no minimum synapse count on
either side; the male CNS has a third detector of its own. Imaging, segmentation, animal and sex remain
inseparable.

<!-- sources: syndet_results.md (the two connectomes; weight scales; simulation table; primary D1 table, D3, D4 table; secondary D1 table, D3, D4 table; limits); analysis_plan_syndet.md (what had been seen) -->

### 11. Dependence on the weight-scale calibration

The male CNS has more detected synapses per neuron than FlyWire, and one scalar fixed from wiring alone (0.5583,
the median over shared cell types of FlyWire's mean input synapses over the male's) multiplies its weights. To see how much the result depends on that number, the male CNS was rerun
with the scalar multiplied by 0.5, 0.7, 0.85, 1.2, 1.4 and 2.0 (planned), and analysed in two ways.

*The wiring model is told the scale in use.* The correction beats no correction in all four directions at 0.7,
0.85, 1.2 and 1.4 times the calibrated scale (prediction C1, held), with gains over channel sets of +0.156 to
+0.290, +0.167 to +0.270, +0.142 to +0.227 and +0.098 to +0.217. It does so at 0.5 times as well (+0.153 to
+0.341; outside the prediction). Against the best learned map it holds in 4 of 4 directions from 0.5 to 1.2 times
and in 2 of 4 at 1.4 times (+0.007 to +0.183).

*The wiring model keeps the calibrated scale whatever was simulated.* With the scale wrong by 15 or 20 % (0.85 and
1.2 times) the correction still beats no correction in all four directions (prediction C2, held; +0.170 to +0.248
and +0.127 to +0.200) and the best learned map in all four. At 1.4 times it beats no correction in 4 of 4 (+0.102
to +0.154) and the best learned map in 0 of 4.

The upper end is set by the model, not by the predictor. Above the calibrated scale the male CNS starts to enter
the runaway state the guard detects: 11 and 11 of 180 stimuli (left, right) at 1.2 times, 45 and 23 at 1.4 times,
168 and 143 at 2.0 times, where the analysis failed or was not run, as the plan allowed for when almost every
stimulus trips the guard. Scores fall with it: the
correction scores 0.841 to 0.908 at the calibrated scale, 0.782 to 0.843 at 1.2 times and 0.614 to 0.766 at 1.4
times (informed reading). At every multiplier analysed, in both readings, the true target's wiring beats the
source's other side in 4 of 4 directions.

So the result does not need the male CNS at exactly the calibrated scale, and a calibration error of 15 to 20 %
does not remove it. Together with section 10 the condition reads: the male weight scale must lie within roughly
half to 1.2 times the wiring-only value for this pair, and a common scale alone is not enough (in the uncalibrated
runs of section 10 the male CNS was calibrated to the Princeton build, and the lead over learned maps was still lost);
beyond about 1.4 times the model itself leaves the regime in which it can be read. Only the overall scale of one
connectome was varied.

<!-- sources: calib_results.md (both tables, C1 and C2 statements, limits); official_rerun_results.md (calibration scalar); analysis_plan_calib.md (testability rule) -->

### 12. Smell could not be tested in this model

We planned to repeat the main study on 51 olfactory channels (olfactory receptor neuron types with at least five
neurons per side in both connectomes; the other senses together have 7 such channels and were left out). The plan
fixed in advance that a study in which fewer than ten channels survive the pilot is not testable. In the pilot,
each channel alone at 100 Hz, 46 to 49 of the 51 channels tripped the ignition guard in each of the four instances,
and one channel tripped it in none. No library was simulated and no prediction was tested.

Two exploratory checks, run after that outcome and written down before they were run, say why. First, lowering the
rate does not open a usable range. At lower rates fewer channels trip the guard (11 to 22 of 51 at 6.25 Hz; at
50 Hz still 40 to 50), but a channel that does not trip it evokes almost nothing downstream (a median of 0 to 49 other neurons
firing, over all rates and instances), and at no rate does any channel stay under the guard in all four instances
with at least ten other neurons firing. Second, the guard is not what stands in the way. With the guard ten times
higher no channel is stopped, and the activity stays bounded, averaging 4,399 (FlyWire left) and 3,770 (male left)
spikes per 10 ms with a median of 8,375 and 7,875 other neurons firing, about the same number for every channel
that responds. In this model, in both connectomes, input to an olfactory channel gives either next to no downstream
response or one state of several thousand neurons. That state was reported for FlyWire before (issue 11 of the
model's repository, and our own first study); the male CNS, which carries its own transmitter predictions, shows it
too. The cell-type forward model is not built to predict an all-or-none state, and we did not ask it to.

<!-- sources: modalities_olfactory_results.md (outcome; pilot table; lower-rate table; guard table; Reading); analysis_plan_modalities.md (channel counts, testability rule); exploratory_olfactory_dose.md (what was run and why, written before the run); study_design.md (earlier observation in FlyWire) -->

### 13. The main result does not depend on the stimulus library

Sections 1 to 6 and 8 to 11 rest on one library of 180 stimuli. To see whether the result depends on that draw, we built
five further libraries from the same 25 channels with new seeds, which changes the assignment of channels to
folds, the mixtures and the rates, and repeated the main study and its controls on each. The plan was frozen
before the libraries were built and asked two things of every library: that the wiring correction beat no
correction and the best learned map in all four directions (N1), and that the gain need the target's wiring, in
the sense of section 4 (N2).

Both held in five of five libraries. Across the five, no correction scores 0.597 to 0.707 and the wiring
correction 0.843 to 0.911; over channel sets the wiring correction is ahead of no correction by +0.150 to +0.241
and of the best learned map by +0.140 to +0.216, in 4 of 4 directions in every library. Given the source
connectome's other side instead of the target's wiring it scores 0.619 to 0.710, and with the restricted
permutation 0.211 to 0.404; the true target is better in 4 of 4 directions in every library. The forward model
needs the target's wiring (K2) and the result holds for units with no direct input (K4) in 4 of 4 directions in
every library. The stimulus-only predictor scores 0.888 to 0.919, as in section 5. Between 0 and 2 of 180 stimuli
per instance tripped the guard. The original library gave 0.591 to 0.683 and 0.841 to 0.908 (Table 1).

These libraries share the channels, the connectomes, the model and the calibration with the original. They show
that the result is not a property of one draw of folds, mixtures and rates; they are not independent
confirmations of it. The learned maps here are the main study's set, not the widened ones of section 3.

<!-- sources: replib_results.md (N1, N2 statements; table rows of the five new libraries; "Over the 6 libraries" line; limits; deviations: none); analysis_plan_replib.md (seeds, what changes between libraries, N1, N2) -->

## Limits and negative results

**A third connectome (BANC).** A first planned attempt was not testable: under the wiring-only calibration (scalar
2.0857) BANC enters the runaway state for most single-channel stimuli and 4 of 14 candidate channels survived the
pilot where the plan required 10. A second plan fixed in advance an ordered list of rules to try and let a pilot
choose; the first rule passed (transmitter sign by cell type taken from FlyWire in the other two connectomes; 13
channels, 156 stimuli). Under it the FlyWire and male CNS pair passes again on this second stimulus set (W-diff
0.763 to 0.900 against r0 0.500 to 0.575, ahead of no correction and of the best learned map in 4 of 4
directions). The pairs with BANC do not: FlyWire with BANC, W-diff 0.371 to 0.784 against r0 0.347 to 0.354, ahead
of no correction in 4 of 4 directions and of the best learned map in 2 of 4; male CNS with BANC, 0.283 to 0.601
against 0.306 to 0.369, 3 of 4 and 2 of 4. By the plan's rule the result is not shown in a second pair of
connectomes. An audit then found an error in our analysis that handicapped the wiring correction in pairs with
BANC (sensory neurons were stimulated by channel name but grouped by exact cell type). With that corrected, post
hoc, the correction rises to 0.485 to 0.784 and 0.337 to 0.644 and beats no correction in 4 of 4 directions in
both pairs, but still beats the best learned map in only 2 of 4 in each. The negative result stands. BANC's two
sides also agree with each other far less than the other connectomes' do (r0 0.395 to 0.406 against 0.736 to
0.795), BANC has incomplete optic lobes and far fewer detected synapses per connection, and the sign rule makes
the three connectomes more alike in signed wiring than their published tables are. The controls reported as held
in that study are the two that cannot fail (Results, section 4).

<!-- sources: threeanimal_results.md (outcome; table of calibration scalars); threeanimal2_results.md (outcome table; verdict; regime rules; within-connectome rows of the three pair tables; "What this does and does not show"); threeanimal2_sensory_results.md (summary table; outcome; limits); audit_2026-12-02.md (findings 1 and 2) -->

**Stimulation across connectomes.** We asked whether a stimulation pattern chosen from the wiring difference could
make one connectome respond more like the other (planned; constant drive on up to 20 cell-type groups, dose rule
fixed in advance). On the units that receive no drive in any condition, which was the primary outcome, it does
not: agreement is 0.245 to 0.367 without stimulation and changes by -0.002 to +0.007 with it; the prediction that
it improves held in 1 of 4 directions and the prediction that it beats all three controls in 0 of 4. On all units
agreement rises from 0.592 to 0.681 up to 0.821 to 0.868, but that is the stimulated cells themselves, and a
control given the wrong wiring gains almost as much (the wiring-chosen pattern is ahead of it by 0.013 to 0.036).
An oracle that uses the stimulated connectome's own response does no better on undriven units (-0.001 to +0.005).
The wiring difference predicts the activity difference; it did not tell us how to remove it. The actuator is also
one no experiment has: current added to every non-sensory neuron of a cell type.

<!-- sources: xstim_results.md (outcome; primary and secondary tables; "Reading the two outcomes together"; "What this does and does not show") -->

**Recorded activity.** No fly has both a connectome and recorded activity, so nothing here tests the claim against
animals. Two planned analyses touch recordings.

The model, driven through the sound-receptor neurons of Johnston's organ, was compared by neuropil with the
auditory regions recorded by Pacheco et al. (2021) in 33 flies. Model and recording agree on where activity is
across 36 neuropils (Spearman +0.514), but with neuropil size controlled the partial correlation is +0.366 with
one-sided p = 0.015, short of the 0.01 fixed in the plan; the prediction did not hold. Anatomy alone, a count of
weight within two synaptic steps, gives +0.308, and the simulation is not shown to add to it (+0.212, p = 0.11).
The model's difference between the two connectomes does not follow the recorded variability between flies (-0.580
and -0.641, 12 neuropils). Descriptively, the model's response stays within a few hundred neurons near the
periphery (491 of 138,639 FlyWire neurons fire at 1 Hz or more), while the recordings show auditory regions across
most of the brain, including neuropils where the model is silent.

In the antennal lobe, the spread of a glomerulus's wiring across the three connectomes was compared with the
spread of its recorded response between 69 flies (Churgin et al. 2025). Over 17 glomeruli the rank correlation is
0.352, one-sided p = 0.083: no relation detected. The design calculation, made for 20 glomeruli where the test had
17, gave 29 to 54 % power for a true rank relation of 0.7, so the outcome is uninformative. Of four planned secondary variants one is positive (0.494,
p = 0.023) and one negative (-0.486); none replaces the primary test.

<!-- sources: pacheco_results.md (verdict table; "reported next to them"; stimulated-neuron line; "By the plan"); claim.md (33 flies; descriptive paragraph); recorded_al_results.md (outcome; table of tests) -->

**Scope of the stimuli.** Touch and taste channels only: 25 channels in the main study. Vision is not tested, and
the 763 connections corrected in the official male files are mostly in the optic lobe, so the agreement between
the two builds of the male connectome is not known to hold there.

**Smell.** Not testable in this model (Results 12). In both connectomes, input to an olfactory channel gives either
almost no downstream response or a runaway response, at every rate from 6.25 to 100 Hz; at 100 Hz with the guard
raised, the runaway settles at about 8,000 active neurons (medians of 8,375 and 7,875, left sides; whether they
are the same neurons for every channel was not computed). The claim is therefore about touch and taste stimuli, and the reason is a property of the
model, not a choice of ours.

<!-- sources: modalities_olfactory_results.md (lower-rate table; guard table; Reading) -->

**The weight calibration is a condition.** Without the weight calibration of the Princeton build, a change
of synapse detector on fixed neurons is as large as the between-connectome difference, and the correction no
longer beats the best learned map in every direction (Results, section 10). The rule we use is computed from
wiring alone. Others have set the male CNS weight differently: an independent wiring-only estimate gives 0.1594 mV
per synapse against our 0.154 mV (Peng and Li), an activity criterion gives 0.18 mV (Muñoz Arias 2026). The
sensitivity analysis covers a range around our value (Results, section 11), not other rules.

<!-- sources: syndet_results.md (secondary); claim.md (0.275 x 0.558 = 0.154 mV); related_work_closest.md (Peng and Li: 0.1594 mV; Muñoz Arias: 0.18 mV) -->

**Simulated activity, one model family, shared parameters.** The same wiring generates the activity and enters the
prediction. The mismatched-model and model-class tests bound this circularity and do not remove it: every class is
a point-neuron network on the same wiring with the same sign rule. The transmitter signs themselves carry errors
(Eckstein et al. 2024 report about 94 % correct per neuron; a public issue on the model's repository traces a
runaway state to sign errors), and the male CNS and FlyWire signs come from different pipelines. Cell-type matching
between the two connectomes is taken from the male CNS annotations and was not checked by us.

<!-- sources: modelclass_results.md ("What this does and does not show"); related_work.md (section B: Eckstein et al., issue 11); claim.md (referee objections 2 and 9) -->

**One pair, four simulations.** The main result rests on one pair of connectomes and four simulated instances; the
four directions are not independent, and the within-connectome comparisons reuse the same simulations. Under rank
correlation the correction is behind no correction in one direction (Results, section 7).

<!-- sources: controls_results.md (limits); metrics_results.md (outcome table) -->

## Discussion

In the Shiu et al. model, most of the difference between how FlyWire and the male CNS respond to an unseen touch
or taste stimulus can be predicted from how their wiring differs at the level of cell types. Assuming matched cell
types respond alike leaves a pattern correlation of 0.59 to 0.68; a threshold-linear forward model with two
fitted parameters, given the other connectome's cell-type wiring, reaches 0.84 to 0.91; the model's own
trial-to-trial agreement is 0.99. The prediction loses most of its gain when given another real brain's wiring, survives removal of
the units next to the stimulated neurons, and holds in other point-neuron model classes on the same wiring.

The result is a statement about wiring and a model, not about translating activity. A predictor that sees only the
stimulus and the target's wiring does as well as one that also sees the other connectome's response. We had begun
with the second framing and changed it when a control planned for that purpose came out this way.

The learned maps tell a narrower story than "learning fails". Fitted on a channel, they reproduce the other
connectome's response to mixtures of that channel almost to the ceiling, better than the wiring model. On channels
they were not fitted on they add at most 0.033, with tuning grids widened by a rule fixed in advance and up to four
times the paired data (the perceptron's searches often ended at a preset bound while still improving slightly). With 25 channels of two senses this is the narrow-training-set
effect known from hyperalignment (Haxby et al. 2011), and richer training sets are known to behave differently
(Feilong et al. 2023; Wang et al. 2025). What the comparison shows is that the wiring carries information about
unseen channels that paired activity on other channels does not.

What differs between the two connectomes cannot be separated with existing data. Two reconstruction-only pairs
narrow it. Proofreading stage contributes almost nothing. The synapse detector alone produces 0.28 and 0.36 of the
between-connectome shortfall once weights are calibrated, and as much as a change of connectome when they are not. That
last result is the one we would stress to anyone comparing connectome models: an overall difference in detected
synapses, left uncorrected, looks like a difference between brains. It agrees with the report that detector
differences rival between-fly differences in a compass circuit (Yad and Nabila 2026). The wiring model also predicts
part of the effect of a detector change (gains of +0.018 to +0.078, with calibration only), which fits reading the result
as "wiring differences, whatever their origin, predict activity differences in this model".

The limits are substantial. The same wiring generates and predicts the activity. A third connectome gave a mixed
result that we report as not passing. Stimulation chosen from the wiring did not bring one connectome's undriven
cells closer to the other's. Where the model could be set against recordings, at the level of neuropils and for
sound, its placement of activity was not supported beyond neuropil size at the threshold we had fixed, and its
response stayed near the periphery while recorded responses were widespread. A connectome alone does not fix
dynamics when cell parameters are unknown (Beiran and Litwin-Kumar 2025), and anatomy-based predictions of
propagation fail in measured data from another species (Randi et al. 2023). Nothing here predicts anything for an
individual fly.

What would change the picture: recorded activity from flies that also have connectomes; a second pair of
connectomes in which the result passes or clearly fails; stimuli beyond touch and taste; learned maps of other
kinds or trained on richer stimulus sets than the six tried here. The control that shuffles cell-type matches, which a related
analysis found to recover much of a similar correction's effect (Peng and Li), has now been run on ours
(`docs/shuffle_results.md`; to be written into Results as section 14): with the target's cell types relabelled
within cell class and size bin the correction scores 0.299 to 0.328, below no correction, in every one of 20
seeds, and with 10, 25 and 50 % of types shuffled it falls to 0.806 to 0.871, 0.735 to 0.783 and 0.626 to 0.644.

<!-- sources: Table 1 and Results sections 3, 5, 9, 10 above with their sources; related_work_closest.md (Peng and Li, caution 5; Yad and Nabila headline numbers); related_work.md (sections B, C, D) -->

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
stimuli were compared and none differed. Each model class of Results section 7 was tested against a dense
implementation written from its equations, and the standard model run through that code path reproduced the main
study's spike counts in all four instances.

<!-- sources: phase0_report.md (summary; findings 1, 3, 4); analysis_plan_mismatch.md (threshold, membrane time constant); analysis_plan_modelclass.md (delay; tests); claim.md and related_work_closest.md (0.275 mV); official_rerun_results.md (runner check); modelclass_results.md (anchor) -->

### Connectomes and builds

- **FlyWire v783**, from the files released with the model, cell types and sides from Schlegel et al. (2024):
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
- **FlyWire v630**: 127,400 neurons, weight scale 1; 106,220 neuron IDs are shared with v783.
- **FlyWire v783 with Princeton synapses**: rows between the model's neurons, autapses dropped, counts summed over
  neuropils, every pair kept. Of the presynaptic neurons, 138,001 keep the sign they have in the released file and
  615 without output there take the Princeton transmitter label. Calibrated to the released FlyWire: 0.7284.
- **BANC v888** (limits only): 124,943 neurons, 7,972,989 connections, 22,639,184 synapses; calibration 2.0857.
- An **instance** is a connectome and a stimulated side: FlyWire left, FlyWire right, male left, male right.

<!-- sources: syndet_results.md (the two connectomes; weight scales); official_rerun_results.md (what was run); analysis_plan_crossanimal.md (brains; calibration; interquartile range); recon_results.md (neurons); analysis_plan_syndet.md (build rule); threeanimal_results.md (BANC row) -->

### Stimulus library and folds

Candidate channels are sensory cell types of the FlyWire classes gustatory or mechanosensory with at least five
neurons on each side in both connectomes: 26 candidates. In a pilot every candidate was stimulated alone at 100 Hz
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
analysed stimulus: 2,273 for the left pair and 1,631 for the right. The metric is the Pearson correlation across
units between a prediction and each trial of the target, averaged over the target's trials; the ceiling is the
correlation between the target's two trials; summaries are medians over stimuli.

<!-- sources: analysis_plan_crossanimal.md (units and metric); official_rerun_results.md (eligible cell types; units) -->

### Predictors and the transfer function

Group-level wiring: S[p, q] is the signed synapse count from cell-type group p to group q, sensory groups
included, times the connectome's weight scale. The expected drive onto group q is d(q) = sum over p of
S[p, q] r(p) / n(q), with r(p) the mean rate of group p and n(q) the number of neurons in q. The transfer function
is f(d) = a max(d - theta, 0); a and theta are fitted by least squares over a grid of theta, on the source
connectome's own drive and response, on fitting stimuli only.

- **r0**: the source's activity, matched by cell type.
- **W-diff**: max(x + f(d_target) - f(d_source), 0), where x is the source's activity and the two drives are
  computed from x through the target's and the source's wiring; two further propagation passes with the sensory
  groups held at their driven rates. The number of passes was selected in an earlier within-FlyWire study and
  fixed thereafter. It uses no activity of the target.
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
median is positive and p < 0.01; a prediction holds when it does so in all four primary directions, which are
reported separately and never pooled. The first studies were planned with a test over single stimuli; the audit
pointed out that this treats rate variants of one channel set as independent, so stimulus-level p-values are given
as descriptive only.

<!-- sources: analysis_plan_controls.md (statistic); audit_2026-12-02.md (finding 6) -->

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
analysis it describes. Deviations are listed at the end of each results document, and anything computed beyond a
plan is labelled post hoc or exploratory there and here. Results documents are generated by scripts from result
files. Several analyses begin with a check that they reproduce an earlier analysis to four decimals before
anything new is read.

After the main results existed, a separate reader was given the analysis code without our conclusions and asked
for reasons the headline comparison could be wrong or unfair. It found no path by which the target's activity on
held-out channels reaches the wiring correction and no leakage across channel folds. It found that the two
original controls could not fail; that nothing showed what the source's activity adds beyond the stimulus; that
the same channel stimulates different numbers of neurons in the two connectomes; that the score may rest on few
units near the periphery; that the stimulus-level p-values were pseudoreplicated; that the learned-map grids sit
at their regularised edge; and an error in the three-connectome analysis. Results sections 4, 5, 6 and 8, the
change of primary statistic, the post hoc three-connectome correction and the widened-grid study of section 3
are the responses.

<!-- sources: audit_2026-12-02.md (sound; findings 1 to 7; what changes now); analysis_plan_controls.md (why); analysis_plan_learners.md (why) -->

## Figures

Figures 2 to 6 exist as files: `docs/figures/fig2_main`, `fig3_controls`, `fig4_robustness`, `fig5_reconstruction`
and `fig6_limits` (.png and .pdf), written by `scripts/make_figures.py` from the result files, with full captions
in `docs/figures/captions.md` (every number in a caption is read from a result file by the script). Figure 2 has a
row for the best learned map of the widened-grid study; Figure 4 has a panel for the five further libraries.
Figure 1 is a schematic and has not been drawn. The list below is the plan the figures were made to.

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

Status as recorded in `docs/related_work.md`, `docs/related_work_closest.md`, `docs/recorded_activity_datasets.md`
and `docs/synapse_detector_pair_sources.md`. "Summary" means only a search-result summary was seen. Entries not
read in full are to be read before submission.

| Work | Status |
|---|---|
| Shiu et al. 2024, Nature 634:210-219 | read (through a summarising tool, first part of the page) |
| Dorkenwald et al. 2024, Nature 634:124-138 | summary |
| Schlegel et al. 2024, Nature 634:139-152 | read |
| Berg et al. 2026, Cell, doi 10.1016/j.cell.2026.08.015 | journal version: summary; preprint: first part read |
| Bates, Phelps et al. 2026, Nature, doi 10.1038/s41586-026-10735-w | journal version: summary; preprint: first part read |
| Yad and Nabila 2026, arXiv 2610.29205 (preprint) | full text read |
| Muñoz Arias 2026, arXiv 2611.31644 (preprint) | full text read; figures by caption only |
| Peng and Li, repository github.com/ParaRose/drosophila-feeding-model-data (unreviewed) | supplements, protocol and parts of the code read; manuscript not obtained |
| Tobin, Wilson and Lee 2017, eLife 6:e24838 | summary |
| Churgin et al. 2025, eLife 12:RP90511 | read |
| Haxby et al. 2011, Neuron 72:404-416 | read |
| Feilong et al. 2023, Imaging Neuroscience | summary |
| Wang et al. 2025, Nature 640:470-477 | read |
| Beiran and Litwin-Kumar 2025, Nature Neuroscience 28:2561-2574 | journal record read; content from summary |
| Randi et al. 2023, Nature 623:406-414 | abstract read |
| Eckstein et al. 2024, Cell | summary |
| Issue 11, github.com/philshiu/Drosophila_brain_model | read |
| Pacheco, Thiberge, Pnevmatikakis and Murthy 2021, Nat. Neurosci. 24:93 | full text read for methods; data file read for structure, then analysed under the plan |
| Yu, Bae, Matsliah et al. 2025, bioRxiv 10.1101/2025.07.11.664377 (Princeton synapses) | not read |
| Buhmann et al. 2021 (synapse detection) | [CHECK: full reference; named in `docs/synapse_detector_pair_sources.md` without one] |

## Checks outstanding (collected from the text)

1. Methods, model: resting and reset potential, synaptic time constant and integration step are in no results
   document.
2. Methods, connectomes: resolved (the official-file loader uses `consensus_nt`; stated in Methods).
3. References: full reference for Buhmann et al. 2021.
4. Results section 3: resolved 2026-12-04. The 0.23 in `claim.md` was wrong and is corrected there; the headline
   figures for learned maps now come from `learners_results.md` (largest gain +0.033; smallest lead +0.135, the
   latter also checked over every learned variant in `results/learners/pair_*.json`). The 0.019 of the earlier
   study is in a result file but not printed by `baselines_results.md`.
5. Sections 6 to 13 compare against the best of the main study's learned maps; the widened learners were run on
   the main study's simulations only.
6. The whole draft has been spot-checked against its sources, not read line by line.
7. From the number-by-number check of 2026-12-04 (two independent readers, about 570 values; the mismatches they
   found are corrected above). Still to be rewritten, not yet done:
   - The notation says tests are over channel sets unless stated, but the model-class, metric, three-connectome and
     stimulation verdicts (sections 7 and Limits) are tests over single stimuli, as their plans fixed. Each place
     must say so; so must the baselines numbers in section 3 (paired medians over stimuli).
   - Section 7: the planned verdict of M4 (failed, 0 of 4 against the best learned map) is not stated; under
     Spearman, W-diff is significantly worse than no correction in one direction, not merely "not ahead"; "four
     classes" are three named classes, one of them with two parameter-draw schemes.
   - Section 5: the stimulus-only predictor is significantly ahead of W-diff in two directions; give the numbers.
   - Methods: the candidate-channel rule also excludes names containing "unclear".
   - Introduction: "between brains" for the 30 % figure is not what the source says; Randi et al. "fail" rests on
     an abstract.
   - "Every analysis followed a plan committed before" needs the commit hashes as its source.
8. Referee objections the draft does not answer (both readers raised the first two):
   - Nothing scores the predicted difference against the simulated difference (target minus source); every score
     is a correlation with the target's whole response, and the stimulus-only predictor does as well. A planned
     analysis of predicted against actual change is the next study.
   - Channel sets are not independent: about 95 sets are mixtures of 25 channels in 5 folds, from 4 simulations.
     The channel-level test (p up to 0.009) should lead, not p near 1e-15.
   - No parameter-free anatomical baseline is shown; W-diff with no extra passes already scores 0.794 to 0.862
     (`official_rerun_results.md`), and the result weakens wherever recurrence matters. The paper may be showing
     that a shallow feedforward cascade is predictable; it should say what it does and does not show about that.
