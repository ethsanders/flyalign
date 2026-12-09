# Analysis plan: a pre-registered test of depth (stream S1)

**FROZEN 2026-12-09**, committed alone before any simulation of this study (pilot included). Before freezing: the wiring
census and the dry run on the official library (V1 passed in all four directions; V2 passed), both without new simulation.

## Question

Table 2 of the manuscript scores the predictors by synaptic distance from the stimulated cell types, but at three hops
only 16 to 34 stimuli per direction have at least 10 active units, and at four or more hops none. So the paper cannot
say whether the wiring-based prediction holds far from the input. This study builds a stimulus library on the FlyWire
v783 / male CNS v1.0 pair that drives activity deeper and tests, with predictions fixed here, whether the reduction
(S-forward) still beats no correction at three and at four or more hops, and how its score falls with distance.

## What was done before freezing (no simulation, no score of new data)

1. **Wiring census** (`scripts/dp_census.py` -> `results/depth/census.json`). For every target instance and every
   channel, alone and as a whole fold, it counts eligible units at each hop distance from the stimulated groups in the
   target's wiring. Findings that shape this plan:
   - Any-edge distance (the definition of Table 2), three hops: thousands of eligible units for every channel
     (per-target medians 6,798 to 9,578) and 1,005 to 6,464 for whole folds. Three hops is limited by activity, not
     by wiring.
   - Any-edge distance, four or more hops: in the male targets most channels have no unit there (male left: median 1,
     8 of 25 channels with >= 10 eligible units; male right: median 2, 7 of 25); with a whole fold stimulated, 0 to 3
     units in every target. FlyWire targets have more (24 or 25 of 25 channels with >= 10). So **no library can give
     >= 15 channels with >= 10 active units at any-edge hop >= 4 in the two FlyWire -> male directions**: the any-edge
     four-hop test is untestable by the wiring itself.
   - Strong-edge distance (edges whose per-neuron weight is at least the median over the target's connections, the
     second definition of R4 in `docs/analysis_plan_revision.md`, as computed by `scripts/rv_analyze.py`): at four or
     more hops every channel has 38 to 4,911 eligible units, whole folds 17 to 146. Four hops is reachable there.
2. **A structural property of the reduction.** As frozen (three drive computations from the stimulated groups), the
   reduction is exactly zero at every unit more than three any-edge hops from the stimulus, so it cannot be scored at
   any-edge hop >= 4, whatever the stimulus. Strong-edge hop >= 4 units can be one to three any-edge hops away, so the
   reduction is defined there.
3. **Dry run** of the analysis code on the official library (`results/crossanimal_official`, already reported):
   `scripts/dp_analyze.py --dry` -> `results/depth/dryrun_official.json`; see V1. It tests code; its verdicts are not
   results of this study.

Because of 1 and 2, the four-hop prediction is stated on strong-edge distance (D2). The any-edge four-hop comparison is
reported descriptively, with its census, as untestable.

## Data and builds

FlyWire v783 (released with the model) and male CNS v1.0 official flat files, nerve cord removed, calibration 0.5583,
wiring-matched side rule (default), exactly as `results/crossanimal_official`. Model, parameters, simulator
(`scripts/gpu_run.py`, PyTorch), Poisson input seeding (from mixture id, brain, side and trial) and ignition guard
(more than 2,000 plus twice the number of stimulated neurons spikes in any 10 ms window) are unchanged. The 25 channels
and their five folds are those of `results/crossanimal_official/library.json`.

## Stimulus library

A *block* (`scripts/dp_common.py`, `block`) has, for each of the five folds, every channel of the fold alone once and
five mixtures of two or three channels of that fold (two or three with equal probability, channels without
replacement): 50 stimuli. Each channel's rate is drawn uniformly from the condition's range. Two trials per stimulus.

