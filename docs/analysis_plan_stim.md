# Analysis plan: first open-loop stimulation rung (frozen before running)

Written 2026-12-01, sitting 4, committed before any stimulation was simulated. Seen so far: everything in
`docs/wiring_results.md` and stress tests S2 and S3 of `docs/analysis_plan_stress.md`.

## Question

Can additive drive, chosen without looking at the stimulated hemisphere's activity, move its response to
an unknown-channel mixture towards the other hemisphere's response?

## Setup

- Stimuli: the 60 unknown-channel mixtures (test-B), FlyWire v783 as released, 0.5 s, 2 trials.
- Target: twin A's response x (left stimulation, trial mean, stimulus-centred frame).
- Stimulated: twin B (right stimulation), with the same input rasters as its existing unstimulated runs.
- Actuator: a constant addition to the synaptic variable g of every non-sensory neuron of a chosen cell
  type group on every time step (`stim_g`), positive or negative. A wanted change of rate D (Hz) is turned
  into extra synaptic events per second D / a, with a the slope of the transfer function fitted in
  `wiring_translation.py` (left to right), capped at 10,000 events per second in size; each event is worth
  w_syn on g, so the per-step addition is (D / a) * w_syn * dt.
- Which groups: the 20 units with the largest absolute wanted change, per mixture.

## Conditions

1. No stimulation (existing runs).
2. Wiring-chosen: wanted change = x - y_hat, where y_hat is the W-diff prediction of B's unstimulated
   response from A's response and the two wirings. Uses no activity of B.
3. Shuffled control: the same 20 drive values as condition 2, applied to 20 units drawn at random from the
   units active in training. Same cost, wrong places.
4. Oracle: wanted change = x - y, with y the actually measured unstimulated response of B. Shows what this
   actuator could do with perfect knowledge of the mismatch.

## Outcome

Per mixture, the correlation across units between B's response and the target x (mean over B's two
trials). Primary comparison: condition 2 against condition 1, paired Wilcoxon over mixtures; condition 2
against condition 3 the same way. Reported with medians, the number of mixtures improved and worsened,
the ceiling (correlation between A's two trials), ignitions, and cost: neurons stimulated and summed
absolute drive in mV of g per second.

## Expectations stated in advance

- Oracle improves on no stimulation.
- Wiring-chosen improves on no stimulation and on shuffled, by less than the oracle.
- Shuffled does not improve.
I hold the second with low confidence: one uniform drive per cell type and a single linear gain for
converting rate to drive are crude, and extra drive propagates downstream in ways the choice ignores. A
failure of the oracle would mean the actuator, not the translation, is the limit.
