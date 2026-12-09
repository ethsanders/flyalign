# The claim, its evidence and what is missing (repository copy, 2026-12-01)

The live page is a private working page . This file is the copy to keep current from now
on; if the two disagree, this file wins. Numbers updated 2026-12-06 to the rerun with the male side labels of 127
ascending-neuron types exchanged (`docs/sidefix_results.md`); dated decision records below keep the numbers of their date.

## The claim

**Current claim (2026-12-08, by the framing rule of `docs/analysis_plan_revision.md`).** In the Shiu et al. model, a
threshold-linear cell-type reduction with two fitted parameters (plus one input gain), fitted on one connectome,
predicts the other connectome's response to held-out touch and taste channels as well as the same reduction fitted on
that connectome itself (transfer loss -0.015 to +0.012; scores 0.890 to 0.906 against 0.885 to 0.913). Run through the
first connectome's own wiring it scores 0.618 to 0.698 on the second, about no correction (0.633 to 0.696); the
second's wiring is ahead by +0.197 to +0.254 over channels in all four directions. The prediction is accurate one and
two synapses from the input and weak beyond; it gets the sign of changed units right for 0.964 to 1.000 and finds
0.600 to 0.750 of the top 20 changing units. Adding the source's simulated activity (W-diff) does not improve on it.
The synapse-detector part of the difference is mostly the strength of shared connections (share 0.869 to 1.002) rather
than which connections exist (0.505 to 0.559). Sources: `docs/revision_results.md`, `docs/edgesplit_results.md`. The
earlier claim below is kept as the record; its numbers remain correct.

**Earlier claim (2026-12-02).** When two fly connectomes (FlyWire, female; male CNS) are run through the same
whole-brain model, the difference between their wiring at the level of cell types predicts how their responses to
unseen stimuli differ. A two-parameter group-level forward model, fitted on one connectome and given the other's
wiring, predicts the other's activity on stimulus channels neither was fitted on (0.85 to 0.91 in median pattern
correlation, against 0.63 to 0.70 for assuming that matched cell types respond alike). The gain needs that
connectome's wiring: given the wiring of the source connectome's other side instead, it scores 0.687 to 0.728,
close to no correction from FlyWire left to male left (0.687 against 0.691) and above it in the other three
directions (a difference not tested), and the true target's wiring is ahead in all four. It holds for units
with no direct input from the stimulated neurons, in four classes of neuron model, and between the two halves of
each brain, and on five further stimulus libraries drawn from the same channels. Maps learned from the two
connectomes' paired activity gain little on stimuli they have not seen: with tuning grids widened until they stop
helping and predictions clipped to possible rates, the largest gain of any learned map over no correction is 0.017
(median over channel sets; 0.017 as the median of per-stimulus gains), at most 0.10 of what the wiring correction
gains, at the current and at four times the paired data. Stated as scores, the best learned map reaches a median of
0.66 to 0.74 where no correction gives 0.63 to 0.70 and the wiring correction 0.85 to 0.91, and the wiring
correction is at least 0.133 ahead of every learned map (`docs/learners_results.md`; these figures replace "at most
0.02" and "0.068", 2026-12-04). The first connectome's activity is not needed: the stimulus and the second
connectome's wiring predict as well.

Limits that belong next to it wherever it is stated: both brains are simulated; one pair of connectomes (with a
third, BANC, the result is mixed); touch and taste stimuli only (smell was tried and cannot be tested in this
model: `docs/modalities_olfactory_results.md`). The two connectomes differ in animal, sex, imaging
and reconstruction at once: proofreading stage is ruled out as the source of the difference
(`docs/recon_results.md`); synapse detection is part of it but not all of it (next paragraph); the rest cannot be
separated with the data that exist. (Wording changed 2026-12-02 from "animal" to "connectome" for that reason.)

Synapse detection (`docs/syndet_results.md`, plan frozen first, 2026-12-02). On the same FlyWire neurons, the
Buhmann synapses were replaced by the Princeton ones (76.9 million synapses against 54.5 million) and the build was
given the same weight calibration the male brain gets. Against the Buhmann build it scores 0.925 and 0.848 (left,
right) where the male brain scores 0.693 and 0.634: a detector change alone moves activity less than a change of
connectome (D1 held), but its shortfall is 0.29 and 0.41 of the between-connectome one, so it is not small. The
wiring correction also predicts what the detector change does (D3 held; gains +0.018 to +0.078). The main result
holds with the Princeton build on the FlyWire side (D4 held; W-diff 0.759 to 0.923 against 0.628 to 0.751
uncorrected, ahead of the best learned map in all four directions). **Without the weight calibration none of the
three holds:** the uncalibrated Princeton build against the Buhmann one scores 0.737 and 0.640, not distinguishable
from what the male brain scores (0.697 and 0.642), and W-diff then still beats no correction in all four directions
but beats the best learned map in one of four only (male left to FlyWire left, p = 0.006; p = 0.02, 0.4 and 0.02 in
the other three). So the weight
calibration is a necessary condition of the result, not a detail, and a difference in how many synapses a detector
finds is by itself enough to produce a between-connectome-sized difference in this model. How sharp that condition
is: next paragraph.

Weight scale (`docs/calib_results.md`, plan frozen first; read 2026-12-03). The male brain was simulated again with
its calibrated weight scale multiplied by 0.5, 0.7, 0.85, 1.2, 1.4 and 2.0. When the wiring model is given the scale
in use, the correction beats no correction in all four directions at every multiplier from 0.5 to 1.4 (C1 held;
gains over channel sets +0.096 to +0.327) and beats the best learned map in all four from 0.5 to 1.2. When it is not
given the scale, it still beats no correction in all four directions from 0.5 to 1.4 (C2, which asked this of 0.85
and 1.2 only, held; +0.087 to +0.225) and the best learned map from 0.5 to 1.2. At 1.4 the male brain trips the
ignition guard on 45 and 23 of 180 stimuli and the advantage over the best learned map is gone (two of four
directions when given the scale, none when not). At 2.0, 168 and 143 of 180 stimuli trip the guard and 12 to 37
stimuli per direction remain, below the plan's testability rule (at least 90 of 180 in every direction), so 2.0 is
not counted (analysed anyway: ahead of no correction in 2 of 4 directions when given the scale, 0 of 4 when not).
This is in line with the synapse-detection pair: the uncalibrated Princeton build runs at about 1.37
times the calibrated scale (1 / 0.7284), and the outcome there was the same in kind, ahead of no correction in four
directions and ahead of the best learned map in one. So the condition is wider than "exactly calibrated" and
narrower than "any scale": the gain over no correction holds from half to 1.4 times the calibrated scale; the
advantage over learned maps holds up to 1.2 times and is lost at 1.4; nothing holds once the model ignites.

Further stimulus libraries (`docs/replib_results.md`, plan frozen before the libraries were built; read
2026-12-03). The main study and its controls were repeated on five new libraries (new folds, mixtures and rates;
the same 25 channels, connectomes, model and calibration). In each of the five the wiring correction beats no
correction and the best learned map in all four directions (N1 held, 5 of 5), and the gain needs the target's
wiring: the true target beats the source's other side and the restricted permutation in all four directions (N2
held, 5 of 5). Over the six libraries, the original included: no correction 0.629 to 0.724; wiring correction 0.844
to 0.914; gain over no correction, over channel sets, +0.146 to +0.214; lead over the best learned map of the main
study's set +0.130 to +0.195; stimulus-only predictor 0.889 to 0.919. No deviation from the plan. What this shows
is that the result does not hang on the one library it was found on. The libraries share everything but the folds,
mixtures and rates, so they are not independent confirmations.

