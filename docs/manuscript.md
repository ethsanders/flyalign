# How much do simulated responses differ between fly connectomes, and why: one spiking model in three connectome pairs

Ethan S. Sanders, School of Electrical and Computer Engineering, Georgia Institute of Technology, Atlanta, GA, USA

## Abstract

Whole-brain models are now rerun on other connectomes. We ran fly connectomes through one leaky
integrate-and-fire model (Shiu et al. 2024) and measured how much their simulated responses to the same stimuli
differ, and what produces the difference. In FlyWire (female) against the male CNS, matched cell types respond
differently (pattern correlation 0.63 to 0.70, against 0.99 between trials; 0.655 to 0.716, exploratory, without stimuli on which the
simulated male switches into a second activity state); the nerve cords of BANC and the male CNS
differ as much (0.613 to 0.630). Further proofreading of FlyWire (v630 against v783) changes almost nothing. A change of synapse detector on the
same neurons produces 0.292 to 0.408 of the shortfall once weights are calibrated by one wiring-based scalar, and a
between-connectome-sized difference when they are not. A threshold-linear cell-type reduction with three fitted
scalars, fitted on one connectome and run through the other's wiring, reproduces the other's response (0.890 to
0.906; equivalent within ±0.03 to fitting there). This transfer is expected, since the simulations share their neuron
model: the reduction is a surrogate of the model, not evidence about brains. Through the source's own wiring it scores
about as well as assuming no difference. Accuracy is
established only near the input: scores fall from about 0.9 one synapse out to 0.666 to 0.846 at two, and beyond two
no test was possible. The reduction transferred in the nerve-cord pair (0.884 to 0.921), not equivalently in a
same-sex pair with the truncated hemibrain, only in part into BANC's brain, and not for vision. None of nine planned
tests against recordings held, and across 25 auditory cell types the model ranked responses largely opposite to the recordings (Spearman -0.68).
The lead predictor, primary test and two statistical safeguards were set after some results were known.

## Author summary

Maps of every connection in a fly's brain, connectomes, now exist for several flies, and computer models built on one
of them are being rerun on the others. We asked how much such a model's simulated activity changes when only the
connectome is swapped, and why. Swapping a female brain for a male one changes the simulated responses of matching
cell types a lot. Part of that change does not come from the animals at all: rebuilding the same brain with a
different automatic synapse detector produces a sizeable share of it, and a change as large as swapping brains if the
overall synapse strength is not recalibrated. A much simpler model that only follows activity from cell type to cell
type reproduces the full simulation, and fitted on one brain it reproduces the other from its wiring, but reliably only
one or two synapses from the stimulated neurons. All of this concerns simulations: when we compared the model with
recordings from real flies, none of our planned tests succeeded. Model results built on one connectome should not be
assumed to carry over to another without checking how the connectomes were made.

## Introduction

Electron-microscopy connectomes of the adult *Drosophila* brain now exist for several flies: FlyWire, a female brain
(Dorkenwald et al. 2024; Schlegel et al. 2024; Matsliah et al. 2024; Lin et al. 2024), the male CNS (Berg et al. 2026) and BANC, a female brain and nerve
cord (Bates, Phelps et al. 2026), alongside the hemibrain and nerve-cord connectomes (Scheffer et al. 2020; Takemura et
al. 2024; Azevedo et al. 2024; Marin et al. 2024). A whole-brain leaky integrate-and-fire model built on FlyWire
predicted the outcome of feeding and grooming experiments (Shiu et al. 2024) and has since been run on other
connectomes (Muñoz Arias 2026, a preprint; Peng and Li, an unreviewed repository). Each new connectome raises the
question of whether a simulated result carries over, and if not, by how much and why.

A spiking neuron's response to its input can often be approximated by a linear-nonlinear model (Ostojic and Brunel 2011), and
mean-field theory says when a rate description of a sparse spiking network holds (Brunel 2000); a rate reduction of
one model is therefore expected to transfer between connectomes that share that model. The FlyWire connectome has been
proposed as a route to a linear "effectome" (Pospisil et al. 2024); connectome-constrained
networks predict recorded activity in the fly visual system (Lappalainen et al. 2024), but a connectome often does not
constrain a network's dynamics when cell parameters are unknown (Beiran and Litwin-Kumar 2025; Litwin-Kumar and Turaga
2019), although in one fly circuit cell-type wiring fixed ring-attractor dynamics over a wide range of parameters
(Kakaria and de Bivort 2017), and measured propagation in *C. elegans* departs from anatomy (Randi et al. 2023).
Wiring variation between flies has been tied to behavioural individuality (Linneweber et al. 2020), variation in
neural responses to individual preference (Churgin et al. 2025), and, within one fly, wiring to functional variation
through a model (Tobin et al. 2017). Connectomes have been
compared across individuals and development (Witvliet et al. 2021; Gerhard et al. 2017) and between hemispheres
(Winding et al. 2023), and statistical tests such as those of bilateral symmetry in the larval connectome (Pedigo
et al. 2023) compare wiring directly. We ask instead what a wiring difference does to simulated activity. The question
is about connectome datasets, not individual flies: FlyWire and the male CNS differ in animal, sex, imaging,
segmentation and synapse detection at once, and a change of synapse detector alone changes wiring by most of the
smallest difference between flies in one circuit (Yad and Nabila 2026, a preprint). The closest work is unreviewed, and we know
of none that measures, on held-out stimuli, how far one model's response differs between connectomes and how much of
that a change of reconstruction produces.

When both connectomes exist each can simply be simulated, cheaply here. What is not known in advance is how large the
difference between them is in a widely reused model, and how much of it comes from how the connectomes were
reconstructed rather than from the animals. We make three contributions. First, we measure how much the simulated
responses of matched cell types differ between current connectomes in one model, in three pairs (sections 1, 7, 8).
Second, with two reconstruction-only pairs we decompose part of that difference: proofreading stage contributes almost
nothing, and a change of synapse detector alone produces 0.292 to 0.408 of it once weights are calibrated by one
scalar, and as much as a change of connectome when they are not (section 5). Third, we validate a cell-type reduction of
the model as a surrogate: fitted on one connectome, it reproduces the other's response from the other's wiring, as
expected. We test it on stimuli held out from all fitting, against the same reduction fitted within each connectome,
with controls that ask whether the specific assignment of wiring to cell types matters, with a permutation null and an
equivalence test, and by replication in further pairs, under plans frozen before each simulation or analysis (Supplementary Table
1); the permutation null and the equivalence test were added after the first results (Methods, Deviations from the
plans). The reduction does not attribute a response difference to particular connections, and no analysis here does. It
held in a second female-male pair, held only in part in a third connectome and in a same-sex pair, was accurate only
within two synapses of the input, and did not extend to vision (Limits).

## Results

**Terms.** A *source* connectome is used to predict a *target*. *No correction* takes the source's activity, matched
by cell type, as the prediction. *The reduction* (S-forward in the figures) drives the stimulated cell types at their
nominal rates and propagates activity through a connectome's cell-type wiring with a threshold-linear transfer function
f(d) = a max(d - theta, 0), three drive computations in all; a, theta and one input gain are fitted on the source
alone (Methods; Figure 1). It was a planned comparator in the earlier studies and became the lead predictor at the
revision of 2026-12-08, after their results were known (Methods, Deviations from the plans). *The wiring correction*
(W-diff in the figures; the lead predictor of the earlier plans) adds to the source's activity the difference between
the transfer function applied to the drive that activity gives through the target's and through the source's wiring. *Learned maps* turn the source's response into the
target's, fitted on paired activity. Scores are Pearson correlations across cell-type units with the target's
simulated response, medians over stimuli. The four primary directions (FlyWire left to male left, FlyWire right to
male right and the reverses) reuse four simulations and are not independent. A comparison holds in a direction when,
over the 25 channels, the median of the per-channel mean difference is positive with p < 0.01 (two-sided Wilcoxon
signed-rank); a prediction holds when it does so in all four directions. This channel-level test became primary at the
revision of 2026-12-08; earlier studies were planned with tests over channel sets or single stimuli, and their own
test applies where they are quoted (Methods).

Table 1. Predicting the target's response on stimulus channels not used in fitting (25 touch and taste channels, 180
stimuli). Medians over stimuli.

| source -> target | units | ceiling | no correction | reduction, source's wiring | reduction, target's wiring | reduction fitted on target | wiring correction | best learned map |
|---|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | 2260 | 0.993 | 0.691 | 0.697 | 0.898 | 0.913 | 0.881 | 0.711 |
| FlyWire right -> male right | 1619 | 0.989 | 0.633 | 0.672 | 0.890 | 0.887 | 0.846 | 0.684 |
| male left -> FlyWire left | 2260 | 0.993 | 0.696 | 0.698 | 0.906 | 0.893 | 0.910 | 0.736 |
| male right -> FlyWire right | 1619 | 0.991 | 0.635 | 0.618 | 0.891 | 0.885 | 0.878 | 0.662 |

"Ceiling": agreement of the target's two trials, which differ only in their Poisson input; the model has no intrinsic
noise, so this is not a biological ceiling. "Best learned map": the best activity-only map of the widened-grid study.
The outcome the earlier plans made primary, the wiring correction against no correction by their test over channel
sets, held in all four directions, as it does by the channel-level test (`docs/revision3_results.md`, row M5).

### 1. Two connectomes in one model respond differently to the same stimuli

