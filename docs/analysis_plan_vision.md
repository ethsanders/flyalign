# Analysis plan: the two-connectome result with photoreceptor channels (vision; campaign stream B)

**FROZEN 2026-12-09**, after the testability pilots listed below and before any simulation of the stimulus library.
Scripts: `scripts/vision_library.py` (pilot decision and library), `scripts/gpu_run.py` (simulations, unchanged apart
from recording the sign rule), `scripts/vision_analyze.py` (analysis), `scripts/vision_report.py` (report). Drivers:
`cluster/vision.sh`, `cluster/vision_pilot.sh`, `cluster/vision_sim.sh`. Output `results/vision/` and
`docs/vision_results.md`.

## Question

The main study stimulated 25 touch and taste channels. Both FlyWire and the male CNS (brain-only build) include the
optic lobes, the largest part of either brain. Does the main result carry over when the stimulated neurons are
photoreceptors and the responding units are mostly optic-lobe cell types: (i) does the reduction fitted on one
connectome predict the other connectome's response to held-out photoreceptor channels about as well as the same
reduction fitted on the other connectome (transfer), (ii) is it the target's wiring that makes the prediction right,
and (iii) does the wiring correction (W-diff) beat no correction, the best learned map and the wrong wiring, and
predict the change itself?

## What was done and seen before freezing (testability pilots, allowed by campaign rule 1)

All of this decided only whether and how vision can be tested; no stimulus-library simulation existed.