Learned maps with widened grids and clipped predictions (`docs/learners_results.md`, plan frozen first after a dry
run on shuffled targets; read 2026-12-03; answers finding 7 of the audit). Five activity-only learners (gain per
unit, ridge, reduced-rank ridge, kernel ridge, a multilayer perceptron) and the wiring-masked hybrid were refitted
on the main study's simulations at the current and at four times the paired data, with predictions clipped to 0 to
454.5 Hz and each grid widened while its edge still gained more than 0.001 in the inner cross-validation. The
analysis first reproduced the earlier numbers to four decimals. All four predictions held: the wiring correction
beats the best activity-only learned map of any variant in all four directions at the current size (L1; +0.136 to +0.173 over
channel sets) and at four times the data (L2; +0.137 to +0.178); no activity-only learned map gains a quarter of
what the wiring correction gains (L3; the largest is 0.10 of it, +0.017 against +0.163, ridge with the widened
grid at the current size, male left to FlyWire left); and the wiring correction beats the hybrid (L4). Every
search ended inside its grid, on a plateau or at a bound. Checked in the result files: the wiring correction is
ahead of every learned variant in every direction at both sizes (152 comparisons, smallest lead +0.133), and the
widened activity-only learners do beat no correction in 28 of 40 learner-direction-size cases, by these small
amounts. Clipping matters for the main study's own ridge (0.435 to 0.614 unclipped, 0.551 to 0.642 clipped), which
still stays below no correction. Limits as the results document gives them: six learners; widening shows these
learners were not held back by their grids, not that no learned map could do better; "best" is picked by test
score, which favours the learned maps. The five further libraries above were analysed with the main study's
learners, not the widened ones.

