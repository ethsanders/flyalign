# Wiring differences predict simulated activity differences between two fly connectomes

Ethan Sanders, School of Electrical and Computer Engineering, Georgia Institute of Technology, Atlanta, GA, USA

## Abstract

We ran two fly connectomes, FlyWire (female) and the male CNS, through one leaky integrate-and-fire model (Shiu et al.
2024), asking whether the difference in their simulated responses can be predicted from the difference in their
wiring. Stimuli drove touch and taste sensory cell types (25 channels); predictions were scored on held-out channels
by their correlation across cell types with the simulated response. Assuming matched cell types respond alike scores
0.63 to 0.70; repeated trials agree at 0.99. A threshold-linear forward model with two parameters, fitted on one
connectome and given the other's cell-type wiring, scores 0.85 to 0.91, and 0.756 to 0.830 on the difference alone,
with the first connectome's activity regressed out. Maps learned from paired activity gain at most 0.017. The gain is
lost when cell-type matches are shuffled, also within cell class and size. It survives restriction to the 2,524 most reliably matched cell types. The first connectome's activity is not
needed: a model given only the stimulus and the second connectome's wiring does as well. Part of the gain is the input
each cell type receives; the planned test that the rest of the wiring adds to it failed in one of four directions.
With 37 non-sensory cell types driven, it held with a gain about a third as large. All activity is simulated, in one
pair of connectomes in which sex, individual and reconstruction are confounded, under a weight calibration computed
from wiring, for touch and taste only (olfactory drive ignites the model). Tests with a third connectome and against
recorded activity did not pass.

## Introduction

Electron-microscopy connectomes of the adult *Drosophila* brain now exist for several flies: FlyWire, a female brain
(Dorkenwald et al. 2024; Schlegel et al. 2024), the male CNS (Berg et al. 2026) and BANC, a female brain and nerve
cord (Bates, Phelps et al. 2026). A whole-brain leaky integrate-and-fire model built on FlyWire, with signs taken from
predicted transmitters and one free parameter, predicted the outcome of feeding and grooming experiments (Shiu et al.
2024). The same model has since been run on other connectomes, in a preprint (Muñoz Arias 2026) and in several public
repositories.

Run through one model, two connectomes respond differently to the same stimulus. We ask whether that difference can be
predicted from the difference in wiring at the level of cell types, for stimuli not used to fit anything. This matters
for anyone who runs a model on more than one connectome. Simulations built on FlyWire are used to propose circuit
mechanisms and to choose neurons for experiments (Shiu et al. 2024), and each new connectome raises the question of
whether such a result carries over. Rerunning every study on every connectome says nothing about why results differ.
Where a prediction from wiring succeeds, the difference between two connectome models is accounted for by cell-type
wiring; where it fails, the difference lies in something that description leaves out, such as recurrence,
reconstruction method or model parameters.

The question is about connectome datasets, not about individual flies. FlyWire and the male CNS differ in animal, sex,
imaging method, segmentation and synapse detection at once. Reconstruction choices alone change wiring by an amount
comparable to the smallest difference between flies in one circuit (Yad and Nabila 2026), and differences in edge
weight of up to about 30 % may be technical noise (Schlegel et al. 2024). We therefore write "connectomes" throughout,
and we test two reconstruction-only pairs directly.

Running two connectomes through the Shiu et al. model has been done, with a comparison at the level of outcomes (Muñoz
Arias 2026). Rescaling one connectome model by the synapse counts of matched neurons in another has been done in an
unreviewed repository, which reports that much of its gain remains when the matches are shuffled (Peng and Li); that
makes the same control necessary here. In the antennal lobe, wiring variation has been related to functional variation
through a model (Tobin et al. 2017; Churgin et al. 2025). In a limited search, not a systematic review, we found no
work that predicts one connectome model's stimulus-specific activity from another's or compares such a prediction with
maps learned from paired activity. What this paper adds is such a test with stimulus channels held out from fitting, a
comparison with learned maps, controls on which wiring the prediction needs, a score on the difference itself, two
reconstruction-only pairs, a sensitivity analysis of the one calibration parameter, and the negative results.

In outline: a forward model of cell-type wiring predicts the second connectome's response on unseen channels well
above the assumption that matched cell types respond alike, where learned maps gain little (sections 1 and 2). The
first connectome's simulated activity is not needed: a predictor given only the stimulus and the target's wiring does
as well (sections 2 and 4). The gain needs the right assignment of wiring to cell types, although rescaling the
source's wiring to the target's input per cell type keeps 0.239 to 0.383 of it (section 3). Scored on the change alone
the prediction holds and is specific to the stimulus, but much of it is shallow: a difference in summed synaptic input
with no fitted parameter scores 0.520 to 0.577 where the full model scores 0.756 to 0.830 (section 4). The result
survives changes of model class, stimuli and calibration, and holds with a smaller gain when non-sensory cell types
are driven (section 5). Synapse detection, not proofreading, accounts for part of the difference between the
connectomes (section 6). The result did not pass with a third connectome or against recorded activity (Limits).

Two cautions frame everything below. A connectome often does not substantially constrain a recurrent network's dynamics when cell parameters are
unknown, unless some of its neurons are also recorded (Beiran and Litwin-Kumar 2025), and measured signal propagation in *C. elegans* departs from predictions based on
anatomy (Randi et al. 2023). The prediction studied here works in a setting where both connectomes share one known
neuron model. Every analysis followed a plan written and committed before the simulation or analysis it describes;
exploratory and post hoc analyses are labelled where they appear.

## Results

**Terms.** A *source* connectome's activity is used to predict a *target*'s. *No correction* takes the source's
activity, matched by cell type, as the prediction. *The wiring model* adds to it the difference between a
cell-type-level forward model run through the target's wiring and through the source's (Methods). *The forward wiring
model* is that forward model through the target's wiring alone, and *the stimulus-only model* is the same forward
model driven by the nominal stimulus instead of the source's activity. *Learned maps* are fitted to turn the source's
response into the target's from paired activity. Scores are Pearson correlations across cell-type units between a
prediction and the target's response, medians over stimuli. A *direction* is a source and a target; the four primary
directions are FlyWire left to male left, FlyWire right to male right and the two reverses, where left and right name
the stimulated side. A *channel set* is the group of stimuli that share fold and channels and differ only in rates.
Unless stated otherwise, a comparison holds in a direction when the median difference is positive with p < 0.01 in a
Wilcoxon signed-rank test over channel sets (where a test over single channels exists it is given first), and a
prediction holds when it does so in all four primary directions. The four directions reuse four simulations of one
pair of connectomes and are not independent. Tests over single stimuli, used by a few early studies, are descriptive
(Methods).

Table 1. The main study on stimulus channels not used in fitting (25 touch and taste channels, 180 stimuli).

| source -> target | units | ceiling | no correction | best learned map | wiring model | forward wiring model | stimulus-only model | wiring model, source's other side | wiring model minus no correction | wiring model minus best learned |
|---|---|---|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | 2260 | 0.993 | 0.691 | 0.711 (reduced-rank ridge, widened grid, clipped) | 0.881 | 0.880 | 0.898 | 0.687 | +0.155 | +0.139 |
| FlyWire right -> male right | 1619 | 0.989 | 0.633 | 0.684 (ridge, clipped) | 0.846 | 0.861 | 0.890 | 0.696 | +0.172 | +0.157 |
| male left -> FlyWire left | 2260 | 0.993 | 0.696 | 0.736 (ridge, widened grid, clipped) | 0.910 | 0.899 | 0.906 | 0.728 | +0.163 | +0.136 |
| male right -> FlyWire right | 1619 | 0.991 | 0.635 | 0.662 (gain per unit) | 0.878 | 0.887 | 0.891 | 0.693 | +0.195 | +0.173 |

