# Differences in cell-type wiring predict how simulated responses differ between fly connectomes: tests in three connectome pairs

Ethan Sanders, School of Electrical and Computer Engineering, Georgia Institute of Technology, Atlanta, GA, USA

## Abstract

Whole-brain models built on one connectome are now rerun on others, but it is unclear how much of a result depends on
which connectome was used. We ran fly connectomes through one leaky integrate-and-fire model (Shiu et al. 2024) and
asked whether the difference between their simulated responses to held-out stimuli can be predicted from the
difference in their wiring. In FlyWire (female) against the male CNS, matched cell types respond differently (pattern
correlation 0.63 to 0.70, against 0.99 between repeated trials). A threshold-linear reduction at the level of cell
types, with three scalars fitted on one connectome (so that its transfer is expected; the question is what makes it
right), predicts the other connectome's response from its wiring (0.89 to
0.91) as well as when fitted there; through the first connectome's own wiring it does no better than assuming no
difference. The result replicates in a second female-male pair with a different female and pipeline but the same male
connectome, the nerve cords of BANC and the male CNS
(0.884 to 0.921 against 0.613 to 0.630), and the wiring-based prediction holds in a same-sex pair, the truncated hemibrain against FlyWire, where the
reduction's transfer failed in one of four directions and the dry check of the change score failed. The planned controls, repeated for the reduction,
held in all but one secondary comparison, and the main comparisons exceed a stimulus-permutation null. The prediction is accurate one and two synapses
from the input, picks out the cell types that change most, and needs the right cell-type wiring. Changing only the
synapse detector on the same neurons produces up to two fifths of the between-connectome difference, mostly through the
strength of shared connections. Maps learned from paired activity do not generalise to new channels. All activity is
simulated; the result did not extend to vision, replicated only in part in BANC's brain, and was not shown against
recorded activity.

## Introduction

Electron-microscopy connectomes of the adult *Drosophila* brain now exist for several flies: FlyWire, a female brain
(Dorkenwald et al. 2024; Schlegel et al. 2024; Matsliah et al. 2024; Lin et al. 2024), the male CNS (Berg et al. 2026) and BANC, a female brain and nerve
cord (Bates, Phelps et al. 2026), alongside the hemibrain and nerve-cord connectomes (Scheffer et al. 2020; Takemura et
al. 2024; Azevedo et al. 2024; Marin et al. 2024). A whole-brain leaky integrate-and-fire model built on FlyWire, with
signs taken from predicted transmitters and one free parameter, predicted the outcome of feeding and grooming
experiments (Shiu et al. 2024). The same model has since been run on other connectomes, in a preprint (Muñoz Arias
2026) and in several public repositories.

Run through one model, two connectomes respond differently to the same stimulus. Simulations built on FlyWire are used
to propose circuit mechanisms and to choose neurons for experiments (Shiu et al. 2024), and each new connectome raises
the question of whether such a result carries over, and if not, where and why. We ask whether the difference can be
predicted from the difference in wiring at the level of cell types, for stimuli not used to fit anything, and what
kind of model is enough to do it.

Two lines of work bear on the answer. First, reductions: the response of a spiking network can often be approximated
by a linear-nonlinear model (Ostojic and Brunel 2011), the FlyWire connectome has been proposed as a route to a linear
"effectome" of the fly brain (Pospisil et al. 2024), and connectome-constrained networks trained on task data predict
recorded activity across the fly visual system (Lappalainen et al. 2024); across animals, activity has been aligned
in a latent space when they perform the same behaviour (Safaie et al. 2023). If such a reduction captures one
connectome's simulated response, the question becomes whether the same reduction, unchanged, captures another's.
Second, limits: a connectome often does not substantially constrain a recurrent network's dynamics when cell
parameters are unknown, unless some of its neurons are also recorded (Beiran and Litwin-Kumar 2025), and measured
signal propagation in *C. elegans* departs from predictions based on anatomy (Randi et al. 2023). What a connectome can and cannot fix in
a model has been reviewed (Litwin-Kumar and Turaga 2019); in the fly, cell-type wiring from light microscopy was
enough to fix the qualitative dynamics of the protocerebral bridge (Kakaria and de Bivort 2017). Here both
connectomes share one known neuron model, which is the setting most favourable to a reduction; we test it there first.

The question is about connectome datasets, not about individual flies. FlyWire and the male CNS differ in animal, sex,
imaging method, segmentation and synapse detection at once. Reconstruction choices alone change wiring by an amount
comparable to the smallest difference between flies in one circuit (Yad and Nabila 2026, a preprint), and differences
in edge weight of up to about 30 % may be technical noise (Schlegel et al. 2024). Wiring variation between individual flies has been tied to
behavioural individuality (Linneweber et al. 2020) and, through a model, to functional variation in the antennal lobe
(Tobin et al. 2017; Churgin et al. 2025), and connectomes of one species have been compared across individuals and
development (Witvliet et al. 2021; Winding et al. 2023). We therefore write "connectomes" throughout, and we test two reconstruction-only pairs directly. Rescaling one connectome model by the synapse counts
of matched neurons in another has been explored in an unreviewed repository (Peng and Li), and two connectomes have
been compared through the Shiu et al. model at the level of behavioural outcomes (Muñoz Arias 2026). We know of no work
that tests, on held-out stimuli, whether a reduction fitted on one connectome predicts another's response and the
difference between them.

In outline: FlyWire and the male CNS respond differently (section 1). A cell-type reduction with three fitted
scalars, fitted on one connectome, predicts the other as well as if it had been fitted there, and the other
connectome's wiring is what makes it right (section 2). The prediction needs the right assignment of wiring to cell
types, though input totals per cell type carry part of it (section 3). It is accurate near the input and fades with
distance, and it identifies the cell types that change (section 4). Synapse detection, not proofreading, accounts for
part of the difference between the connectomes, and weight calibration is a condition of the result (section 5). The
result survives other neuron models, stimuli and metrics (section 6), replicates in a second female-male pair, the
nerve cords (section 7), and holds for the wiring correction in a same-sex pair (section 8); it does not extend to
vision, and it was not shown against recordings (Limits). Every analysis followed a plan written and committed before
the simulation or analysis it describes (Supplementary Table 1); exploratory and post hoc analyses are labelled where
they appear.

## Results

**Terms.** A *source* connectome is used to predict a *target*. *No correction* takes the source's activity, matched
by cell type, as the prediction. *The reduction* drives the stimulated cell types at their nominal rates and
propagates activity through a connectome's cell-type wiring with a threshold-linear transfer function
f(d) = a max(d - theta, 0), three drive computations in all; a, theta and one input gain are fitted on the source
alone (Methods; Figure 1); the figures label it S-forward. *The wiring correction* (W-diff in the figures) adds to the source's activity the difference between the reduction's output
through the target's and the source's wiring. *Learned maps* are fitted to turn the source's response into the
target's from paired activity. Scores are Pearson correlations across cell-type units between a prediction and the
target's simulated response, medians over stimuli. The four primary directions are FlyWire left to male left,
FlyWire right to male right and the two reverses (left and right name the stimulated side); they reuse four
simulations of one pair of connectomes and are not independent. A comparison holds in a direction when, over the 25
channels, the median of the per-channel mean difference is positive with p < 0.01 (two-sided Wilcoxon signed-rank;
with all 25 channels positive the smallest p is about 6e-08); a prediction holds when it does so in all four
directions (Methods). This channel-level test became primary at the revision of 2026-12-08, after the earlier
studies had been planned and run with tests over channel sets or single stimuli; one of those earlier tests had
failed in one direction (section 2). Where the Results quote an earlier study, its own test is named.

Table 1. Predicting the target's response on stimulus channels not used in fitting (25 touch and taste channels, 180
stimuli). Medians over stimuli.