FlyWire v783 and the male CNS (brain only, weights calibrated; Methods) were each stimulated on the left and on the
right with the same 180 stimuli built from 25 touch and taste channels. With cell types matched and no correction, one
connectome's response predicts the other's at 0.633 to 0.696, where the target's two trials agree at 0.989 to 0.993.
The simulated male CNS switches at random into a second, high-activity state in 31 and 23 of 360 trials (left, right;
FlyWire in none); without the affected stimuli the score is 0.655 to 0.716, while the wiring correction and the
reduction change by less than 0.012 (exploratory; `docs/state_sensitivity_results.md`).
Between the two sides of one connectome the same score is 0.814 in FlyWire and 0.762 to 0.767 in the male CNS (planned,
held; medians over different unit sets, not a paired test); in the larval mushroom body, identified connections are
largely reproducible between the two sides of one animal (Eichler et al. 2017). The nerve cords of the male CNS and BANC differ about as much (0.613 to
0.630, section 7), and the hemibrain and FlyWire, both female, more (0.501 to 0.554 with central stimulus channels, section 8). In
the brain pair, a change of synapse detector alone produces 0.292 to 0.408 of the between-connectome shortfall once
weights are calibrated, and proofreading stage almost none of it (section 5).

### 2. A cell-type reduction reproduces each connectome's simulated response and transfers between them, as expected

Fitted on one connectome and scored on its own held-out channels, the reduction scores 0.885 to 0.913; fitted on one
connectome and given the other's wiring and input, it scores 0.890 to 0.906 on the other (Table 1, Figure 2). The
transfer loss is -0.015 to +0.012 (planned: below 0.03 in all four directions, held; an equivalence test within ±0.03,
added at the third revision, holds in all four), distinguishable from zero only from FlyWire left to male left (channel-level median +0.014, p = 0.004). The parameters describe the shared neuron model, so this transfer is expected;
it is the reference against which a transfer between connectomes should be judged (Figure 7 compares it across the connectome pairs).

Run through the source's own wiring, the fitted reduction scores 0.618 to 0.698 on the target, about no correction
(0.633 to 0.696); run through the target's, it is ahead by +0.197 to +0.254 in all four directions (planned, held). The
fitted scalars therefore carry little specific to a connectome (the transfer loss is within ±0.03): the difference in the reduction's output is the
difference in wiring passed through one transfer function. Against the within-fold permutation null (Methods) this
lead is +0.112 to +0.154 above the null's median and 1.80 to 2.08 times its 99th percentile; that null keeps part of
the real signal, since stimuli of a fold share channels, and a null reassigning only to stimuli that share no channel
is centred at +0.000 to +0.007 (`docs/review4_results.md`). The threshold matters: without it, the best linear version
(two drive computations) scores 0.799 to 0.856 and the version with three 0.753 to 0.827; the reduction is ahead of the three-computation
version by +0.056 to +0.154 (planned, held).

The wiring correction scores 0.846 to 0.910 and is ahead of no correction by +0.170 to +0.232 in all four directions
(planned, held; +0.097 to +0.155 above the null's median, 1.69 to 2.23 times its 99th percentile; the same test
restricted to single-channel stimuli, a secondary aggregation, missed p < 0.01 from male left to FlyWire left, p =
0.012). It is not ahead of the reduction in any direction (-0.036 to -0.008): significantly behind from FlyWire right to
male right (-0.036, p = 1e-05), nearly so from male right to FlyWire right (-0.031, p = 0.011), and indistinguishable in
the other two. In the change score neither is ahead when the reduction's change is taken, like the wiring
correction's, against the source activity; taken as its output through the target's wiring minus that through the
source's (the version plotted in Figure 4), the wiring correction is ahead in all four directions by the channel-level
test (`docs/revision2_stats_results.md`, T13). The source's simulated activity adds nothing we could show, so the
claim is limited, as planned, to predicting the difference given the stimulus.

Maps learned from paired responses reproduce the target almost to the ceiling on channels they were fitted on (0.969 to
0.984), but on new channels none gains more than 0.017 over no correction, even with widened grids and four times the
data (planned; Supplementary note 1). Such a map has never seen the target units a new channel drives, so by
construction it cannot generalise to them; the comparison shows that paired activity on other channels does not stand
in for wiring, and we do not count it as a validation of the reduction. The wiring correction is ahead of the best
map of the main study's learned set by +0.162 to +0.206. From male right to FlyWire right that map is the global gain, which cannot change a
correlation, so there the comparison is the one with no correction.

### 3. Controls: the specific cell-type assignment of the wiring matters, and input totals carry part of it

These controls ask whether the specific assignment of wiring to cell types matters. A permuted or shuffled wiring is a
wrong wiring, so by construction it is expected to do far worse than the true one, and it does; passing these controls
shows that the prediction uses the cell-type assignment of the target's wiring, not that it attributes a response
difference to particular connections. Given the wiring of the source connectome's other side, the wiring correction
scores 0.687 to 0.728; with the target's non-sensory cell types permuted, 0.298 to 0.357; with cell-type matches
shuffled within class and size bin, 0.306 to 0.339, below no correction. The true target wiring beats each in all four
directions (planned, held; Figure 3, Figure 4e). Coarse information carries part of the gain: rescaling the source's
wiring to the target's input per neuron for each cell type (*input totals*) keeps 0.239 to 0.383 of it (planned: less
than half, held), and the prediction that the full wiring beats input totals in all four directions failed from male
left to FlyWire left (p = 0.111, over single channels; it holds there by the channel-level test and the permutation
null, `docs/revision3_results.md`). On the 2,524 most reliably matched cell types the gain keeps 0.74 to 0.90 of its
size (planned, held). Repeated for the reduction under a frozen plan, together with the comparisons across model
classes (Figure 5a, for the wiring correction), libraries, calibration and the detector pair, every control held except one secondary comparison
(the detector pair at scale 1, against the best learned map: 2 of 4 directions); the shuffle is weaker evidence for the
reduction, which has no source activity to fall back on (the shuffled reduction scores near 0; Supplementary note 2).

### 4. Where the reduction is accurate: within two synapses of the input

Table 2. Scores by synaptic distance from the stimulated cell types in the target's wiring (hops between cell-type
groups; stimulated groups excluded), ranges over the four directions. A stimulus counts at a distance when at least 10
units there are active in the source or the target.

| hops | stimuli | active units (median) | no correction | wiring correction | reduction |
|---|---|---|---|---|---|
| 1 | 140 to 164 | 37.5 to 43.5 | 0.726 to 0.735 | 0.903 to 0.927 | 0.925 to 0.936 |
| 2 | 121 to 127 | 49.0 to 54.0 | 0.187 to 0.377 | 0.618 to 0.829 | 0.666 to 0.846 |
| 3 | 16 to 34 | 25.5 to 46.5 | -0.019 to 0.022 | 0.046 to 0.248 | -0.011 to 0.826 |

One synapse from the input both predictors reach 0.90 or more; two synapses away, where the connectomes agree far less,
the prediction falls to 0.618 to 0.846. Hop-1 units carry 0.868 to 0.924 of the target's across-unit sum of squares, so the whole-response
scores of sections 2 and 3 mostly reflect units next to the input; on units two or more synapses away only, the
reduction stays ahead of no correction by +0.281 to +0.491 (planned at the second revision, held). At three synapses few
stimuli qualify; the reduction's wide range there comes from male left to FlyWire left, the direction with the most such
stimuli (34), and is at most 0.162 in the others (descriptive). A dedicated study with a larger library, planned and
frozen to test three and four synapses out, could test neither: at three synapses at least 105 stimuli qualified in
each direction but only 10 to 12 channels, short of the 15 required, and at four synapses along strong connections none
did (`docs/depth_results.md`). Its pilot rule chose the shortest of four stimulus conditions by a tie-break, the
condition with the fewest qualifying stimuli at three synapses (5 to 9 per direction in the pilot, against 11 to 28 for
2 s stimuli; Methods, Deviations from the plans). At three synapses the reduction gives every unit the same value,
scored 0, for 57 to 96 qualifying stimuli per direction (any connection); descriptively, its lead over no correction there is large from
male left to FlyWire left (+0.387) and near zero from FlyWire right to male right (+0.002). Beyond two synapses the
prediction is not established.

Per cell type, among units whose rate differs by at least 5 Hz between the connectomes, the wiring correction predicts
the direction of the change for 0.964 to 1.000 of them, and of the 20 units it predicts to change most, 0.600 to 0.750
are among the 20 that change most (chance about 0.01). Scored on the change alone, with the source's activity regressed
out (Figure 4), it reaches 0.756 to 0.830 against a ceiling of 0.971 to 0.977, needs the target's wiring (0.151 to
0.389 with the source's other side) and is specific to the stimulus (0.202 to 0.213 against other stimuli of the same
fold); all three planned predictions held, though a difference in summed input with no fitted parameter already
scores 0.520 to 0.577. These are the closest this study comes to locating a response difference; no connection was
removed to test that it causes the difference. Driving 37 non-sensory cell types, the planned predictions held with a
gain about a third as large (Supplementary note 4).

### 5. Synapse detection, not proofreading, accounts for part of the difference, and calibration is a condition

FlyWire v630 and v783 are the same brain at two stages of proofreading. Without correction, v630 predicts v783 at 0.993
(left) and 0.992 (right), where the male CNS predicts it at 0.709 and 0.659 on the same units (planned, held; Figure
6): proofreading produces 0.026 and 0.030 of the between-connectome shortfall, and 0.000 and 0.001 relative to the trial
ceiling, which is within trial noise.