The last two columns are medians over channel sets; all eight have p of 2e-12 or smaller. "Best learned map" is the
best, by its median on the test stimuli, of the learned maps that use activity alone (section 2), a choice that
favours the learned maps.

Bootstrap 95 % intervals of these medians (descriptive; 10,000 resamples over channel sets):
wiring model minus no correction 0.133 to 0.178, 0.164 to 0.198, 0.143 to 0.186 and 0.174 to 0.237 in the order of the table; wiring model minus
the main study's best learned map 0.128 to 0.172, 0.143 to 0.176, 0.130 to 0.167 and 0.174 to 0.237. Over the 21 to 23
single channels, the lower ends against no correction are 0.048 to 0.135.

### 1. Two connectomes in one model respond differently to the same stimuli

FlyWire v783 and the male CNS (brain only, weights calibrated; Methods) were each stimulated on the left and on the
right with the same 180 stimuli built from 25 touch and taste channels. With cell types matched and no correction, one
connectome's response predicts the other's at 0.691, 0.633, 0.696 and 0.635 in the four primary directions, where the
target's two trials agree at 0.989 to 0.993. Between the two sides of one connectome the same score is 0.814 in
FlyWire and 0.762 to 0.767 in the male CNS, so the two connectomes differ from each other more than the two halves of
either do (a planned prediction, held; Figure 1). This shows that there is a difference to predict, not what it is a
difference of: animal, sex, imaging and reconstruction change together between the two datasets (section 6).

### 2. A wiring model fitted on one connectome predicts the other on unseen channels; maps learned from paired activity do not

The wiring model uses the source's activity, the cell-type-level wiring of both connectomes and a threshold-linear
transfer function with two parameters fitted on the source alone; it uses no activity of the target. On channels that
were in no fitting stimulus it scores 0.881, 0.846, 0.910 and 0.878 (Table 1, Figure 2). Over single channels (23, 21,
23 and 21 channels with a defined score) it is ahead of no correction by a median of +0.122, +0.144, +0.100 and
+0.180, with p = 5e-05, 3e-06, 0.012 and 1e-05; from male left to FlyWire left it therefore does not hold over single
channels by the rule used here. Over channel sets it is ahead by +0.155, +0.172, +0.163 and +0.195, with p of 5e-13 or
smaller (planned, held). In the secondary directions it holds as well: across connectomes with opposite sides it
scores 0.810 to 0.914 against 0.668 to 0.684 (median gain over single channels +0.084 to +0.155, p from 2e-07 to
9e-04), and between the two sides of one connectome 0.892 to 0.934 against 0.762 to 0.814 (+0.036 to +0.079, p from
2e-06 to 0.004). A gap to the ceiling remains.

A learned map sees the two connectomes' responses to the same stimuli. On reserved mixtures of channels it was fitted
on, the main study's ridge map reaches 0.969 to 0.984, above the wiring model's 0.828 to 0.903 there. On channels it
was not fitted on, it scores 0.435 to 0.614, below no correction. As that map was tuned by a cross-validation that
mixes channels, two further planned studies tuned learners by leaving whole channel folds out, at up to four times the
paired data; the second also clipped predictions to the range of rates the model can produce and widened each tuning
grid by a rule fixed in advance (Methods; Supplementary note 1). In that study all four planned predictions held. The
wiring model beats the best learned map in all four directions, by +0.136 to +0.173 over channel sets at the main
study's size and by +0.137 to +0.178 at four times the data. No learned map that uses activity alone gains a quarter
of what the wiring model gains over no correction: the largest gain is +0.017, 0.10 of the wiring model's +0.163 in
the same direction. The wiring model also beats a hybrid that learns its weights from paired activity but takes its
inputs from the target's wiring. These comparisons were tested over channel sets only, and six learners, two sizes and
25 channels of two senses are a narrow test (Discussion).

**The first connectome's activity is not needed.** The stimulus-only model never sees the source's response to the
test stimulus, only the nominal stimulus, the target's wiring and the transfer function fitted on the source. It
scores 0.898, 0.890, 0.906 and 0.891. The wiring model does not beat it: over channel sets the difference is -0.000,
-0.025, -0.001 and -0.010, negative in all four directions (no prediction had been made). From FlyWire right to male
right the stimulus-only model is significantly ahead (-0.025, p = 2e-05; the wiring model better in 30 and worse in 64
of 94 channel sets); from male right to FlyWire right it is ahead by 0.010 with p = 0.02; on the left the two do not
differ (p = 0.2 and 0.5). With eleven drive computations, a variant the plan of the controls study required us to
report, the one significant lead is kept. The stimulus-only model is itself ahead of no correction by +0.176 to
+0.243. The consequence was fixed before the number existed: we may not say that one connectome's activity is
translated into the other's, only that the wiring difference predicts the difference in simulated activity on unseen
stimuli, given the stimulus.

### 3. The prediction needs the right wiring, assigned by cell type

Given the wiring of the source connectome's other side in place of the target's (a real wiring, but of the same brain
as the source), the wiring model scores 0.687, 0.696, 0.728 and 0.693: close to the uncorrected level from FlyWire
left to male left and above it in the other three directions, a difference we did not test. The true target's wiring
is better by +0.128 to +0.166 over channel sets in all four directions. Given the target's wiring with eligible
non-sensory cell types permuted among themselves and sensory types left in place, it scores 0.298 to 0.357, and the
true target is better by +0.452 to +0.526 (planned, held). The forward wiring model scores 0.861 to 0.899 through the
target's wiring and 0.617 to 0.714 through the source's own (planned, held). Given the wiring of the target
connectome's other side, reported without a prediction, the wiring model scores 0.701 to 0.827, between the two, so
part of what it uses is specific to the connectome and part to the side (Figure 3). These tests are over channel sets
only.

The closest prior work reports that much of its correction's gain remains when matches are shuffled (Spearman agreement 0.77 with shuffled
matches against 0.89 with the true ones, from 0.60 without rescaling; Peng and Li), so part of that effect is normalisation as such. We repeated our permutation with 20 seeds and
with shuffles that keep coarse properties of a cell type: among all 6,949 eligible types, only among types of the same
FlyWire cell class, and only among types of the same class and size bin; a partial shuffle moves a random 10, 25 or 50
% of the types. Both planned predictions held. At all three levels the true target beats the shuffled one in all four
directions for every seed, and with class and size kept the shuffled correction keeps less than half of the true gain
in every direction; the fraction kept is -1.824, -1.226, -2.023 and -1.206, negative because the shuffled correction
scores 0.306 to 0.339, below no correction. Keeping class and size rescues nothing. The loss is graded: with 10 % of
the types shuffled the correction keeps 0.742 to 0.879 of the gain, with 25 % 0.437 to 0.625, and with 50 % -0.298 to
0.153. The comparison of true against shuffled wiring is weak alone (in a dry run on target responses reassigned to
other stimuli, the true target still came out ahead), and a relabelled wiring is a wrong wiring, not a missing one, so
the shuffle does not measure what a correction built only from coarse properties would achieve.