| source -> target | units | ceiling | no correction | reduction, source's wiring | reduction, target's wiring | reduction fitted on target | wiring correction | best learned map |
|---|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | 2260 | 0.993 | 0.691 | 0.697 | 0.898 | 0.913 | 0.881 | 0.711 |
| FlyWire right -> male right | 1619 | 0.989 | 0.633 | 0.672 | 0.890 | 0.887 | 0.846 | 0.684 |
| male left -> FlyWire left | 2260 | 0.993 | 0.696 | 0.698 | 0.906 | 0.893 | 0.910 | 0.736 |
| male right -> FlyWire right | 1619 | 0.991 | 0.635 | 0.618 | 0.891 | 0.885 | 0.878 | 0.662 |

"Ceiling": agreement of the target's two trials. "Reduction fitted on target": fitted on the target's own fitting
stimuli, the best this reduction does there. "Best learned map": the best by its median of the learned maps that use
activity alone, from the study that tuned them by leaving whole channels out with widened grids (section 2).

### 1. Two connectomes in one model respond differently to the same stimuli

FlyWire v783 and the male CNS (brain only, weights calibrated; Methods) were each stimulated on the left and on the
right with the same 180 stimuli built from 25 touch and taste channels. With cell types matched and no correction, one
connectome's response predicts the other's at 0.633 to 0.696, where the target's two trials agree at 0.989 to 0.993.
Between the two sides of one connectome the same score is 0.814 in FlyWire and 0.762 to 0.767 in the male CNS, so the
two connectomes differ from each other more than the two halves of either do (planned, held), as identified
connections are more reproducible between sides than across animals (Eichler et al. 2017; Gerhard et al. 2017). This shows that there is
a difference to predict, not what it is a difference of (section 5).

### 2. A cell-type reduction transfers between connectomes, and the target's wiring makes its prediction right

Fitted on one connectome and scored on that connectome's own held-out channels, the reduction scores 0.885 to 0.913.
Fitted on one connectome and given the other's wiring and input, it scores 0.890 to 0.906 on the other: as well as when
it is fitted on the other connectome itself (Table 1, Figure 2). The transfer loss, the score when fitted on the target minus
the score when fitted on the source, is -0.015 to +0.012 over stimuli (planned: below 0.03 in all four directions,
held). By the channel-level test it is distinguishable from zero only from FlyWire left to male left, where it is
+0.014. The reduction's parameters describe the neuron model, which the two simulations share; that they transfer is
expected, and it is the reference against which any transfer between connectomes should be judged.

What makes the prediction right is the target's wiring. Given the source's own wiring, the same fitted reduction scores
0.618 to 0.698 on the target, about the level of no correction (0.633 to 0.696); given the target's, it is ahead by
+0.197 to +0.254 in all four directions (planned, held). A linear version without the threshold scores 0.753 to 0.827
with the same three drive computations (0.799 to 0.856 at best, with two), and the reduction is ahead of it by +0.056
to +0.154 (planned, held): the threshold matters: a purely linear propagation of this kind loses +0.056 to +0.154 of a gain
over no correction of +0.220 to +0.255.

The wiring correction, which adds the reduction's predicted change to the source's activity, scores 0.846 to 0.910 and
is ahead of no correction by +0.170 to +0.232 in all four directions (planned, held). It is not ahead of the reduction
in any direction (-0.036 to -0.008): the source's simulated activity adds nothing we could show, a consequence our
plan for that control fixed in advance as limiting the claim to predicting the difference given the stimulus. Over
the single-channel stimuli alone, the test used first, the wiring correction's lead over no correction missed p < 0.01
from male left to FlyWire left (p = 0.012). By the channel-level test the reduction is significantly ahead of the
wiring correction from FlyWire right to male right (-0.036, p = 1e-05) and indistinguishable from it in the other
three directions; in the change score neither is ahead.

Maps learned from the two connectomes' paired responses reproduce the target almost to the ceiling on mixtures of
channels they were fitted on (0.969 to 0.984), but on new channels no learned map gains more than 0.017 over no
correction, even tuned by leaving whole channels out, with widened grids and at four times the paired data (planned;
Supplementary note 1). A map from one connectome's activity to the other's has never seen the target units a new
channel drives, so this is expected; it shows that the wiring carries information about unseen channels that paired
activity on other channels does not. The wiring correction is ahead of the best learned map by +0.162 to +0.206
(channel-level test, best of the main study's maps) and by +0.136 to +0.173 over channel sets in the widened-grid
study.

### 3. The prediction needs the target's wiring assigned by cell type; part of it is input totals

Given the wiring of the source connectome's other side in place of the target's, the wiring correction scores 0.687
to 0.728; given the target's wiring with eligible non-sensory cell types permuted among themselves, 0.298 to 0.357; the
true target's wiring is ahead of both in all four directions (planned, held; Figure 3). Given the target connectome's
other side it scores 0.701 to 0.827, so part of what it uses is specific to the connectome and part to the side. With
cell-type matches shuffled within cell class and size bin, in 20 seeds, the shuffled correction scores 0.306 to 0.339,
below no correction, in every seed and direction (planned, held); the loss is graded, and with 10 % of types shuffled
it keeps 0.742 to 0.879 of the gain. A relabelled wiring is a wrong wiring, not a missing one, so the shuffle does not
measure what coarse information alone would achieve.

To measure that, we built two coarse corrections from the source's wiring rescaled with coarse quantities of the
target. *Input totals* scales each cell type's incoming weights so that its input per neuron equals the target's;
*class-and-size blocks* rescales input summed over blocks of cell class, size bin and frame half. Neither keeps half
of the gain (planned, held): input totals keeps 0.239 to 0.383 of it and class-and-size blocks -0.085 to 0.116. The
prediction that the full wiring beats both in all four directions over channel sets and single channels failed: from
male left to FlyWire left it is ahead of input totals over channel sets but not over single channels (p = 0.111). So
how much input each cell type receives carries roughly a quarter to two fifths of the gain, and wiring specific to cell
types beyond that is shown in three of four directions.

The gain does not come from doubtful matches between the connectomes. Restricted to the 2,524 cell types whose neuron
counts agree within a factor 0.8 to 1.25 on both sides, that receive at least 20 synapses per neuron, whose wiring
agrees at or above the median and that are not side-ambiguous, the wiring correction is ahead of no correction by
+0.128 to +0.153 and of the best learned map by +0.117 to +0.153, keeping 0.74 to 0.90 of the gain over all units; all
three planned predictions held, and on the remaining types the gain is larger.

These controls were planned for the wiring correction. At the second revision every one of them that needs no new
simulation was repeated for the reduction under a frozen plan (`docs/revision2_controls_results.md`): the target's
wiring beats the source's other side and the restricted permutation, the true wiring beats every shuffle, each coarse
correction keeps less than half of the gain (input totals up to 0.47), the reliably matched types keep the result,
and the change score holds, in all four directions; across model classes, stimulus libraries, calibration, the
non-sensory channels and the synapse-detector pair the reduction's predictions held as well. One secondary prediction
failed: in the secondary synapse-detector comparison (Princeton build at scale 1, male CNS calibrated to it), the reduction is ahead of the best learned map in only
2 of 4 directions. The shuffle controls are weaker evidence for the reduction than for the wiring correction: with
shuffled wiring the reduction has no source activity to fall back on and drops to about zero.

### 4. Where the prediction is right: near the input, and for the cell types that change

Table 2. Scores by synaptic distance from the stimulated cell types in the target's wiring (hops between cell-type
groups; stimulated groups excluded), ranges over the four directions. A stimulus counts at a distance when at least 10
units there are active in the source or the target; scores are over all units at that distance.

