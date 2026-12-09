# Analysis plan: revision 2, statistics (stream A2 of `docs/campaign_2026-12-09.md`)

**FROZEN 2026-12-09**, before any statistic of parts 1 to 4 was computed (the capture dry run below computed none).

Analysis only, on existing simulations; no new simulation. Answers ranked fixes 3 to 7 of
`docs/review_cold_2026-12-09.md` (M3, M4, M5, M6, M7) and the figure parts of M1 and M3c. Stream A1 reruns the
controls for the reduction (S-forward); this plan does not. Everything in part 1 is a **sensitivity analysis** of
predictions whose planned verdicts stand: no earlier verdict is changed, and where the channel-level verdict differs
from the planned one both are reported side by side.

Scripts: `scripts/r2s_hook/sitecustomize.py` and `scripts/r2s_capture.sh` (capture), `scripts/r2s_inventory.py`
(locates each captured test in its result file), `scripts/r2s_explicit.py` (scores no earlier script wrote out),
`scripts/r2s_analyze.py` (all statistics), `scripts/r2s_report.py` (writes `docs/revision2_stats_results.md`),
`scripts/make_figures.py` (figures). Output `results/revision2_stats/results.json`.

## Done before freezing (disclosed)

A capture dry run that computes no new statistic: every existing analysis script was rerun unchanged on the
<cluster-login-host> L40S node with a hook on `flyalign.translate.wilcoxon_p` that records, for each Wilcoxon test the script
computes, the per-stimulus difference vector behind it, the stimuli it used and how the original test aggregated them
(single stimuli, channel sets, channels over single-channel stimuli, channels over all stimuli). The aggregation is
identified by recomputing it and requiring equality with the values the script tested. The rerun result files were
compared with the committed ones and then restored. The inventory of captured tests (which tests exist, where) was
used to write the test table below. No channel-level statistic of a test that did not already have one was computed
before freezing.

## The channel-level test (R3 of `docs/analysis_plan_revision.md`, unchanged)

For a per-stimulus difference D (predictor minus comparator, one value per stimulus the original test used):

- **(a) primary aggregation, all stimuli:** channel score = mean of D over the stimuli that contain the channel
  (a mixture counts for each of its channels).
- **(b) secondary aggregation, single-channel stimuli only:** channel score = mean of D over the stimuli that
  consist of that channel alone.
- Median over channels; Wilcoxon signed-rank, two-sided, over channels; a comparison **holds** in a direction when
  the median is > 0 and p < 0.01. Bootstrap 95 % interval of the median over channels (10,000 resamples, seed
  20261208). Also the Hodges-Lehmann estimate (median of Walsh averages) with its 95 % interval from the signed-rank
  distribution (normal approximation), so that a disagreement between the bootstrap interval and the test (review
  M3e) can be read.
- **Per-fold signs:** for each of the 5 test folds, the sign of the median of D over that fold's stimuli, reported as
  "k of 5 positive". The fold, not the channel, is the unit of an independent fit; the four directions reuse four
  simulations and are not four replications.
- A prediction stated for "all four directions" ("every seed", "three or more directions", "every size") holds at
  channel level when its comparisons hold by (a) in the number of cases the original prediction requires; (b) is
  reported next to it. A prediction that X does **not** beat Y is evaluated by counting cases where X beats Y by (a).
- Threshold predictions on medians (transfer loss below 0.03, keeps less than half of the gain, at least half of the
  gain) are restated on channel-level medians: the same threshold on the median over channels of the per-channel mean.
- With 25 channels all of one sign the smallest two-sided p is about 6e-08; with 13 (BANC library) about 2.4e-04;
  with fewer than 6 channels p < 0.01 is unattainable and the case is marked untestable.

**Ignition** (runaway state): stimuli that tripped the guard in either connectome were excluded by each original
analysis; the captured vectors carry those exclusions unchanged. In part 3 the exclusions of
`scripts/x3_analyze.py` apply. A direction with fewer than 6 channels left is untestable.

## Part 1. Planned predictions quoted as held or failed, retested at channel level (fix 3, M3)

All directions and all cases of each key are retested. Keys are the result-file paths of the original tests.

