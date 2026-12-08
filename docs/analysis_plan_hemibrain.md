# Analysis plan: a same-sex pair, hemibrain (female) against FlyWire (female), central channels

**FROZEN 2026-12-08**, after the type match, the draw of candidate channels and the ignition pilot (which decide only
testability and are allowed before freezing by `docs/campaign_2026-12-09.md`, rule 1) and before any mixture
simulation. Stream D of that campaign. Scripts: `scripts/hb_common.py` (loading and type match), `scripts/hb_pick.py`
(draw), `scripts/hb_run.py` (simulation; `scripts/gpu_run.py` with the three-brain loader), `scripts/hb_library.py`,
`scripts/hb_analyze.py`, `scripts/hb_report.py`; job `cluster/job_hemibrain.sbatch`; loader `Brain.hemibrain` in
`src/flyalign/brains.py`. Output `results/hemibrain/`, report `docs/hemibrain_results.md`.

## Question

Every pair so far is female against male (FlyWire against the male CNS; BANC against both). A difference between two
connectomes mixes sex, individual and reconstruction pipeline. A same-sex pair separates sex from the other two. Does
the two-connectome result (W-diff on unseen channels, the need for the target's wiring, the predicted change, and the
reduction fitted on one connectome transferring to the other) hold between two female brains, and is the activity
difference between the two females smaller than between FlyWire and the male?

## Data and builds (public files only, no login, no token)

- **FlyWire v783** as in every study (Shiu et al. files; Schlegel et al. annotations).
- **Hemibrain v1.2** from `storage.googleapis.com/hemibrain/v1.2` (public bucket): `hemibrain-v1.2-all-traced-adjacencies`
  (every traced or cropped body and the total synapse counts between them), `exported-traced-adjacencies-v1.2`
  (the non-cropped traced neurons), `hemibrain-v1.2-body-mean-neurotransmitters.feather` (Eckstein et al. 2024
  predictions). The bucket holds v1.2, not v1.2.1; v1.2.1 changed annotations, not the reconstruction. Downloaded to
  the RG cluster only (sha256 in the results). Loader rules (`Brain.hemibrain`): every body of the all-traced table is
  a model neuron; autapses dropped; predicted GABA, glutamate or histamine inhibitory, everything else (and the 4,746
  bodies without a prediction) excitatory, as in the other loaders; side from an underscore-delimited `R` or `L` token
  in the instance name, else none.
- **Male CNS v1.0** official files, as in the main study (wiring-matched side rule), for the comparison of interest
  and the wrong-animal control.

**Truncation, modelled as it is.** The hemibrain stops at the edge of its volume (most of the right central brain,
part of the left). A cropped neuron (one that leaves the volume) is simulated with its synapses inside the volume and
nothing else; no input is invented for the part outside, and the FlyWire and male models are not cut. What is
restricted is what is read and what is driven: units and channels are labels whose hemibrain neurons are **all
non-cropped**, on the **right** side. The left half of the hemibrain is simulated but never read out. The difference
between the FlyWire and hemibrain models therefore includes the missing rest of the brain; the results say so.

**Cell-type match.** Through the FlyWire annotations' `hemibrain_type` column. FlyWire types and hemibrain types are
the two sides of a bipartite graph (one edge per FlyWire neuron and named hemibrain type, comma-separated names
split); each connected component is one label (its FlyWire types joined by `|`). The same label replaces the FlyWire
type in FlyWire and in the male CNS (whose types are FlyWire names) and the hemibrain type in the hemibrain.
Unmatched hemibrain types are never shared. Result of the match (inspection, `results/hemibrain/driven_types.json`):
4,222 of 5,620 hemibrain types matched, 4,156 labels, 3,437 one to one, the largest component 12 types (VS cells).
A hemibrain neuron is sensory when most FlyWire neurons of its label are sensory (and unmatched `ORN` types).

**Calibration.** Wiring-only rule of the main study (`Brain.calibrate_to`): one scalar on the hemibrain weights, the
median over shared labels of FlyWire mean input synapses per neuron over hemibrain's, restricted to labels whose
hemibrain neurons are all non-cropped (a cropped neuron loses input to the cut, not to synapse detection). Result:
0.946 over 3,607 labels. The male CNS keeps its main-study scalar.