**Pilot conditions** (window, rate range), in this order: C1 0.5 s, 20 to 100 Hz (the official regime); C2 1.0 s, 20
to 100 Hz; C3 1.0 s, 100 to 200 Hz; C4 2.0 s, 100 to 200 Hz. Higher rates are not tried.

**Pilot** (decides testability only): one block per condition (seed 20261211 + condition index 0 to 3), simulated in
all four instances. `scripts/dp_pilot.py` computes, per condition and direction, only: the number of stimuli excluded
by the guard (tripped in the source or the target), and among the others the number that *qualify* in the D1 bin (at
least 10 eligible units at any-edge hop 3 with non-zero trial-mean rate in the source or the target), in the D2 bin
(the same at strong-edge hop >= 4) and, descriptively, at any-edge hop >= 4. Nothing is fitted or scored on pilot data;
pilot stimuli are not reused.

**Pilot rule.** A condition is admissible if at most 20 % of its pilot stimuli are excluded by the guard in every
direction. Among admissible conditions, choose the one with the largest min over the four directions and the two bins
(D1, D2) of the qualifying count; on ties the earlier condition. With q the smallest qualifying count of the chosen
condition in a bin (over directions), that bin needs ceil(100 / q) blocks for an expected 100 qualifying stimuli (twice
the 50 required). The main library has max(4, the larger need over the bins still testable) blocks, capped at 20 (1,000
stimuli). A bin is declared untestable before the main run if q = 0 or 20 q < 50; the main run then goes ahead and the
untestable bin is reported with its counts. If no condition is admissible there is no main run and the pilot is the
result.

**Main library**: the chosen condition, that many blocks, seed 20261212 (`scripts/dp_library.py main`).

## Simulations

`cluster/dp_sim.sh <library dir>`: `scripts/gpu_run.py --stage mix` for FlyWire and male CNS, left and right, on one
GPU (<cluster-login-host> `nvidia-l40s`, or RG). **GPU check** (V3) before the pilot: `scripts/gpu_run.py --brain male --side
left --stage mix --limit 16 --check results/crossanimal_official` on the L40S must report 0 differing mixtures (the
official run used an H200); if it fails, stop.

## Analysis (`scripts/dp_analyze.py`)

Four primary directions, never pooled: FlyWire left -> male left, male left -> FlyWire left, FlyWire right -> male
right, male right -> FlyWire right. Everything as `scripts/rv_analyze.py` (revision study), restricted to three
predictors: **no correction** (`r0_anatomical`), **the wiring correction** (`W_diff`, two extra passes) and **the
reduction** (`S_forward`, three drive computations, gain fitted on the source). New-channel test: per test fold, the
transfer function and the reduction's gain are fitted on the source's own non-excluded stimuli of the other four folds.
Units: eligible groups (cell type and side, no sensory neuron in either connectome), active in the source or the target
for at least one analysed stimulus of this library.

**Distance.** Shortest path in hops between the target's cell-type groups from the groups stimulated by that stimulus
(minimum over them), any-edge and strong-edge adjacency as in `rv_analyze.py` (strong cut: median of |S[p, q]| / n(q)
over the target's non-zero group connections). Bins 1, 2, 3, >= 4 (finite). A stimulus **qualifies** in a bin when at
least 10 of the bin's units are active (non-zero trial-mean rate) in the source or the target; its score uses all
units of the bin.

**Score convention.** Per stimulus and bin: Pearson correlation across the bin's units between the prediction and each
target trial, averaged over trials; a trial constant over the bin's units is left out (if both are, no score); a
prediction constant over the bin's units scores 0 against a non-constant trial (it carries no information about the
pattern; dropping such stimuli would keep only those where a predictor happens to vary). The Table 2 convention
(constant prediction dropped) is reported alongside, descriptively.

**Channel-level test** (R3 of `docs/analysis_plan_revision.md`, aggregation (a)): per channel, the mean of the
per-stimulus difference D over the qualifying test stimuli containing it; two-sided Wilcoxon signed-rank over channels;
holds in a direction when the median is positive and p < 0.01.