Predicted change against simulated change (`docs/change_results.md`, plan frozen first after three dry runs;
2026-12-04). Until this analysis every score was a correlation with the target's whole response. Here the source's
activity is regressed out of both the predicted change and the target's activity (a partial correlation given the
source); the plain correlation with target minus source was dropped before freezing because a predictor that only
moves every unit towards zero scored 0.63 to 0.77 on it in the dry run. A comparison had to hold over channel sets
and over single channels. C1, C2 and C3 held in 4 of 4 directions: W-diff's predicted change scores 0.756 to 0.830
(ceiling 0.971 to 0.977); with the wiring of the source's other side 0.151 to 0.389; scored against the target's
responses to other stimuli 0.202 to 0.213. Descriptive rows: learned maps with frozen grids 0.090 to 0.259; the
difference in summed input with no fitted parameter 0.520 to 0.577; W-diff with no extra passes 0.632 to 0.712; the
stimulus-only change 0.672 to 0.751, with W-diff ahead in 2 of 4 directions. So "wiring differences predict activity
differences" now rests on a test of the difference itself, and the same test shows that the source's simulated
activity is not needed and that much of the predicted change is a one-step difference in summed input.

Central cell types as stimulus channels (`docs/central_results.md`, `docs/central_change_results.md`, plan frozen
before the types were drawn; 2026-12-04). 241 eligible excitatory central types, 40 drawn by fixed seed, 37 survived
the pilot. Z0, Z1 and Z2 held in 4 of 4 directions: no correction 0.784 to 0.806, W-diff 0.838 to 0.885 (gain
+0.047 to +0.071 over channel sets, +0.045 to +0.069 over the best learned map); the gain needs the target's wiring;
change score 0.628 to 0.755 against 0.119 to 0.207 with the source's other side wiring, specific to the stimulus.
So the result is not confined to sensory input, but the gain is about a third of that under sensory drive because
the uncorrected agreement is higher, and the stimulus-only predictor again does as well as W-diff on the whole
response (0 of 4). Forced firing of central types is not a physiological stimulus.

Coarse corrections (`docs/coarse_results.md`, plan frozen first after a dry run; 2026-12-04). Two corrections that
give W-diff the source's wiring rescaled with coarse quantities of the target. **G1 did not hold; G2 held.** Neither
keeps half of the gain: input totals per cell type keeps 0.239 to 0.383 (scores 0.711 to 0.784), class-and-size
blocks -0.085 to 0.116 (0.642 to 0.737). The full correction beats blocks in 4 of 4 directions and input totals in 3
of 4; in male left to FlyWire left it is ahead by +0.102 over channel sets but +0.031 with p = 0.111 over single
channels. On the change score it is ahead of both in 4 of 4. Consequence for the claim, decided 2026-12-04 under
the delegated wording: the paper says that part of the gain (about a quarter to two fifths) is how much input each
cell type receives, and that the cell-type-specific wiring beyond that is shown in 3 of 4 directions on the whole
response and 4 of 4 on the change. Correction, 2026-12-06: keeping the title went against the frozen plan, which says that if
G1 fails the title's "cell-type wiring differences" is not supported beyond that coarse correction "and is
reworded". The plan is followed: the title becomes "Wiring differences predict simulated activity differences
between two fly connectomes", and the text says that how much input each cell type receives carries part of the
gain.

Shuffled cell-type matches (`docs/shuffle_results.md`, plan frozen first after a dry run; 2026-12-04). The target
wiring given to the correction had its eligible cell types relabelled by a permutation, 20 seeds at each of three
levels: all 6,949 eligible types among themselves; only within FlyWire cell class; only within cell class and size
bin. The check that seed 11 reproduces the controls study's permutation passed. H1 held: the true target beats the
shuffled one in all four directions in 20 of 20 seeds at every level. H2 held: even the strictest shuffle keeps none
of the gain; it scores 0.306 to 0.339 (median over seeds) against 0.633 to 0.696 for no correction and 0.846 to
0.910 for the true wiring, and beats no correction in 0 of 20 seeds in every direction. Breaking a fraction of the
matches lowers the score gradually: 0.812 to 0.871 with 10 % of types shuffled, 0.740 to 0.787 with 25 %, 0.632 to
0.647 with 50 %. So, unlike the normalisation of Peng and Li, where shuffled matches kept much of the effect, this
correction depends on which cell type is which, beyond class and size. Two cautions: the dry run showed that the
true wiring can beat a shuffled one for reasons unrelated to the stimulus, so H1 alone is weak; and a relabelled
wiring is wrong wiring, so that it does worse than no correction is expected. The informative facts are that class
and size carry none of the gain and that the loss is graded.

