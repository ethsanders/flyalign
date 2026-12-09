# Analysis plan: a second female-male pair, the ventral nerve cords of the male CNS and BANC (stream C)

**FROZEN 2026-12-08**, after the testability pilot described below and before any mixture simulation or any
translation analysis in the nerve cords. Campaign rules: `docs/campaign_2026-12-09.md`. Results will go to
`docs/vnc_results.md`, written by `scripts/vnc_report.py` from `results/vnc/`.

## Question

The paper's result rests on one pair of connectomes (FlyWire brain, female; male CNS brain). The one attempt to
repeat it with a third connectome, BANC's brain, did not pass, and under the wiring-only calibration BANC's brain ran
away for most stimuli. Both the male CNS and BANC also contain a nerve cord. Does the result repeat in this second
female-male pair, in a different part of the nervous system: does the cell-type reduction, fitted on one nerve cord,
transfer to the other; does the other cord's wiring make its prediction right; does the wiring correction beat no
correction and learned maps on held-out channels? Sex, individual and reconstruction remain confounded, as in the
brain pair. The pair shares one dataset (the male CNS) with the brain pair, so it is a second pair of cords, not an
independent pair of animals for the male side.

## Data and builds (fixed; code in `src/flyalign/brains.py`, `scripts/vnc_common.py`)

- **Male CNS v1.0 nerve cord**, official flat files (minconf 0.5; the files of the main study): annotated bodies whose
  superclass starts with `vnc` or contains `ascending` or `descending` (`Brain.malecns_vnc_official`). Descending
  neurons are kept without their brain inputs, as the brain builds keep ascending neurons without their cord inputs.
- **BANC v888 nerve cord**, the compiled tables of the earlier BANC studies (SHA-256 equal to those recorded there):
  neurons (not glia, trachea, not_a_neuron) with region `ventral_nerve_cord` or a super_class containing `ascending`
  or `descending` (`Brain.banc_vnc`); integer synapse counts as published, autapses dropped, no minimum count.