| id | manuscript statement | study, result file | original test | keys |
|---|---|---|---|---|
| T1 | sec. 1: connectomes differ more than sides (P1) | crossanimal_official | medians on different unit sets | not a paired test: **not retestable**, reported as such |
| T2 | sec. 2: transfer loss below 0.03 (R1a) | revision | median threshold | `tests/transfer loss ...` (channel median; HL interval) |
| T3 | sec. 2: reduction with target beats source wiring (R1b) | revision | channel (a) | `tests/R1b ...` |
| T4 | sec. 2: reduction beats linear (R2) | revision | channel (a) | `tests/R2 ...` |
| T5 | sec. 2: W-diff beats no correction and best learned map | revision | channel (a) | `tests/W_diff - r0`, `tests/W_diff - best learned` |
| T6 | sec. 2, Supp. 1: widened-grid learners L1, L2, L4; L3 threshold | learners | channel sets | `sizes/*/best_learned`, `sizes/*/W_diff_minus/*` |
| T7 | Supp. 1: first learner study B1 (failed), B2 (failed), B4 | baselines | as captured | all W-diff-minus-learner and learner-minus-r0 tests |
| T8 | sec. 3: target wiring vs source's other side and permutation (K1); K0, K2 | controls | channel sets | `comparisons/K0_*`, `K1a_*`, `K1b_*`, `K2_*` |
| T9 | sec. 3: shuffles H1 (every seed, levels A to C); H2 threshold | shuffle | channel sets | every shuffle test |
| T10 | sec. 3: coarse G1 (failed), G2 threshold | coarse | channel sets and single-channel stimuli | `true_minus_coarse`, `coarse_minus_r0`, `W_diff_minus_r0` |
| T11 | sec. 3: matching MT1, MT2; MT3 threshold | matching | channel sets | all tests |
| T12 | sec. 4: units without direct input (K4) | controls | channel sets | `K4_units_without_direct_input/*` |
| T13 | sec. 4: change score C1 to C3 | change | channel sets and single-channel stimuli | `tests/C1_*`, `C2_*`, `C3_*` |
| T14 | sec. 4, Supp. 3: non-sensory channels K0, K1, K4, C1 to C3 | central, central/controls, central/change | channel sets | as T8, T12, T13 |
| T15 | sec. 5: v630 against v783 (recon R1) | recon | channel sets | all tests |
| T16 | sec. 5: synapse detector D1, D3, D4, primary and uncalibrated | syndet | channel sets | all tests |
| T17 | sec. 5: edge split (planned, descriptive) | edgesplit | channel (a) | all tests (adds (b) and fold signs) |
| T18 | sec. 5: calibration sweep, W-diff beats no correction 0.5 to 1.4 times | calib | as captured | each multiplier and reading |
| T19 | sec. 6: model classes MC1, MC2 | modelclass_{het, het_indep, cond, rate} | single stimuli | `new_channels/W_diff`, `W_diff_vs_best_learned` |
| T20 | Supp. 2: mismatched models M1 (A, B) | crossanimal_official_mismatch_{A,B} | single stimuli | as T19 |
| T21 | sec. 6: five further libraries | replib s20261211 to s20261215 | single stimuli; channel sets | as T19 and T8 |
| T22 | sec. 6, Supp. 2: metrics M1 to M4 (Q1 vs r0, Q2 vs best learned) | metrics | single stimuli | all tests, primary directions |
| T23 | main study P3 | crossanimal_official | single stimuli; channel (b) | `new_channels/*` |
| T24 | Limits: BANC T1, T2 (post hoc grouping) | threeanimal2_sensory | single stimuli; channel (b) | `new_channels/W_diff`, `W_diff_vs_best_learned` |
| T25 | Limits: stimulation X1 to X3 | xstim | single stimuli | all tests; vectors from `r2s_explicit.py --part xstim` (the script's `compare` wrapped to keep library indices; the hook cannot index them) |

Tests in these files that carry no planned prediction are retested too and listed as descriptive. Pacheco and the
antennal-lobe tests are not over stimuli and channels and are not retested.

Rule for the paper: a statement may keep "(planned, held)" with the label "channel level" where it holds by (a); where
it held as planned but not by (a), both verdicts are given and the text names the test it rests on; a planned failure
stays a failure whatever the channel level says.

## Part 2. Comparisons that tell against the preferred predictor (fix 4, M4)

- **A1, change score.** The reduction's change score (its prediction minus the source activity, partial correlation
  as in `docs/analysis_plan_change.md`) against W-diff's: `tests/W_diff_vs_S_forward` of `results/change/results.json`
  and `results/central/change/results.json`, channel level, with both medians. Positive: W-diff ahead.
- **A2, W-diff against the reduction**, all directions (FlyWire right -> male right singled out by the review):
  `tests/W_diff - S_forward` of `results/revision`, both aggregations, fold signs.
- **A3, synapse detector without calibration (D3, secondary analysis)**, channel level from the syndet capture.
- **A4, recordings:** Pacheco V1 and the anatomy-alone "where" score quoted from `results/pacheco/results.json` with
  their paths; no new statistic.

## Part 3. The reduction on BANC (fix 5, M7)