Why this wording: Ethan handed the choice to this session on 2026-12-02 (to choose the wording the evidence best supports). The controls study (`docs/controls_results.md`) showed that a predictor which never sees the first
animal's activity does as well as the wiring correction, so "translating activity between brains" is not what the
evidence shows; and the full read of prior work (`docs/related_work_closest.md`) showed that a wiring-derived
correction between connectomes is not new in itself. What the evidence supports, with controls that could have
failed, is the statement above. It is the old "safe" version, now with its evidence. The word "translation" in older
documents is to be read with this limit; new text does not use it for this result.

**Earlier working claim (medium, wording corrected 2026-12-01; Ethan's decision; superseded 2026-12-02).** When two fly brains are run through the
same whole-brain model, a map learned from their paired activity translates the stimuli it was trained on and any
difference that is the same for every stimulus; on stimuli it has not seen it gains little (at most 0.02 in median
pattern correlation over no correction, with up to four times the paired data). A correction computed from the two
wiring diagrams, using no activity from the target brain, also translates stimulus-specific differences on stimuli
the pair never shared (a gain of 0.16 to 0.23 there). This holds between a female and a male brain and between the
two halves of each.

**Strong (not supported, do not use).** "Wiring is enough to translate neural activity between individuals." Both
brains are simulated; nothing here touches recorded activity.

**Ethan's decisions (2026-12-01).**
1. Work toward the medium claim, provisionally: it stands only if (a) the rerun from the official male files holds
   and (b) stronger learned baselines still fail on new channels; if (b) fails, fall back to the safe version and
   tell him.
2. Condition (a) is met (`docs/official_rerun_results.md`: R1 and R2 held).
3. Condition (b) was not met as the frozen plan defined it (`docs/baselines_results.md`): learned maps tuned by
   leaving channel folds out do beat no correction on new channels, by at most 0.019, and one planned comparison
   failed through a numerically defective MLP. The wiring correction is at least 0.147 ahead of every learned map at
   every training size (corrected 2026-12-03: this line used to give "0.147 to 0.23"; 0.23 is the gain over no
   correction, not the lead over learned maps, which against the best learner is +0.150 to +0.216). With widened
   grids and clipped predictions (`docs/learners_results.md`, 2026-12-03) the largest learned gain is 0.033 and the
   smallest lead 0.135; the wording at the top uses those. He was told, and decided: **"Keep medium, corrected"**. The medium claim stays, with the
   statement about learned maps replaced by what was measured (the wording above). "Learned translation does not
   generalise" is not to be written anywhere.

**Safe (fallback), with the same correction.** In the Shiu et al. model, wiring differences at the level of cell
types account for most of the difference between two brains' responses to new stimuli, and maps learned from paired
activity gain little on stimulus channels they were not fitted on.

**Target beyond medium, to be earned digitally.** If the result survives a model-class test (rate model,
conductance-based model, randomised per-cell-type parameters) and a second pair of animals, the claim becomes:
"Across connectome-constrained models and several fly brains, wiring-derived translation generalises to unseen
stimuli far better than translation learned from paired activity, which gains little there." (Ethan's wording of
2026-12-01 ended "where learned translation does not"; corrected in line with decision 3.) If it fails the
model-class test, that is said plainly and the claim stays model-specific.

**Off the table.** Any claim about real individuals: no pair of animals has both a connectome and recorded activity.

## Evidence (numbers are in the named documents, generated from result files)

