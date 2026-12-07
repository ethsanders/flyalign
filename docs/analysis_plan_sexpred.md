# Analysis plan: pre-registered predictions of female-versus-male response differences

Frozen before the script is run on real (not reassigned) male activity. Analysis only, on existing simulations; no
new simulation. Script `scripts/xa_sexpred.py`, job `cluster/job_sexpred.sbatch`. Output `results/sexpred/` and
`docs/sexpred_predictions.md`.

## Purpose

FlyWire is a female connectome and the male CNS a male one. The model therefore makes, for every stimulus channel
and every cell type, a prediction of how a female and a male brain differ in response. This analysis selects the
predictions robust enough to hand to a laboratory that can image identified cell types in both sexes, together with
null predictions (no difference expected) that serve as controls in such an experiment. It makes no claim about
real flies; it fixes in advance which simulated differences would be tested, so that any later experiment is a
prospective test.

## Quantity

For stimulus channel c (25 touch and taste channels of the main library) and readout group g (an eligible cell
type on the stimulated or the other side, as in the main study), the response is the mean firing rate of g over the
single-channel stimuli of c, averaged over trials, with stimuli that tripped the ignition guard in either
connectome left out. The predicted difference is d = ln((male rate + 1 Hz) / (female rate + 1 Hz)). A candidate is
a (c, g) with a rate of at least 2 Hz in at least one connectome in both simulated instances (left and right
stimulation) of the main study.

## A positive prediction must pass all of

- **P1, size and both sides.** |d| of at least ln 2 (a twofold difference) in both instances of the main study, with
  the same sign.
- **P2, robustness.** The same sign (a) in at least 80 % of the values from the five further stimulus libraries,
  (b) in all values of at least three of the four other neuron-model classes, among those whose library contains c,
  (c) with the male weight scale times 0.85 and times 1.2, and (d) in the same-detector pair (FlyWire and the male
  CNS both with Princeton synapses).
- **P3, above reconstruction noise.** |d| in both main instances larger than twice the largest |d| of the same
  (c, g) between two reconstructions of the same female brain (FlyWire v630 against v783; Princeton against Buhmann
  synapses).
- **P4, explained by wiring.** The W-diff prediction from the female to the male connectome, fitted on the folds
  that do not contain c, gives the same sign in both instances.

For each positive prediction the three presynaptic groups whose change in input (female rate times the change in
per-neuron weight) moves the drive most in the predicted direction are listed, as a candidate mechanism.

**A null prediction** has |d| below ln 1.25 in both main instances and in every further library, and a
reconstruction floor below ln 1.25. Null predictions are controls for an experiment: if real flies differ as much
in those as in the positives, the positives say nothing.

Positives are ranked by the smallest |d| over the main instances and the further libraries.

## Dry run

`--dry` reassigns the male responses to other stimuli (one permutation per source, not applied to the two
reconstruction floors). It is run before freezing; with no real correspondence between stimuli, the number of
positives should be a small fraction of the real count. Its counts are recorded below before the real run.

## Limits known in advance

Simulated activity only; sex is confounded with individual, imaging and reconstruction pipeline, and the
reconstruction floors measure only two of those factors. The model drives sensory neurons as Poisson inputs at
fixed rates; real tastants and touch do not. Firing rates of cell types are not what calcium imaging measures.
Whether a driver line exists for a cell type is not checked here; that is for the laboratory. Thresholds (2 Hz,
twofold, 80 %, three of four) are choices made here, not derived.