A second pair changes only the synapse detector. The model's FlyWire file uses the Buhmann synapse table (Buhmann et
al. 2021; Heinrich et al. 2018); we built a second FlyWire from the Princeton synapses (Yu et al. 2025) on the same
neurons by the same rule and calibrated it as the male CNS is. The Princeton build predicts the Buhmann build at 0.925
and 0.848 without correction, where the male CNS predicts it at 0.693 and 0.634: a detector change moves simulated
activity less than a change of connectome (planned, held), but its shortfall is 0.292 and 0.408 of the
between-connectome one (0.252 and 0.361 measured from the trial ceiling instead). The wiring correction predicts what the
detector change does, in both directions on both sides (planned, held), with small gains over no correction: +0.018
from the Princeton to the Buhmann build on both sides, +0.034 and +0.078 the other way. In calibrated hybrids (planned,
descriptive), the Princeton counts on connections present in both tables (weights only) produce 0.869 to 1.002 of the
detector change and the Princeton set of connections (connections only) 0.505 to 0.559: the larger share of the detector
effect is a change in how strong shared connections are; the change in which connections exist produces about half on
its own, and the two overlap.

Without calibration, the Princeton build predicts the Buhmann build at 0.737 and 0.640, not distinguishable from the
male CNS on the same units (0.697 and 0.642): a change of detector, left uncalibrated, produces a
between-connectome-sized difference in this model. The calibration is one scalar per connectome computed from wiring
alone (0.5583 for the male CNS), and the result depends on it: with the male CNS calibrated to the uncalibrated
Princeton build, the wiring correction beats no correction in all four directions but the best learned map in only
one, and across weight scales its lead over the learned maps is the fragile part (Supplementary note 5).

### 6. Robustness

In three other classes of neuron model and on five further stimulus libraries (which share channels and are not
independent confirmations) the wiring correction beat no correction and the main study's learned maps in all four
directions (planned, held; Figure 5). Exchanging the male side labels of 132 cell types changed one planned outcome
(stimulation). Under rank correlation over all units the wiring correction is behind no correction in one direction
(0.403 against 0.464 from FlyWire left to male left in the revision study; the planned rank-correlation test of the metrics study failed, 3 of 4), consistent with an
effect of units tied at zero (descriptive; Supplementary note 3, with two failed predictions of the
mismatched-model study).

### 7. The reduction transfers in a second female-male pair: the nerve cords

The male CNS includes its ventral nerve cord, and BANC, a female, includes hers. We built both cords (24,154 and 25,252
neurons; Methods), matched cell types by their shared nerve-cord type names, calibrated BANC to the male cord by the
same rule, and drove 53 leg, wing and haltere mechanosensory and gustatory
channels (236 stimuli; plan frozen before the stimulus library was simulated; `docs/vnc_results.md`; Figure 7b). All eight
planned predictions held in all four directions. The cords differ about as much as the brains: no correction scores
0.613 to 0.630 against a ceiling of 0.991 to 0.993. Fitted on the source and given the target's wiring the reduction
scores 0.884 to 0.921, fitted on the target itself 0.885 to 0.927 (transfer equivalent within ±0.03 in all four
directions), and given the source's own wiring 0.625 to 0.676.
The wiring correction beats no correction by 0.169 to 0.245 and the best learned map by 0.175 to 0.217, and its change
score is 0.769 to 0.797 with the target's wiring against 0.118 to 0.270 with the source's other side. As in the brains,
and here significantly, it is behind the reduction (-0.072 to -0.011). With 53 channels the channel-level test also
reached p < 0.01 on dry-run data with target responses reassigned to other stimuli (channel medians up to 0.070, against
0.085 to 0.772 on real data); this was found after the results and did not change a verdict. A stimulus-permutation
null was then planned and applied, post hoc to these results, to the six headline comparisons of each pair (Methods);
each exceeded all 1,000 permutations in every direction of both pairs. Here the effects stand further from that null than
in the brains: the wiring correction's lead over no correction is 2.82 to 4.25 times the null's 99th percentile, the
reduction's lead over its source-wiring version 3.13 to 4.45 times (`docs/review4_results.md`). The male CNS is shared with the brain pair, the stimuli are mostly
mechanosensory, and median activity is sparse.

### 8. A same-sex pair: the hemibrain against FlyWire

We paired FlyWire with the hemibrain (Scheffer et al. 2020), also female. The hemibrain covers most of one side of the central brain and cuts neurons at its boundary; only cell types wholly
inside it served as units or channels, and with few sensory types in the volume 34 central cell types were driven (879
units, 190 stimuli; plan frozen after an ignition pilot and before the stimulus library was simulated; `docs/hemibrain_results.md`; Figure 7c), a stimulus regime like the
non-sensory study's, not the touch and taste result's. The wiring correction beat no correction and the best learned
map, needed the target's wiring, and predicted the change in all four directions, as planned (0.740 to 0.838 against
0.501 to 0.554). The planned transfer loss of the reduction failed in one direction (+0.050 from hemibrain to FlyWire
left, threshold 0.03; the later equivalence test fails in all four directions); fitted on the truncated hemibrain, the reduction describes the hemibrain less well (0.686) than
when fitted on FlyWire (0.824 to 0.837). The two female connectomes agree less than FlyWire and the male CNS on the same
units (0.501 to 0.554 against 0.759 to 0.779), which by the plan cannot rank sex against truncation. The planned dry
check of the change score failed: with target responses reassigned at random, three of the four change-score comparisons still held (not the
stimulus-specificity test),
mostly because reassigned stimuli share channels with the true one; a post hoc reassignment to stimuli sharing no
channel removes most of this, but a small common change remains (dry channel medians up to 0.051, against 0.528 or more
on real data). The plan said the change analysis would not be reported until the cause of a failed check was
understood. We report it because the post hoc diagnostic located most of the cause (reassignments that share channels),
which is a judgement made after the result; by that plan's own rule the change results of this pair would have been
withheld. They carry that caveat; under the stimulus-permutation null, applied later on the study's own code, C1, C2a and C2b hold
in all four directions (`docs/revision3_results.md`).

## Limits and negative results

**A second activity state.** Part of the difference between FlyWire and the male CNS is associated with the simulated male
CNS switching at random into a second, high-activity state on some stimuli (31 and 23 of 360 trials; FlyWire in
none): without those stimuli no correction scores 0.655 to 0.716 instead of 0.633 to 0.696 (exploratory, under a plan
frozen before the computation; `docs/state_sensitivity_results.md`). The corrections are almost unaffected (changes
below 0.012). The same kind of state limits the comparison with BANC (below).

**A third connectome.** Under the wiring-only calibration BANC's brain enters the runaway state for many single-channel
stimuli, so a first plan was not testable. Under the first rule of a second plan (transmitter sign by cell type from
FlyWire; 13 channels, 156 stimuli) the FlyWire and male CNS pair passes again, but in the pairs with BANC the wiring
correction beats the best learned map in only 2 of 4 directions (Figure 8a; planned, failed), also after a post hoc
correction of an analysis error. BANC's two sides agree with each other far less than the other connectomes' do
(Figure 8b). At the second and third revisions (planned), the reduction with the target's wiring beats the source's wiring in all
four directions of every pair (+0.123 to +0.343; Figure 7d), but its transfer loss exceeds the threshold in one
direction of each pair with BANC (up to +0.035) and is equivalent within ±0.03 in only 1 (FlyWire with BANC) and 2 (male CNS with BANC) of 4 directions. Into
BANC's right side it is not shown to be ahead of the best learned map (p = 0.68 and 0.74), and fitted on BANC's right side it
describes that side poorly (0.538 and 0.544). The generalisation to BANC's brain is
therefore partial. An exploratory diagnosis after these results (`docs/banc_diagnosis.md`) locates the poor fit in a state of the
model's dynamics, without testing that the state causes it: simulated BANC switches at random, near a threshold, into a second state in which about
2,000 to 3,000 neurons fire, largely of the central brain (1187 of the 1318 neurons common to both sides' assembly; 557 have no cell class, and among
the rest central-complex intrinsic, input and output neurons, 190, 169 and 130, form the largest group), whose cell types receive more input than in FlyWire after
the single calibration scalar. FlyWire never enters this state; the male CNS enters a smaller one. On stimuli where BANC's right
side stays in the usual state, its own reduction scores 0.852 and 0.859 (the two fits); where both trials switch, 0.381 and 0.387. Every remedy in view
would be chosen after seeing the result, so we ran no further test.