| hops | stimuli | active units (median) | no correction | wiring correction | reduction |
|---|---|---|---|---|---|
| 1 | 140 to 164 | 37.5 to 43.5 | 0.726 to 0.735 | 0.903 to 0.927 | 0.925 to 0.936 |
| 2 | 121 to 127 | 49.0 to 54.0 | 0.187 to 0.377 | 0.618 to 0.829 | 0.666 to 0.846 |
| 3 | 16 to 34 | 25.5 to 46.5 | -0.019 to 0.022 | 0.046 to 0.248 | -0.011 to 0.826 |

One synapse from the input, where no correction already
agrees at 0.726 to 0.735, both predictors reach 0.90 or more. Two synapses away, where the connectomes agree far less (0.187 to
0.377), the prediction keeps most of its accuracy (0.618 to 0.846). Three synapses away few stimuli have enough active
units, the connectomes do not agree at all, and the prediction is weak in most directions (descriptive; Table 2). The
earlier planned test agrees: restricted to cell types with no direct synapse from any stimulated group, the wiring
correction scores 0.611 to 0.843 against 0.156 to 0.317 and is ahead of no correction and the best learned map in all
four directions (planned, held). Hop-1 units carry 0.868 to 0.924 of the target's variance, so we repeated the
comparison on units two or more synapses away only: the reduction stays ahead of no correction by +0.281 to +0.491
(channel-level test, all four directions; planned at the second revision, held).

The prediction is useful per cell type, not only as a pattern. Among units whose rate differs by at least 5 Hz between
the connectomes on a stimulus, the wiring correction predicts the direction of the change for 0.964 to 1.000 of them
(medians over stimuli), and of the 20 units it predicts to change most, 0.600 to 0.750 are among the 20 that change
most, where chance is about 0.01. Scored on the change alone, with the source's activity regressed out of the predicted
and the actual response (a partial correlation; Figure 4), the wiring correction reaches 0.756 to 0.830 against a
ceiling of 0.971 to 0.977, needs the target's wiring (0.151 to 0.389 with the source's other side) and is specific to
the stimulus (0.202 to 0.213 against the target's responses to other stimuli of the same fold); all three planned
predictions held. Much of the predicted change is shallow: a difference in summed synaptic input with no fitted
parameter scores 0.520 to 0.577 on the change, and one propagation step 0.632 to 0.712.

Driving 37 non-sensory cell types instead of sensory channels moves the input away from the periphery (planned;
Supplementary note 3). The three planned predictions held in 4 of 4 directions, with a gain about a third as large:
no correction scores 0.784 to 0.806 and the wiring correction 0.838 to 0.885. Forced firing of these neurons is not a
physiological stimulus.

### 5. Synapse detection, not proofreading, accounts for part of the difference, and calibration is a condition

FlyWire v630 and v783 are the same brain and synapse detection at two stages of proofreading. Without correction, v630
predicts v783 at 0.993 (left) and 0.992 (right), the trial-to-trial ceiling of v783, where the male CNS predicts it at
0.709 and 0.659 on the same units (planned, held; Figure 6). Proofreading alone produces 0.026 and 0.030 of the
between-connectome shortfall.

A second pair changes only the synapse detector. The model's FlyWire file is the Buhmann synapse table (Buhmann et al.
2021; Heinrich et al. 2018) with no minimum count; we built a second FlyWire from the Princeton synapses (Yu et al.
2025) on the same neurons by the same rule, keeping cell types, sides, signs and stimulated neurons, and calibrated it
as the male CNS is. The Princeton build predicts the Buhmann build at 0.925 and 0.848 without correction, where the
male CNS predicts it at 0.693 and 0.634: a detector change moves simulated activity less than a change of connectome
(planned, held), but its shortfall is 0.292 and 0.408 of the between-connectome one. The wiring correction predicts
what the detector change does, in both directions on both sides (planned, held), and with the Princeton build on the
FlyWire side the main result holds in all four directions (planned, held).

Which part of the detector change matters? We built two hybrids on the same neurons (planned, descriptive): the
Buhmann connections with the Princeton synapse counts on connections present in both tables (weights only), and the
Princeton set of connections with Buhmann counts where both have one (connections only), each calibrated. The weights
of shared connections alone produce 0.869 to 1.002 of the detector change, which connections exist alone 0.505 to
0.559; the two overlap rather than add. So the detector effect is mostly a change in how strong shared connections are,
not in which neurons are connected, and the wiring correction predicts each half of it in both directions on both
sides (+0.011 to +0.069 over no correction, channel-level test).

Without calibration the detector comparison changes. Run at its raw weight scale, the Princeton build predicts the
Buhmann build at 0.737 and 0.640, not distinguishable from the male CNS on the same units (0.697 and 0.642). A change of
synapse detector on the same neurons, left uncalibrated, is enough to produce a between-connectome-sized difference in
this model. The calibration is one scalar per connectome computed from wiring alone (0.5583 for the male CNS), and the
result depends on it: with the male CNS calibrated to the uncalibrated Princeton build, the wiring correction is still
ahead of no correction in all four directions but ahead of the best learned map in one. Varying the male CNS scale
from 0.5 to 2.0 times its calibrated value (planned), the wiring correction beats no correction in all four directions
from 0.5 to 1.4 times, also when it is not told the scale in use and the scale is wrong by 15 or 20 %; its lead over the
learned maps is the fragile part, and above the calibrated scale the male CNS approaches the runaway state (45 and 23
of 180 stimuli excluded at 1.4 times). Imaging, segmentation, animal and sex remain inseparable.

### 6. Robustness: other neuron models, stimuli, metrics and labels

With both connectomes rerun in three other classes of neuron model (heterogeneous cell types under two schemes for
drawing their parameters, conductance-based synapses, a rate network) and the predictor not told the class, the wiring
correction beats no correction and the main study's learned maps in all four directions in every class (planned, held;
Figure 5). With only the male CNS's neuron parameters changed, it still beats no correction in all four directions,
though two of the three planned predictions of that study failed in one variant each. Five further stimulus libraries
from the same channels with new seeds gave the same result in five of five (planned); they share channels, connectomes,
model and calibration with the original and are not independent confirmations. Rebuilt from the official files, which
differ in 763 connections from the third-party build used first, the male CNS changed no spike count in any stimulus
compared. After 132 cell types whose input pattern matches FlyWire only with left and right exchanged (127 of them
ascending neurons) were relabelled, using wiring only, every analysis was rerun under a frozen plan; every planned
outcome was unchanged except one in the stimulation study (Limits).

Under Pearson correlation of log(1 + rate), and with the 20 or 100 loudest units removed, the wiring correction is
ahead of no correction and the best learned map in all four directions. Under rank correlation over all units it is
behind no correction in one direction (0.397 against 0.464 from FlyWire left to male left); 0.877 to 0.939 of the units are zero in both the
prediction and the target, and over the units that are non-zero in the prediction, the source or the target, the wiring correction is ahead in all four
directions (0.442 to 0.579 against 0.279 to 0.390; descriptive). The reversal is a property of the ties, not of the
prediction. These studies used tests over single stimuli, as
their plans fixed; their p-values are descriptive.

### 7. The result replicates in a second female-male pair: the nerve cords