| Result | Where | Status |
|---|---|---|
| Simulator identical to Brian2, spike for spike | `docs/phase0_report.md` | tested |
| Left/right halves of FlyWire differ; learned ladder; wiring predictor | `docs/ladder_results.md`, `docs/wiring_results.md` | planned |
| Stress tests, synthetic individuals, first stimulation rung (one direction) | `docs/stress_stim_results.md` | planned; stimulation dose not robust; **the stimulation gain there was read on all units and is probably the driven cells themselves (see `docs/xstim_results.md`)** |
| Two animals, new channels: 0.63-0.70 uncorrected, 0.44-0.61 learned, 0.85-0.91 wiring (relabelled: `docs/controls_results.md`, `docs/learners_results.md`) | `docs/official_rerun_results.md` (supersedes `docs/crossanimal_results.md`; numbers identical) | planned, all five predictions held; confirmed on the male brain built from the official files |
| Size versus pattern (60-87 % pattern, relabelled) | `results/crossanimal_official/exploratory.json` | exploratory |
| Matching errors: on 2,524 high-confidence types W-diff still beats no correction (+0.128 to +0.153) and the best learned map in 4 of 4 directions, keeping 0.74-0.90 of the gain | `docs/matching_results.md` | planned; MT1-MT3 held |
| Model mismatch: wiring still beats no correction; 0.64-0.73 under the harsher variant | `results/crossanimal_official_mismatch_A/results.json`, `results/crossanimal_official_mismatch_B/results.json` (relabelled; original-label values in `docs/official_rerun_results.md`) | planned; two of three predictions failed in one variant each |
| Stronger learned baselines, learning curve: learned maps gain at most 0.015 on new channels, wiring 0.15 to 0.21; two of four predictions failed | `docs/baselines_results.md` | planned; B1 (formally, through a defective MLP) and B2 failed, B3 and B4 held |
| Metric check: W-diff better than r0 and than every learned map under log-rate correlation (0.71-0.78 against 0.54-0.59 and 0.55-0.60) and with the 20 or 100 loudest units removed; under rank correlation better than r0 in 3 of 4 directions | `docs/metrics_results.md` | planned; Q1 failed in one direction under the rank metric; the planned log-error metric was ill-defined (a corrected one, post hoc, favours W-diff 4 of 4) |
| Stimulation across animals: no improvement on cells that receive no drive; on all cells the gain is the driven cells themselves and a wrong-wiring control gains almost as much | `docs/xstim_results.md` | planned; **negative**: X1 held in 1 of 4 directions, X2 in 2 (0 of 4 under the original side labels; it holds where the controls lose more) |
| Three animals (FlyWire, male, BANC): not testable, BANC ignites under the calibrated weights and 4 of 14 channels survive the pilot | `docs/threeanimal_results.md` | planned; no translation analysed; the female-to-female pair is open |
| Three animals, second attempt (transmitter signs by cell type taken from FlyWire, a rule chosen by the pilot from a list fixed in advance; 13 channels, 156 stimuli): FlyWire-male W-diff 0.769-0.901 against r0 0.523-0.626; FlyWire-BANC W-diff 0.364-0.781 against r0 0.349-0.381; male-BANC W-diff 0.282-0.601 against r0 0.306-0.369 | `docs/threeanimal2_results.md` | planned; all three pairs testable. FlyWire-male: T1 to T3 held in 4 of 4 directions, so the main result holds on a second stimulus set and under harmonised signs. **Pairs with BANC: not shown.** T1 (beats no correction) held in 4 of 4 and 3 of 4 directions, T2 (beats the best learned map) in 2 of 4 and 2 of 4, T3 everywhere. By the plan's rule the result is not shown in a second pair of animals and the claim stays with one pair. Post hoc, not planned: every failed primary direction involves BANC's right side, whose instance fires 6.58 million spikes over the library against 3.96 million on the left, and BANC's two sides agree with each other far less (r0 0.395 to 0.406) than FlyWire's or the male brain's (0.736-0.795) |
| Model-class test: under heterogeneous cell-type parameters (matched and unmatched between the animals), conductance-based synapses and a rate network, W-diff beats no correction and the main study's learned maps on new channels in 4 of 4 directions in every class (W-diff 0.801-0.831, 0.702-0.788, 0.875-0.927, 0.846-0.930; rate network on 15 of 26 channels) | `docs/modelclass_results.md` | planned, MC1 to MC3 held in all four classes; one deviation (analyses run twice after my own error, results identical byte for byte); the learners tuned by channel folds (`docs/baselines_results.md`) were not run in these classes |
| Recorded activity, antennal lobe (the only analysis on recordings): over 17 glomeruli, wiring spread between the three connectomes against recorded spread between 69 flies (Churgin et al. 2025): Spearman 0.352, one-sided p 0.083 | `docs/recorded_al_results.md` | planned as a low-power secondary analysis; **P1 did not hold; no relation detected, uninformative at this power**; of four secondary variants one is positive (total synapses, 0.494, p 0.023) and one negative (left against right, -0.486), none a substitute; the claim is unchanged |
| GPU simulator equals the NumPy reference on an H200 | `results/validate_gpu/` (pilot, four instances), `results/gpu_check_prebuilt/` (whole library, main study and both mismatch variants: 1,010 stimuli, 0 differ) | validated |
| Rerun from the official male files: no spike count changed, calibration scalar unchanged, all verdicts unchanged | `docs/official_rerun_results.md` | planned, both predictions (R1, R2) held |
| Five further stimulus libraries (same channels; new folds, mixtures, rates): W-diff 0.844 to 0.914 against r0 0.629 to 0.724; beats r0 and the best learned map in 4 of 4 directions in every library; needs the target's wiring in every library | `docs/replib_results.md` | planned, N1 and N2 held in 5 of 5 libraries; no deviation |
| Learned maps with widened grids and clipped predictions, current and fourfold data: largest learned gain over no correction +0.017 (0.10 of W-diff's gain); W-diff ahead of the best learned map by +0.136 to +0.173 and +0.137 to +0.178 | `docs/learners_results.md` | planned, L1 to L4 held; earlier numbers reproduced first; no deviation |

## Referee objections

1. One brain, left against right: answered by the two-animal study.
2. Circularity (same model generates and corrects): open, the most serious. Bounded by the mismatch test, not removed.
   A full answer needs recorded activity from two animals.
3. Reconstruction differences, not individuality (arXiv 2610.29205): partly answered. Proofreading stage is ruled
   out (`docs/recon_results.md`, 2026-12-02: FlyWire v630 against v783 agree at 0.993 and 0.992, the trial-to-trial
   ceiling, where the male brain against v783 gives 0.709 and 0.659 on the same units and stimuli; R1 held). Synapse
   detection (`docs/syndet_results.md`, 2026-12-02): with the weight calibration, a change of detector on the same
   neurons gives 0.925 and 0.848 where the male brain gives 0.693 and 0.634, and the main result holds with either
   detector (D1, D3, D4 held); without the calibration a change of detector is as large as the between-connectome
   difference. So the objection is answered only under the calibration rule, and the paper says so. Imaging,
   segmentation, animal and sex remain inseparable.
4. Ridge is a weak learned baseline: answered, and the answer changes the wording (`docs/baselines_results.md`).
   Five learners tuned by leaving channel folds out, at a quarter to four times the paired data: two of them (ridge,
   kernel ridge) beat no correction on new channels in three or more directions, by at most 0.015; the wiring
   correction is at least 0.130 ahead of every one of them (the closest is the planned MLP with its preprocessing
   defect, p = 0.09; the next, ridge, is 0.136 behind), and +0.143 to +0.209 ahead of the best at the current and
   fourfold data size (corrected 2026-12-03 from "0.147 to 0.23"). A wiring-masked learned map does not close the gap either. The audit's follow-up objection,
   that those learners sat at the edge of their grids and that ridge predictions were not clipped, is answered by
   `docs/learners_results.md` (2026-12-03, L1 to L4 held): with grids widened until they stop helping and
   predictions clipped, the largest learned gain is 0.017 and the wiring correction is at least 0.133 ahead of
   every learned variant. Still open: six learners on 25 channels is not "no learned map can".
5. "The other animal just has fewer sensory neurons": answered only by an exploratory analysis; make it planned.
6. Calibration scalar: rule-based, one number. Sensitivity curve done (`docs/calib_results.md`, read 2026-12-03):
   C1 and C2 held; the weight-scale paragraph at the top says where the result stops holding (the advantage over
   learned maps at 1.4 times the calibrated scale; 2.0 times is not testable under the plan's rule).
7. Narrow stimulus set (25 touch and taste channels): true, and it stays. Within those channels the result does
   not depend on the library: five further libraries all held (`docs/replib_results.md`). Smell was tried under a frozen plan and
   is not testable in this model (`docs/modalities_olfactory_results.md`, 2026-12-03): 50 of 51 odour channels trip
   the ignition guard at the pilot rate in at least one of the four instances, in both connectomes. This is the
   runaway state of philshiu/Drosophila_brain_model issue 11, already seen in this project's first study; the male
   CNS shows it too. Exploratory checks: at no rate from 6.25 to 100 Hz is there a graded downstream response
   (a channel either does next to nothing or trips the guard), and with the guard ten times higher the activity
   stays bounded in one state of about 8,000 neurons (medians 8,375 and 7,875) whichever channel is driven. Vision
   has 3 shared channels and is untested.
8. Correlation rewards a few loud units: largely answered (`docs/metrics_results.md`). The agreement between two animals
   is indeed carried by few units (about 50 of some 2,000 analysed units are active per stimulus; without the 100
   loudest, r0 is 0.18 in one direction), but the wiring correction stays ahead of no correction and of every learned
   map under log-rate correlation and with the 20 or 100 loudest units removed, in all four directions. Under rank
   correlation it is ahead of no correction in three of four directions and behind in one. The claim should name the
   metric.
9. Cell-type matching taken on trust: true.
10. Male data from a third-party copy: answered. 763 connections differed; the study was rerun from the official
    files and nothing changed, because for these touch and taste stimuli the corrected connections either have
    silent presynaptic neurons or end on stimulated sensory neurons (`docs/official_rerun_results.md`). This is a
    statement about these 25 channels: most corrected connections are in the optic lobe and would matter for vision.

## Prior work

`docs/related_work.md` (2026-12-01) is a one-session review, about 60 searches and 55 page reads, every entry tagged
read, summary or unverified. It was written by a parallel agent and has not been checked line by line; treat its
statements as leads until the papers are read. What it changes here:

- **Novelty, as far as the search reached:** nothing was found that translates activity between connectome models on
  held-out stimuli, or that tests learned paired-activity maps against a wiring-derived correction.
- **Do not claim to be first to simulate two connectomes in one model.** Several public repositories run male and
  female Shiu-type models side by side.
- **Closest work to read in full before any submission:** Yad and Nabila (arXiv 2610.29205; trained compass-circuit
  models moved between four connectomes fail without retraining), Munoz Arias (arXiv 2611.31644; the same LIF model on
  BANC and the male CNS, compared at outcome level), and an unreviewed repository by Peng and Li on cross-connectome
  transfer of a feeding model with wiring-only baselines, whose manuscript could not be found. The last one is the
  overlap risk.
- **Framing:** the learned-map result has a known human analogue (hyperalignment fitted on a narrow stimulus set does
  not carry to other stimuli; Haxby et al. 2011), so it should be presented as a narrow-training-set effect, not as a
  surprise. The wiring result has analogues to cite (Tobin et al. 2017; Churgin et al. 2025).
- **Wording:** say "connectome datasets" or "reconstructed brains" where the text now says "individuals" or "brains";
  the pairs differ by animal, sex, imaging and reconstruction at once. The claim sentence should say that both brains
  share one known neuron model.
- **Corrections to earlier notes:** Berg et al. 2026 (male CNS) is in Cell, not Nature. Okuno et al. (eLife 107990)
  was retitled and no longer claims inter-individual variability.

### Earlier notes (two searches, kept for the record)

- Shiu et al. 2024 (the model). philshiu/Drosophila_brain_model issue 11 reports the brain-wide "ignition" state first.
- arXiv 2610.29205, Yad and Nabila: networks trained on one compass-circuit connectome fail on every other; synapse
  detection differences within one fly are more than half the smallest between-fly difference.
- arXiv 2611.31644, "The cyborg fly": Shiu-type model on two connectomes with a per-dataset synapse weight chosen by
  an activity criterion (0.18 mV for the male CNS; our wiring-only rule gives 0.275 x 0.558 = 0.154 mV).
- Several public repositories simulate the male CNS and FlyWire side by side. None found that tests translation of
  activity between them on held-out stimuli.
- Berg et al. 2026 (male CNS), Schlegel et al. 2024 (FlyWire annotations and cell typing).

## Contact with recorded activity, 2026-12-02 (`docs/pacheco_results.md`; plan frozen first)

A check of the model, not of the claim (no recorded fly has wiring). The model, driven through the sound-receptor
neurons of Johnston's organ on both sides, was compared by neuropil with the auditory regions recorded by Pacheco et
al. 2021 in 33 flies.
- **P1 did not hold**: recorded and model "where" correlate across 36 neuropils (Spearman +0.514), but controlling
  for neuropil size the partial correlation is +0.366 with one-sided p = 0.015, short of the 0.01 fixed in the plan.
- P2 did not hold: the simulation is not shown to add to counting synaptic steps (+0.212, p = 0.11).
- The variability comparison did not hold (V1 -0.580, V2 -0.641, 12 neuropils): no sign that the model's difference
  between the two connectomes follows the recorded variability between flies.
- Descriptive: the model's response is confined to a few hundred neurons (491 of 138,639 in FlyWire fire at 1 Hz or
  more) in AMMC, WED and SAD, while the recordings show auditory regions across most of the brain, including
  neuropils where the model is silent (antennal lobe, lateral horn, mushroom body).
- Meaning: at neuropil level these recordings do not support the model's placement of sound-driven activity beyond
  what size and the first synaptic steps explain. The claim is about simulations and stays so; this is a stated limit
  on reading it as being about brains.

## Still missing, in priority order (Ethan's order of 2026-12-01; the full list is in the project's internal notes)

1. ~~Rerun from the official male files.~~ Done 2026-12-01, `docs/official_rerun_results.md`. Condition (a) of the
   decision is met.
2. ~~Model-class test.~~ Done 2026-12-01, `docs/modelclass_results.md`: held in all four classes. The model-class
   half of the target claim is met for point-neuron models on the same wiring and sign rule; the "several fly
   brains" half is not (item 4).
3. ~~Stronger learned baselines and a learning curve.~~ Done 2026-12-01, `docs/baselines_results.md`. Condition (b)
   was not met as defined; Ethan decided to keep the medium claim with the wording corrected (decision 3 above).
4. More animals. Done as far as the public data allow, 2026-12-01: BANC loads as a `Brain`; first attempt not
   testable (`docs/threeanimal_results.md`); second attempt testable and **not passed** in the pairs with BANC
   (`docs/threeanimal2_results.md`). The "several fly brains" half of the target claim is not met; the claim stays
   with one pair of animals. Whether to try BANC a third time (new plan, for example treating its two sides
   separately) or to stop here is Ethan's decision.
   Correction, 2026-12-02 (post hoc, `docs/threeanimal2_sensory_results.md`): an audit found that my analysis grouped
   sensory neurons by exact cell type while stimulating them by channel name, which handicapped the wiring correction
   in pairs with BANC. With that corrected the wiring correction rises in the affected directions (for example
   FlyWire left to BANC left 0.364 to 0.521) and beats no correction in 4 of 4 directions in both pairs with BANC,
   but still beats the best learned map in only 2 of 4 in each. The negative result stands.
5. Stimulation across animals, both directions, dose rule fixed beforehand, read out from unstimulated cells only.
6. Literature task: public fly calcium-imaging datasets recorded across individuals, and whether any can test the
   model's predicted between-brain variability. Report what exists before proposing an analysis.
7. Reconstruction-only pair (FlyWire v630 against v783). Note 2026-12-02 from the full read of prior work
   (`docs/related_work_closest.md`): these two differ in proofreading only; the large reconstruction effect reported
   elsewhere comes from the synapse detector, so a pair of synapse tables on the same neurons is the stronger test.
   Done 2026-12-02 (`docs/recon_results.md`): R1 held, the two proofreading states are at the ceiling. The
   synapse-detection pair (Buhmann against Princeton synapses on the v783 neurons) is done too
   (`docs/syndet_results.md`): primary D1, D3 and D4 held; the uncalibrated secondary analysis did not.
8. Robustness: calibration sensitivity, log-rate metric, size versus pattern as a planned analysis, more mismatch
   variants chosen before running, smell and vision stimuli. State on 2026-12-04: calibration sensitivity done
   (`docs/calib_results.md`); log-rate metric done (`docs/metrics_results.md`); smell done, not testable
   (`docs/modalities_olfactory_results.md`); five further libraries done (`docs/replib_results.md`); learned maps
   with widened grids done (`docs/learners_results.md`). Open: size versus pattern as a planned analysis, further
   mismatch variants, vision (3 shared channels).
9. ~~Literature review~~ first pass done (`docs/related_work.md`); the three closest works read in full 2026-12-02
   (`docs/related_work_closest.md`, by a parallel agent, not checked line by line): none pre-empts the result, but a
   wiring-derived correction between connectomes is not new in itself (Peng and Li). Then a fly neuroscientist
   reader (Ethan said to leave this for later).

## Audit of 2026-12-02: what the evidence above does not yet show

**Controls study, run 2026-12-02 under `docs/analysis_plan_controls.md` (frozen first); `docs/controls_results.md`.**
All tests over distinct channel sets, four primary directions, official-rerun simulations.
- Held: the headline at channel-set level (W-diff minus r0 +0.155 to +0.195; minus the best learned map +0.145 to
  +0.195). Held: the gain needs the target animal's wiring (given the source's other side instead, W-diff scores
  0.687 to 0.728 against r0 0.633 to 0.696, above r0 in three directions, a difference not tested; given a permuted target, 0.298 to 0.357). Held: the forward prediction needs the target's
  wiring. Held: units with no direct input from stimulated groups (W-diff 0.611 to 0.843 against r0 0.156 to 0.317).
  The gain is not tied to unequal numbers of stimulated neurons.
