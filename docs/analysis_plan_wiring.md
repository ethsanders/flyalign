# Analysis plan: wiring-informed translation and synthetic individuals (frozen before running)

Written 2026-12-01, sitting 3, committed before any of the analyses below were run. Already seen: the
correction-ladder results (`docs/ladder_results.md`), including that corrections learned from activity
fail on unknown channels. The mixture simulations already exist (`results/mixtures/`); no new simulation
is needed for part 1.

## Part 1. Can the wiring difference predict the functional difference?

Twin A = left stimulation, twin B = right stimulation, same mixtures, units and primary metric as in
`docs/analysis_plan.md`. New here: predictors that use A's activity plus the anatomy of both sides, and
no activity of B on the stimulus being predicted.

Group-level anatomy. S[p, q] = signed synapse count (sign as in the released file) from (cell type, side)
group p to group q, all typed neurons including sensory ones. In the stimulus-centred frame, twin A's
wiring is S ordered [left | right] and twin B's is S ordered [right | left]. Expected synaptic drive onto
group q is d(q) = sum_p S[p, q] r(p) / n(q), with r the mean rate per neuron of group p and n(q) the number
of neurons in q.

A's full response x (all groups, including the driven sensory groups) is used as the presynaptic rates on
both sides: d_A = drive through A's wiring, d_B|A = drive through B's wiring.

Predictors of B's response y on readout units:

- W-ratio: y_hat = x * clip(d_B|A / d_A, 0, c) where x > 0 and d_A > 0; elsewhere y_hat = x.
- W-diff: y_hat = max(x + f(d_B|A) - f(d_A), 0), with f(d) = a * max(d - theta, 0) fitted on training
  mixtures from A's data only (drive d_A against response x).
- W-forward: y_hat = f(d_B|A), no anchoring on x.
- Each also in an iterated form in which y_hat (with the sensory groups kept at their driven rates)
  replaces x as presynaptic rates for k further steps.

Choices made on training mixtures only (training has both twins): clip c in {2, 4, 8}; iterations k in
{0, 2}; maximising the primary metric. theta and a by least squares over a grid of theta.

Comparators on the same units and mixtures: rung 0 (anatomical matching), rung 2 (gain per unit learned
from activity) and rung 3 (ridge), refitted exactly as in `mixture_analyze.py`.

Primary test: unknown-channel mixtures (test-B), both directions, paired Wilcoxon against rung 0.
Secondary: known-channel mixtures (test-A); and, over unit-mixture pairs of test-B with x > 0 and y > 0,
the Spearman correlation between log(y / x) and log(d_B|A / d_A) where both drives are positive. This last
number asks the bare question, does the sign and size of a wiring difference predict the sign and size of
the response difference, without any predictor design.

Expectations stated in advance:
- E1: the Spearman correlation is positive but modest (below 0.5).
- E2: at least one wiring-informed predictor beats rung 0 on unknown channels in both directions.
- E3: none reaches the 0.92 that B's own single-channel dictionary gives (exploratory lookup).
I hold E2 with low confidence: a one-step group-average drive ignores thresholds and within-type
heterogeneity. If E2 fails, the conclusion is that this particular coarse predictor fails, not that wiring
cannot predict function.

## Part 2. Synthetic individuals from the measured left-right distribution

Generator: every connection of the released v783 connectome has its synapse count c replaced by
round(c * r), with r drawn from the empirical distribution of mirror-count ratios (other side / this side)
observed for connections with a similar count among the 4,468 identified neuron pairs
(`results/twins/unique_pair_edges.npz`, both directions pooled; count bins 1, 2, 3, 4, 5-6, 7-9, 10-14,
15-19, 20-29, 30-49, 50-99, 100+). Signs are kept. Connections absent in the original cannot appear, so
the generator can only weaken, remove or rescale existing connections; this is a known under-estimate of
real variability and is reported as such.

Test: 3 synthetic individuals (seeds 0, 1, 2). Each receives the single-channel stimuli of the twin
experiment on the left side (4 trials, 1 s, 100 Hz, same ignition guard). Its cell-type response pattern is
correlated with the original brain's left-side response to the same stimulus, for the same 30 stimuli used
for the hemisphere figure. Reported: median correlation per individual, next to the hemisphere value
(0.82) and the noise ceiling (0.99); plus the 5%-synapse-loss individual of Phase 0 for comparison
(binomial thinning, one seed).

Expectation stated in advance: the calibrated individuals come out more similar to the original than the
other hemisphere is (above 0.82), because the generator adds no new connections and keeps neuron numbers;
the 5% loss individual is far closer to the ceiling.

## Part 3 (only if time): not planned here; it gets its own file.