To measure that, we built two coarse corrections from the source's wiring rescaled with coarse quantities of the
target. *Input totals* scales each cell type's incoming weights by one factor so that its unsigned input per neuron
equals the target's, keeping the source's partners and their proportions. *Class-and-size blocks* scales every
connection by the target-over-source ratio of input summed over blocks of cell class, size bin and frame half (116
strata per half). One planned prediction held: neither keeps half of the gain in any direction. Input totals scores
0.711 to 0.784 and keeps 0.239 to 0.383 of the gain; class-and-size blocks scores 0.642 to 0.737 and keeps -0.085 to
0.116. The other planned prediction, that the full wiring model beats both in all four directions over channel sets
and over single channels, failed. It beats class-and-size blocks in 4 of 4 directions and input totals in 3 of 4; from
male left to FlyWire left it is ahead of input totals by +0.102 over channel sets (p = 3.2e-10) but by +0.031 over
single channels with p = 0.111. On the change score of section 4, reported without a prediction, the full model is
ahead of both in 4 of 4 directions (descriptive). So how much input each cell type receives carries roughly a quarter
to two fifths of the gain, and the claim that wiring specific to cell types matters beyond it is limited to three of
four directions. Both constructions start from the source's own cell-type wiring, and all these controls use the same
forward model as the predictor they test: they show what the prediction depends on, not that the model is right about
brains.

A further planned test (planned and frozen before it ran) asked
whether the gain comes from cell types whose matching between the connectomes is doubtful. It scored only the 2,524
types whose neuron counts agree within a factor 0.8 to 1.25 on both sides, that receive at least 20 synapses per
neuron, whose wiring agrees at or above the median (0.6996) and that are not side-ambiguous. On these types the
wiring model is ahead of no correction by +0.128 to +0.153 and of the best learned map by +0.117 to +0.153 over channel
sets (p of 7.1e-11 or smaller), in all four directions, and keeps 0.74 to 0.90 of the gain over all units; all three
planned predictions held. On the remaining types the gain is larger (+0.159 to +0.335). Doubtful matches between the
connectomes therefore do not produce the result; the test bounds this one source of error and says nothing about
whether the model is right about brains.

### 4. The wiring model predicts the difference itself, stimulus by stimulus

The two connectomes' responses are already correlated at 0.633 to 0.696 with no correction, so a predictor could score
well without predicting how the target differs from the source. We therefore scored the predicted change directly
(Figure 4). The change score is a partial correlation: for each test stimulus the source's activity is regressed out,
over units, of both the predicted change (prediction minus the source activity the predictor saw) and the target's
activity, and the score is the correlation of what remains. (The plain correlation of predicted and simulated change
was dropped before this study's plan was frozen: on dry-run data, moving every unit towards zero scored 0.63 to 0.77
on it.) A comparison holds in a direction only if it holds over channel sets and over single channels (22 to 25
channels).

All three planned predictions held in 4 of 4 directions. The change predicted by the wiring model scores 0.756 to
0.830 against a ceiling of 0.971 to 0.977. With the wiring of the source's other side given as the target's, it scores
0.151 to 0.389, a difference of +0.354 to +0.549 over channel sets; over single channels the true target's wiring is
ahead by +0.367 to +0.456 (p of 3e-05 or smaller). The predicted change is specific to the stimulus: against the
target's responses to other stimuli of the same fold it reaches 0.202 to 0.213, and the share of those other stimuli
placed below the right one, minus one half, is +0.469 to +0.493 of a possible +0.5. On dry-run data with responses
reassigned to other stimuli, none of the three held.

The comparisons without a prediction say what kind of result this is. The two learned maps with frozen grids score
0.090 to 0.259; the wiring model is ahead of them by +0.391 to +0.654 over 20 to 21 single channels (p of 7e-05 or
smaller). The difference in summed synaptic input between the two wirings, with no transfer function and no fitted
parameter, scores 0.520 to 0.577, and the wiring model is ahead of it by +0.157 to +0.256 over channel sets. The
wiring model with one propagation step (no extra passes) scores 0.632 to 0.712, and the two extra passes account for
+0.076 to +0.116 of the lead. The difference of the stimulus-only model through the target's and the source's wiring
scores 0.672 to 0.751; the wiring model is ahead of it in 2 of 4 directions and not shown ahead in the other two (p =
0.019 and 0.021 over single channels). Against the stimulus-only model referenced to the source (its prediction with
the source's activity subtracted as the baseline), which scores 0.778 to 0.797, the wiring model is ahead in 0 of 4
directions, and neither is significantly ahead of the other in any direction by the rule of this section. So, as for
the whole response, the source's simulated activity is not needed to predict the change, and a large part of the
predicted change is already in a one-step difference of summed input.

Regressing the source out removes only its linear part, and the change score is undefined for 2 to 15 stimuli per
direction for the wiring-based predictors and 11 to 23 for the learned maps.

### 5. The result survives changes to the analysed cells, the neuron model, the stimuli and the calibration

About 50 of some 2,000 analysed units are active per stimulus. Restricted to cell types that receive no direct synapse
from any stimulated group in either connectome (1,424 of 2,260 units on the left, 959 of 1,619 on the right), no
correction scores 0.156 to 0.317 and the wiring model 0.611 to 0.843; it is ahead of no correction by +0.214 to +0.343
and of the best learned map by +0.172 to +0.402 in all four directions (planned, held). Units two synapses from the
stimulated neurons remain. The same channel stimulates different numbers of neurons in the two connectomes; the gain
is not reliably related to how unequal the counts are, and on stimuli whose channels all have a source-to-target ratio
between 0.8 and 1.25 the wiring model is ahead of no correction by +0.108 to +0.204 in all four directions (no
prediction made).

With both connectomes rerun in three other classes of neuron model (heterogeneous cell types, with two schemes for
drawing their parameters; conductance-based synapses; a rate network) and the predictor not told the class, the wiring
model beats no correction and the main study's learned maps in all four directions in every class (planned, held;
Figure 5). It scores 0.702 to 0.788 with the parameters drawn independently in each connectome and 0.875 to 0.927 with
conductance-based synapses. All classes are point neurons on the same wiring and sign rule. With only the male CNS
changed and the predictor not told, the wiring model still beats no correction in all four directions in both
variants, though two of the three planned predictions of that study failed in one variant each. Rebuilt from the
official files, which differ in 763 connections from the third-party build used first, the male CNS changed no spike
count in any stimulus compared. Under Pearson correlation of log(1 + rate), and with the 20 or the 100 loudest units
of each stimulus removed, the wiring model is ahead of no correction and the best learned map in 4 of 4 directions.
Two planned comparisons under other metrics failed (Limits; Supplementary note 2). These studies were tested over
single stimuli, as their plans fixed; their p-values are descriptive.

Five further libraries built from the same 25 channels with new seeds, which changes the assignment of channels to
folds, the mixtures and the rates, gave the same result (planned; Figure 5d): in five of five, the wiring model beat
no correction and the best learned map in all four directions, and the gain needed the target's wiring. Across the
five, no correction scores 0.629 to 0.724 and the wiring model 0.844 to 0.914. These libraries share channels,
connectomes, model and calibration with the original; they are not independent confirmations.

To ask whether the result is confined to the first steps after sensory input, we repeated the study with 37
non-sensory cell types as stimulus channels, driven exactly as sensory channels are and never read out (planned;
Supplementary note 3). The three planned predictions held in 4 of 4 directions. No correction already scores 0.784 to
0.806 and the wiring model 0.838 to 0.885, a gain of +0.047 to +0.071, about a third of the gain under sensory drive
(+0.155 to +0.195). The gain needs the target's wiring, and on the change score the wiring model reaches 0.628 to
0.755 and is specific to the stimulus. On the whole response it does not beat the stimulus-only model in any
direction. Forced firing of these neurons is not a physiological stimulus, the pilot keeps the channels that do not
ignite the model, and the 37 are one draw of 40 types.