The one-pair limit can be tested inside existing data. The male CNS includes its ventral nerve cord, and BANC, a
female, includes hers; BANC's brain could not be analysed under the wiring-only calibration (Limits), but its nerve
cord can. We built both cords (24,154 and 25,252 neurons), matched cell types by their shared nerve-cord type names
(84.5 % and 91.3 % of neurons have a type in the other cord), calibrated BANC to the male cord by the same rule
(1.4308), and drove 53 leg, wing and haltere mechanosensory and gustatory channels, none of which tripped the ignition
guard (236 stimuli; plan frozen before the stimulus library was simulated; `docs/vnc_results.md`). All eight planned
predictions held in all four directions. The cords' responses differ about as much as the brains' do: no correction
scores 0.613 to 0.630 against a ceiling of 0.991 to 0.993, and between the two sides of one cord it is 0.895 to 0.896
in the male CNS and 0.749 to 0.756 in BANC. The reduction transfers between the cords: fitted on the source and given
the target's wiring it scores 0.884 to 0.921 on the target, fitted on the target itself 0.885 to 0.927. Given the
source's own wiring it scores 0.625 to 0.676, about no correction; the target's wiring adds 0.241 to 0.287 over
channels. The wiring correction beats no correction by 0.169 to 0.245 and the best learned map by 0.175 to 0.217, and
the predicted change follows the target's wiring (change score 0.769 to 0.797 with it, 0.118 to 0.270 with the
source's other side, ceiling 0.978 to 0.980). As in the brains, and here significantly, the wiring correction is
behind the reduction (-0.072 to -0.011 over channels). With 53 channels the channel-level test also reached p < 0.01
on dry-run data in which target responses were reassigned to other stimuli, with channel medians up to 0.070 where
the real ones are 0.169 to 0.639; this was found after the results and is reported, not used to change a verdict. A stimulus-permutation null for the
channel-level test, planned after this finding (Methods), was then applied to both pairs; every headline comparison
exceeded all 1,000 permutations in every direction. The
male CNS is shared with the brain pair, the stimuli are mostly mechanosensory, and median activity is sparse.

### 8. A same-sex pair: the hemibrain against FlyWire

To separate sex from individual and pipeline we paired FlyWire with the hemibrain (Scheffer et al. 2020), also a
female, from the public v1.2 files. The hemibrain covers most of one side of the central brain and cuts neurons at its
boundary; a cut neuron keeps only its synapses inside the volume, and only cell types wholly inside it served as units
or channels. With few sensory types in the volume, 34 central cell types were driven, as in the non-sensory study
(879 units, 190 stimuli; plan frozen before the stimulus library was simulated; `docs/hemibrain_results.md`). The
wiring correction beat no correction and the best learned map, needed the target's wiring, and predicted the change in
all four directions, all as planned: it scores 0.740 to 0.838 where no correction scores 0.501 to 0.554. The planned
transfer loss of the reduction failed in one direction (+0.050 from hemibrain to FlyWire left, against the threshold
0.03); the reduction fitted on the truncated hemibrain describes the hemibrain itself less well (0.686) than the
reduction fitted on FlyWire does (0.824 to 0.837). The comparison of interest came out the other way from a simple
reading of sex: on the same units and channels the two female connectomes agree less than FlyWire and the male CNS do
(no correction 0.501 to 0.554 against 0.759 to 0.779, lower in all four directions). By the plan this cannot rank sex
against truncation, which is the most likely cause; what it does show is that a same-sex pair is no guarantee of
similar simulated activity. The planned dry check of the change score failed: with target responses reassigned at random,
the change-score comparisons still held, mostly because many reassigned stimuli share a channel with the true one. A
post hoc diagnostic that reassigns only to stimuli sharing no channel removes most of this, but a small change common
to all stimuli remains in some directions (dry channel medians up to 0.051, against 0.528 or more on real data). The
change-score results of this pair are reported with that caveat.

## Limits and negative results

**A third connectome.** A first planned attempt with BANC was not testable: under the wiring-only calibration BANC
enters the runaway state for most single-channel stimuli. A second plan fixed an ordered list of rules in advance; the
first passed (transmitter sign by cell type taken from FlyWire; 13 channels, 156 stimuli). Under it the FlyWire and
male CNS pair passes again, but the pairs with BANC do not: the wiring correction beats the best learned map in only 2
of 4 directions in each (Figure 7a; descriptive). An error in our analysis that handicapped the wiring correction in
pairs with BANC was found and corrected post hoc; it then beats no correction in 4 of 4 directions in both pairs but the
best learned map still in only 2 of 4. The negative result stands. BANC's two sides also agree with each other far
less than the other connectomes' do (Figure 7b), and the sign rule makes the three connectomes more alike in signed wiring than
their published tables are. At the second revision the reduction itself was evaluated on this library (planned):
with the target's wiring it is ahead of the source's wiring in all four directions of every pair (+0.123 to +0.343),
but its transfer loss exceeds the threshold in one direction of each pair with BANC (up to +0.035), and into BANC's
right side it is not ahead of the best learned map (-0.116 and +0.121, p = 0.68 and 0.74). The generalisation to
BANC's brain is therefore partial; the nerve cords (section 7) are the clean replication.

**Recorded activity.** No fly has both a connectome and recorded activity. Driven through the sound-receptor neurons
of Johnston's organ, the model was compared by neuropil with the auditory regions recorded by Pacheco et al. (2021) in
33 flies. Model and recording agree on where activity is across 36 neuropils (Spearman +0.514; Figure 7c), but with
neuropil size controlled the partial correlation is +0.366 with one-sided p = 0.015, short of the planned 0.01, and the simulation does not add to anatomy (+0.212, p = 0.11); anatomy alone,
controlling for size, reaches +0.308. The planned test of whether the model's difference between the connectomes
follows the recorded variability between flies went the wrong way (Spearman -0.580, and -0.641 with distance from the
periphery and regions per fly controlled; n = 12 neuropils; `docs/pacheco_results.md`). In the
antennal lobe, the spread of a glomerulus's wiring across the three connectomes was not related to the spread of its
recorded response between 69 flies (Churgin et al. 2025; 17 glomeruli, 0.352, one-sided p = 0.083), in a test with 29
to 54 % power, so that outcome is uninformative.

**Recorded sex differences.** No published recording compares, in both sexes, any of the cell types the model
predicts to differ. Of five case checks planned against recordings in both sexes (`docs/sexdiff_cases_results.md`),
four were not testable in this model: song-detector neurons are not driven by Johnston's-organ input in either
connectome, olfactory drive ignites the model, and the visual descending neuron is not reached by photoreceptor drive.
The fifth is a wiring observation, not a test of the simulation: projection neurons of the cVA-sensing glomerulus DA1
send 24.57 to 27.06 calibrated synapses per neuron to one lateral-horn cluster (aSP-f) in the male CNS and none in
FlyWire, and 2.83 to 3.00 to another (aSP-g) in FlyWire against 0.00 to 0.50 in the male CNS: the bidirectional switch
recorded by Kohl et al. (2013), if the cluster names map as the annotations say, which we did not check against that
paper's full text.

**Stimulation.** A stimulation pattern chosen from the wiring difference did not make one connectome respond more like
the other on the units that receive no drive, the primary outcome: agreement is 0.255 to 0.407 without stimulation and
changes by -0.013 to +0.019 with it (planned; descriptive). The prediction that it improves held in 1 of 4 directions
and that it beats all three controls in 2 of 4 (0 of 4 under the original male side labels; it now holds where the
controls lose more, not where the pattern gains). The reduction predicts the activity difference; it does not provide
an inverse that removes it.