Data: `results/threeanimal2` (simulations under the first passing rule of `docs/analysis_plan_threeanimal2.md`,
transmitter sign by cell type from FlyWire), sensory neurons grouped by channel as in
`docs/analysis_plan_threeanimal2_sensory.md`; 13 channels, 156 stimuli, 5 folds. Pairs FlyWire-male, FlyWire-BANC,
male-BANC; four primary directions each (same side). Units, folds, exclusions and fits of `scripts/x3_analyze.py`;
the reduction `s_forward(nom, S, n, theta, a, gain, 2)` with nominal input from each channel's stimulated neurons, as
in `scripts/rv_analyze.py`.

Per direction (R1 quantities): reduction within source, within target, across (fitted on source, target's wiring and
input), source wiring scored on target, transfer loss (within target minus across); and no correction, W-diff and the
best of the x3 learned maps by median, for reference.

Predictions, stated for all four directions of each pair:
- **B-R1a.** Median transfer loss over stimuli below 0.03 in all four directions.
- **B-R1b.** Across beats source wiring on target by the channel-level test (a) in all four directions.
- Descriptive: across minus no correction and minus the best learned map, channel level.

Meaning: if B-R1a and B-R1b hold for the pairs with BANC, the reduction transfers there although W-diff's lead over
the learned maps did not, and the paper may say so with the sign-rule caveat (it makes the connectomes more alike in
signed wiring, which favours passing). If either fails for a pair with BANC, the reduction's transfer is shown for
one pair only, and title and abstract must say so. FlyWire-male in this library is the positive control: if B-R1b
fails there, the 13-channel library cannot test the reduction and the BANC result is called untestable.

## Part 4. Hops without hop-1 units; learned-map definitions (fixes 6, 7; M5, M6)

**Hops** (main study; any-edge hop distance in the target's group wiring from the stimulated groups, as R4):
- Per stimulus, score of no correction, W-diff and the reduction over all analysed units at two or more hops
  (unreachable units included; stimulated groups and hop-1 units excluded), when at least 10 of them are active in
  source or target. Secondary: only units at finite distance two or more.
- **H1.** The reduction beats no correction on these units by the channel-level test (a), all four directions.
- **H2.** W-diff beats no correction on these units, same test.
- Descriptive: share of the target's across-unit sum of squares carried by hop-1 units (median over stimuli); share
  of the prediction-target covariance carried by hop-1 units for the reduction and W-diff; number of stimuli with at
  least 10 active units at four or more hops and the median number of units there; median number of active units per
  stimulus (bears on minor 6).

**Learned maps** (descriptive):
- Three definitions of "best learned map" per direction: (i) best by median on test stimuli among the main study's
  activity-only maps (r1, r2, r3, ridge_cf, kernel_ridge); (ii) best of the widened-grid study (`results/learners`,
  size x1, by its plan); (iii) proposed single definition: best by median on test stimuli over the union of (i) and
  (ii). For each: its name; whether it is the global gain (equal to no correction in correlation); for W-diff and the
  reduction, the difference of medians, the median of per-stimulus differences and the channel-level test (a). Where a
  widened-grid map is available only as a difference from W-diff, the reduction's difference is formed as (W-diff
  minus map) minus (W-diff minus reduction) on the same stimuli.
- Model classes: whether the best of the main study's maps is the global gain in each of the 16 rows.

## Part 5. Figures

`scripts/make_figures.py`: Figure 2 gains rows for the reduction fitted on the target and for the reduction through
the source's wiring; the reduction is named "reduction (S-forward)" in every figure; intervals become 95 %
channel-cluster bootstrap intervals of the median over stimuli (10,000 resamples of channels with replacement; each
drawn channel contributes the analysed stimuli that contain it), and captions quote the channel-level test (a) with
per-fold signs for the headline comparisons. Figure 1 (`paper/fig1_schema.tex`) shows the reduction as the lead
predictor. Captions regenerated from result files only.

## Validity checks (must pass before anything else is read)

1. Every result file rerun by the capture equals the committed one apart from wall-clock fields.
2. Every captured test is located in its result file (exact p) and its recovered vector reproduces the original
   statistic (n, median, p); tests not recovered are listed with the reason.
3. `r2s_explicit.py --part main` reproduces the medians of `results/revision/results.json` (r0, W-diff, S-forward,
   within target, source wiring, learned maps) to 1e-4; `--part banc` reproduces the r0 and W-diff medians of
   `results/threeanimal2_sensory` to 1e-4.

## What would make parts untestable

Fewer than 6 channels with defined scores in a direction (parts 1, 3); fewer than 10 stimuli with enough active units
at two or more hops (part 4); a validity check failing (then the cause is found first and nothing else is reported).

## What this does not do

No simulation; no change to any earlier verdict; no control of the reduction (stream A1); no edit of the manuscript
(the coordinator integrates). The channel-level test reduces but does not remove dependence (mixtures share channels;
folds share fits).