Last, one scalar fixed from wiring alone (0.5583) multiplies the male CNS weights. Rerun with that scalar multiplied
by 0.5 to 2.0 (planned), the wiring model beats no correction in all four directions at 0.7, 0.85, 1.2 and 1.4 times
the calibrated scale when it is told the scale in use, and at 0.5 times as well; when it keeps the calibrated scale
whatever was simulated, it still does so with the scale wrong by 15 or 20 % (both planned, held) and at 1.4 times. The
lead over the best learned map is the fragile part: at 1.4 times it holds in 2 of 4 directions in the first reading
and in 0 of 4 in the second. Above the calibrated scale the male CNS starts to enter the runaway state (45 and 23 of
180 stimuli tripped the guard at 1.4 times, 168 and 143 at 2.0 times), and at 2.0 the model leaves the regime in which
it can be analysed. 0.5 is the lowest value tested, not a bound.

### 6. Part of the difference between the connectomes comes from synapse detection, almost none from proofreading

FlyWire v630 and v783 are the same brain and synapse detection at two stages of proofreading. Without correction, v630
predicts v783 at 0.993 (left) and 0.992 (right), the trial-to-trial ceiling of v783 (0.993 and 0.991); on the same
units the male CNS predicts v783 at 0.709 and 0.659 (difference over channel sets +0.271 and +0.332, p of 1e-15 or
smaller; planned, held). Proofreading alone produces 0.026 and 0.030 of the between-connectome shortfall (Figure 6).
The comparison runs on fewer cell types (5,556 of 6,949) because cell types are annotated for v783 neuron IDs only,
and it bounds proofreading only.

A second pair changes the synapse detector. The model's FlyWire file is the Buhmann synapse table (Buhmann et al. 2021) with no minimum
count; we built a second FlyWire from the Princeton synapses (Yu et al. 2025) on the same neurons by the same rule, keeping cell types,
sides, signs and stimulated neurons, and calibrated it as the male CNS is (scale 0.7284). The Princeton build predicts
the Buhmann build at 0.925 and 0.848 without correction, where the male CNS predicts it at 0.693 and 0.634. A detector
change therefore moves simulated activity less than a change of connectome (planned, held), but its shortfall is 0.292
and 0.408 of the between-connectome one (Figure 6). The wiring model predicts what the detector change does, in both
directions on both sides, by +0.018 to +0.078 over no correction (planned, held). With the Princeton build on the
FlyWire side the main result holds: the wiring model scores 0.833, 0.923, 0.759 and 0.902 and is ahead of no
correction and the best learned map in all four directions (planned, held); the stimulus-only model is above it in two
directions here (no test computed).

Without calibration the detector comparison changes. Run at scale 1, the Princeton build predicts the Buhmann build at
0.737 and 0.640, not distinguishable from the male CNS on the same units (0.697 and 0.642; p = 0.8 and 1). With the
male CNS calibrated to that build, the wiring model is still ahead of no correction in all four directions but ahead
of the best learned map at p < 0.01 in one of four. A change of synapse detector on the same neurons, left
uncalibrated, is enough to produce a between-connectome-sized difference in this model (the builds differ in which
connections exist as well as in their synapse counts; we did not separate the two), and the calibration rule is a
condition of the result. Imaging, segmentation, animal and sex remain inseparable.

## Limits and negative results

**A third connectome.** A first planned attempt with BANC was not testable: under the wiring-only calibration BANC
enters the runaway state for most single-channel stimuli. A second plan fixed an ordered list of rules in advance; the
first passed (transmitter sign by cell type taken from FlyWire; 13 channels, 156 stimuli). Under it the FlyWire and
male CNS pair passes again, but the pairs with BANC do not: the wiring model beats the best learned map in only 2 of 4
directions in each (Figure 7a; tests over single stimuli, descriptive). An error in our analysis that handicapped the
wiring model in pairs with BANC was found and corrected post hoc; the wiring model then beats no correction in 4 of 4
directions in both pairs but the best learned map still in only 2 of 4. The negative result stands. BANC's two sides
also agree with each other far less than the other connectomes' do, and the sign rule makes the three connectomes more
alike in signed wiring than their published tables are.

**Recorded activity.** No fly has both a connectome and recorded activity. Driven through the sound-receptor neurons
of Johnston's organ, the model was compared by neuropil with the auditory regions recorded by Pacheco et al. (2021) in
33 flies. Model and recording agree on where activity is across 36 neuropils (Spearman +0.514; Figure 7c), but with
neuropil size controlled the partial correlation is +0.366 with one-sided p = 0.015, short of the planned 0.01; the
prediction did not hold, and the simulation is not shown to add to anatomy alone. The model's response stays within a
few hundred neurons near the periphery, while the recordings show auditory regions across most of the brain. In the
antennal lobe, the spread of a glomerulus's wiring across the three connectomes was not related to the spread of its
recorded response between 69 flies (Churgin et al. 2025; 17 glomeruli, 0.352, one-sided p = 0.083), in a test with 29
to 54 % power, so that outcome is uninformative.

**Stimulation.** A stimulation pattern chosen from the wiring difference did not make one connectome respond more like
the other on the units that receive no drive, the primary outcome: agreement is 0.255 to 0.407 without stimulation and
changes by -0.013 to +0.019 with it (planned; tests over single stimuli, descriptive). The prediction that it improves
held in 1 of 4 directions and that it beats all three controls in 2 of 4 (0 of 4 under the original male side labels;
it now holds where the controls lose more, not where the pattern gains). The wiring difference predicts the activity
difference; it did not tell us how to remove it.

**Touch and taste only.** No visual stimulus was tested. Smell was not testable: in a planned pilot of 51 olfactory
channels, each driven alone at 100 Hz, one survived the ignition guard where ten were required, and no olfactory
comparison was computed (Supplementary note 4). This follows from how the model behaves; it is not evidence about
smell in the fly or about how the wiring model would do on graded olfactory responses.

**Conditions of the model and the data.** The weight calibration is a condition (section 6); others have set the male
CNS weight differently (0.1594 mV per synapse, Peng and Li; 0.18 mV, Muñoz Arias 2026, against our 0.154 mV), and our
sensitivity analysis covers a range around our value, not other rules. The same wiring generates the activity and
enters the prediction, in one model family. Transmitter signs carry errors (Eckstein et al. 2024). Cell-type matching
was taken from the male CNS annotations and checked by us only for side; 22 male CNS types still match better with
left and right exchanged. Under rank correlation the wiring model is worse than no correction in one primary direction
(-0.075, p = 2e-04), and under the planned median absolute log error the prediction that it beats the best learned map
failed in 4 of 4 directions; we found after the run that this metric was ill-defined as written (Supplementary note
2). Every predictor is fitted by least squares on rates.

## Discussion

In the Shiu et al. model, how FlyWire and the male CNS differ in their response to an unseen touch or taste stimulus
can in large part be predicted from how their wiring differs at the level of cell types. Assuming matched cell types
respond alike leaves a pattern correlation of 0.63 to 0.70; a threshold-linear forward model with two fitted
parameters, given the other connectome's cell-type wiring, reaches 0.85 to 0.91, against a trial-to-trial agreement of
0.99. Scored on the change alone it reaches 0.756 to 0.830 against a ceiling of 0.971 to 0.977. The prediction needs
the target's wiring, assigned to the right cell types; it survives removal of the units next to the stimulated
neurons, other point-neuron model classes, new stimulus libraries and a calibration error of 15 to 20 %.