- **Signs, the project rule:** GABA, glutamate and histamine inhibitory, everything else (and no prediction)
  excitatory; male consensus transmitter, BANC predicted transmitter, each dataset's own, as in the brain builds. No
  sign harmonisation (the second three-animal plan's `sign` rule takes signs from FlyWire, which has no nerve cord).
- **Cell types, matched by name:** the MANC-matched type where the dataset gives one (male `mancType`, BANC
  `manc_cell_type` unless it begins `auto:`), else the dataset's own type (`type`, `cell_type`): the nerve-cord
  counterpart of the brain builds' FlyWire-matched type. Sides: male soma side, else root side; BANC `side`. No side
  relabelling (the side-flip lists were derived for brain builds against FlyWire).
- **Calibration, the project wiring-only rule (`Brain.calibrate_to`):** FlyWire has no nerve cord. The male cord takes
  the male CNS's scalar against FlyWire computed by the main study's rule on the brain (one synapse detector per
  dataset); BANC's cord is calibrated to the male cord by the same rule over shared nerve-cord types and multiplied by
  the male scalar.
- **Channels:** sensory cell types with at least 5 neurons per side in both cords, male CNS class mechanosensory (any)
  or gustatory, majority male entry nerve a leg nerve (ProLN, MesoLN, MetaLN), the wing nerve (ADMN) or the haltere
  nerve (DMetaN); names containing `unclear` or ending in `xx` (placeholders for unassigned neurons) excluded. A
  channel is a cell type, stimulated by the same name in both cords.

## What was seen before freezing (testability only)

All of this is in `results/vnc/` (annotations, wiring and the single-channel pilot; no mixture has been simulated and
no translation, learned map or reduction has been computed in either cord).

- **Annotation inspection** (`scripts/vnc_inspect.py`, `scripts/vnc_inspect_types.py`, exploratory): the column
  choices above. Under the chosen naming (MANC-matched names in both) 3,528 of BANC's and the male's nerve-cord type
  names coincided in that inspection, more than under any other pair of columns tried (BANC `cell_type` or
  `malecns_cell_type` against male `type` or `mancType`).
- **Build** (`scripts/vnc_build.py` -> `build.json`): male cord 24,154 neurons, 4,043,592 connections, 25,379,367
  synapses; BANC cord 25,252 neurons, 2,758,631 connections, 10,173,770 synapses. Match by name: 84.5 % of male
  neurons (92.9 % of their input synapses) and 91.3 % of BANC neurons (94.9 %) have a type that exists in the other
  cord; 3,555 of 4,394 names shared; 2,896 types eligible as units. Calibration: male 0.5583 (the male brain's scalar
  against FlyWire, 6,949 types); BANC to male ratio 2.5627 over 2,896 types (interquartile range of the per-type ratio
  1.92 to 3.54), so BANC 1.4308. For comparison the brain scalars were 0.5583 (male) and 2.0857 (BANC) against FlyWire.
- **Channels:** 55 types met the class and nerve rule; two of them are placeholder names (`SNppxx`, `SNtaxx`), which
  I excluded after seeing the list of names and before any simulation, as the main study excluded `unclear`: 53
  candidates (40 leg, 10 wing-nerve, 3 haltere, by the male entry nerve; BANC's own body-part label names a leg for all 40 leg
  channels, the same leg for only 22 of them).
- **Pilot** (each candidate alone at 100 Hz, two trials of 0.5 s, all four instances; `pilot_*.json`): **no channel
  tripped the ignition guard in any instance** (0 of 53 in each). Activity is sparse: median spikes per trial 1,505
  (male left), 1,664 (male right), 1,849 (BANC left), 1,776 (BANC right), most of them in the 19 to 33 driven neurons;
  median active neurons per stimulus 63 to 82.
- **Units** (`scripts/vnc_pilot_units.py` -> `pilot_units.json`, which counts active units in the pilot and computes
  nothing else): 1,418 eligible units active on at least one pilot stimulus on the left pair, 1,405 on the right;
  median 57 to 59 per stimulus (about 40 active in the male cord, 21 in BANC's).
- The planned analysis code was run on nothing. The plan's testability rules (below) are met by the pilot so far: 53
  channels; no ignition; more than 500 units expected.

Consequence for the plan: all 53 channels enter the library (106 single-channel stimuli plus 130 mixtures, 236 in
all). The sparse regime is a property of the model in these cords under the project rules and is reported, not
corrected.

## Simulations

The model, parameters, simulator (`TorchLIF`, integer delivery), ignition guard (more than 2,000 plus twice the number
of stimulated neurons spikes in any 10 ms window) and seed rule of the main study. Library by
`xa_common.build_library` (seed 20261202, five folds, every channel alone twice, 26 mixtures of 2 or 3 channels of the
fold per fold, the last six reserved) from the channels that pass the pilot (`scripts/vnc_library.py`). Each of the
four instances (male left, male right, BANC left, BANC right) is simulated on every stimulus, two trials of 0.5 s
(`scripts/vnc_run.py`). Output `results/vnc/`.

**Ignition.** A channel that tripped the guard in any pilot instance is not in the library (none did). A stimulus that
trips the guard in an instance is excluded from every comparison involving that instance and counted.

## Analysis (`scripts/vnc_analyze.py`, as committed with this plan)

As in the main study (`scripts/xa_controls.py`, `scripts/rv_analyze.py`, `scripts/xa_change.py`), unchanged except
for the brains. Units: (cell type, side) groups of eligible types (at least one non-sensory neuron per side in both
cords, no sensory neuron), active in source or target on at least one analysed stimulus. New-channel test: fit on the
non-reserved stimuli of four folds, test on every stimulus of the fifth. Score: Pearson correlation across units with
each target trial, averaged; medians over stimuli. Primary directions (four): male left -> BANC left, male right ->
BANC right, BANC left -> male left, BANC right -> male right.

Predictors: no correction (r0); W-diff (two extra passes); the reduction (S-forward) fitted on the source and given the
target's wiring and input; the same fitted reduction given the source's own wiring, scored on the target; the reduction
fitted on the target; its linear version (no threshold, 0 to 2 extra passes); learned maps r1, r2, r3 (tuned inside
the fitting stimuli), ridge and kernel ridge tuned by leaving channel folds out. The best learned map is the best of
these five by median on the target, which favours the learned maps. Wrong wiring: W-diff given (a) the source cord's
other side mirrored into the frame, (b) a restricted permutation of the target's eligible non-sensory types (seed 11).
Change score: the partial correlation given the source of `docs/analysis_plan_change.md`, for W-diff with the
target's wiring and with the source's other side, and for the stimulus-only change.

**Test (R3 of `docs/analysis_plan_revision.md`).** For a per-stimulus difference D: channel score = mean of D over the
analysed held-out stimuli that contain the channel; two-sided Wilcoxon signed-rank over channels; holds when the
median is above 0 and p < 0.01; bootstrap 95 % interval of the median over channels (10,000 resamples, seed
20261208). The channel-set test is reported next to it. A prediction holds when its test holds in all four primary
directions. The change score is tested at channel level only (not at both levels as in the change plan), so that every
prediction here uses the same test.

## Predictions (each in all four primary directions)

- **V1.** W-diff beats no correction.
- **V2.** W-diff beats the best learned map.
- **V3.** Transfer loss (the reduction fitted on the target minus the reduction fitted on the source, both scored on
  the target), median over stimuli, below 0.03.
- **V4.** The reduction given the target's wiring beats the same fitted reduction given the source's wiring, scored
  on the target.
- **V5.** W-diff with the target's wiring beats W-diff with (a) the source's other side and (b) the restricted
  permutation; both must hold.
- **V6.** The change score of W-diff is above zero.
- **V7.** The change score with the target's wiring beats that with the source's other side.
- **V8.** The reduction beats its linear version with two extra passes.

Descriptive, no prediction: W-diff against the reduction; the reduction against no correction; no correction between
the two sides of one cord and across cords on opposite sides; the stimulus-only change score.

What I expect: I am unsure. The BANC pairs of the brain failed V2's counterpart in half the directions, but there
BANC's regime was far from the others and signs had to be harmonised; here neither was needed. I expect V1, V3, V4 and
V5 to hold, and I am less sure of V2, V6 and V7. With activity this sparse, many units are zero on most stimuli, which
may make every score noisier than in the brain.

## What each outcome means for the paper

- V1 to V5 all hold: the result is repeated in a second female-male pair of connectomes, in the nerve cord, under the
  project's own build rules. The paper may say so, with the limits below.
- V3 and V4 hold but V1 or V2 fails: the reduction transfers and the target's wiring makes it right, but the wiring
  correction's lead over no correction or learned maps is not repeated; reported as such.
- V4 fails in any direction: the paper's lead statement (the other connectome's wiring makes the prediction right) is
  not repeated in the second pair; reported in the paper's limits and the coordinator is told at once.
- V3 fails: the reduction does not transfer without loss in this pair; the transfer loss is reported as a result.
- V5 fails: the gain is not shown to need this target's wiring in this pair.
- V6 or V7 fails: the predicted change is not shown to follow the target's wiring in this pair.
- V8 fails: the threshold is not shown to matter in this pair.

## What makes the pair untestable

Fewer than 10 channels pass the pilot; or more than 25 % of the library's stimuli trip the guard in any instance; or a
primary direction has fewer than 500 analysed units. Then the pair is reported as not testable, with the reason, and
counts neither for nor against.

## Dry run

After the simulations and before the real analysis, `vnc_analyze.py --dry` reassigns the target responses to other
stimuli (one fixed permutation) and runs end to end. It may lead to code fixes, never to a change of this plan; its
output is reported. Nothing else is computed on the mixture simulations before the real analysis.

## Not in this plan

FANC (a second female nerve cord): its data are served through a login-gated service and no public flat files were
found quickly, so it is not used. Hop-distance and per-unit analyses (R4 of the revision), stimulation, other neuron
models. The cords are not compared with the brains.

## Limits known in advance

One pair, four instances, directions not independent; touch, proprioception and taste of legs, wing and haltere
only. Type matching by MANC names may pair neurons that differ (for leg channels the two datasets' body-part labels
name the same leg for 22 of 40). The male cord's scalar is taken from the male brain. Descending neurons lack their
brain input, ascending neurons their brain targets. Both datasets name nerve-cord types after MANC, which makes them
more alike than independent naming would. The male CNS is shared with the brain pair.

## Compute

Pilot (done) and mixtures on one GPU (RG A100 or <cluster-login-host> L40S); expected well under one GPU-hour. Analysis on CPU.
