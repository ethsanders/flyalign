# Analysis plan addendum: a stimulus-permutation null for the channel-level test (stream A2)

Status: FROZEN 2026-12-09, committed alone before any number below was computed. Addendum to
`docs/analysis_plan_revision2_stats.md`, which is unchanged.

## Why

Stream C's dry run (target responses reassigned to other stimuli by one fixed permutation) found that the channel-level
test can reach p < 0.01 with no stimulus-specific information: on the nerve-cord pair (53 channels), channel medians under
that reassignment were +0.01 to +0.07 against real +0.17 to +0.64. A predictor that matches the target's generic,
stimulus-independent activity pattern better than its comparator wins the per-stimulus difference whatever the stimulus.
So "median > 0 and p < 0.01" does not by itself show that a comparison depends on the stimulus. This addendum measures
how much of each headline channel median survives once the stimulus is taken away.

## The null

For each direction, every predictor is fitted and predicts exactly as in the original analysis (same folds, units,
fits; nothing is refitted). The null keeps the predictions and the source fixed and reassigns the **target's** simulated
responses (both trials) to other stimuli: within each test fold, a uniform random permutation of the analysed stimuli of
that fold (stimuli excluded by the ignition guard are not analysed and not permuted). Every per-stimulus score is then
recomputed against the reassigned target, the per-stimulus difference D of the comparison is formed, and its channel
median is computed exactly as the original channel-level test (aggregation (a): per-channel mean of D over all analysed
stimuli containing the channel; median over channels). The same permutation is used for both predictors of a comparison
and for all comparisons of a direction.

- Permutations: 1,000 per direction; seed 20261209 (`numpy.random.default_rng`), one generator per direction in the
  order of the directions listed below.
- Reported per comparison and direction: the real channel median, its Wilcoxon p over channels, the null median, 95th
  and 99th percentiles of the null channel median, and the permutation p = (1 + #{null >= real}) / (1 + 1,000).
- For the change score (source activity regressed out), the target trial of the reassigned stimulus is residualised on
  the source trial of the stimulus being predicted, as in the dry run of `scripts/xa_change.py`.

## Comparisons

Brain pair (FlyWire v783 / male CNS, `results/crossanimal_official`; predictors as in `scripts/rv_analyze.py` and
`scripts/xa_change.py`), four primary directions:

1. R1b: the reduction through the target's wiring minus the same reduction through the source's wiring, scored on the target.
2. W-diff minus no correction (r0).
3. W-diff minus the best learned map (the map chosen on the real scores, as in `rv_analyze.py`; held fixed under the null).
4. The reduction minus its linear version with two extra passes (`linear_2`).
5. Transfer loss: the reduction fitted on the target minus fitted on the source. Its planned criterion is a threshold
   (loss < 0.03), not a positive difference; it is reported against the null descriptively and the rule below is not
   applied to it.
6. Change score with the target's wiring minus with the source's other side (C2).
7. Secondary (not requested, the lead predictor's headline): the reduction minus no correction.

Nerve-cord pair (male CNS / BANC, `results/vnc`, `scripts/vnc_analyze.py`), the same seven, if time allows: V4, V1, V2,
V8, V3, V7, and the reduction minus r0.

## Rule

A comparison **holds under the null** in a direction when the real channel median is positive, its channel-level
Wilcoxon p < 0.01, **and** the real channel median is above the 99th percentile of the null channel medians. It holds
for the pair when it holds in all four directions. This rule is reported next to the original verdict; no earlier
verdict is rewritten.

## Validity checks

1. The real channel medians computed by the null script reproduce the channel-level medians of
   `results/revision/results.json` (brain, comparisons 1 to 5), `results/vnc/results.json` (nerve cord) to 1e-4. For the
   change score (brain), reproduction is checked against the single-channel aggregation of `results/change/results.json`.
   A comparison that fails reproduction is reported as such and not interpreted.
2. With the identity permutation the null machinery must return the real medians exactly.

## Outputs

`scripts/r2n_null.py` -> `results/revision2_stats/null_brain.json`, `null_vnc.json`; reported as a separate section of
`docs/revision2_stats_results.md` by `scripts/r2s_report.py`. CPU only.

## Descriptive extra: a channel-disjoint null (added 2026-12-09, after the freeze above, before it was computed)

Stream D found that reassigning target responses among stimuli that share a channel leaks real signal into the null
(each channel is driven alone twice, and the mixtures of a fold share channels), so the within-fold null above is
conservative. A second null is therefore reported **descriptively**; **the verdict rule stays the one frozen above (the
within-fold permutation)**. In the channel-disjoint null each analysed stimulus is scored against the target response of
a stimulus drawn uniformly, independently for each stimulus (with replacement), from the analysed stimuli of the same
fold that share no channel with it; where a fold has no such stimulus, from the analysed stimuli of any fold that share
no channel with it (the number of such stimuli is reported). 1,000 draws per direction, seed 20261210. The same table
(real median, null median, 95th and 99th percentiles, permutation p, the rule applied descriptively) is reported next
to the within-fold null. Output: `results/revision2_stats/null_<pair>_disjoint.json`.
