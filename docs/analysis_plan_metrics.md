# Analysis plan: does the result depend on the metric?

Frozen 2026-12-01, before any of the metrics below (other than the main one) was computed on any prediction.
Deviations go at the end of `docs/metrics_results.md`.

## Why

Every result so far is scored by the Pearson correlation, across (cell type, side) units, between predicted and
observed firing rates. A correlation of rates is dominated by the units that fire most. The stimulation study
(`docs/xstim_results.md`) showed how much: with the roughly 100 units of largest mismatch removed, agreement between
the two animals falls from 0.59 to 0.68 down to 0.25 to 0.37. So a referee's objection ("correlation rewards a few
loud units") is not hypothetical, and the claim has to say which aspect of activity the wiring correction translates.

## Data and predictors

The two-animal study on the male brain from the official files (`results/crossanimal_official/`), new-channel test,
current training size, exactly as in `scripts/xa_analyze.py`. Predictions are computed once per test fold and then
scored under every metric: r0 (no correction), r3 (ridge of the main study), `ridge_cf` and `kernel_ridge` (tuned by
leaving channel folds out, on the main metric, as in `docs/analysis_plan_baselines.md`), and W-diff. "Best learned"
is the best of the three learned maps by median under the metric in question.

## Metrics

Each is computed per test stimulus over the analysed units, against each trial of the target animal and averaged
over its trials; the noise ceiling is the same metric between the target's two trials.

- **M0** Pearson correlation of rates. The main metric; must reproduce `results/crossanimal_official/results.json`.
- **M1** Pearson correlation of log(1 + rate).
- **M2** Spearman rank correlation of rates.
- **M3a, M3b** Pearson correlation of rates after removing, per stimulus, the 20 (a) or 100 (b) units with the highest
  trial-mean rate in the target animal.
- **M4** Error instead of correlation: the median over units that are active in the prediction or in the target of
  |log(1 + predicted) - log(1 + observed)|. Lower is better.

## Predictions, and what would count against them

For each metric M1 to M4, in each of the four primary directions, paired Wilcoxon over test stimuli:

- **Q1.** W-diff is better than r0 (p < 0.01, median difference in the favourable direction).
- **Q2.** W-diff is better than the best learned map (same test).

What I expect: Q1 and Q2 hold under M1 and M4. Under M2 I expect Q1 to hold and am unsure of Q2. Under M3a I expect
Q1 to hold; under M3b (100 loudest units removed) I do not know, and say so: the stimulation study suggests that
little structure is left there.

Consequences, fixed now:
- Q1 failing under M1 and under M2 in two or more directions: the wiring correction translates the rates of the
  strongly responding units and not the pattern of activity more broadly. The claim is restricted accordingly in
  `docs/claim.md`, and Ethan is told, because that changes what the paper says.
- Q1 or Q2 failing under M3a or M3b only: the document says up to how many loud units the result extends, and the
  claim names the main metric and this limit.
- Q2 failing under a metric while Q1 holds: under that metric the wiring correction is not better than a learned map;
  reported next to the main result with the same prominence.
- All of Q1 and Q2 holding under M1, M2 and M4: objection 8 in `docs/claim.md` is answered for those metrics.

## What this cannot show

The learned maps and the transfer function of W-diff are fitted by least squares on rates, so every predictor is
tuned towards M0; a predictor fitted under another metric might rank differently. Calcium imaging reports something
closer to a compressed rate than to a spike count, so M1 is the metric nearest to what a recording would give, but
none of these is a recording.