## Instances and stimuli

Four simulated instances: FlyWire left, FlyWire right, hemibrain right, male CNS right. Frames are stimulus-centred as
always, so FlyWire left stimulation lines up with hemibrain right stimulation (mirror image) as FlyWire right does.

**Channels (drawn before freezing; annotations and wiring only).** As `docs/analysis_plan_central.md`, adapted: a
label is eligible if it is matched, has no "unclear" in its name, no neuron of it is sensory in any brain, every
neuron of it has a side in every brain, it has at least five neurons on each side in FlyWire, at least five on the
right in the hemibrain (all non-cropped) and at least five on the right in the male CNS, and every one of its neurons
is net excitatory in every brain. 80 labels were eligible; 40 were drawn with seed 20261209 (list in
`results/hemibrain/driven_types.json`). Driven neurons of a label are all its neurons on the stimulated side; after
calibration every neuron of a driven label is marked as an input neuron (never read out; never a unit).

**Pilot (run before freezing; decides only which channels survive).** Each candidate alone at 100 Hz for 0.5 s, two
trials, in the four instances; a candidate that trips the ignition guard in any instance is dropped. Outcome (`results/hemibrain/pilot_*.json`, `results/hemibrain/library.json`): six candidates dropped: lLN1_bc (all four instances), KCg-m (FlyWire right, hemibrain), KCg-d and CB3194|CB3458|CB3777|CB3778 (FlyWire right), KCa'b'-ap1|KCapbp-ap1 and KCapbp-ap2 (hemibrain); **34 channels survive** (198 stimuli), above the testability floor of ten. No candidate was silent in any instance.

**Library and simulations.** `xa_common.build_library` on the surviving channels (seed 20261202: five folds, every
channel alone twice, 26 mixtures of two or three channels per fold of which the last six are reserved, rates 20 to
100 Hz), two trials, 0.5 s, the same model, guard (2,000 + 2 x driven) and seeding rule, in all four instances.

**Ignition.** A stimulus that trips the guard in any of the four instances is left out of every pair, so that all
comparisons are on the same stimuli.

## Units

Labels on the stimulated side that have readout neurons and no sensory or driven neuron in FlyWire (both sides), in
the hemibrain (right; all its neurons non-cropped) and in the male CNS (right), and that are active (nonzero) in at
least one instance on an analysed stimulus. One unit set for every pair (unlike the main study, where units were per
pair), so that the comparison of interest is on identical units.

## Analysis

`scripts/hb_analyze.py`, built from `xa_controls.py`, `xa_change.py` and `rv_analyze.py` (same transfer function and
its fit, ladder, ridge and kernel-ridge maps, stimulus-only reduction `s_forward`, change score, channel-level test).
Held-out channel folds: each fold's channels are the test stimuli; fits use the other folds' non-reserved stimuli.

**Primary directions (four):** FlyWire left -> hemibrain right, FlyWire right -> hemibrain right, hemibrain right ->
FlyWire left, hemibrain right -> FlyWire right. "Holds" means in all four.

**Test (all predictions but R1a):** the channel-level test of `docs/analysis_plan_revision.md` (R3): per-stimulus
difference, channel score = its mean over analysed held-out stimuli containing the channel, Wilcoxon signed-rank over
channels, holds when the median is above 0 and p < 0.01; bootstrap 95 % interval (10,000 resamples, seed 20261208).
The channel-set and single-channel versions are reported beside it, without changing the verdicts.

Predictors: no correction (r0); the best learned map (of r1, r2, r3, ridge on channel folds, kernel ridge; chosen per
direction by median score); W-diff (two extra passes), with no extra passes, W-forward; W-diff with wrong wiring;
the stimulus-only reduction across (parameters from the source, target wiring and input), within source, within
target (parameters fitted on the target), and with the source's wiring scored on the target.

**Wrong wiring.** (a) a restricted permutation of the target's group wiring over eligible units (seed 11, as K1b);
(b) the wiring of an animal outside the pair: the male CNS right hemisphere in the FlyWire-hemibrain directions.
Also descriptive: the other FlyWire hemisphere (the source's other side when FlyWire is the source, the target's when
it is the target).