**Vision.** Only three photoreceptor channels match between FlyWire and the male CNS (R1-6, R7, R8), and the two
connectomes give photoreceptors opposite signs: male CNS photoreceptors are histaminergic, inhibitory under the sign
rule, while FlyWire's transmitter predictions have no histamine class. Under the published signs the male model does
not respond to photoreceptor drive at all. With photoreceptor outputs made excitatory in both connectomes (a rule
chosen after seeing that, and stated in the frozen plan), the reduction's transfer loss stayed small in all four
directions, but the other planned predictions held in only three of four and the linear comparison in two of four,
with most failures from male left to FlyWire left (`docs/vision_results.md`). With three channels the test is weak, and Poisson
drive of whole photoreceptor types is not light; the result does not extend to vision in this model, and nothing here
is a finding about vision in the fly. All 26 touch and taste candidate channels are excitatory in both connectomes
(at most 0.037 of one channel's output is inhibitory).

**Touch and taste only.** Smell was not testable: in a planned pilot of 51 olfactory
channels, each driven alone at 100 Hz, one stayed below the ignition guard where ten were required (Supplementary note
4). This is how this model behaves at the tested rates; it is not evidence about smell in the fly.

**Conditions of the model and the data.** The same wiring generates the activity and enters the prediction, in one
model family; the reduction's success says that this model's response to these stimuli is close to a thresholded
linear function of cell-type input, not that brains work this way. Others have set the male CNS weight differently
(0.1594 mV per synapse, Peng and Li; 0.18 mV, Muñoz Arias 2026, against our 0.154 mV). Transmitter signs carry errors
(Eckstein et al. 2024). Cell-type matching was taken from the male CNS annotations and checked by us for side and
match confidence only; 22 male CNS types still match better with left and right exchanged. Under the planned median
absolute log error the prediction that the wiring correction beats the best learned map failed in 4 of 4 directions;
we found after the run that this metric was ill-defined as written (Supplementary note 2). The channel-level test
reduces but does not remove dependence between tests (mixtures share channels; folds share fits).

## Discussion

In the Shiu et al. model, a cell-type reduction with three fitted scalars, fitted on FlyWire predicts the male CNS's response to
touch and taste stimuli it was never fitted on as well as the same reduction fitted on the male CNS itself, and the
reverse. Run through the male CNS's wiring it predicts the male CNS; run through FlyWire's it does no better than
assuming the two respond alike. So the difference between the two connectomes' simulated responses is, to a large
extent, the difference between their cell-type wiring passed through a simple reduction of the shared neuron model.

That is a statement about a model, and its plainest reading is this: the reduction is good within a connectome,
and it stays good when the wiring is swapped, because the two simulations share their neuron model. The reduction is a rate model with one population per cell type, in the line
of Wilson and Cowan (1972); mean-field theory of sparse integrate-and-fire networks says when such a description of a
spiking network holds and identifies runaway excitation, our ignition, as a regime where it fails (Brunel 2000).
Linear-response theory expresses a recurrent spiking network's response as a sum over paths through its connectivity,
with weights set by each neuron's operating point (Trousdale et al. 2012), and maps several spiking models onto the
same linear rate description (Grytskyy et al. 2013), which is why transfer across neuron-model classes is expected
here. Spiking networks are often well approximated by linear-nonlinear models (Ostojic and Brunel 2011), and the
FlyWire connectome has been proposed as a route to a linear effectome (Pospisil et al. 2024). Two results
here add to that picture. A linear version of the same propagation does clearly worse than the thresholded one. This is
expected in a sparse, mostly silent network, where the threshold decides which units are active and so which linear
system applies (Hahnloser et al. 2000); how the shape of the nonlinearity changes the summation of inputs has been
analysed for supralinear networks (Ahmadian et al. 2013). And the reduction's accuracy is concentrated near the input: high one
synapse away, still good two synapses away, weak beyond. No study here varies the amount of recurrence, so that the result weakens with depth is a measurement
of where the scores fall, not a tested mechanism.

All of this is simulated, and that is the main limit. None of the planned comparisons with recordings passed. In
each female-male pair sex, individual and reconstruction pipeline are confounded; the nerve-cord pair replicates the
result with a different female and pipeline, but shares the male CNS with the brain pair. The same-sex pair cannot
separate sex from the hemibrain's truncation, BANC's brain supports the result only in part, and vision does not. Whether real activity differences follow wiring differences in
the same way is untested, and nothing here predicts anything for an individual fly. A direct test is possible: the
reduction names cell types predicted to respond differently between the two connectomes, and imaging them in many
females and males would separate sex from individual and reconstruction, which no pair of connectomes can.

What differs between the two connectomes cannot be separated with existing data, but the reconstruction-only pairs
narrow it. Proofreading stage contributes almost nothing. The synapse detector alone produces about a third to two
fifths of the between-connectome shortfall once weights are calibrated, mostly through the strength of shared
connections rather than through which neurons are connected, and as much as a change of connectome when
they are not. That is the result we would stress to anyone comparing connectome models: an overall difference in
detected synapses, left uncorrected, looks like a difference between brains. It agrees with the report that detector
differences rival between-fly differences in a compass circuit (Yad and Nabila 2026).

The learned maps behave as alignment methods do when trained on a narrow stimulus set. Fitted on a channel they
reproduce the other connectome almost to the ceiling; on new channels they add at most 0.017, the narrow-training-set
effect known from hyperalignment (Haxby et al. 2011) and from alignment of population dynamics anchored by shared
behaviour (Gallego et al. 2020; Safaie et al. 2023); models trained on large, naturalistic stimulus sets do predict responses to new stimuli (Feilong et al.
2023; Wang et al. 2025). Wiring offers what paired activity on other channels cannot: where a new input goes.

Two uses follow, within these limits. A modeller who moves a result from FlyWire to the male CNS, or the reverse, can
predict much of how the simulated response will change, and which cell types will change most, from the two wirings
and a reduction fitted on the source alone; that this has been shown for one pair and failed for the next pair tested
should be part of how it is used. And the checks used here can be reused by anyone who claims that two connectome
models differ in function: test on stimuli held out from all fitting, compare with the same model fitted within each
connectome, score the difference itself, give the model wrong and coarse versions of the wiring, and calibrate weights
before comparing builds. In our hands each of these checks changed what we could claim.

## Methods

### Model and simulators

The neuron and synapse model is the leaky integrate-and-fire model of Shiu et al. (2024) with its published
parameters, applied unchanged to every connectome: the weight of a connection is its synapse count times a weight per
synapse (0.275 mV in FlyWire) times the sign of the presynaptic neuron; the threshold is -45 mV, the membrane time
constant 20 ms, the refractory period 2.2 ms and the synaptic delay 1.8 ms; resting and reset potential are both -52
mV, the synaptic time constant is 5 ms and the integration step 0.1 ms. There is no intrinsic noise. Stimulated
sensory neurons act as relays (68.75 mV per input event, no refractory period). A NumPy re-implementation reproduces
the reference Brian2 code (Stimberg et al. 2019) spike for spike, and a GPU implementation reproduces the NumPy one (1,010 stimuli compared,
none differed).

### Connectomes and calibration

FlyWire v783 is taken from the files released with the model (138,639 neurons), with cell types and sides from
Schlegel et al. (2024) and signs as released. The male CNS v1.0 is built from the official flat files with nerve-cord
neurons removed (146,221 neurons); GABA, glutamate and histamine are inhibitory and everything else excitatory, using
the consensus transmitter column, with a neuron with no entry counted as excitatory. One scalar multiplies a
connectome's weights: the median, over cell types shared with FlyWire, of FlyWire's mean input synapses per neuron
divided by the connectome's own; for the male CNS 0.5583 over 6,949 types (interquartile range of the per-type ratio
0.42 to 0.70). No activity is used; the rule rests on the observation that matched neurons keep their input fractions while
total synapse numbers change (Gerhard et al. 2017). For the 132 cell types whose input pattern matches FlyWire only with left and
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
correction* is the source's activity x matched by cell type. *The wiring correction* is max(x + f(d_target) - f(d_source),
0), with both drives computed from x, followed by two further propagation passes with sensory groups held at their
driven rates (three drive computations in all); the number of passes was selected in an earlier within-FlyWire study
and fixed thereafter. *The forward wiring model* is f of the drive computed from x through the target's wiring. *The reduction* (in earlier documents the stimulus-only model, S-forward) holds the stimulated groups at the nominal rate (rate times the number of stimulated neurons of that type and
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
calibration rule, the ignition guard and the pilot rules for channels; the reduction has one further fitted
gain. For the within-connectome reference (section 2) the reduction is fitted on the target's own fitting
stimuli and scored on its held-out channels, and the source-fitted reduction is also run through the source's own
wiring and scored against the target. *Linear versions* drop the threshold (f(d) = a d, a refitted by least squares)
and use one to three drive computations. *Synaptic distance* is the shortest path, in hops between the target's
cell-type groups, from the stimulated groups to a unit, counting any connection.

