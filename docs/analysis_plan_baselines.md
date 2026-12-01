# Analysis plan: stronger learned baselines and a learning curve

Frozen 2026-12-01, before any of the learners below was fitted to brain data and before the additional stimuli were
simulated. The code (`src/flyalign/learners.py`, `scripts/xa_baselines.py`, `scripts/xa_ext_library.py`) has been run
only on synthetic frames (`tests/test_learners.py`, 6 tests). Deviations go at the end of `docs/baselines_results.md`.

## Why

The first half of the claim is that maps learned from paired activity do not carry over to stimulus channels they
were not fitted on. So far "learned" means three rungs: a global gain, a gain per unit and a ridge map, with
hyper-parameters tuned by a cross-validation that mixes channels. A referee will say that this is a weak learner,
tuned for the wrong thing, on little data. Ethan's decision of 2026-12-01 makes the medium claim conditional on
this test (condition (b)): if a stronger learned baseline generalises to new channels, the paper falls back to the
safe claim and he is told.

## Data

- The two-animal study on the male brain from the official files (`results/crossanimal_official/`): 25 channels in
  5 folds, 180 stimuli. Units, test stimuli, noise ceiling, r0, r3 and W-diff exactly as in `scripts/xa_analyze.py`.
  At the current training size the script must reproduce the medians of that analysis for r0, r3 and W-diff; it
  writes the comparison into its output.
- **More fitting stimuli** (`scripts/xa_ext_library.py`, seed 20261203): on the same channels and folds, per fold
  every channel alone 6 more times and 60 more mixtures of 2 or 3 channels, rates uniform 20 to 100 Hz as before.
  450 new stimuli, 0.5 s, 2 trials, all four instances, GPU runner. They are used for fitting only, never for
  testing, and they do not change which units are analysed. A new stimulus that trips the guard in either animal of
  a pair is left out of that pair's fitting pool.

## Test

New-channel test, as in the main study: for fold f, test on the main library's stimuli of fold f; fit on stimuli of
the other four folds only. Pairs: the four primary directions with the learning curve; the four within-animal
pairs at the current size only (reported, not part of the predictions).

**Learning curve.** Training-set sizes 0.25, 0.5, 1, 2 and 4 times the current one (about 30, 60, 120, 240, 480
stimuli). The current set is the main library's non-reserved stimuli of the four fitting folds. Smaller sets are
random subsets of it (one fixed permutation, seed 0, nested); larger sets add new stimuli of the four fitting folds
in a fixed random order (nested). If guard exclusions leave fewer than four times the current number, the largest
set is the whole pool and its size is reported.

**Known-channel test**, current size only: fit on all non-reserved main-library stimuli, test on the reserved ones.
It shows whether a learner can learn at all.

## Learners

All are anchored at the identity (they predict a correction to the source activity). Hyper-parameters are chosen
by an inner cross-validation that **leaves whole channel folds out** among the fitting folds, by the primary metric,
so every learner is tuned for generalisation across channels. Grids are in `src/flyalign/learners.py` and are fixed.

Activity-only learners (they see paired activity and nothing else):
- `r3`: the ridge rung exactly as in the main study (mixed-channel tuning), for continuity.
- `ridge_cf`: the same ridge with channel-fold-out tuning.
- `reduced_rank`: ridge with the correction restricted to its leading 1 to 16 output directions.
- `kernel_ridge`: Gaussian-kernel ridge on log(1 + rate), four kernel widths around the median distance.
- `mlp`: one hidden layer (64 or 256 units) on log(1 + rate), AdamW, three weight decays, 400 full-batch steps,
  fixed seed, initialised at the identity map.

Hybrid (kept apart):
- `wired_ridge`: for each target unit, a ridge regression of the correction on the source activity of the groups
  that are presynaptic to it in the target animal's wiring (the 64 strongest at most). The weights are learned
  from paired activity; only the choice of inputs comes from wiring.

Not included, with the reason: ridge with channel-identity features (in the queue's candidate list). A feature that
names the channel is a column the map has never seen for a new channel, so it cannot contribute to the new-channel
test by construction.

Reference predictors at every size: r0 (no correction) and W-diff, whose transfer function is fitted on the same
fitting set (source animal only).

## Predictions, and what would count against them

On new channels, in each of the four primary directions:

- **B1 (condition (b) of the claim decision).** At every training-set size, W-diff beats every activity-only
  learner: Wilcoxon signed-rank over test stimuli p < 0.01 with a positive median difference.
- **B2.** No activity-only learner generalises: none beats r0 (p < 0.01, positive median gain) in three or more of
  the four directions at any size.
- **B3 (learning curve).** More paired data does not close the gap: for the best activity-only learner at 4x, the
  median distance to W-diff is more than half of what it is for the best activity-only learner at 1x, in at least
  three of the four directions.
- **B4 (hybrid).** `wired_ridge` beats r0 at the current size in at least three of the four directions, and W-diff
  beats `wired_ridge` at the current size in all four.

On known channels I expect every learner to beat r0 in all four directions (they can learn); a learner that does
not is reported as not having learned and its new-channel failure is given no weight.

Consequences, fixed now:

- **B1 failing** for any activity-only learner, at any size, in any primary direction: condition (b) is not met.
  `docs/claim.md` falls back to the safe claim and Ethan is told, with the learner, the size and the direction.
- **B2 failing while B1 holds**: the statement "learned maps do not generalise across channels" is replaced by
  "generalise less than the wiring correction", with the numbers.
- **B3 failing**: the document says that the gap is closing with data and gives the sizes; the claim must then be
  stated for the amounts of paired data tested, not in general.
- **B4**: if `wired_ridge` reaches or beats W-diff, the document says that wiring used as structure for a learned
  map does as well as the wiring correction; the claim's contrast is then between using wiring and not using it,
  not between learning and not learning. If `wired_ridge` does not beat r0, that is reported as a negative result
  for wiring-structured learning.

## What this test cannot show

Five learners and five sizes do not exhaust learned maps. A pass means these did not generalise with up to four
times the current paired data, on 25 touch and taste channels, in one neuron model. The MLP is small and trained
for a fixed number of steps; a larger network with more data could behave differently.