**Recorded activity.** Of nine planned tests against recordings (P1, P2, V1 and V2 of the auditory study; P1 of the
antennal-lobe study; P1, P2, S1 and S2 of the auditory cell-type study) none held, and five pointed the wrong way. Driven
through Johnston's organ, the model was compared with the auditory recordings of Pacheco et al. (2021) on where
activity is across 36 neuropils: the planned partial correlation, with neuropil size controlled, is +0.366 (one-sided p
= 0.015, short of the planned 0.01; Figure 8c), against +0.308 for anatomy alone, and the simulation is not shown to add to
anatomy (+0.212, p = 0.11); the uncontrolled correlation, not a planned test, is +0.514. The model's difference between the
connectomes went the wrong way against recorded variability between flies (V1, Spearman -0.580; V2, -0.641; n = 12
neuropils; `docs/pacheco_results.md`). An exploratory diagnosis under a plan frozen before it ran
(`docs/diag_pacheco_results.md`) found the P1 shortfall consistent with two choices fixed in the plan, the drive rate
(P1 +0.554 at 20 Hz, +0.400 at 40 Hz, +0.366 at 80 Hz, the planned rate) and pooling the three recorded stimuli
(pulse +0.474, sine +0.374, white noise +0.537); these are post hoc and do not change the verdict. No candidate
explained V1 and V2: one neuropil, transmitter signs, near-silent types, the unequal number of driven Johnston's-organ
neurons and pooling the sexes were each ruled out, name mapping was not decided, and the V1 coefficient changes sign across pairs of
drive rates (-0.580 to +0.327), so at 12 neuropils it is not a stable property of the model. In the antennal lobe, no relation was detected between wiring spread across the three connectomes
and recorded spread between 69 flies (Churgin et al. 2025; 17 glomeruli, 0.352, one-sided p = 0.083), in a test of low
power: for a true rank correlation of 0.7 the design calculation gives 0.22 to 0.39 with 13 glomeruli and 0.29 to 0.54
with 20 (it was not run at 17; `docs/review4_results.md`). Of five planned case checks against recorded sex
differences, four were not testable in this model and the fifth rests on an unverified cluster-name mapping; we do not
count it as agreement (Supplementary note 6).
The most direct test came last. Baker et al. (2022) recorded responses to courtship song in identified auditory
cell types of female flies; 25 of the 39 recorded lines (111 of 143 flies) could be mapped to FlyWire neurons. Under a plan frozen before any comparison,
we predicted that the model's net synaptic input to a type (most of these types barely fire in the model) would rank the
recorded responses. It ranked them in the opposite order (Spearman -0.677, n = 25, Figure 9; the plan's one-sided test does not
pass), also beyond anatomy (-0.691); the preference for pulse or sine song was not predicted (+0.178, p = 0.21), and
the female connectome did not fit these female recordings better than the male one (`docs/baker_results.md`).
An exploratory diagnosis under a frozen plan (`docs/baker_diag_results.md`) found the inversion consistent with
the model reaching the most responsive types through inhibition: across types, inhibitory input to a type rises with
its recorded response (Spearman +0.402), and much of that input comes from a few GABAergic neurons, chiefly CB3911.
Low-confidence transmitter predictions (at the plan's primary threshold; not decided at the secondary one), the mapping of types to neurons, input from undriven Johnston's-organ neurons
(the balance between the driven zones was not decided), neuron size, the scale of the calcium signal and rebound responses were each ruled out. A test in the full spiking
model, planned after the diagnosis (`docs/baker_inhibition_results.md`), removed the outgoing synapses of the three hub
types (CB3911, AN_multi_33, CB3882; four neurons): the ranking moved from -0.677 to -0.039, short of the planned 0 or
above (partial); making them excitatory instead gave +0.075. The matched control was weak, since the only eligible
control types barely fire and removing them changed nothing. This is consistent with the inversion arising from the model's
inhibition by a few neurons; whether these neurons inhibit these types in real flies is not tested here. In this auditory pathway, the model's ranking of cell types is not supported by recordings.

**Vision and smell.** Only three photoreceptor channels match between FlyWire and the male CNS, and the connectomes
sign photoreceptors differently: all output is inhibitory in the male CNS (histaminergic), while FlyWire's released
signs are mixed, mostly excitatory for R1-6 and R8 but 0.636 to 0.704 inhibitory for R7. With photoreceptor outputs made
excitatory in both (a rule stated in the frozen plan after seeing that), the reduction's transfer loss stayed small, but
the other planned predictions held in only three of four directions and the linear comparison in two of four, with
most failures from male left to FlyWire left (`docs/vision_results.md`); the result does not extend to vision in this
model, and Poisson drive of photoreceptor types is not light. An exploratory diagnosis (`docs/diag_vision_results.md`)
found no cause: the sign rule was applied as intended, and neither downstream sign disagreement, the dorsal-rim grouping
nor unequal photoreceptor counts tracks the failures; the closest candidate, few active target units where comparisons
fail, fell short of its planned threshold (Spearman -0.478 against -0.5). In an exploratory check (`results/channel_sign_check.json`, no generated report), all 26 touch and taste
candidate channels are excitatory in both connectomes (at most 0.037 of one channel's output inhibitory). Smell was not
testable: of 51 olfactory channels, one stayed below the ignition guard where ten were required (Supplementary note 7).

**Stimulation.** On the units that receive no drive (the planned primary outcome), a stimulation pattern chosen from the
wiring difference did not reliably make one connectome respond more like the other (the planned improvement held in 1
of 4 directions); on all units agreement rose, through the
driven cells themselves (planned; 0.633 to 0.692 without stimulation, 0.836 to 0.873 with; `docs/xstim_results.md`).

**Conditions of the model and the data.** The same wiring generates the activity and enters the prediction, in one
model family; the result says that this model's response is close to a thresholded linear function of cell-type input,
not that brains work this way. Others have set the male CNS weight differently (0.2683 mV per synapse in Peng and Li's primary setting, with a wiring-only 0.1594 mV among their alternatives;
0.18 mV, Muñoz Arias 2026, against our 0.154 mV), and transmitter signs carry errors (Eckstein et al. 2024). Cell-type
matches come from the male CNS annotations, checked by us only for side and confidence; 22 male CNS types still match
better with left and right exchanged. Under the planned median absolute log error the wiring
correction failed against the best learned map in 4 of 4 directions, a metric we found ill-defined after the run
(Supplementary note 3). The channel-level test reduces but does not remove dependence between tests.

## Discussion

In the Shiu et al. model, current fly connectomes give clearly different responses to the same stimuli, and part of
that difference comes from how they were reconstructed. A cell-type reduction fitted on FlyWire reproduces the male
CNS's response to touch and taste stimuli as well as the same reduction fitted on the male CNS, and the reverse; run
through the source's own wiring it does about as well as assuming the two respond alike. Its plainest reading is that the reduction is good within a connectome and
stays good when the wiring is swapped, because the simulations share their neuron model. It is a rate model with one
population per cell type (Wilson and Cowan 1972); mean-field theory says when such a description of a sparse spiking
network holds and identifies runaway excitation, our ignition, as a regime where it fails (Brunel 2000), and
linear-response theory writes a recurrent network's response as a sum over paths through its connectivity (Trousdale
et al. 2012; Grytskyy et al. 2013), which is why transfer between connectomes that share a neuron model is expected. That the threshold
matters fits a sparse, mostly silent network, where it decides which linear system applies (Hahnloser et al. 2000). That accuracy falls with depth is a measurement, not a tested mechanism.

We would stress three findings, none of which the shared neuron model guarantees. First, matched cell types in current connectomes respond
differently enough in one model (0.63 to 0.70, and similarly in the nerve cords) that a simulated result should not be
assumed to carry over. Second, proofreading stage contributes almost nothing to that difference, while the synapse
detector alone produces 0.292 to 0.408 of it once weights are calibrated, mostly through the
strength of shared connections, and as much as a change of connectome when they are not: an uncorrected difference
in detected synapses looks like a difference between brains, as reported for a compass circuit (Yad and Nabila 2026, a
preprint); the calibration, one scalar computed from wiring, decides whether a detector change looks like a change of
brain. Third, the reduction is accurate only near the input: units one synapse from the stimulated cell types carry
most of the variance it is scored on, and beyond two synapses we could not test it. The validation protocol of the
Introduction, with weights calibrated before builds are compared, can be reused for any claim that two connectome
models differ in function, and each of its checks changed what we could claim: the within-connectome reference showed the transfer to
be expected, the coarse controls that input totals carry part of the gain, the nerve-cord dry run that our test was
liberal, and BANC and vision where the result stops.

Why fit a reduction when both connectomes can be simulated? As a surrogate it is cheap, it is checked against the full
model, and it says which cell types it expects to change most (0.650 to 0.700 of its top 20 are among the 20 that do).
We have not shown that it attributes a response difference to particular connections: that would need, for a worked
case, removing the connections it points to and simulating again, which we did not do. Learned maps cannot stand in for
it on new inputs: on new channels they add at most 0.017, the narrow-training-set
effect known from hyperalignment (Haxby et al. 2011; alignments of population dynamics across days and animals are fitted on matched
conditions, Gallego et al. 2020; Safaie et al. 2023), whereas models trained on large, naturalistic stimulus sets do generalise (Feilong et
al. 2023; Wang et al. 2025). By construction such a map cannot reach target units it never saw driven; wiring says where
a new input goes.

All of this is simulated, and that is the main limit. None of the planned tests against recordings held. Sex,
individual and pipeline are confounded in each female-male pair, the nerve-cord pair shares the male CNS with the brain
pair, the same-sex pair cannot separate sex from truncation, BANC's brain supports the result only in part, and vision
does not. Nothing here predicts anything for an individual fly. Imaging the cell types the reduction predicts to differ,
in many females and males, would separate sex from individual and reconstruction, which no pair of connectomes can.

## Methods

### Model and simulators

The neuron and synapse model is the leaky integrate-and-fire model of Shiu et al. (2024) with its published
parameters, applied unchanged to every connectome: the weight of a connection is its synapse count times a weight per
synapse (0.275 mV in FlyWire) times the sign of the presynaptic neuron; the threshold is -45 mV, the membrane time
constant 20 ms, the refractory period 2.2 ms and the synaptic delay 1.8 ms; resting and reset potential are both -52
mV, the synaptic time constant is 5 ms and the integration step 0.1 ms. There is no intrinsic noise. Stimulated
sensory neurons act as relays (68.75 mV per input event, no refractory period). A NumPy re-implementation reproduces
the reference Brian2 code (Stimberg et al. 2019) spike for spike, and a GPU implementation reproduces the NumPy one (1,010 stimuli compared,
none differed; `docs/official_rerun_results.md`, from `results/gpu_check_prebuilt/`).

### Connectomes and calibration

FlyWire v783 is taken from the files released with the model (138,639 neurons), with cell types and sides from
Schlegel et al. (2024) and signs as released. The male CNS v1.0 is built from the official flat files with nerve-cord
neurons removed (146,221 neurons); GABA, glutamate and histamine are inhibitory and everything else excitatory, using
the consensus transmitter column, with a neuron with no entry counted as excitatory. One scalar multiplies a
connectome's weights: the median, over cell types shared with FlyWire, of FlyWire's mean input synapses per neuron
divided by the connectome's own; for the male CNS 0.5583 over 6,949 types (interquartile range of the per-type ratio
0.42 to 0.70, `results/crossanimal_official/meta_male_left.json`; `docs/review4_results.md`). No activity is used; the rule rests on the observation that matched neurons keep their input fractions while
total synapse numbers change (Gerhard et al. 2017). For the 132 cell types whose input pattern matches FlyWire only with left and
right exchanged (127 of them ascending; correlation margin fixed in advance), the male side labels are exchanged,
using wiring only; the same rule flagged 75 BANC types. The main analyses were rerun after this relabelling under a
frozen plan (every analysis that uses the male CNS or BANC side labels); every planned
outcome is unchanged except one in the stimulation study (2 of 4 directions instead of 0 of 4). FlyWire v630 is used at weight scale 1. The Princeton build keeps
rows between the model's neurons, drops autapses, sums counts over neuropils and keeps every pair; it is calibrated to
the released FlyWire (0.7284). BANC v888 has calibration 2.0857. In the
nerve-cord pair, 84.5 % of the male cord's neurons and 91.3 % of BANC's have a type in the other cord, and the BANC cord, calibrated to the male cord
(ratio 2.5627), runs at weight scale 1.4308. An *instance* is a connectome and a stimulated side.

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