**Testability.** A test is testable in a direction if at least 50 qualifying stimuli have a finite D and at least 15 of
the 25 channels are represented. A prediction is *untestable* if untestable in any direction; this is reported as a
failure of the study to test it, not as support or refutation.

**Permutation null** (frozen rule of `docs/analysis_plan_revision2_null.md`, adapted to bins). Predictions and fits are
held. Within each test fold, the target's responses (both trials) are reassigned among the qualifying stimuli of that
fold in that bin by a uniform random permutation; each stimulus is scored against its reassigned target on its own
units of the bin (same convention), and the channel median of D is recomputed. 1,000 permutations per direction; one
generator per direction, `numpy.random.default_rng([20261209, d])`, d = 0 to 3 in the direction order above; all 1,000
permutations of the D1 bin are drawn first, then those of the D2 bin (fold by fold); within a bin one permutation serves
every comparison. Reported: real channel median, null median, 95th and 99th percentiles, permutation p = (1 + #{null >=
real}) / (1 + 1,000). Descriptive second null: each stimulus scored against a target drawn uniformly with replacement
from the qualifying stimuli of its fold that share no channel with it (any fold if none), 1,000 draws,
`default_rng([20261210, d])`.

**Ignition.** Stimuli that trip the guard in the source or the target are excluded from that direction and counted; the
pilot rule bounds the fraction (20 %). Nothing else is done about ignition.

## Predictions

- **D1** (three hops). At any-edge hop 3, the reduction minus no correction holds at channel level (median > 0,
  p < 0.01) **and** its channel median exceeds the 99th percentile of the within-fold null, in each of the four
  directions.
- **D2** (four or more hops). The same comparison and rule at strong-edge hop >= 4, all four directions.
- **D3** (decay model). The reduction's score falls with any-edge distance: per channel, the mean score at hop 1
  exceeds that at hop 2, and hop 2 exceeds hop 3 (channels with qualifying stimuli at all three hops, at least 15; each
  step a Wilcoxon over channels, median > 0 and p < 0.01), in all four directions. Descriptive with it: a geometric
  model s(h) = s(1) rho^(h - 1) fitted to the per-hop stimulus medians (rho reported when all three are positive), and
  the per-hop medians of all three predictors on both adjacencies.
- Secondary (planned, not headline): D1_W and D2_W, the wiring correction minus no correction in the D1 and D2 bins,
  same rule and null.
- Descriptive only: any-edge hop >= 4 (qualifying stimuli, the comparison where computable); expected untestable.

## What the outcomes mean for the paper

- D1 holds: the wiring-based prediction beats no correction three synapses from the input on a library built to test
  it. D1 fails (testable): three synapses out it is no better than the source's own activity; the claim is limited to
  one and two synapses.
- D2 holds: the advantage persists at four or more strong-edge hops. D2 fails: it does not; the claim stops at three.
  D2 untestable: say so, with counts.
- D3 holds: the prediction degrades with distance as expected. D3 fails: the score does not fall step by step; report,
  do not reinterpret.
- No outcome changes an earlier verdict.

## Untestable when

No admissible pilot condition; fewer than 50 qualifying stimuli or 15 channels in a direction; V1 or V3 fails.

## Validity checks

- **V1** (dry run, before freezing): on the official library `dp_analyze.py --dry` reproduces the overall medians of
  the three predictors in `results/revision/results.json` and every R4 hop bin (stimuli, median active units, the
  three medians under the Table 2 convention) to 1e-4, all four directions.
- **V2**: the identity reassignment reproduces every real per-stimulus score in the null machinery.
- **V3**: the GPU check above.

## Outputs

`results/depth/{census,pilot,dryrun_official,results,gpu_hours}.json`; simulated counts in `results/depth/pilot_C*/`
and `results/depth/main/`; `docs/depth_results.md` generated by `scripts/dp_report.py`. GPU-hours reported.