- **Did not hold in the result's favour: W-diff does not beat a predictor that sees only the stimulus and the
  target's wiring** (S-forward 0.890 to 0.906; W-diff 0.846 to 0.910; difference -0.025 to -0.000 over channel
  sets). The source animal's activity adds nothing measurable beyond the stimulus.
- By the plan: the documents may not say that the source's activity is what is translated. Supported: the wiring
  difference between the two connectomes predicts the difference in simulated activity on unseen stimuli, through a
  two-parameter group-level forward model fitted on the other animal, and no map learned from activity does.
  **Which wording the claim takes is Ethan's decision (pending).** Until then, "translation" in the text above and
  in the other documents is to be read with this limit.

What prompted it: an independent read of the analysis code (`docs/audit_2026-12-02.md`) found no leakage, and these
gaps:

- The "same wiring" and "permuted types" controls cannot fail (the first returns r0 by construction). Predictions P4
  and T3 "held" say little. Whether the gain needs the right animal's wiring is untested.
- A predictor that uses only the stimulus and the target's wiring has not been run. If it matches the wiring
  correction, the result is "wiring predicts activity in this model" and not "activity translates between brains".
  Which of the two the claim may say is Ethan's decision once the number exists.
- The same channel stimulates different numbers of neurons in the two animals, and only the wiring correction is
  told. How much of the gain that is has not been measured as a planned analysis.
- The stimulus-level p-values count rate variants of the same channel set as independent. The channel-level test in
  the result files is the one to lead with.
