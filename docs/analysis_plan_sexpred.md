# Analysis plan: pre-registered predictions of female-versus-male response differences

**FROZEN 2026-12-06** before the script is run on real (not reassigned) male activity. Analysis only, on existing simulations; no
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
- **P5, specific to the channel.** In both main instances, d for (c, g) minus the median d of g over the other
  channels is at least ln 2 in size, with the same sign as d. A (c, g) passing P1 to P4 but not P5 is reported as
  **cell-type-wide**: g differs between the connectomes whatever the stimulus, which may be a real difference or a
  cell-type matching problem, and is not a stimulus prediction.
- **P6, reachable in both.** In both main instances, g fires at 2 Hz or more for some channel in each connectome. A
  (c, g) passing P1 to P4 where g is silent for every channel in one connectome is reported as **silent in one
  connectome**: the first thing to check for those is whether the cell type is matched correctly, before any
  experiment.

For each positive prediction the three presynaptic groups whose change in input (female rate times the change in
per-neuron weight) moves the drive most in the predicted direction are listed, as a candidate mechanism.

**A null prediction** has |d| below ln 1.25 in both main instances and in at least 80 % of the values from the
further libraries, and a reconstruction floor below ln 1.5. Null predictions are controls for an experiment: if real flies differ as much
in those as in the positives, the positives say nothing.

Positives are ranked by the smallest |d| over the main instances and the further libraries.

## Negative control: the screen on two female-versus-female pairs

The single-simulation part of the criteria (activity, P1, P5, P6, on the main library) is also applied to two pairs
of simulations of the same female brain, where no sex difference exists: FlyWire v630 against v783 (reconstruction)
and Princeton against Buhmann synapses (detector). Their counts were computed before the real run (below) and do not
involve male activity. Rule, fixed now: if the female-versus-male screen count is less than twice the larger
control count, the report states that a single simulation pair does not separate sex from reconstruction or detector
differences, and that the positives rest on P2 (d) and P3. Either way the control counts are reported beside the
real one.

## Dry runs (before freezing; male responses reassigned to other stimuli, one permutation per source)

The first draft expected few positives on reassigned data. That expectation was wrong, and is recorded as such:
reassigning stimuli does not remove differences, it creates them, since a male response to one channel set against a
female response to another differs whenever the cell type is selective. The dry runs therefore check that the
pipeline runs and show which kinds of (c, g) survive mismatching; they are not a false-positive rate.

| dry run | change before it | candidates | positive | cell-type-wide | silent in one | null |
|---|---|---|---|---|---|---|
| 1 | first draft (P1 to P4) | 857 | 72 | not defined | not defined | 0 |
| 2 | P5 added; null rule relaxed from "every library" and floor below ln 1.25 | 857 | 72 | 0 | not defined | 0 |
| 3 | P6 added | 857 | 29 | 0 | 43 (36 groups) | 0 |

In dry runs 1 and 2 every positive was a cell type silent in the male for all channels (for example AN_AVLP_GNG_4,
about 110 to 127 Hz in the female for BM_InOm, 0 Hz in the male); a constant response cannot be scrambled, which is
why P6 separates them. The 29 left in dry run 3 are cell types that respond strongly to one channel in the female
and weakly to all channels in the male, which reassignment cannot remove either. Screen counts, dry run 4 (same
criteria as run 3): reassigned female-versus-male 383; v630 against v783 **0**; Princeton against Buhmann synapses
**150** (25 and 24 channels). The detector alone produces many twofold, channel-specific differences on a single
pair; this is why P2 (d) and P3 are required.

## Limits known in advance

Simulated activity only; sex is confounded with individual, imaging and reconstruction pipeline, and the
reconstruction floors measure only two of those factors. The model drives sensory neurons as Poisson inputs at
fixed rates; real tastants and touch do not. Firing rates of cell types are not what calcium imaging measures.
Whether a driver line exists for a cell type is not checked here; that is for the laboratory. Thresholds (2 Hz,
twofold, 80 %, three of four, ln 1.25, ln 1.5) are choices made here, not derived. The candidate set is the 25 main
channels; the predictions are many and correlated (one channel, many downstream groups), so the count of positives
is not a number of independent findings.