All of this is simulated, and that is the main limit. No fly has both a connectome and recorded activity. The two
planned comparisons with recordings did not pass: the model's auditory response by neuropil fell short of the planned
threshold once neuropil size was controlled, and the spread of antennal-lobe wiring across connectomes was not related
to the spread of recorded odour responses between flies, in a test with low power. There is one pair of connectomes,
in which sex, individual and reconstruction pipeline are confounded, and the attempt to repeat the result with a third
connectome (BANC) did not pass. What is shown is a property of this model on these two wirings; whether real activity
differences follow wiring differences in the same way is untested, and nothing here predicts anything for an
individual fly.

A sceptical reader should take two further things from the Results. First, the source's activity adds nothing we could
show. The stimulus-only model, computed from the stimulus and the target's wiring, is not beaten by the wiring model
in any direction on either score, and on the whole response it is significantly ahead in one. A difference in summed
input with no transfer function and no fitted parameter already scores 0.520 to 0.577 on the change. The result can
therefore be read this way: this model's response to these stimuli is close to a thresholded linear function of
cell-type input weights, and the two wirings differ enough for that to matter. We began with the framing that activity
is translated from one connectome to the other and changed it when a control planned for that purpose came out this
way. Second, part of the gain is coarse: how much input each cell type receives carries about a quarter to two fifths
of it, and wiring specific to cell types beyond that is shown in 3 of 4 directions.

Much of what is predicted is shallow. With no extra propagation passes the wiring model scores 0.632 to 0.712 on the
change and 0.796 to 0.866 on the whole response, so most of the gain over no correction is there after one largely
feedforward step, and the further passes add less. This fits the regime the test stimuli put the model in: about 50 of
some 2,000 units are active per stimulus, and for sound the response stays near the periphery. The result is weakest
where more than a shallow step is involved. On units with no direct input from the stimulated neurons the wiring model
scores 0.611 to 0.843; as the male CNS approaches the runaway state the scores fall (0.797 to 0.843 at 1.2 times the
calibrated scale, 0.629 to 0.773 at 1.4 times); and for olfactory input, where the model ignites, nothing could be
tested. Driving non-sensory cell types moves the input away from the periphery, and the predictions hold with a gain
about a third as large, but the shallow pattern repeats (summed input 0.376 to 0.452 on the change, one propagation
step 0.599 to 0.699, the full model 0.628 to 0.755). No study here varies the amount of recurrence, so the statement
that the result weakens with depth is a reading of where the scores fall, not a tested prediction, and the result
should not be read as a claim that a cell-type forward model captures the dynamics of this network.

Is the correction more than coarse normalisation? A related analysis found that a similar correction keeps much of its
effect when matches are shuffled (Peng and Li). Ours does not: with cell types relabelled within class and size bin it
falls below no correction in every seed and direction. The coarse corrections answer the question in part. Neither
keeps half of the gain, but rescaling to each cell type's input total keeps 0.239 to 0.383 of it, and the full wiring
is not shown to add to that in one direction at the level of single channels. These are two constructions among many,
both starting from the source's wiring. Coarse normalisation is also a condition of the result in another way: the
weight calibration is one scalar per connectome, and without it the wiring model is ahead of the best learned map in
one of four directions only.

The learned maps tell a narrower story than "learning fails". Fitted on a channel, they reproduce the other
connectome's response to mixtures of that channel almost to the ceiling, better than the wiring model. On channels
they were not fitted on they add at most 0.017, with grids widened by a rule fixed in advance and up to four times the
paired data. With 25 channels of two senses this is the narrow-training-set effect known from hyperalignment (Haxby et
al. 2011); models trained on large, naturalistic stimulus sets do predict responses to new stimuli (Feilong et al.
2023; Wang et al. 2025). What the comparison shows
is that the wiring carries information about unseen channels that paired activity on other channels does not.

What differs between the two connectomes cannot be separated with existing data, but the two reconstruction-only pairs
narrow it. Proofreading stage contributes almost nothing. The synapse detector alone produces 0.29 and 0.41 of the
between-connectome shortfall once weights are calibrated, and as much as a change of connectome when they are not.
That is the result we would stress to anyone comparing connectome models: an overall difference in detected synapses,
left uncorrected, looks like a difference between brains. It agrees with the report that detector differences rival
between-fly differences in a compass circuit (Yad and Nabila 2026).

Two uses follow, within these limits. A modeller who moves a result from FlyWire to the male CNS, or the reverse, can
predict much of how the simulated response will change from the two wirings, with two parameters fitted on the source
alone, and can see which cell types the prediction says will change; where the prediction fails, as for smell and the
third connectome, the failure is a warning in itself. And the checks used here can be reused by anyone who claims that
two connectome models differ in function: test on stimuli held out from all fitting, score the difference itself and
not only the whole response, compare with maps learned from paired activity, and give the model wrong and coarse
versions of the wiring. In our hands each of these checks changed what we could claim.

What would change the picture: recorded activity from flies that also have connectomes; a second pair of connectomes
in which the result passes or clearly fails; sensory stimuli beyond touch and taste; a study that varies the amount of
recurrence, or a regime in which activity spreads further; coarse corrections that do not start from the source's own
cell-type wiring; learned maps trained on richer stimulus sets; and a model version in which olfactory input gives
graded responses.

## Methods

### Model and simulators

The neuron and synapse model is the leaky integrate-and-fire model of Shiu et al. (2024) with its published
parameters, applied unchanged to every connectome: the weight of a connection is its synapse count times a weight per
synapse (0.275 mV in FlyWire) times the sign of the presynaptic neuron; the threshold is -45 mV, the membrane time
constant 20 ms, the refractory period 2.2 ms and the synaptic delay 1.8 ms; resting and reset potential are both -52
mV, the synaptic time constant is 5 ms and the integration step 0.1 ms. There is no intrinsic noise. Stimulated
sensory neurons act as relays (68.75 mV per input event, no refractory period). A NumPy re-implementation reproduces
the reference Brian2 code spike for spike, and a GPU implementation reproduces the NumPy one (1,010 stimuli compared,
none differed).

### Connectomes and calibration

FlyWire v783 is taken from the files released with the model (138,639 neurons), with cell types and sides from
Schlegel et al. (2024) and signs as released. The male CNS v1.0 is built from the official flat files with nerve-cord
neurons removed (146,221 neurons); GABA, glutamate and histamine are inhibitory and everything else excitatory, using
the consensus transmitter column, with a neuron with no entry counted as excitatory. One scalar multiplies a
connectome's weights: the median, over cell types shared with FlyWire, of FlyWire's mean input synapses per neuron
divided by the connectome's own; for the male CNS 0.5583 over 6,949 types (interquartile range of the per-type ratio
0.42 to 0.70). No activity is used. For the 132 cell types whose input pattern matches FlyWire only with left and
right exchanged (127 of them ascending; correlation margin fixed in advance), the male side labels are exchanged,
using wiring only; the same rule flagged 75 BANC types. The main analyses were rerun after this relabelling under a
frozen plan (every analysis that uses the male CNS or BANC side labels); every planned
outcome is unchanged except one in the stimulation study (2 of 4 directions instead of 0 of 4). FlyWire v630 is used at weight scale 1. The Princeton build keeps
rows between the model's neurons, drops autapses, sums counts over neuropils and keeps every pair; it is calibrated to
the released FlyWire (0.7284). BANC v888 has calibration 2.0857. An *instance* is a connectome and a stimulated side.

