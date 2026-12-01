# Analysis plan: does the result depend on the class of neuron model?

Frozen 2026-12-01, after the rerun from the official male files (`docs/official_rerun_results.md`) and before any
simulation of a brain under the models below, with one exception stated here: a smoke test of the runner (three
pilot stimuli, male left, each model) was run to see that the code executes and how long it takes. Its outputs
were deleted unread; only exit codes and timings were looked at (all exited 0; about 5 s for six instances of a
spiking model, about 1 s for the rate model). Deviations go at the end of `docs/modelclass_results.md`, never in here.

## Why

Everything so far uses one neuron model, the current-based leaky integrate-and-fire neuron of Shiu et al. with one
parameter set for all cells. The model-mismatch test (`docs/mismatch_results.md`) changed two parameters of one
animal. It did not change the class of model. A referee can say that the wiring correction works because the
simulated neurons are exactly the kind of unit the correction assumes: a threshold-linear function of summed signed
synaptic drive. Ethan's decision of 2026-12-01 makes this the second item of the queue: the stronger claim ("across
connectome-constrained models ...") may be made only if the result survives here.

The question, in his words: does the wiring correction still beat learned maps on new channels when the neuron model
changes? At minimum a rate model, a conductance-based model, and randomised per-cell-type parameters.

## The model classes

In every class **both** animals run the same class (this is not the mismatch design). Wiring, signs, the wiring-only
calibration scalar of the male brain, the synaptic time constant, the delay, the stimuli and the input spike trains
are those of the main study on the official male brain. Code: `src/flyalign/sim_models.py`, runner
`scripts/mc_run.py`, tests `tests/test_sim_models.py` (each class against a dense NumPy implementation written from
the equations; 12 tests pass on CPU and on the H200).

- **H, heterogeneous cell types.** Current-based LIF. Every named cell type gets two log-normal factors with median 1
  and log-standard-deviation 0.25: one multiplies the distance from rest to threshold, one the membrane time
  constant. The factors depend only on the cell-type name and the seed 20261201, so a matched cell type has the same
  physiology in both animals. Untyped neurons keep the defaults.
- **Hi, heterogeneous and unmatched.** The same, drawn independently in each animal. Matched cell types then differ
  in physiology between the animals, on top of the wiring.
- **C, conductance-based synapses.** Excitation and inhibition are separate conductances with reversal potentials
  0 mV and -80 mV. A synapse has the same effect as in the Shiu model when the neuron is at rest; away from rest the
  effect scales with the driving force, and inhibition cannot move a neuron below -80 mV. Integration: exponential
  Euler with the mean of the decaying conductance over the step. No other constant is introduced.
- **R, rate network.** No spikes. Rate dynamics with the membrane time constant, driven through the steady-state
  transfer function of the same LIF neuron (`lif_rate`), synaptic variable as in the Shiu model. Sensory neurons
  relay their input events. Clock step 1 ms, delay 2 ms (1.8 ms rounded to the clock). Expected spike counts take
  the place of spike counts everywhere, including in the ignition guard. No constant of its own.

The sizes (0.25, the two reversal potentials) are round numbers chosen before running. They are not fitted to
anything. Three literature searches found no whole-brain FlyWire rate or conductance-based model with published
parameters to adopt instead; that is three searches, not a review.

**Anchor (a check, not a class).** `mc_run.py --model lif` runs the Shiu model through the new code path. It must
reproduce the male and FlyWire spike counts of `results/crossanimal_official/` exactly, on the whole library.
If it does not, nothing below is run until the reason is found.

## Procedure, per class, fixed in advance

1. Pilot: the 26 candidate channels alone at 100 Hz, 0.5 s, 2 trials, all four instances. A channel is dropped if it
   trips the ignition guard in any instance (rule unchanged: more than 2000 + 2 x driven-neuron-count spikes in any
   10 ms window).
2. Library: `xa_common.build_library` with the same seed, from the channels that survive. If the same single channel
   is dropped as in the main study, the library is the main study's.
3. Mixtures: all four instances, 0.5 s, 2 trials.
4. Analysis: `scripts/xa_analyze.py` unchanged, male source official. The predictor is not told the class: W-diff uses
   the same group-level signed wiring, a threshold-linear transfer function fitted on the source animal only, and
   2 extra passes.
5. Each class is run once. No parameter is adjusted after a run, and a class is not replaced by a milder one.

**Not testable.** A class is reported as not testable, and counts neither for nor against, if any of these holds:
(a) fewer than 15 of the 26 channels survive its pilot; (b) more than 25 % of the library's stimuli trip the guard in
any one instance (read per instance, as `docs/mismatch_results.md` did); (c) any primary pair has fewer than 500
analysed units (the main study has 1,631 to 2,273).

## Predictions, and what would count against them

For each class, on the four primary directions (FlyWire left to male left, FlyWire right to male right, and the two
reverses), new channels:

- **MC1.** W-diff beats r0: Wilcoxon signed-rank over mixtures p < 0.01, positive median gain, fold median positive in
  at least 4 of 5 folds. In all four directions.
- **MC2.** W-diff beats the best learned rung (r1 to r3): p < 0.01 and positive median gain. In all four directions.
- **MC3.** Learned maps do not carry over: the best learned rung gains less on new channels than half of what it
  gains on known channels. In all four directions.

What I expect: MC1 to MC3 hold in H, C and R. In Hi, MC1 and MC2 hold, and W-diff is lower than in H in at least
three of the four directions, because the predictor is not told that matched cell types differ in physiology. R is
the easy case and I say so now: above threshold its transfer function is close to the threshold-linear function the
predictor fits, so a pass in R is weak evidence and a failure in R would be strong evidence against.

What counts against, and what follows (fixed now):

- MC1 or MC2 failing in any testable class among H, C, R: the result does not extend to that class. The claim stays
  specific to the model classes in which it passed, the classes in which it failed are named in `docs/claim.md` and
  in the abstract, and the target claim "across connectome-constrained models" is not made.
- MC1 or MC2 failing in Hi while holding in H: the claim is limited to animals whose matched cell types share their
  physiology, and says so.
- MC3 failing in a class (a learned map generalising across channels there): reported as a result in its own right;
  the first half of the claim ("where learned translation does not") is then not made for that class.
- A class that is not testable leaves the question open for that class. The target claim needs H, C and R all
  testable and all passing MC1 and MC2.

Reported whatever the outcome: every median next to the main study's; guard counts per instance; number of analysed
units; the pilot outcome of each class.

## What this test cannot show

All four classes are point neurons on the same wiring with the same sign rule, and three of them keep the LIF
threshold mechanism. Passing says the result is not an artefact of one parameter set or of current-based synapses or
of spiking. It does not make the models realistic, and it is not evidence about recorded activity. The correction is
still computed from the wiring that generates the activity.