1. **Annotation and wiring inventory** (`scripts/vis_feasibility.py` -> `results/vision/feasibility.json`; the
   starter script's bug, unpacking the dict returned by `xa_common.load` as a tuple, is fixed). Under the main
   study's channel rule (FlyWire sensory class, at least 5 neurons per side in both connectomes) the visual class
   gives three channels: R1-6 (FlyWire 4,044 left / 3,888 right; male 1,112 / 2,265), R7 (668 / 668; 608 / 692) and
   R8 (662 / 652; 625 / 704). The male lamina is less complete on the left, so R1-6 counts differ up to 3.6-fold;
   R1-6 output goes almost entirely to lamina types (L1, L2, L3, Lai, T1). Ocellar photoreceptors are untyped in
   both tables and cannot be matched. The male CNS annotates pale, yellow and dorsal-rim (DRA) subtypes of R7 and R8
   (R7p/R7y/R7d, R8p/R8y/R8d, plus R7_unclear/R8_unclear); FlyWire's table marks only the dorsal rim
   (`cell_sub_class` DRA on 77 R7 and 77 R8). Pale and yellow cannot be matched; the dorsal rim can.
2. **Signs.** Every male photoreceptor has consensus transmitter histamine, which the model makes inhibitory (output
   100 % inhibitory). The released FlyWire file signs neurons from predicted transmitters, which have no histamine
   class: R1-6 output is 94 % / 70 % excitatory (left / right), R7 36 % / 30 %, R8 72 % / 66 %. Photoreceptor input
   is therefore of opposite sign in the two connectomes as released.
3. **Pilot, rule 0 (published signs)** (`results/vision/pilot_rule0/`): each of R1-6, R7, R8 alone at 100 Hz, 0.5 s,
   two trials, all four instances, the main study's ignition guard. No guard trips. In the male CNS no neuron other
   than the driven ones fires for any channel (the model has no resting activity, so pure inhibition is invisible);
   in FlyWire R1-6 activates 1,341 / 1,167 other neurons, R7 1 / 16, R8 17 / 46. Under published signs vision is not
   testable: the male response is identically zero.
4. **Pilot, rule 1 (photoreceptor outputs excitatory in both connectomes)** (`results/vision/pilot_rule1/`): every
   outgoing connection of the neurons of the candidate photoreceptor types is made excitatory in both connectomes
   (`FLYALIGN_SENSORY_SIGN=1`); nothing else changes; calibration (unsigned counts) is unchanged. No guard trips;
   other neurons active: FlyWire 1,462 / 1,868 (R1-6), 56 / 207 (R7), 38 / 109 (R8); male 548 / 1,002, 532 / 561,
   181 / 166.
5. **Pilot, rule 1 with dorsal-rim channels** (`results/vision/pilot_rule1_dra/`; `FLYALIGN_VIS_DRA=1`): FlyWire R7/R8
   with `cell_sub_class` DRA and male R7d/R8d become channels R7_DRA and R8_DRA; all other R7/R8 neurons (including
   the male's R7_unclear/R8_unclear) stay R7/R8. Channels R7_DRA and R8_DRA have 35 to 42 neurons per side;
   no guard trips; other neurons active: R7_DRA FlyWire 1 / 15, male 24 / 26; R8_DRA FlyWire 0 / 12, male 22 / 20;
   R1-6, R7 and R8 (now without their dorsal-rim neurons) as under rule 1 (FlyWire 1,462 / 1,868, 56 / 186, 37 / 97;
   male 548 / 1,002, 515 / 522, 163 / 154). By the usability rule below (at least 10 other neurons active in every
   instance) both dorsal-rim channels fail in FlyWire left, so **the usable channels are R1-6, R7 and R8 (K = 3)**,
   with the dorsal-rim neurons removed from R7 and R8 and left undriven.

Rule 1 was written after the rule-0 pilot had been seen; the dorsal-rim split was decided from the annotations
alone, before its pilot. No other rule was tried.

## Data, builds and model

FlyWire v783 (Shiu et al. files, Schlegel et al. annotations) and the male CNS v1.0 official files, brain only,
calibrated by the wiring-only rule (one scalar), male side labels by the `wiring_matched` rule: the main study's
builds. LIF model, parameters, guard, seeding rule and GPU simulator unchanged. Two changes, both fixed above and
applied to both connectomes: rule 1 (photoreceptor outputs excitatory) and the dorsal-rim channel split.

**What the stimulus is, said plainly.** A channel is Poisson spiking at a fixed rate in every neuron of one
photoreceptor type on one side: all ommatidia at once, no spatial pattern, no motion, no colour contrast, no
adaptation, no graded potentials. Real photoreceptors are non-spiking and histaminergic and hyperpolarise their
lamina and medulla targets; under rule 1 the model's photoreceptor input has the wrong sign, and the model has no gap
junctions (which couple photoreceptors and lamina neurons) and no tonic activity through which disinhibition could
act. This is a test of the wiring-transfer method on visual-pathway wiring under a crude, sign-reversed drive, not a
model of vision; results say nothing about what flies see.

## Stimuli and simulations

- **Channels:** the usable channels of the rule-1 dorsal-rim pilot (`scripts/vision_library.py`): a channel is usable
  if it trips the guard in no instance and at least 10 neurons other than the driven ones fire in every instance. At
  least 3 usable channels are needed; otherwise the study is not testable and stops.
- **Library** (pure function of the usable channels and fixed seeds): `xa_common.build_library` with **one fold per
  channel** (seed 20261202): per channel, the channel alone twice and 26 further single-channel stimuli at rates
  drawn uniformly from 20 to 100 Hz, the last six of them reserved (never used to fit). Mixtures of two or three
  channels within a fold, as in the main study, are impossible with one channel per fold. A **cross-channel block**
  is added: every combination of two or more usable channels, six rate draws each (uniform 20 to 100 Hz, seed
  20261209), fold -1, never used for fitting; descriptive only.
- 0.5 s, two trials with independent Poisson input, all four instances (FlyWire and male, left and right), one Slurm
  array task per instance on <cluster-login-host> L40S (or RG if <cluster-login-host> is full; same code and data).

## Ignition

The main study's guard (more than 2,000 plus twice the number of stimulated neurons spikes in any 10 ms window).
Channels that trip it in the pilot are dropped. A library stimulus that trips it in either instance of a comparison
is excluded from that comparison and counted in the report. If more than half of a direction's held-out stimuli are
excluded, that direction is reported as not testable (counts as not holding).

## Analysis (`scripts/vision_analyze.py`)

As the main study and revision R1 (`scripts/rv_analyze.py`, `xa_controls.py`, `xa_change.py`), unchanged except for
the fold structure: units (eligible cell types, no sensory neuron in either connectome, active in source or target on
some held-out stimulus), stimulus-centred frames, primary metric (Pearson across units, mean over the target's two
trials), medians over stimuli. Four primary directions: FlyWire left -> male left, male left -> FlyWire left, and the
same on the right.

**Held-out channels.** For each fold (one channel): everything is fitted on the non-reserved stimuli of the other
folds and scored on every stimulus of the held-out channel. No channel of a test stimulus is seen in fitting.

Predictors (definitions as in the manuscript's Methods): no correction (`r0`); W-diff (two extra passes); the
reduction S-forward **across** (fitted on the source, target's wiring and nominal input), **within source** (fitted
on the source, source's wiring, scored on the source), **within target** (fitted on the target's fitting stimuli,
target's wiring, scored on the target), **source wiring on target** (the within-source prediction scored on the
target); the linear version with two extra passes (`linear_2`); learned maps r1 to r3, `ridge_cf`, `kernel_ridge`,
the best by test median taken as "best learned map" (favours the maps); W-diff given the source's other side (K1a)
and given a restricted permutation of the target's types (K1b, seed 11). **Change score:** the partial correlation of
`docs/analysis_plan_change.md` (source trial regressed out of the predicted change and of the target), for W-diff
and for W-diff given the source's other side, with its ceiling. The specificity test (C3) of that plan needs other
channel sets in the same fold and is not computed. Cross-channel block: fitted on every non-reserved single-channel
stimulus; r0, W-diff, S-forward across and within target reported, no test.

## Tests

The revision's channel-level test (R3) is used with the channel as the unit: for each comparison, the per-stimulus
difference is averaged over the held-out stimuli of each channel. **Reason for departing from p < 0.01:** with K
channels the smallest two-sided Wilcoxon p is 2 / 2^K (0.25 for 3 channels, 0.0625 for 5), so the main study's
threshold cannot be met. A comparison **holds in a direction** when the mean difference is positive for every
library channel (under a null of no difference with symmetric errors, chance 1 / 2^K per direction). A prediction
**holds** when it holds in all four directions. Stimulus-level Wilcoxon p-values are reported as descriptive only
(they treat rate variants of one channel as independent). This criterion is weaker than the main study's; a vision
result that holds is consistent with the main result, not a confirmation at its standard, and the report says so.

## Predictions (all four directions; each is falsifiable in each direction)

- **V1 (R1a).** Transfer loss (S-forward within target minus across), median over held-out stimuli, below 0.03.
- **V2 (R1b).** S-forward across beats S-forward with the source's wiring, scored on the target.
- **V3 (K0).** W-diff beats no correction.
- **V4 (K0).** W-diff beats the best learned map.
- **V5 (K1a).** W-diff with the target's wiring beats W-diff given the source's other side.
- **V6 (C1).** The W-diff change score is above zero.
- **V7 (C2).** The W-diff change score beats the change score with the source's other side.
- **V8 (R2).** S-forward beats the linear version with two extra passes.

Descriptive, no prediction: K1b, W-diff minus S-forward, the transfer loss per channel, ceilings, units, exclusions,
fitted parameters, the cross-channel block. No correction for multiple comparisons (as in the main study).

## What each outcome means for the paper

- **All of V1 to V8 hold:** the limit "no visual stimulus was tested" becomes "touch and taste, and a crude
  photoreceptor drive under a common sign rule, with K channels and a weaker test". The manuscript may say the
  reduction and the wiring correction behave the same way on visual-pathway wiring, with the sign rule and the test
  stated next to it.
- **V1 and V2 hold, some of V3 to V8 fail:** the reduction transfers, but the named comparison does not extend to
  this input; each failure is stated next to the claim with its numbers.
- **V1 fails:** the reduction does not transfer for this input; reported as a limit of the transfer claim.
- **V2 or V3 fails:** the target's wiring does not make the prediction right for photoreceptor input; reported as a
  negative result with the same weight as a positive one, and the coordinator is told (campaign rule 6) before any
  claim is changed.
- **No correction already near the ceiling** (r0 within 0.02 of the target's ceiling in a direction): nothing to
  predict there; reported as that, not as a failure or success of the predictor.
- **Untestable** (fewer than 3 usable channels, or a direction with more than half its stimuli excluded): reported as
  untestable; nothing further simulated without a new plan.

Whatever the outcome, rule 0 is reported: as released, the two connectomes give photoreceptor input opposite signs,
and under the published signs the male model does not respond to photoreceptor drive at all.

## Dry run

After the simulations and before the real analysis, `scripts/vision_analyze.py --dry` (target responses reassigned to
other stimuli; no real score exists) is run once as a code check. A code error found by it is fixed without changing
anything in this plan and noted in the report; its output is not reported as a result.

## Not done

No spatial or retinotopic channels (FlyWire's table carries no column assignment for photoreceptors; the male's
does), no pale/yellow channels, no ocellar channels, no other sign rule, no other rate range. One pair of
connectomes; sex, individual and reconstruction confounded, as in the main study.