### Stimulus library and folds

Candidate channels are gustatory or mechanosensory cell types (FlyWire classes) with at least five neurons on each
side in both connectomes, excluding names containing "unclear": 26 candidates. In a pilot each was stimulated alone at
100 Hz for 0.5 s, twice, in all four instances, and dropped if it tripped the ignition guard in any; one was, leaving
25. Channels are shuffled into five folds by a seed; per fold the library has every channel alone twice and 26
mixtures of two or three channels of that fold, with rates drawn uniformly from 20 to 100 Hz per channel; the last six
mixtures of each fold are reserved. That gives 180 stimuli, each 0.5 s, two trials with independent Poisson input. In
the new-channel test (primary), everything is fitted on the non-reserved stimuli of four folds and tested on every
stimulus of the fifth, so no channel of a test stimulus was seen in fitting. The known-channel test fits on all
non-reserved stimuli and tests on the reserved mixtures.

**Ignition guard.** A trial is stopped when it produces more than 2,000 plus twice the number of stimulated neurons
spikes in any 10 ms window, and a stimulus that trips the guard in any instance of a comparison is excluded from that
comparison and counted. In the main study 2 and 1 of 180 stimuli tripped it in the male instances and none in FlyWire.

### Units and metric

A unit is the mean firing rate of a cell type on one side. Cell types are eligible if they have at least one
non-sensory neuron on each side in both connectomes (6,949 types). Analysed units have no sensory neuron in either
connectome and are active in the source or the target for at least one analysed stimulus: 2,260 for the left pair and
1,619 for the right. The metric is the Pearson correlation across units between a prediction and each trial of the
target, averaged over the target's trials; the ceiling is the correlation between the target's two trials; summaries
are medians over stimuli.

### Predictors

S[p, q] is the signed synapse count from cell-type group p to group q, sensory groups included, times the connectome's
weight scale. The drive onto group q is d(q) = sum over p of S[p, q] r(p) / n(q), with r(p) the mean rate of group p
and n(q) the number of neurons in q. The transfer function is f(d) = a max(d - theta, 0); theta is chosen from a grid
of 0 and the 5th, 10th, ..., 95th percentiles of the positive drives (20 values), and for each theta a is the
least-squares slope, fitted on the source's own drive and response on fitting stimuli only, once per fold. *No
correction* is the source's activity x matched by cell type. *The wiring model* is max(x + f(d_target) - f(d_source),
0), with both drives computed from x, followed by two further propagation passes with sensory groups held at their
driven rates (three drive computations in all); the number of passes was selected in an earlier within-FlyWire study
and fixed thereafter. *The forward wiring model* is f of the drive through the target's wiring. *The stimulus-only
model* holds the stimulated groups at the nominal rate (rate times the number of stimulated neurons of that type and
side in the target, over group size, times one gain fitted on the source), starts every other group at zero, and uses
the same transfer function and number of drive computations. *Learned maps*: a global gain, a gain per unit and an
identity-anchored ridge map, tuned by cross-validation inside the fitting stimuli; and, tuned by leaving whole channel
folds out, ridge, reduced-rank ridge, Gaussian-kernel ridge on log(1 + rate), a one-hidden-layer perceptron and a
hybrid ridge whose inputs are chosen from the target's wiring. In the widened-grid study these learners and a gain per
unit tuned by channel folds were refitted with predictions clipped to 0 to 454.5 Hz and each grid extended, at most
six steps per side, while its edge still gained more than 0.001 in the inner cross-validation; rule, step sizes and
bounds were fixed before fitting. *Wiring controls* replace the target's wiring by the source connectome's other side
mirrored into the frame, by a permutation of the target's eligible non-sensory types with sensory types in place, or
by the target's other side. Shuffles of section 3 use FlyWire cell class (39 strata) and class with size bins by
FlyWire neuron count (1 to 2, 3 to 6, 7 to 20, 21 or more; 86 strata), seeds 1 to 20.

Besides a and theta, the results depend on choices fixed before the tests: the theta grid, the number of passes, the
calibration rule, the ignition guard and the pilot rules for channels; the stimulus-only model has one further fitted
gain.

### Statistics

The primary test averages the per-stimulus difference between two predictors within each channel set and applies a
two-sided Wilcoxon signed-rank test over channel sets (93 to 98 sets per direction); a comparison holds in a direction
when the median is positive and p < 0.01, and a prediction holds when it does so in all four primary directions, which
are reported separately and never pooled. No correction for multiple comparisons is applied: each plan fixed a few
named predictions in advance, each must hold in four directions at p < 0.01, and other comparisons are descriptive.
Channel sets share channels, so where a test over single channels exists (the stimuli that drive one channel alone,
averaged per channel, 20 to 25 channels) it is reported first. Single channels are not fully independent either, since
the channels of one fold share a fit; the Results state which comparisons have each test. The first studies were
planned with a test over single stimuli, which treats rate variants of one channel set as independent; their p-values
are descriptive. The two comparisons with recordings report one-sided p-values.

### Reconstruction pairs, weight scale, model classes

The proofreading pair simulates FlyWire v630 with the main library (stimuli containing one channel with too few typed
neurons in v630 left out); a v630 group is the mean over neurons that kept their ID. The synapse-detection pair adds
three sets of simulations (Princeton build calibrated, Princeton build at scale 1, male CNS calibrated to the latter).
For the weight scale, the male CNS was simulated at six multipliers of its calibrated scale; a multiplier is testable
if at least 90 of 180 stimuli remain in every direction. Heterogeneous cell types use two log-normal factors per cell
type (median 1, log-standard-deviation 0.25) on the distance from rest to threshold and on the membrane time constant,
shared between connectomes or drawn independently; conductance-based synapses use reversal potentials 0 mV and -80 mV;
the rate network uses the steady-state transfer function of the same neuron. The mismatch variants change the male CNS
only: threshold gap raised by 25 %, or weights multiplied by 1.25 with a membrane time constant of 16 ms. Non-sensory
channels were drawn with a fixed seed from types that in both connectomes have no sensory neuron, at least five
neurons per side and only net excitatory neurons (241 types; 40 drawn; 37 survived the pilot).

### Planning and checking

Each study's plan (question, simulations, analysis, predictions, meaning of each outcome) was committed before the
simulation or analysis it describes. Supplementary Table 1 lists the 30 plans with the commit and date of each freeze;
for all 28 with a results document the freeze precedes the first results. Anything beyond a plan is labelled post hoc
or exploratory. After the main results existed, an independent reviewer given the analysis code without our
conclusions found no leakage of the target's activity into the wiring model or across folds, but found weaknesses
(controls that could not fail, pseudoreplicated p-values, learned-map grids at their edge, an error in the
three-connectome analysis, among others); the controls of section 3, the stimulus-only model, the checks of section 5,
the test over channel sets, the post hoc three-connectome correction and the widened-grid study are the responses. The
plan for the olfactory study did not name the runaway state as the expected obstacle, although the project's first
study had recorded that 50 of 53 olfactory stimuli ended in it.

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

## References