**Ignition guard.** A stimulus is stopped when any of its trials produces more than 2,000 plus twice the number of
stimulated neurons spikes in a 10 ms window, and a stimulus that trips the guard in any instance of a comparison is excluded from that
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
0), with both drives computed from x, followed by two further propagation passes in which the analysed units take the previous prediction and all other
groups stay at the source's activity (three drive computations in all); the number of passes was selected in an earlier within-FlyWire study
and fixed thereafter. *The forward wiring model* is f of the drive computed from x through the target's wiring, propagated with the same
passes. *The reduction* (in earlier documents the stimulus-only model, S-forward) holds the stimulated groups at the nominal rate (rate times the number of stimulated neurons of that type and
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
gain. Of the three fitted scalars, theta is poorly identified: its fitting error is often nearly flat across the grid
(Reproducibility, below), so the predictions, not the value of theta, are what the results rest on. For the within-connectome reference (section 2) the reduction is fitted on the target's own fitting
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
predictions in advance, each must hold in four directions at p < 0.01, and other comparisons are descriptive. The planned
tests against recordings report one-sided p-values.

**Equivalence of the transfer loss.** The earlier plans asked for a transfer loss (the reduction fitted on the target
minus fitted on the source, scored on the target) below 0.03, a threshold on a median, not an equivalence test. At the
third revision two one-sided t tests over the channel means of the per-stimulus loss were added (margin ±0.03, alpha
0.01 each; equivalent when the 98 % interval lies inside the margin; `docs/revision3_results.md`, part B). Results:
brain pair 4 of 4 directions, nerve cords 4 of 4, hemibrain 0 of 4, and in the three-connectome library FlyWire and
male CNS 4 of 4, FlyWire and BANC 1 of 4, male CNS and BANC 2 of 4. In two hemibrain directions the source-fitted
reduction scores better on the hemibrain than the hemibrain's own (channel means -0.091 and -0.088): not a failure of
transfer, but not equivalence either, and a sign that the hemibrain-fitted reference is poor.

**Permutation null.** With many channels, the channel-level test can pass on data without a stimulus-specific
relation, because a predictor that better matches the pattern common to all stimuli wins on every stimulus (found in
the nerve-cord study). A null planned and frozen after that finding permutes the target's
responses among the analysed stimuli of each test fold, keeping predictions and fits, 1,000 times per direction (seed
20261209). It was applied to six headline comparisons per pair: the reduction with the target's against the source's wiring, against
its linear version and against no correction; the wiring correction against no correction and against the best
learned map; and the change score with the target's wiring against the source's other side. A comparison holds if its channel median is positive and exceeds the null's 99th percentile and
the channel-level test also holds. Stimuli of a fold share channels, so this null keeps part of the real signal and
is conservative; a null reassigning only to stimuli that share no channel (seed 20261210) is reported descriptively.
At the third revision the within-fold null was applied to every cited prediction whose per-stimulus scores could be
recovered (`docs/revision3_results.md`). Its median is well above zero (for the wiring correction against no correction
in the brain pair +0.073 to +0.090, against a real +0.170 to +0.232), so a raw channel median overstates what the null
rule certifies; the Results give each headline effect minus the null median and as a multiple of the null's 99th
percentile, and both are tabulated for every prediction in `docs/revision3_results.md` and for the headline comparisons
in `docs/review4_results.md`. The channel-disjoint null is centred near zero (+0.000 to +0.007 for the reduction's lead
in the brain pair), so most of the within-fold null's median is real signal leaking into it. In the identity check of
that revision, scores recomputed from the captured predictions reproduce the recorded ones to 2.8e-13 in all but 2 of
8201 comparisons; in those two, both the perceptron of the first learned-map study at a quarter of the paired data
from male left to FlyWire left, they differ by up to 7.1e-02. The differences actually tested match the captured
vectors there too (to 1.5e-13); the deviation is between the recomputed score matrix and the recorded scores of that
one learner, its cause was not traced, and neither comparison is a headline comparison.

**Reproducibility.** The analyses of the nerve-cord, hemibrain and vision studies were rerun on both clusters from
the committed simulations; medians and verdicts reproduce, with differences only in descriptive p-values and learned
maps (`docs/repro_results.md`). The reduction's threshold is fitted on a grid whose error is often nearly flat: in
these three studies 34 of 40 (nerve cord), 72 of 120 (hemibrain) and 10 of 32 (vision) fits have a runner-up within 1 % of the best error. Taking the
runner-up in those fits moves medians by at most 0.0901 and changes no verdict (exploratory); a shift of that size
from a near-tie means theta itself is poorly identified.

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
simulation or analysis it describes. Supplementary Table 1 lists the 47 plans with the commit and date of each freeze (freeze times are git commit
times in the project repository);
for all 46 with a results document the freeze was committed no later than the first results (in the same commit for one, the official rerun's plan; see the note to Supplementary Table 1). What a reader can check is commit order:
for the nerve-cord, vision, hemibrain, Baker and depth studies and the official rerun, the commit adding the frozen plan
precedes the first commit adding the main simulation output by 9 to 87 minutes, and the simulations those commits hold
ran for 4 to 1742 seconds of recorded wall time (`docs/review4_results.md`). Pilot runs and wiring censuses preceded
several freezes, as their plans provided (the vision pilot by four minutes). Commit order cannot show that no
simulation was run and discarded before a freeze: the simulation result files record package versions, hardware, wall
time and, except in the stimulation studies and one synthetic-individual run, the SHA-256 of every input file, but no clock time and no code commit, and the job logs record no times. A
third-party timestamp of the plans (for example a deposit at release) would be needed for more. Anything beyond a plan is labelled post hoc
or exploratory. After the main results existed, an internal audit (an AI reviewer given the analysis code without our
conclusions; not journal peer review; `docs/audit_2026-12-02.md`) found no leakage of the target's activity into the wiring correction or across folds, but found weaknesses
(controls that could not fail, pseudoreplicated p-values, learned-map grids at their edge, an error in the
three-connectome analysis, among others); the controls of section 3 with the units without direct input (Supplementary note 2), the reduction of section 2,
the test over channel sets, the post hoc three-connectome correction and the widened-grid study are the responses (the distance analysis of section 4 answers the later cold review). The
plan for the olfactory study did not name the runaway state as the expected obstacle, although the project's first
study had recorded that 50 of 53 olfactory stimuli ended in it.

### Deviations from the plans

Every change made after some results were known, with its date (git commit dates; `docs/review4_results.md` and
Supplementary Table 1) and reason. None changed a planned verdict; each planned verdict is reported as planned.

1. *Lead predictor* (2026-12-08, plan `analysis_plan_revision.md`, 5bddbc4). The earlier plans made the wiring correction
   the lead predictor and the reduction a comparator. After an internal cold review (not peer review) pointed out that the forward model through the target's
   wiring scored within about 0.01 of the wiring correction in every direction and the reduction as high (0.890 to
   0.906; `docs/review_cold_2026-12-08.md`), the reduction became the
   lead. The earlier lead outcome, the wiring correction against no
   correction by the test over channel sets, held in all four directions (Table 1 note).
2. *Primary test* (2026-12-08, same plan; channel-level retests of every earlier planned test whose per-stimulus values could be recovered, under
   `analysis_plan_revision2_stats.md`, 60824ab). Tests over channel sets or single stimuli were replaced by the
   channel-level Wilcoxon, because tests over single stimuli treat rate variants of one channel set as independent. Of
   5190 recomputed cases, 143 held by the earlier test and not at channel level, and 52 the other way round (Statistics).
3. *Permutation null* (2026-12-08, `analysis_plan_revision2_null.md`, 2199cae). Frozen two minutes after the nerve-cord
   results were committed (72db30b), because that study's dry run showed the channel-level test passing on reassigned
   data; applied post hoc to the nerve-cord and brain pairs, and at the third revision (82f2e52) to every cited
   prediction whose per-stimulus scores could be recovered.
4. *Equivalence test* (2026-12-08, `analysis_plan_revision3.md`, 82f2e52). Added after the transfer-loss threshold
   results of the brain, nerve-cord and hemibrain pairs were known, because a threshold on a median is not an
   equivalence test (Statistics).
5. *Vision sign rule* (2026-12-08, `analysis_plan_vision.md`, 9276130). The rule making photoreceptor outputs excitatory
   in both connectomes was written into the plan after a feasibility check and pilot (committed four minutes before the
   freeze) showed that under the published signs the male model does not respond to photoreceptor drive.
6. *Depth pilot rule* (2026-12-08, `analysis_plan_depth.md`, 3364dec). Not a deviation but a flaw of the frozen rule,
   which was followed: the condition was chosen by the largest smallest qualifying count over both distance bins, and
   since the bin of four or more synapses along strong connections qualified no stimulus (or one) in every condition, all four tied and the tie-break chose
   the shortest window, which had the fewest qualifying stimuli three synapses out by any connection (5 to 9 against 7 to 28 in the other conditions). The study was
   untestable as planned; no other condition was run.
7. *Hemibrain change scores* (2026-12-08, 429d663). The plan said the change analysis would not be reported until the
   cause of a failed dry check was understood. A post hoc diagnostic the same day found most of the cause (random
   reassignment to stimuli that share a channel with the true one; with reassignment to stimuli sharing none, dry
   channel medians fall to 0.051 or less against 0.528 or more on real data) and a small change common to all stimuli;
   the results were then reported with that caveat. By that plan's own rule they would have been withheld. The
   within-fold permutation null, applied on 2026-12-09 on the study's own code, holds for them in all four directions.
8. *BANC diagnosis* (2026-12-08, `docs/banc_diagnosis.md`, 5dea571). Exploratory, after the partial BANC result; no
   remedy was frozen or tested, because each would be chosen after seeing the result.
9. *Second activity state and failure diagnoses* (2026-12-09; plans frozen in 628304a, 0832ef0, b83566d and
   9a23f35; Supplementary Table 1). Exploratory diagnoses and one confirmatory test of an in-model
   mechanism (the inhibition test), added after all planned results, each under a plan frozen before it ran; the hypothesis of the inhibition test was chosen from the Baker diagnosis, which used
   the recordings. None re-scores a planned test.

Earlier post hoc changes are labelled where they are reported: the corrected sensory grouping of the three-connectome
analysis (2026-12-02; Figure 8a), the corrected perceptron (Supplementary note 1) and the metric found ill-defined after
its run (Supplementary note 3).

## Data and code availability

**Connectomes and annotations.** FlyWire v783 as distributed with the Shiu et al. model
(github.com/philshiu/Drosophila_brain_model, commit 91bdd1e, 2024-09-14); FlyWire cell types and sides from
github.com/flyconnectome/flywire_annotations (commit a83b277, 2026-09-29); the male CNS v1.0 official flat files
(connectome weights and body annotations at minimum confidence 0.5, body neurotransmitters; Berg et al. 2026);
BANC release 888 (edge list and metadata; Bates, Phelps et al. 2026); the Princeton synapse table for FlyWire v783
(`connections_princeton_no_threshold.csv.gz`, FlyWire Codex storage, `codex/data/fafb/783/`; Yu et al. 2025). All were downloaded on 2026-12-01, the Princeton synapse table on 2026-12-02; the meta files of every simulation except those of the stimulation studies (`results/stim`, `results/xstim`) and one synthetic-individual run record the SHA-256 of their input files.
No connectome data are redistributed with the code.

**Recordings.** Median auditory responses of Pacheco et al. (2021) and the antennal-lobe responses of Churgin et
al. (2025), as published by the authors; the calcium-imaging recordings of Baker et al. (2022), doi
10.34770/7zem-x425 (only derived per-class statistics are used). **Further connectomes.** The hemibrain v1.2 (Scheffer et
al. 2020; public release files, SHA-256 recorded in `results/hemibrain/meta_hemibrain_right.json`) and the nerve cords
of the male CNS v1.0 and BANC release 888 (built from the same files as the brains; `results/vnc/build.json`).

**Code.** All simulation and analysis code, the frozen analysis plans with their commit history, and every result
file named in the text are in the project repository https://github.com/ethsanders/flyalign (release tag v1.0). The code and results this paper
reports are those of commit 23abc307554fea4057b3d73bb4d3923095654b72; between that commit and the tag, only this sentence was added
and cited commit IDs were mapped to the public history (`HISTORY_REWRITE.md`).
Simulations ran with the NumPy simulator on CPU or the PyTorch simulator on NVIDIA L40S, H200 and A100 GPUs (the meta
files of most GPU runs record the GPU) with PyTorch 2.15.0 (CUDA 13.2), Python 3.13.18, NumPy 2.5.3 and SciPy 1.18.1;
the reference simulator is Brian2 2.11.0; the NumPy simulator matches it spike for spike, and the PyTorch simulator
matches the NumPy one on CPU and, for the GPU runner, over the whole library (`docs/official_rerun_results.md`). Package versions are in `requirements-lock.txt`; the PyTorch version is in the meta files of
most GPU runs.

**Author contributions.** E.S.S. is the sole author: he designed and directed the study and its analyses, with the AI
assistance described below, and edited and approved the paper. **Competing interests.** None. **Funding.** This work received no specific funding. Simulations were run on
computing resources of the Georgia Institute of Technology.

**Use of AI tools.** An AI assistant (Claude, Anthropic) was used throughout: to write and run the analysis code,
operate the computing cluster, check references and draft and edit the text. Each analysis plan was committed to the
repository no later than its first results (in the same commit for one, the official rerun's plan; Supplementary
Table 1); the permutation-null addendum was frozen after the nerve-cord results and applied post hoc (Deviations
from the plans, item 3). Every number in the paper is generated from, or checked against, a result
file in the repository. The author directed the project and takes responsibility for its content.

## References

1. Azevedo, A., Lesser, E., Phelps, J. S. et al. Connectomic reconstruction of a female *Drosophila* ventral nerve cord. *Nature* **631**, 360–368 (2024). https://doi.org/10.1038/s41586-024-07389-x
2. Baker, C. A., McKellar, C., Pang, R., Nern, A., Dorkenwald, S., Pacheco, D. A., Eckstein, N., Funke, J., Dickson, B. J. & Murthy, M. Neural network organization for courtship-song feature detection in *Drosophila*. *Curr. Biol.* **32**, 3317–3333.e7 (2022). https://doi.org/10.1016/j.cub.2022.06.019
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
15. Gerstner, W., Kistler, W. M., Naud, R. & Paninski, L. *Neuronal Dynamics: From Single Neurons to Networks and Models of Cognition* (Cambridge Univ. Press, 2014). https://doi.org/10.1017/CBO9781107447615
16. Grytskyy, D., Tetzlaff, T., Diesmann, M. & Helias, M. A unified view on weakly correlated recurrent networks. *Front. Comput. Neurosci.* **7**, 131 (2013). https://doi.org/10.3389/fncom.2013.00131
17. Hahnloser, R. H. R., Sarpeshkar, R., Mahowald, M. A., Douglas, R. J. & Seung, H. S. Digital selection and analogue amplification coexist in a cortex-inspired silicon circuit. *Nature* **405**, 947–951 (2000). https://doi.org/10.1038/35016072
18. Haxby, J. V., Guntupalli, J. S., Connolly, A. C. et al. A common, high-dimensional model of the representational space in human ventral temporal cortex. *Neuron* **72**, 404–416 (2011). https://doi.org/10.1016/j.neuron.2011.08.026
19. Heinrich, L., Funke, J., Pape, C., Nunez-Iglesias, J. & Saalfeld, S. Synaptic cleft segmentation in non-isotropic volume electron microscopy of the complete *Drosophila* brain. In *Medical Image Computing and Computer Assisted Intervention – MICCAI 2018* (eds Frangi, A. F., Schnabel, J. A. et al.) 317–325 (Springer, 2018). https://doi.org/10.1007/978-3-030-00934-2_36
20. Kakaria, K. S. & de Bivort, B. L. Ring attractor dynamics emerge from a spiking model of the entire protocerebral bridge. *Front. Behav. Neurosci.* **11**, 8 (2017). https://doi.org/10.3389/fnbeh.2017.00008
21. Kohl, J., Ostrovsky, A. D., Frechter, S. & Jefferis, G. S. X. E. A bidirectional circuit switch reroutes pheromone signals in male and female brains. *Cell* **155**, 1610–1623 (2013). https://doi.org/10.1016/j.cell.2013.11.025
22. Lappalainen, J. K., Tschopp, F. D., Prakhya, S. et al. Connectome-constrained networks predict neural activity across the fly visual system. *Nature* **634**, 1132–1140 (2024). https://doi.org/10.1038/s41586-024-07939-3
23. Lin, A., Yang, R., Dorkenwald, S. et al. Network statistics of the whole-brain connectome of *Drosophila*. *Nature* **634**, 153–165 (2024). https://doi.org/10.1038/s41586-024-07968-y
24. Linneweber, G. A., Andriatsilavo, M., Dutta, S. B. et al. A neurodevelopmental origin of behavioral individuality in the *Drosophila* visual system. *Science* **367**, 1112–1119 (2020). https://doi.org/10.1126/science.aaw7182
25. Litwin-Kumar, A. & Turaga, S. C. Constraining computational models using electron microscopy wiring diagrams. *Curr. Opin. Neurobiol.* **58**, 94–100 (2019). https://doi.org/10.1016/j.conb.2019.07.007
26. Marin, E. C., Morris, B. J., Stürner, T. et al. Systematic annotation of a complete adult male *Drosophila* nerve cord connectome reveals principles of functional organisation. *eLife* reviewed preprint RP97766 (2024). https://doi.org/10.7554/eLife.97766.1
27. Matsliah, A., Yu, S.-C., Kruk, K. et al. Neuronal parts list and wiring diagram for a visual system. *Nature* **634**, 166–180 (2024). https://doi.org/10.1038/s41586-024-07981-1
28. Muñoz Arias, M. The cyborg fly: reflexes survive engineered actuators, coordination needs stand-ins. Preprint at https://arxiv.org/abs/2611.31644 (2026).
29. Ostojic, S. & Brunel, N. From spiking neuron models to linear-nonlinear models. *PLoS Comput. Biol.* **7**, e1001056 (2011). https://doi.org/10.1371/journal.pcbi.1001056
30. Pacheco, D. A., Thiberge, S. Y., Pnevmatikakis, E. et al. Auditory activity is diverse and widespread throughout the central brain of *Drosophila*. *Nat. Neurosci.* **24**, 93–104 (2021). https://doi.org/10.1038/s41593-020-00743-y
31. Pedigo, B. D., Powell, M., Bridgeford, E. W., Winding, M., Priebe, C. E. & Vogelstein, J. T. Generative network modeling reveals quantitative definitions of bilateral symmetry exhibited by a whole insect brain connectome. *eLife* **12**, e83739 (2023). https://doi.org/10.7554/eLife.83739
32. Peng, Z. & Li, Z. Cross-connectome transfer of a *Drosophila* spiking feeding model: proofreading stability, reconstruction shifts, and homolog calibration. Supporting dataset and code, release v7.1 (GitHub, 2026; unreviewed; manuscript not located). https://github.com/ParaRose/drosophila-feeding-model-data
33. Pospisil, D. A., Aragon, M. J., Dorkenwald, S. et al. The fly connectome reveals a path to the effectome. *Nature* **634**, 201–209 (2024). https://doi.org/10.1038/s41586-024-07982-0
34. Randi, F., Sharma, A. K., Dvali, S. et al. Neural signal propagation atlas of *Caenorhabditis elegans*. *Nature* **623**, 406–414 (2023). https://doi.org/10.1038/s41586-023-06683-4
35. Safaie, M., Chang, J. C., Park, J. et al. Preserved neural dynamics across animals performing similar behaviour. *Nature* **623**, 765–771 (2023). https://doi.org/10.1038/s41586-023-06714-0
36. Scheffer, L. K., Xu, C. S., Januszewski, M. et al. A connectome and analysis of the adult *Drosophila* central brain. *eLife* **9**, e57443 (2020). https://doi.org/10.7554/eLife.57443
37. Schlegel, P., Yin, Y., Bates, A. S. et al. Whole-brain annotation and multi-connectome cell typing of *Drosophila*. *Nature* **634**, 139–152 (2024). https://doi.org/10.1038/s41586-024-07686-5
38. Shiu, P. K., Sterne, G. R., Spiller, N. et al. A *Drosophila* computational brain model reveals sensorimotor processing. *Nature* **634**, 210–219 (2024). https://doi.org/10.1038/s41586-024-07763-9
39. Stimberg, M., Brette, R. & Goodman, D. F. M. Brian 2, an intuitive and efficient neural simulator. *eLife* **8**, e47314 (2019). https://doi.org/10.7554/eLife.47314
40. Takemura, S., Hayworth, K. J., Huang, G. B. et al. A connectome of the male *Drosophila* ventral nerve cord. *eLife* reviewed preprint RP97769 (2024). https://doi.org/10.7554/eLife.97769.1
41. Tobin, W. F., Wilson, R. I. & Lee, W.-C. A. Wiring variations that enable and constrain neural computation in a sensory microcircuit. *eLife* **6**, e24838 (2017). https://doi.org/10.7554/eLife.24838
42. Trousdale, J., Hu, Y., Shea-Brown, E. & Josić, K. Impact of network structure and cellular response on spike time correlations. *PLoS Comput. Biol.* **8**, e1002408 (2012). https://doi.org/10.1371/journal.pcbi.1002408
43. Wang, E. Y., Fahey, P. G., Ding, Z. et al. Foundation model of neural activity predicts response to new stimulus types. *Nature* **640**, 470–477 (2025). https://doi.org/10.1038/s41586-025-08829-y
44. Wilson, H. R. & Cowan, J. D. Excitatory and inhibitory interactions in localized populations of model neurons. *Biophys. J.* **12**, 1–24 (1972). https://doi.org/10.1016/S0006-3495(72)86068-5
45. Winding, M., Pedigo, B. D., Barnes, C. L. et al. The connectome of an insect brain. *Science* **379**, eadd9330 (2023). https://doi.org/10.1126/science.add9330
46. Witvliet, D., Mulcahy, B., Mitchell, J. K. et al. Connectomes across development reveal principles of brain maturation. *Nature* **596**, 257–261 (2021). https://doi.org/10.1038/s41586-021-03778-8
47. Yad, M. A. A. & Nabila, N. T. Reconstruction differences rival individual differences in the fly compass connectome and break trained circuit models. Preprint at https://arxiv.org/abs/2610.29205 (2026).
48. Yu, S.-C., Bae, J. A., Matsliah, A. et al. New synapse detection in the whole-brain connectome of *Drosophila*. Preprint at bioRxiv https://doi.org/10.1101/2025.07.11.664377 (2025).

## Supplementary Table 1: frozen analysis plans

Generated by `scripts/prereg_table.py` from the repository's git history. "Frozen in": the first commit in which the plan
says it is frozen. "First results": the first commit of a results document citing the plan. Where both are the same commit, "frozen
before it" means only that the plan was committed no later than its first result. The one plan without a
results document fixes predictions for a future experiment in flies.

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
| `analysis_plan_revision2_stats.md` | Analysis plan: revision 2, statistics (stream A2 of the campaign of 2026-12-09) | 60824ab | 2026-12-08 |  | revision2_stats_results.md (2026-12-08, 1a185e8) | yes |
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
map from 0.435–0.614 to 0.551–0.642 over the four directions; neither changes the comparison. With widened grids the activity-only
learners beat no correction in 28 of 40 learner, direction and size cases, by small amounts (counted from the
gain-over-no-correction verdicts in `results/learners/pair_*.json`: five learners, two data sizes, four directions).
Over channel sets in the widened-grid study, at the main study's data size, the wiring correction is ahead of the best
learned map by +0.136 to +0.173 (+0.137 to +0.178 at four times the data)
(`docs/learners_results.md`). When the best learned map is the global gain, as from male right to FlyWire right in the
main study and in all 16 model-class rows (Supplementary note 3), "beats the best learned map" is the same comparison
as "beats no correction", because a global gain cannot change a correlation.

## Supplementary note 2: the wiring controls in detail

**Other sides and permutations.** Given the wiring of the source connectome's other side mirrored into the frame, the
wiring correction scores 0.687 to 0.728; given the target's wiring with eligible non-sensory cell types permuted among
themselves, 0.298 to 0.357; given the target connectome's other side (no prediction made), 0.701 to 0.827, so part of
what it uses is specific to the connectome and part to the side (planned tests over channel sets; Figure 3a).

**Shuffled matches.** With cell-type matches shuffled within cell class and size bin, in 20 seeds, the shuffled
correction scores 0.306 to 0.339, below no correction, in every seed and direction (planned, held); the loss is graded,
and with 10 % of types shuffled it keeps 0.742 to 0.879 of the gain (Figure 4e). A relabelled wiring is a wrong wiring,
not a missing one, so the shuffle does not measure what coarse information alone would achieve.

**Coarse corrections.** *Input totals* scales each cell type's incoming weights in the source's wiring so that its
input per neuron equals the target's; *class-and-size blocks* rescales input summed over blocks of cell class, size bin
and frame half. Neither keeps half of the gain (planned, held): input totals keeps 0.239 to 0.383 of it and
class-and-size blocks -0.085 to 0.116. The prediction that the full wiring beats both in all four directions over
channel sets and single channels failed: from male left to FlyWire left it is ahead of input totals over channel sets
but not over single channels (p = 0.111). So how much input each cell type receives carries roughly a quarter to two
fifths of the gain, and wiring specific to cell types beyond that is shown in three of four directions.

**Reliable matches.** Restricted to the 2,524 cell types whose neuron counts agree within a factor 0.8 to 1.25 on both
sides, that receive at least 20 synapses per neuron, whose wiring agrees at or above the median and that are not
side-ambiguous, the wiring correction is ahead of no correction by +0.128 to +0.153 and of the best learned map by
+0.117 to +0.153, keeping 0.74 to 0.90 of the gain over all units; all three planned predictions held, and on the
remaining types the gain is larger.

**Units without direct input.** Restricted to cell types with no direct synapse from any stimulated group, the wiring
correction scores 0.611 to 0.843 against 0.156 to 0.317 and is ahead of no correction and the best learned map in all
four directions (planned, tests over channel sets, held; Figure 3b). Units two synapses away are not excluded; the
hop analysis of section 4 does that.

**The controls repeated for the reduction** (`docs/revision2_controls_results.md`, plan frozen before computing). The
target's wiring beats the source's other side and the restricted permutation, the true wiring beats every shuffle, each
coarse correction keeps less than half of the gain (input totals up to 0.47), the reliably matched types keep the
result, and the change score holds, in all four directions; across model classes, stimulus libraries, calibration, the
non-sensory channels and the synapse-detector pair the reduction's predictions held as well. One secondary prediction
failed: in the secondary synapse-detector comparison (Princeton build at scale 1, male CNS calibrated to it), the
reduction is ahead of the best learned map in only 2 of 4 directions.

**Linear versions.** Without the threshold, the best linear version (two drive computations) scores 0.799 to 0.856,
against 0.753 to 0.827 with three.

**Change score.** The wiring correction with no extra propagation passes scores 0.632 to 0.712 on the change, against
0.756 to 0.830 with them and 0.520 to 0.577 for the difference in summed input with no fitted parameter.

## Supplementary note 3: model classes, mismatched models, libraries, labels and metrics

Tests in this note are over single stimuli or channel sets, as each plan fixed, and p-values over single stimuli are
descriptive.

**Model classes.** With both connectomes rerun in three other classes of neuron model (heterogeneous cell types under
two schemes for drawing their parameters, conductance-based synapses, a rate network) and the predictor not told the
class, the wiring correction beats no correction and the main study's learned maps in all four directions in every
class (planned, held; Figure 5a). It scores 0.801 to 0.831 with cell-type parameters drawn at random and shared between
the connectomes, and 0.846 to 0.930 in a rate network (on the 15 of 26 channels that survived that class's pilot); as
predicted, it is lower with unmatched parameters than with matched ones in 4 of 4 directions. In all 16 class and
direction rows the best of the main study's learned maps is the global gain, which cannot change a correlation, so the
comparison with learned maps adds nothing beyond the comparison with no correction there.

**Mismatched models.** With only the male CNS's neuron parameters changed, the wiring correction still beats no
correction in all four directions. With the male threshold gap raised by 25 % it scores 0.853 to 0.917; with male
weights multiplied by 1.25 and a membrane time constant of 16 ms it falls to 0.639 to 0.733 against 0.429 to 0.518 for
no correction, and 41 and 26 of 180 stimuli trip the guard. Two of the three planned predictions of that study failed
in one variant each: that the score would be lower than in the matched study under the first variant, and that the
learned ridge map on known channels would stay above 0.9 under the second.

**Stimulus libraries, official files and side labels.** Five further stimulus libraries from the same channels with new
seeds gave the same result in five of five (planned; Figure 5d); they share channels, connectomes, model and
calibration with the original and are not independent confirmations. Rebuilt from the official files, which differ in
763 connections from the third-party build used first, the male CNS changed no spike count in any stimulus compared.
After 132 cell types whose input pattern matches FlyWire only with left and right exchanged (127 of them ascending
neurons) were relabelled, using wiring only, every analysis was rerun under a frozen plan; every planned outcome was
unchanged except one in the stimulation study (Supplementary note 6).

**Metrics.** Under Pearson correlation of log(1 + rate), and with the 20 or 100 loudest units removed, the wiring
correction is ahead of no correction and the best learned map in all four directions (Figure 5b); with the 100 loudest
units removed, only 32 to 51 stimuli per direction have a defined score. Under rank correlation over all units it is
behind no correction in one direction: 0.403 against 0.464 from FlyWire left to male left in the revision study
(0.397 against 0.464, -0.075, p = 2e-04, in the metrics study rerun with the same labels). Between the two
sides of FlyWire, without a prediction, the same happens from left to right (-0.090, p = 3e-11). 0.877 to 0.939 of the
units are zero in both the prediction and the target, and over the units that are non-zero in the prediction, the
source or the target, the wiring correction is ahead in all four directions (0.442 to 0.579 against 0.279 to 0.390;
descriptive). The reversal is consistent with an effect of the ties rather than of the prediction (descriptive). The planned median absolute log error
takes each predictor's median over units active in the prediction or in the target; learned maps give a small non-zero
value to almost every unit and so are scored mostly on units silent in the target. We found this only after the run,
so the failed verdict (0 of 4 against the best learned map) stands as the planned outcome; a corrected version on units
active in the target, post hoc, favours the wiring correction over both in 4 of 4.

## Supplementary note 4: driving non-sensory cell types

Driving 37 non-sensory cell types instead of sensory channels moves the input away from the periphery (planned). The
three planned predictions held in 4 of 4 directions, with a gain about a third as large: no correction scores 0.784 to
0.806 and the wiring correction 0.838 to 0.885. Forced firing of these neurons is not a physiological stimulus. The 37
driven types are a mix: about ten optic-lobe and visual projection types, eleven central-complex types, three
ascending neurons, two dopaminergic PAM types, an olfactory projection neuron type, a Kenyon cell type, and
lateral-horn and other types. The library is built by the same rule as the main study's from the central channels, and the model, calibration and
analysis are those of the main study: 204 stimuli
per instance, 2,107 and 2,127 units, and 203 or 204 stimuli analysed per direction (`docs/central_change_results.md`);
the smaller count per direction in `docs/central_results.md` is the number of distinct channel sets, the unit of its
planned tests, not of stimuli. The gain over the best learned map is +0.045
to +0.069, over the source's other side +0.042 to +0.061 and over the restricted permutation +0.128 to +0.207. On the
change score the wiring correction reaches 0.628 to 0.755 (ceiling 0.967 to 0.970) against 0.119 to 0.207 with the
source's other side, with specificity +0.465 to +0.487 of a possible +0.5, each over channel sets and over single
channels (32 to 33 channels). The reduction scores 0.834 to 0.853 on the whole response; the differences from the
wiring correction (+0.002 to +0.018) are not significant. On the change score, against the reduction referenced to the source activity,
the wiring correction holds in 0 of 4 directions. Purely excitatory types with at least five neurons per side are not a
random sample of non-sensory types, the pilot "selects for weak or local effects", as its plan said in advance, and the
higher uncorrected agreement here (0.784 to 0.806) was not tested as an explanation of the smaller gain.

## Supplementary note 5: the synapse-detector pair and the weight scale

With the Princeton build on the FlyWire side, the main result holds in all four directions (planned, held; Figure 6e).
The two hybrids of section 5 (each calibrated) overlap rather than add, and the wiring correction predicts each half of
the detector change in both directions on both sides (+0.011 to +0.069 over no correction, channel-level test).

Varying the male CNS scale from 0.5 to 2.0 times its calibrated value (planned), the wiring correction beats no
correction in all four directions from 0.5 to 1.4 times, also when it is not told the scale in use and the scale is
wrong by 15 or 20 %; its lead over the learned maps is the fragile part, and above the calibrated scale the male CNS
approaches the runaway state (45 and 23 of 180 stimuli excluded at 1.4 times; Figure 5c). With the male CNS calibrated
to the uncalibrated Princeton build, the wiring correction is ahead of no correction in all four directions but ahead
of the best learned map in only one (Figure 6f).

## Supplementary note 6: recorded sex differences and stimulation

**Recorded sex differences.** No published recording compares, in both sexes, any of the cell types the model predicts
to differ. Of five case checks planned against recordings in both sexes (`docs/sexdiff_cases_results.md`), four were not
testable in this model: song-detector neurons are not driven by Johnston's-organ input in either connectome, olfactory
drive ignites the model, and the visual descending neuron could not be tested because the visual channels are photoreceptors and its
reported input route (LC10) is not a channel. The fifth is a wiring
observation, not a test of the simulation: projection neurons of the cVA-sensing glomerulus DA1 give 24.57 to 27.06
calibrated synapses per receiving neuron to one lateral-horn cluster (aSP-f) in the male CNS and none in FlyWire, and 2.83 to
3.00 to another (aSP-g) in FlyWire against 0.00 to 0.50 in the male CNS. The planned verdict is "agrees" with the
bidirectional switch recorded by Kohl et al. (2013) if the cluster names map as the annotations say; we did not check
that mapping against the paper's full text, and under the reverse mapping the same numbers would read "disagrees". We
therefore treat it as unresolved, not as agreement.

**Stimulation.** A stimulation pattern chosen from the wiring difference did not reliably make one connectome respond more like
the other on the units that receive no drive, the primary outcome: agreement is 0.255 to 0.407 without stimulation and
changes by -0.013 to +0.019 with it (planned; descriptive). The prediction that it improves held in 1 of 4 directions
and that it beats all three controls in 2 of 4 (0 of 4 under the original male side labels).

## Supplementary note 7: olfactory ignition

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