## Named predictions (each in all four primary directions)

- **Z0a.** W-diff beats no correction.
- **Z0b.** W-diff beats the best learned map.
- **Z1a.** W-diff with the target's wiring beats W-diff with the restricted permutation.
- **Z1b.** W-diff with the target's wiring beats W-diff with the male CNS wiring.
- **R1a.** The reduction's transfer loss (within target minus across, per stimulus) has a median over stimuli below
  0.03.
- **R1b.** The reduction across (target wiring) beats the reduction with the source's wiring, scored on the target.
- **C1.** The change predicted by W-diff (partial correlation given the source, as `docs/analysis_plan_change.md`)
  is above zero.
- **C2a.** The change score is higher with the target's wiring than with the restricted permutation.
- **C2b.** The change score is higher with the target's wiring than with the male CNS wiring.
- **C3.** The predicted change is specific to the stimulus (share of other stimuli of the fold scored below the same
  stimulus, minus one half, above zero).

**Comparison of interest (CMP).** On the same units, stimuli and channels, the no-correction score (r0) of each
FlyWire-hemibrain direction minus that of the matching FlyWire-male direction, with the male CNS right hemisphere in
place of the hemibrain (FlyWire left -> male right, FlyWire right -> male right, male right -> FlyWire left, male
right -> FlyWire right; simulated with the same library). Channel-level test. Outcomes, fixed now: **"hemibrain pair
more similar"** (the same-sex difference is smaller) if the median is above 0 with p < 0.01 in all four; **"hemibrain
pair less similar"** if it is below 0 with p < 0.01 in all four; otherwise **"neither shown"**. The difference of the
W-diff scores is reported beside it as descriptive. The same analysis as the primary one is also run on the four
FlyWire-male directions (with the hemibrain wiring as the wrong animal) and, descriptive only, on FlyWire left <->
right and hemibrain <-> male.

## Checks before the real analysis

`hb_analyze.py --dry` (every target's responses reassigned to other analysed stimuli by one fixed permutation) is run
first; none of C1, C2a, C2b, C3 may hold there. If one does, the change analysis is not reported until the cause is
understood.

## What each outcome means for the paper

- Z0 to C3 hold: the two-connectome result is not specific to a female-male pair; it holds between two females
  reconstructed by different pipelines, one of them truncated.
- Z0a fails: the result does not carry to this pair; reported in the paper's Limits with the numbers.
- Z1b fails while Z1a holds: the gain needs connectome wiring but not this particular target's over the male's; the
  claim that the target's own wiring is needed is then limited to the female-male pair.
- R1a fails: the reduction's transfer loss is reported as a result for this pair.
- CMP "more similar": the female-female difference is smaller than the female-male one on the same units; consistent
  with a sex contribution, not proof of it (pipeline, individual and truncation differ between the pairs: FlyWire and
  the hemibrain differ in pipeline and the hemibrain is truncated; FlyWire and the male CNS differ in pipeline and sex;
  the hemibrain and the male CNS share the FlyEM pipeline).
- CMP "less similar": the same-sex pair differs more; the most likely contributor is truncation, which this design
  cannot separate; the paper may not say from this that sex is a small part of the difference, nor the opposite.
- CMP "neither shown": no ranking is claimed.

## Not testable if

Fewer than ten channels survive the pilot, or in any primary direction fewer than half of the analysed stimuli have a
defined W-diff score. Reported as the outcome, with the pilot numbers.

## Limits known in advance

The hemibrain model lacks everything outside its volume, including input to cropped neurons; FlyWire and the male are
whole. Units and channels are restricted to labels fully inside the volume on the right, which is not a random sample.
Hemibrain v1.2, not v1.2.1. Transmitter signs from a different predictor (Eckstein et al. 2024) than FlyWire's. One
hemibrain hemisphere against two FlyWire hemispheres: the four directions share the hemibrain instance and are not
independent. Forcing central neurons to fire as Poisson inputs is not physiological. One draw, one library.