1. amthedev (GitHub user). Right-side sugar stimulation recruits ~8,300 neurons; traced to il3LN6 (GABAergic) being excitatory in Connectivity_783. GitHub issue #11, philshiu/Drosophila_brain_model (opened 28 September 2026; open, unreviewed). https://github.com/philshiu/Drosophila_brain_model/issues/11
2. Azevedo, A., Lesser, E., Phelps, J. S. et al. Connectomic reconstruction of a female *Drosophila* ventral nerve cord. *Nature* **631**, 360–368 (2024). https://doi.org/10.1038/s41586-024-07389-x
3. Bates, A. S., Phelps, J. S., Kim, M. et al. Distributed control circuits across a brain-and-cord connectome. *Nature* **656**, 957–970 (2026). https://doi.org/10.1038/s41586-026-10735-w
4. Beiran, M. & Litwin-Kumar, A. Prediction of neural activity in connectome-constrained recurrent networks. *Nat. Neurosci.* **28**, 2561–2574 (2025). https://doi.org/10.1038/s41593-025-02080-4
5. Berg, S., Beckett, I. R., Costa, M. et al. Sexual dimorphism in the complete *Drosophila* male central nervous system connectome. *Cell* **189**, 5504–5526.e15 (2026). https://doi.org/10.1016/j.cell.2026.08.015
6. Buhmann, J., Sheridan, A., Malin-Mayor, C. et al. Automatic detection of synaptic partners in a whole-brain *Drosophila* electron microscopy data set. *Nat. Methods* **18**, 771–774 (2021). https://doi.org/10.1038/s41592-021-01183-7
7. Churgin, M. A., Lavrentovich, D. O., Smith, M. A.-Y. et al. A neural correlate of individual odor preference in *Drosophila*. *eLife* **12**, RP90511 (2025). https://doi.org/10.7554/eLife.90511
8. Dorkenwald, S., Matsliah, A., Sterling, A. R. et al. Neuronal wiring diagram of an adult brain. *Nature* **634**, 124–138 (2024). https://doi.org/10.1038/s41586-024-07558-y
9. Eckstein, N., Bates, A. S., Champion, A. et al. Neurotransmitter classification from electron microscopy images at synaptic sites in *Drosophila melanogaster*. *Cell* **187**, 2574–2594.e23 (2024). https://doi.org/10.1016/j.cell.2024.03.016
10. Feilong, M., Nastase, S. A., Jiahui, G. et al. The individualized neural tuning model: precise and generalizable cartography of functional architecture in individual brains. *Imaging Neurosci.* **1**, imag-1-00032 (2023). https://doi.org/10.1162/imag_a_00032
11. Gerstner, W., Kistler, W. M., Naud, R. et al. *Neuronal Dynamics: From Single Neurons to Networks and Models of Cognition* (Cambridge Univ. Press, 2014). https://doi.org/10.1017/CBO9781107447615
12. Haxby, J. V., Guntupalli, J. S., Connolly, A. C. et al. A common, high-dimensional model of the representational space in human ventral temporal cortex. *Neuron* **72**, 404–416 (2011). https://doi.org/10.1016/j.neuron.2011.08.026
13. Heinrich, L., Funke, J., Pape, C. et al. Synaptic cleft segmentation in non-isotropic volume electron microscopy of the complete *Drosophila* brain. In *Medical Image Computing and Computer Assisted Intervention – MICCAI 2018* (eds Frangi, A. F., Schnabel, J. A. et al.) 317–325 (Springer, 2018). https://doi.org/10.1007/978-3-030-00934-2_36
14. Lappalainen, J. K., Tschopp, F. D., Prakhya, S. et al. Connectome-constrained networks predict neural activity across the fly visual system. *Nature* **634**, 1132–1140 (2024). https://doi.org/10.1038/s41586-024-07939-3
15. Lin, A., Yang, R., Dorkenwald, S. et al. Network statistics of the whole-brain connectome of *Drosophila*. *Nature* **634**, 153–165 (2024). https://doi.org/10.1038/s41586-024-07968-y
16. Linneweber, G. A., Andriatsilavo, M., Dutta, S. B. et al. A neurodevelopmental origin of behavioral individuality in the *Drosophila* visual system. *Science* **367**, 1112–1119 (2020). https://doi.org/10.1126/science.aaw7182
17. Marin, E. C., Morris, B. J., Stürner, T. et al. Systematic annotation of a complete adult male *Drosophila* nerve cord connectome reveals principles of functional organisation. *eLife* reviewed preprint RP97766 (2024). https://doi.org/10.7554/eLife.97766.1
18. Matsliah, A., Yu, S.-c., Kruk, K. et al. Neuronal parts list and wiring diagram for a visual system. *Nature* **634**, 166–180 (2024). https://doi.org/10.1038/s41586-024-07981-1
19. Muñoz Arias, M. The cyborg fly: reflexes survive engineered actuators, coordination needs stand-ins. Preprint at https://arxiv.org/abs/2611.31644 (2026).
20. Ostojic, S. & Brunel, N. From spiking neuron models to linear-nonlinear models. *PLoS Comput. Biol.* **7**, e1001056 (2011). https://doi.org/10.1371/journal.pcbi.1001056
21. Pacheco, D. A., Thiberge, S. Y., Pnevmatikakis, E. et al. Auditory activity is diverse and widespread throughout the central brain of *Drosophila*. *Nat. Neurosci.* **24**, 93–104 (2021). https://doi.org/10.1038/s41593-020-00743-y
22. Peng, Z. & Li, Z. Cross-connectome transfer of a *Drosophila* spiking feeding model: proofreading stability, reconstruction shifts, and homolog calibration. Supporting dataset and code, release v7.1 (GitHub, 2026; unreviewed; manuscript not located). https://github.com/ParaRose/drosophila-feeding-model-data
23. Pospisil, D. A., Aragon, M. J., Dorkenwald, S. et al. The fly connectome reveals a path to the effectome. *Nature* **634**, 201–209 (2024). https://doi.org/10.1038/s41586-024-07982-0
24. Randi, F., Sharma, A. K., Dvali, S. et al. Neural signal propagation atlas of *Caenorhabditis elegans*. *Nature* **623**, 406–414 (2023). https://doi.org/10.1038/s41586-023-06683-4
25. Safaie, M., Chang, J. C., Park, J. et al. Preserved neural dynamics across animals performing similar behaviour. *Nature* **623**, 765–771 (2023). https://doi.org/10.1038/s41586-023-06714-0
26. Scheffer, L. K., Xu, C. S., Januszewski, M. et al. A connectome and analysis of the adult *Drosophila* central brain. *eLife* **9**, e57443 (2020). https://doi.org/10.7554/eLife.57443
27. Schlegel, P., Yin, Y., Bates, A. S. et al. Whole-brain annotation and multi-connectome cell typing of *Drosophila*. *Nature* **634**, 139–152 (2024). https://doi.org/10.1038/s41586-024-07686-5
28. Shiu, P. K., Sterne, G. R., Spiller, N. et al. A *Drosophila* computational brain model reveals sensorimotor processing. *Nature* **634**, 210–219 (2024). https://doi.org/10.1038/s41586-024-07763-9
29. Stimberg, M., Brette, R. & Goodman, D. F. M. Brian 2, an intuitive and efficient neural simulator. *eLife* **8**, e47314 (2019). https://doi.org/10.7554/eLife.47314
30. Takemura, S., Hayworth, K. J., Huang, G. B. et al. A connectome of the male *Drosophila* ventral nerve cord. *eLife* reviewed preprint RP97769 (2024). https://doi.org/10.7554/eLife.97769.1
31. Tobin, W. F., Wilson, R. I. & Lee, W.-C. A. Wiring variations that enable and constrain neural computation in a sensory microcircuit. *eLife* **6**, e24838 (2017). https://doi.org/10.7554/eLife.24838
32. Wang, E. Y., Fahey, P. G., Ding, Z. et al. Foundation model of neural activity predicts response to new stimulus types. *Nature* **640**, 470–477 (2025). https://doi.org/10.1038/s41586-025-08829-y
33. Winding, M., Pedigo, B. D., Barnes, C. L. et al. The connectome of an insect brain. *Science* **379**, eadd9330 (2023). https://doi.org/10.1126/science.add9330
34. Witvliet, D., Mulcahy, B., Mitchell, J. K. et al. Connectomes across development reveal principles of brain maturation. *Nature* **596**, 257–261 (2021). https://doi.org/10.1038/s41586-021-03778-8
35. Yad, M. A. A. & Nabila, N. T. Reconstruction differences rival individual differences in the fly compass connectome and break trained circuit models. Preprint at https://arxiv.org/abs/2610.29205 (2026).
36. Yu, S.-C., Bae, J. A., Matsliah, A. et al. New synapse detection in the whole-brain connectome of *Drosophila*. Preprint at bioRxiv https://doi.org/10.1101/2025.07.11.664377 (2025).