### Statistics

The primary test works over the 25 channels: for each channel, the per-stimulus difference between two predictors is
averaged over the test stimuli that contain that channel, and a two-sided Wilcoxon signed-rank test is applied to the
25 channel means; a comparison holds in a direction when the median is positive and p < 0.01. With all 25 channels on
one side the smallest attainable p is about 6e-08, so smaller p-values are not reported. Bootstrap 95 % intervals of
the channel median use 10,000 resamples of channels (seed 20261208). A prediction holds when the comparison holds in all
four primary directions, which are reported separately and never pooled. Channels are not fully independent, since
mixtures share channels and the channels of one fold share a fit. Earlier studies were planned with a test over channel
sets (93 to 98 sets of stimuli sharing fold and channels per direction) or over single stimuli, which treats rate
variants of one channel set as independent; where the Results quote those studies, their tests are named, and tests
over single stimuli are descriptive. No correction for multiple comparisons is applied: each plan fixed a few named
predictions in advance, each must hold in four directions at p < 0.01, and other comparisons are descriptive. The two
comparisons with recordings report one-sided p-values.

**Permutation null.** Because mixtures share channels, the channel-level test can pass on data without a real
relation (found in the nerve-cord study). A null planned and frozen after that finding permutes the target's
responses among the analysed stimuli of each test fold, keeping predictions and fits, 1,000 times per direction (seed
20261209); a comparison holds if its channel median exceeds the null's 99th percentile with permutation p <= 0.01 and
the channel-level test also holds. Stimuli of a fold share channels, so this null keeps part of the real signal and
is conservative; a null reassigning only to stimuli that share no channel (seed 20261210) is reported descriptively.

**Sensitivity of earlier verdicts.** Every planned test of the earlier studies whose per-stimulus values could be
recovered was recomputed at channel level (5190 cases). The planned verdicts stand as reported; 143 cases that held by
the earlier test do not hold at channel level and 52 the other way round, all listed in `docs/revision2_stats_results.md`.
None of the headline comparisons of the revision study changes.

### Reconstruction pairs, weight scale, model classes

The proofreading pair simulates FlyWire v630 with the main library (stimuli containing one channel with too few typed
neurons in v630 left out); a v630 group is the mean over neurons that kept their ID. The synapse-detection pair adds
three sets of simulations (Princeton build calibrated, Princeton build at scale 1, male CNS calibrated to the latter).
For the weight scale, the male CNS was simulated at six multipliers of its calibrated scale; a multiplier is testable
if at least 90 of 180 stimuli remain in every direction. Heterogeneous cell types use two log-normal factors per cell
type (median 1, log-standard-deviation 0.25) on the distance from rest to threshold and on the membrane time constant,
shared between connectomes or drawn independently; conductance-based synapses use reversal potentials 0 mV and -80 mV;
the rate network uses the steady-state transfer function of the same neuron (Gerstner et al. 2014). The mismatch variants change the male CNS
only: threshold gap raised by 25 %, or weights multiplied by 1.25 with a membrane time constant of 16 ms. Non-sensory
channels were drawn with a fixed seed from types that in both connectomes have no sensory neuron, at least five
neurons per side and only net excitatory neurons (241 types; 40 drawn; 37 survived the pilot).

### Planning and checking

Each study's plan (question, simulations, analysis, predictions, meaning of each outcome) was committed before the
simulation or analysis it describes. Supplementary Table 1 lists the 32 plans with the commit and date of each freeze;
for all 31 with a results document the freeze precedes the first results. Anything beyond a plan is labelled post hoc
or exploratory. After the main results existed, an independent reviewer given the analysis code without our
conclusions found no leakage of the target's activity into the wiring correction or across folds, but found weaknesses
(controls that could not fail, pseudoreplicated p-values, learned-map grids at their edge, an error in the
three-connectome analysis, among others); the controls of section 3, the reduction, the checks of section 5,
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