## Supplementary note 1: maps learned from paired activity

The first channel-fold study tuned five learners at a quarter to four times the paired data of the main study, with
tests over single stimuli (descriptive). Ridge and kernel ridge beat no correction in three or more directions at some
size, by at most 0.015; for the best learner the wiring model is ahead by +0.147 to +0.209 at the main study's size
and by +0.143 to +0.193 at four times that (planned, held), and a hybrid with inputs from the target's wiring stays
behind it in all four directions (planned, held). Two planned predictions failed. The prediction that no learner would
beat no correction in three or more directions failed, because ridge and kernel ridge do, by the small amounts above.
The prediction that the wiring model beats every learner at every size failed in 4 of 100 comparisons, all the planned
perceptron in one direction, which had a preprocessing defect of ours; with a corrected version (post hoc) the wiring
model is ahead by 0.204 to 0.240 at four times the data. The widened-grid study then removed two ways the comparison
could have been unfair to the learned maps (grids at their regularised edge, ridge predictions not clipped). Every
search ended inside its grid, on a plateau or at a bound set in that study's plan. Widening moved the selected setting
in many searches (11 of 40 for ridge, 30 of 40 for the perceptron's width), and clipping lifts the main study's ridge
map from 0.435 to 0.614 to 0.551 to 0.642; neither changes the comparison. With widened grids the activity-only
learners beat no correction in 28 of 40 learner, direction and size cases, by small amounts.

## Supplementary note 2: model classes, mismatched models and other metrics

Tests in this note are over single stimuli and descriptive. The wiring model scores 0.801 to 0.831 with cell-type
parameters drawn at random and shared between the connectomes, and 0.846 to 0.930 in a rate network (on the 15 of 26
channels that survived that class's pilot); as predicted, it is lower with unmatched parameters than with matched ones
in 4 of 4 directions. In all 16 class and direction rows the best of the main study's learned maps is the global gain,
which cannot change a correlation, so the comparison with learned maps adds little there. In the mismatched models,
with the male threshold gap raised by 25 % the wiring model scores 0.853 to 0.917; with male weights multiplied by
1.25 and a membrane time constant of 16 ms it falls to 0.639 to 0.733 against 0.429 to 0.518 for no correction, and 41
and 26 of 180 stimuli trip the guard. The two failed predictions were that the score would be lower than in the
matched study under the first variant, and that the learned ridge map on known channels would stay above 0.9 under the
second. Under Spearman rank correlation, from FlyWire left to male left the wiring model scores 0.397 against 0.464
for no correction (-0.075, p = 2e-04); between the two sides of FlyWire, without a prediction, the same happens from
left to right (-0.090, p = 3e-11). The planned median absolute log error takes each predictor's median over units
active in the prediction or in the target; learned maps give a small non-zero value to almost every unit and so are
scored mostly on units silent in the target. We found this only after the run, so the failed verdict (0 of 4 against
the best learned map) stands as the planned outcome; a corrected version on units active in the target, post hoc,
favours the wiring model over both in 4 of 4. With the 100 loudest units removed, only 32 to 51 stimuli per direction
have a defined score.

## Supplementary note 3: driving non-sensory cell types

The 37 driven types are a mix: about ten optic-lobe and visual projection types, eleven central-complex types, three
ascending neurons, two dopaminergic PAM types, an olfactory projection neuron type, a Kenyon cell type, and
lateral-horn and other types. The library, model, calibration and analysis are those of the main study: 204 stimuli
per instance, 2,107 and 2,127 units. The gain over the best learned map is +0.045 to +0.069, over the source's other
side +0.042 to +0.061 and over the restricted permutation +0.128 to +0.207. On the change score the wiring model
reaches 0.628 to 0.755 (ceiling 0.967 to 0.970) against 0.119 to 0.207 with the source's other side, with specificity
+0.465 to +0.487 of a possible +0.5, each over channel sets and over single channels (32 to 33 channels). The
stimulus-only model scores 0.834 to 0.853 on the whole response; the differences from the wiring model (+0.002 to
+0.018) are not significant. Against the stimulus-only model referenced to the source activity, the wiring model holds
in 0 of 4 directions. Purely excitatory types with at least five neurons per side are not a random sample of
non-sensory types, the pilot "selects for weak or local effects", as its plan said in advance, and the higher
uncorrected agreement here (0.784 to 0.806) was not tested as an explanation of the smaller gain.

## Supplementary note 4: olfactory ignition

The model has a known runaway state, reported before us (issue 11 of the model's repository) and not specific to
smell: in our first study of FlyWire, 50 of 53 olfactory stimuli at 100 Hz ended in it, as did all hygrosensory and
thermosensory stimuli and one gustatory one. In the planned pilot (51 olfactory channels, each alone at 100 Hz, 0.5 s,
two trials) the guard stopped 47 and 47 channels in FlyWire (left, right) and 46 and 49 in the male CNS; one channel
(ORN_DA3) was stopped in no instance. The table gives the channels, of 51, that tripped the guard; only the first row
was planned, and the lower rates are exploratory, run after the outcome was known.

| rate (Hz) | FlyWire left | FlyWire right | male left | male right | channels tripping it in no instance |
|---|---|---|---|---|---|
| 100 | 47 | 47 | 46 | 49 | 1 |
| 50 | 40 | 42 | 43 | 50 | 1 |
| 25 | 31 | 34 | 34 | 45 | 5 |
| 12.5 | 17 | 17 | 25 | 37 | 12 |
| 6.25 | 11 | 12 | 14 | 22 | 27 |

At no rate does a channel stay under the guard in all four instances with at least ten other neurons firing in each; a
channel that stays under it mostly evokes little downstream. The runs last 0.5 s with two trials, and a channel not
stopped at a low rate may only be slow. In FlyWire only, making the two il3LN6 neurons inhibitory, using literature
signs for all 2,890 neurons whose label contradicts the released file, or removing all synapses onto sensory neurons
did not stop the runaway for olfactory probes; no change of sign or wiring was tested in the male CNS. The model lacks
several features that could limit olfactory drive (short-term depression, presynaptic inhibition, non-spiking feedback
inhibition, and a pathway-specific weight per synapse); none was implemented or tested. Nothing here says that the
wiring model fails for smell, and nothing is a finding about olfaction in the fly.