1. Ahmadian, Y., Rubin, D. B. & Miller, K. D. Analysis of the stabilized supralinear network. *Neural Comput.* **25**, 1994–2037 (2013). https://doi.org/10.1162/NECO_a_00472
2. Azevedo, A., Lesser, E., Phelps, J. S. et al. Connectomic reconstruction of a female *Drosophila* ventral nerve cord. *Nature* **631**, 360–368 (2024). https://doi.org/10.1038/s41586-024-07389-x
3. Bates, A. S., Phelps, J. S., Kim, M. et al. Distributed control circuits across a brain-and-cord connectome. *Nature* **656**, 957–970 (2026). https://doi.org/10.1038/s41586-026-10735-w
4. Beiran, M. & Litwin-Kumar, A. Prediction of neural activity in connectome-constrained recurrent networks. *Nat. Neurosci.* **28**, 2561–2574 (2025). https://doi.org/10.1038/s41593-025-02080-4
5. Berg, S., Beckett, I. R., Costa, M. et al. Sexual dimorphism in the complete *Drosophila* male central nervous system connectome. *Cell* **189**, 5504–5526.e15 (2026). https://doi.org/10.1016/j.cell.2026.08.015
6. Brunel, N. Dynamics of sparsely connected networks of excitatory and inhibitory spiking neurons. *J. Comput. Neurosci.* **8**, 183–208 (2000). https://doi.org/10.1023/A:1008925309027
7. Buhmann, J., Sheridan, A., Malin-Mayor, C. et al. Automatic detection of synaptic partners in a whole-brain *Drosophila* electron microscopy data set. *Nat. Methods* **18**, 771–774 (2021). https://doi.org/10.1038/s41592-021-01183-7
8. Churgin, M. A., Lavrentovich, D. O., Smith, M. A.-Y. et al. A neural correlate of individual odor preference in *Drosophila*. *eLife* **12**, RP90511 (2025). https://doi.org/10.7554/eLife.90511
9. Dorkenwald, S., Matsliah, A., Sterling, A. R. et al. Neuronal wiring diagram of an adult brain. *Nature* **634**, 124–138 (2024). https://doi.org/10.1038/s41586-024-07558-y
10. Eckstein, N., Bates, A. S., Champion, A. et al. Neurotransmitter classification from electron microscopy images at synaptic sites in *Drosophila melanogaster*. *Cell* **187**, 2574–2594.e23 (2024). https://doi.org/10.1016/j.cell.2024.03.016
11. Eichler, K., Li, F., Litwin-Kumar, A. et al. The complete connectome of a learning and memory centre in an insect brain. *Nature* **548**, 175–182 (2017). https://doi.org/10.1038/nature23455
12. Feilong, M., Nastase, S. A., Jiahui, G. et al. The individualized neural tuning model: precise and generalizable cartography of functional architecture in individual brains. *Imaging Neurosci.* **1**, imag-1-00032 (2023). https://doi.org/10.1162/imag_a_00032
13. Gallego, J. A., Perich, M. G., Chowdhury, R. H., Solla, S. A. & Miller, L. E. Long-term stability of cortical population dynamics underlying consistent behavior. *Nat. Neurosci.* **23**, 260–270 (2020). https://doi.org/10.1038/s41593-019-0555-4
14. Gerhard, S., Andrade, I., Fetter, R. D., Cardona, A. & Schneider-Mizell, C. M. Conserved neural circuit structure across *Drosophila* larval development revealed by comparative connectomics. *eLife* **6**, e29089 (2017). https://doi.org/10.7554/eLife.29089
15. Gerstner, W., Kistler, W. M., Naud, R. et al. *Neuronal Dynamics: From Single Neurons to Networks and Models of Cognition* (Cambridge Univ. Press, 2014). https://doi.org/10.1017/CBO9781107447615
16. Grytskyy, D., Tetzlaff, T., Diesmann, M. & Helias, M. A unified view on weakly correlated recurrent networks. *Front. Comput. Neurosci.* **7**, 131 (2013). https://doi.org/10.3389/fncom.2013.00131
17. Hahnloser, R. H. R., Sarpeshkar, R., Mahowald, M. A., Douglas, R. J. & Seung, H. S. Digital selection and analogue amplification coexist in a cortex-inspired silicon circuit. *Nature* **405**, 947–951 (2000). https://doi.org/10.1038/35016072
18. Haxby, J. V., Guntupalli, J. S., Connolly, A. C. et al. A common, high-dimensional model of the representational space in human ventral temporal cortex. *Neuron* **72**, 404–416 (2011). https://doi.org/10.1016/j.neuron.2011.08.026
19. Heinrich, L., Funke, J., Pape, C. et al. Synaptic cleft segmentation in non-isotropic volume electron microscopy of the complete *Drosophila* brain. In *Medical Image Computing and Computer Assisted Intervention – MICCAI 2018* (eds Frangi, A. F., Schnabel, J. A. et al.) 317–325 (Springer, 2018). https://doi.org/10.1007/978-3-030-00934-2_36
20. Kakaria, K. S. & de Bivort, B. L. Ring attractor dynamics emerge from a spiking model of the entire protocerebral bridge. *Front. Behav. Neurosci.* **11**, 8 (2017). https://doi.org/10.3389/fnbeh.2017.00008
21. Kohl, J., Ostrovsky, A. D., Frechter, S. & Jefferis, G. S. X. E. A bidirectional circuit switch reroutes pheromone signals in male and female brains. *Cell* **155**, 1610–1623 (2013). https://doi.org/10.1016/j.cell.2013.11.025
22. Lappalainen, J. K., Tschopp, F. D., Prakhya, S. et al. Connectome-constrained networks predict neural activity across the fly visual system. *Nature* **634**, 1132–1140 (2024). https://doi.org/10.1038/s41586-024-07939-3
23. Lin, A., Yang, R., Dorkenwald, S. et al. Network statistics of the whole-brain connectome of *Drosophila*. *Nature* **634**, 153–165 (2024). https://doi.org/10.1038/s41586-024-07968-y
24. Linneweber, G. A., Andriatsilavo, M., Dutta, S. B. et al. A neurodevelopmental origin of behavioral individuality in the *Drosophila* visual system. *Science* **367**, 1112–1119 (2020). https://doi.org/10.1126/science.aaw7182
25. Litwin-Kumar, A. & Turaga, S. C. Constraining computational models using electron microscopy wiring diagrams. *Curr. Opin. Neurobiol.* **58**, 94–100 (2019). https://doi.org/10.1016/j.conb.2019.07.007
26. Marin, E. C., Morris, B. J., Stürner, T. et al. Systematic annotation of a complete adult male *Drosophila* nerve cord connectome reveals principles of functional organisation. *eLife* reviewed preprint RP97766 (2024). https://doi.org/10.7554/eLife.97766.1
27. Matsliah, A., Yu, S.-c., Kruk, K. et al. Neuronal parts list and wiring diagram for a visual system. *Nature* **634**, 166–180 (2024). https://doi.org/10.1038/s41586-024-07981-1
28. Muñoz Arias, M. The cyborg fly: reflexes survive engineered actuators, coordination needs stand-ins. Preprint at https://arxiv.org/abs/2611.31644 (2026).
29. Ostojic, S. & Brunel, N. From spiking neuron models to linear-nonlinear models. *PLoS Comput. Biol.* **7**, e1001056 (2011). https://doi.org/10.1371/journal.pcbi.1001056
30. Pacheco, D. A., Thiberge, S. Y., Pnevmatikakis, E. et al. Auditory activity is diverse and widespread throughout the central brain of *Drosophila*. *Nat. Neurosci.* **24**, 93–104 (2021). https://doi.org/10.1038/s41593-020-00743-y
31. Peng, Z. & Li, Z. Cross-connectome transfer of a *Drosophila* spiking feeding model: proofreading stability, reconstruction shifts, and homolog calibration. Supporting dataset and code, release v7.1 (GitHub, 2026; unreviewed; manuscript not located). https://github.com/ParaRose/drosophila-feeding-model-data
32. Pospisil, D. A., Aragon, M. J., Dorkenwald, S. et al. The fly connectome reveals a path to the effectome. *Nature* **634**, 201–209 (2024). https://doi.org/10.1038/s41586-024-07982-0
33. Randi, F., Sharma, A. K., Dvali, S. et al. Neural signal propagation atlas of *Caenorhabditis elegans*. *Nature* **623**, 406–414 (2023). https://doi.org/10.1038/s41586-023-06683-4
34. Safaie, M., Chang, J. C., Park, J. et al. Preserved neural dynamics across animals performing similar behaviour. *Nature* **623**, 765–771 (2023). https://doi.org/10.1038/s41586-023-06714-0
35. Scheffer, L. K., Xu, C. S., Januszewski, M. et al. A connectome and analysis of the adult *Drosophila* central brain. *eLife* **9**, e57443 (2020). https://doi.org/10.7554/eLife.57443
36. Schlegel, P., Yin, Y., Bates, A. S. et al. Whole-brain annotation and multi-connectome cell typing of *Drosophila*. *Nature* **634**, 139–152 (2024). https://doi.org/10.1038/s41586-024-07686-5
37. Shiu, P. K., Sterne, G. R., Spiller, N. et al. A *Drosophila* computational brain model reveals sensorimotor processing. *Nature* **634**, 210–219 (2024). https://doi.org/10.1038/s41586-024-07763-9
38. Stimberg, M., Brette, R. & Goodman, D. F. M. Brian 2, an intuitive and efficient neural simulator. *eLife* **8**, e47314 (2019). https://doi.org/10.7554/eLife.47314
39. Takemura, S., Hayworth, K. J., Huang, G. B. et al. A connectome of the male *Drosophila* ventral nerve cord. *eLife* reviewed preprint RP97769 (2024). https://doi.org/10.7554/eLife.97769.1
40. Tobin, W. F., Wilson, R. I. & Lee, W.-C. A. Wiring variations that enable and constrain neural computation in a sensory microcircuit. *eLife* **6**, e24838 (2017). https://doi.org/10.7554/eLife.24838
41. Trousdale, J., Hu, Y., Shea-Brown, E. & Josić, K. Impact of network structure and cellular response on spike time correlations. *PLoS Comput. Biol.* **8**, e1002408 (2012). https://doi.org/10.1371/journal.pcbi.1002408
42. Wang, E. Y., Fahey, P. G., Ding, Z. et al. Foundation model of neural activity predicts response to new stimulus types. *Nature* **640**, 470–477 (2025). https://doi.org/10.1038/s41586-025-08829-y
43. Wilson, H. R. & Cowan, J. D. Excitatory and inhibitory interactions in localized populations of model neurons. *Biophys. J.* **12**, 1–24 (1972). https://doi.org/10.1016/S0006-3495(72)86068-5
44. Winding, M., Pedigo, B. D., Barnes, C. L. et al. The connectome of an insect brain. *Science* **379**, eadd9330 (2023). https://doi.org/10.1126/science.add9330
45. Witvliet, D., Mulcahy, B., Mitchell, J. K. et al. Connectomes across development reveal principles of brain maturation. *Nature* **596**, 257–261 (2021). https://doi.org/10.1038/s41586-021-03778-8
46. Yad, M. A. A. & Nabila, N. T. Reconstruction differences rival individual differences in the fly compass connectome and break trained circuit models. Preprint at https://arxiv.org/abs/2610.29205 (2026).
47. Yu, S.-C., Bae, J. A., Matsliah, A. et al. New synapse detection in the whole-brain connectome of *Drosophila*. Preprint at bioRxiv https://doi.org/10.1101/2025.07.11.664377 (2025).

## Supplementary Table 1: frozen analysis plans

Generated by `scripts/prereg_table.py` from the repository's git history. "Frozen in": the first commit in which the plan
says it is frozen. "First results": the first commit of a results document citing the plan. The one plan without a
results document fixes predictions for a future experiment in flies.

| plan | title | frozen in | date | addenda | first results document citing it | frozen before it |
|---|---|---|---|---|---|---|
| `analysis_plan.md` | Analysis plan: correction ladder between mirror twins (frozen before the mixture runs) | 3e4ccfb | 2026-12-01 |  | ladder_results.md (2026-12-01, 800b025) | yes |
| `analysis_plan_baselines.md` | Analysis plan: stronger learned baselines and a learning curve | 7e39b67 | 2026-12-01 |  | baselines_results.md (2026-12-01, a2644f0) | yes |
| `analysis_plan_calib.md` | Plan: how the main result depends on the male brain's weight scale | c64f389 | 2026-12-02 |  | calib_results.md (2026-12-03, 7935afa) | yes |
| `analysis_plan_central.md` | Analysis plan: central cell types as stimulus channels | 3b931b3 | 2026-12-04 |  | central_change_results.md (2026-12-04, 92bb3b7) | yes |
| `analysis_plan_change.md` | Analysis plan: predicted change against simulated change | 3515496 | 2026-12-04 |  | change_results.md (2026-12-04, 5d5d11b) | yes |
| `analysis_plan_coarse.md` | Analysis plan: coarse corrections against the full wiring correction | b00c913 | 2026-12-04 |  | coarse_results.md (2026-12-04, c298c21) | yes |
| `analysis_plan_controls.md` | Plan: controls for the two-animal result (FlyWire and male CNS) | 0e73bad | 2026-12-02 |  | controls_results.md (2026-12-02, c2a46e6) | yes |
| `analysis_plan_crossanimal.md` | Analysis plan: translation between two different animals (frozen before any cross-animal simulation) | 948af73 | 2026-12-01 |  | crossanimal_results.md (2026-12-01, f9a0acb) | yes |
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
| `analysis_plan_sexdiff_cases.md` | Analysis plan: case checks of the model's female-versus-male differences against recordings in both sexes (stream F) | 9f32f71 | 2026-12-08 |  | sexdiff_cases_results.md (2026-12-08, 87a70c7) | yes |
| `analysis_plan_sexpred.md` | Analysis plan: pre-registered predictions of female-versus-male response differences | bc3e9be | 2026-12-06 |  |  |  |
| `analysis_plan_shuffle.md` | Plan: cell-type matches shuffled between the two connectomes | 7bdc347 | 2026-12-04 |  | shuffle_results.md (2026-12-04, 614445c) | yes |
| `analysis_plan_sidefix.md` | Analysis plan: left/right labels of ascending neurons, and what they do to the main result | 49f545e | 2026-12-06 | 2 | sidefix_results.md (2026-12-06, f37da3f) | yes |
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

## Supplementary note 1: maps learned from paired activity

The first channel-fold study tuned five learners at a quarter to four times the paired data of the main study, with
tests over single stimuli (descriptive). Ridge and kernel ridge beat no correction in three or more directions at some
size, by at most 0.015; for the best learner the wiring correction is ahead by +0.147 to +0.209 at the main study's size
and by +0.143 to +0.193 at four times that (planned, held), and a hybrid with inputs from the target's wiring stays
behind it in all four directions (planned, held). Two planned predictions failed. The prediction that no learner would
beat no correction in three or more directions failed, because ridge and kernel ridge do, by the small amounts above.
The prediction that the wiring correction beats every learner at every size failed in 4 of 100 comparisons, all the planned
perceptron in one direction, which had a preprocessing defect of ours; with a corrected version (post hoc) the wiring
correction is ahead by 0.204 to 0.240 at four times the data. The widened-grid study then removed two ways the comparison
could have been unfair to the learned maps (grids at their regularised edge, ridge predictions not clipped). Every
search ended inside its grid, on a plateau or at a bound set in that study's plan. Widening moved the selected setting
in many searches (11 of 40 for ridge, 30 of 40 for the perceptron's width), and clipping lifts the main study's ridge
map from 0.435 to 0.614 to 0.551 to 0.642; neither changes the comparison. With widened grids the activity-only
learners beat no correction in 28 of 40 learner, direction and size cases, by small amounts.

## Supplementary note 2: model classes, mismatched models and other metrics

Tests in this note are over single stimuli and descriptive. The wiring correction scores 0.801 to 0.831 with cell-type
parameters drawn at random and shared between the connectomes, and 0.846 to 0.930 in a rate network (on the 15 of 26
channels that survived that class's pilot); as predicted, it is lower with unmatched parameters than with matched ones
in 4 of 4 directions. In all 16 class and direction rows the best of the main study's learned maps is the global gain,
which cannot change a correlation, so the comparison with learned maps adds little there. In the mismatched models,
with the male threshold gap raised by 25 % the wiring correction scores 0.853 to 0.917; with male weights multiplied by
1.25 and a membrane time constant of 16 ms it falls to 0.639 to 0.733 against 0.429 to 0.518 for no correction, and 41
and 26 of 180 stimuli trip the guard. The two failed predictions were that the score would be lower than in the
matched study under the first variant, and that the learned ridge map on known channels would stay above 0.9 under the
second. Under Spearman rank correlation, from FlyWire left to male left the wiring correction scores 0.397 against 0.464
for no correction (-0.075, p = 2e-04); between the two sides of FlyWire, without a prediction, the same happens from
left to right (-0.090, p = 3e-11). The planned median absolute log error takes each predictor's median over units
active in the prediction or in the target; learned maps give a small non-zero value to almost every unit and so are
scored mostly on units silent in the target. We found this only after the run, so the failed verdict (0 of 4 against
the best learned map) stands as the planned outcome; a corrected version on units active in the target, post hoc,
favours the wiring correction over both in 4 of 4. With the 100 loudest units removed, only 32 to 51 stimuli per direction
have a defined score.

## Supplementary note 3: driving non-sensory cell types

The 37 driven types are a mix: about ten optic-lobe and visual projection types, eleven central-complex types, three
ascending neurons, two dopaminergic PAM types, an olfactory projection neuron type, a Kenyon cell type, and
lateral-horn and other types. The library, model, calibration and analysis are those of the main study: 204 stimuli
per instance, 2,107 and 2,127 units. The gain over the best learned map is +0.045 to +0.069, over the source's other
side +0.042 to +0.061 and over the restricted permutation +0.128 to +0.207. On the change score the wiring correction
reaches 0.628 to 0.755 (ceiling 0.967 to 0.970) against 0.119 to 0.207 with the source's other side, with specificity
+0.465 to +0.487 of a possible +0.5, each over channel sets and over single channels (32 to 33 channels). The
reduction scores 0.834 to 0.853 on the whole response; the differences from the wiring correction (+0.002 to
+0.018) are not significant. Against the reduction referenced to the source activity, the wiring correction holds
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
wiring correction fails for smell, and nothing is a finding about olfaction in the fly.
