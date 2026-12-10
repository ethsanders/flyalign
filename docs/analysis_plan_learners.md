# Plan: learned maps with widened grids and clipped predictions (audit finding 7)

Written 2026-12-03 and frozen by the commit that carries this sentence. Before freezing, nothing below had been run
on brain data except the dry run described in its own section (job 23642, from the draft commit b28f5e9): the seven
unit tests passed, and the settings the frozen grids select for `ridge_cf` and `kernel_ridge` in fold 0 equal those
stored in `results/baselines`. Every score that run printed was computed on shuffled targets.

Scripts: `src/flyalign/learners_ext.py` (new; `src/flyalign/learners.py` is not changed), `scripts/xa_learners.py`,
`scripts/xa_learners_report.py`, `cluster/job_learners.sbatch`, `tests/test_learners_ext.py`. Output
`results/learners/` and `docs/learners_results.md`. Analysis only: no new simulation.

## Question

The claim says that maps learned from the two connectomes' paired activity gain little on stimulus channels they were
not fitted on, and that the wiring correction (W-diff) is ahead of the best of them. The audit
(`docs/audit_2026-12-02.md`, finding 7) found two weaknesses in the learned maps that statement rests on:

- their hyper-parameters were mostly selected at the edge of the grids, so "gain at most 0.019" is an edge value;
- the ridge-family predictions were not clipped at zero, while W-diff and the kernel ridge were.

Does the statement survive when the grids are widened until the selection no longer sits on an improving edge, and
every learned prediction is clipped to the range a firing rate can take?

## What had been seen when this was written

From `results/baselines/pair_*.json` (the frozen run of `docs/analysis_plan_baselines.md`; four primary directions,
five training-set sizes, five test folds: 100 selections per learner on new channels):

- `ridge_cf`, penalty: 59 selections at 1e3 and 28 at 1e4, the top two of seven values (87 of 100, as the audit
  reports); 28 at the top value; none below 10.
- `reduced_rank`: penalty at the top value (1e3) in 90; rank at the top value (16) in 59 and at the lowest (1) in 6.
- `kernel_ridge`: penalty at the top value (10) in 61 and at the lowest (1e-3) in 3; width at the top value (4) in 53
  and at the lowest (0.5) in 7.
- `mlp_robust` (the corrected MLP, post hoc in that study): weight decay at the top value (10) in 83 and at the
  lowest (1e-3) in 9; 64 hidden units in 80 and 256 in 20 (a grid of two values, so both are edges).
- `wired_ridge` (hybrid): penalty at the top value (1e4) in 21 and at the lowest (1e-2) in 1.
- The ladder of the main study (tuned by a cross-validation that mixes channels): the ridge rung's penalty at its
  lowest value in 2 selections and never at its highest; the per-unit gain's penalty at its lowest value in 24 and
  never at its highest.
- Size of the learned gain in that run, activity-only learners with a defined score: the paired median gain over no
  correction is at most 0.019 (`ridge_cf`, twice the paired data, FlyWire right to male right); the difference
  between the two medians is larger, up to 0.068 (`kernel_ridge`, current size, FlyWire right to male right, 0.659
  against 0.591). Both ways of stating the gain are reported below.
- Scores of r0 and the ridge family are defined on 162 to 173 test stimuli per direction, those of W-diff and the
  kernel ridge on 164 to 176 (a score is undefined when a prediction is constant).

From reading the code (`src/flyalign/learners.py`, `src/flyalign/translate.py`):

- `Ridge.predict`, `ReducedRank.predict` and the ladder's ridge rung return unclipped values; `KernelRidge`, both
  MLPs, `WiredRidge` and W-diff clip at zero. None has an upper limit.
- The ridge penalty is the grid value times the mean squared entry of the fitting frames. The mean eigenvalue of the
  matrix being regularised is that quantity times the number of units, so with 2,273 and 1,631 units the top grid
  value 1e4 is a penalty of 4.4 and 6.1 mean eigenvalues. The leading directions, which are far above the mean, are
  therefore only lightly shrunk at the top of the frozen grid: the top of the grid is not close to "no correction",
  and widening it explores settings that have not been tried.

Also known when this was written, from other studies on the same simulations: the wiring correction beats the best
learned map of the controls study in all four directions (`docs/controls_results.md`), and loses that lead when the
male weight scale is 1.4 times its calibrated value (`docs/calib_results.md`).

No learner has been fitted to brain data on a widened grid, and no clipped ridge prediction has been scored.

## What is computed

**Data, units, test and fitting sets** exactly as in `scripts/xa_baselines.py`: the official rerun
(`results/crossanimal_official/`, 25 touch and taste channels in 5 folds, 180 stimuli) and the additional fitting
stimuli (`results/crossanimal_ext/`). New-channel test in the four primary directions: for each fold, test on the
main library's stimuli of that fold, fit on the other four folds. Two training-set sizes: the current one (x1, 118
to 120 fitting stimuli) and four times as many (x4, 472 to 480), the largest the baselines study has.

**Learners.** Activity-only: `gain_cf` (new here: the ladder's per-unit gain, tuned by leaving channel folds out, so
that every rung with a hyper-parameter has a channel-fold-tuned counterpart), `ridge_cf`, `reduced_rank`,
`kernel_ridge`, `mlp_robust`. Hybrid, kept apart: `wired_ridge`. The planned MLP of the baselines study is not run;
its defect is documented there and `mlp_robust` takes its place (trained on CPU here). The ladder rungs r1, r2 and
r3 are computed as in the main analysis, and r3 also clipped.

Each learner is scored in three variants: (i) frozen grid, not clipped, which is the earlier analysis; (ii) the same
fitted model, clipped; (iii) widened grid with clipping in the inner cross-validation and at test.

**Clipping rule.** Every prediction of a learned map in variants (ii) and (iii) is limited to 0 to 454.5 Hz, the
reciprocal of the model's refractory period (2.2 ms). No analysed unit contains a stimulated neuron (the eligibility
rule of the main analysis), so no group rate can exceed that. W-diff is left as in the main analysis (clipped at
zero only), so that its numbers stay those already reported; the upper limit can only help the learned maps.

**Widening rule.** For each learner, test fold and size the search starts from the learner's frozen grid. All
settings of the current grid are scored by the inner cross-validation (whole channel folds left out among the
fitting folds, pooled median of the primary metric, predictions clipped) and the best setting is taken (first
maximum in grid order). For each hyper-parameter on which the best setting is the lowest or the highest value of the
current grid, let d be the best score minus the best score among the settings whose value of that hyper-parameter is
the neighbouring one further in. If d > 0.001 the grid gains one value on that side, the edge value multiplied or
divided by the step in the table, unless the edge value is at the hyper-parameter's bound or six values have already
been added on that side. All settings with the new value are scored and the rule is applied again, until no grid
grows. Each search therefore ends, per hyper-parameter, in one of four states: **inside** the grid; on a **plateau**
(at an edge, d not above 0.001); at a **bound**; at the **cap** (at an edge, still improving after six added
values). The tolerance 0.001 and the cap of six are fixed now.

| learner | hyper-parameter | frozen values | step | bound |
|---|---|---|---|---|
| `gain_cf` | penalty | 1e-2 to 1e4, seven values | x10 | none |
| `ridge_cf` | penalty | 1e-2 to 1e4, seven values | x10 | none |
| `reduced_rank` | penalty | 1e-1, 1e1, 1e3 | x100 | none |
| | rank | 1, 2, 4, 8, 16 | x2 | 1 to 512 (more than the fitting stimuli, so no restriction) |
| `kernel_ridge` | penalty | 1e-3, 1e-1, 1e1 | x100 | none |
| | width | 0.5, 1, 2, 4 | x2 | none |
| `mlp_robust` | hidden units | 64, 256 | x4 | 16 to 1024 |
| | weight decay | 1e-3, 1e-1, 1e1 | x100 | at most 1e3 (learning rate times decay equal to 1; beyond it the decay step overshoots) |
| `wired_ridge` | penalty | 1e-2, 1, 1e2, 1e4 | x100 | none |

**Statistic.** As in the controls study: per-stimulus differences are averaged within each distinct (fold, channels)
set, and a Wilcoxon signed-rank test is run over the sets. A comparison holds in a direction when the median over
sets is above zero and p < 0.01; a prediction holds when that is so in all four primary directions.

**Best learned map.** In each direction and at each size: the activity-only learned predictor with the highest
median over test stimuli, among every variant computed here (the ladder rungs, r3 clipped, and variants (i) to (iii)
of the five activity-only learners). Choosing by the test median favours the learned maps. A predictor is a
candidate only if its score is defined on at least 90 % of the test stimuli on which r0's score is defined; the
others are listed with their counts.

**Check before anything is read.** With the frozen grids and without clipping the script must reproduce, to four
decimals, the medians of `results/baselines` at both sizes (r0, r3, W-diff, `ridge_cf`, `reduced_rank`,
`kernel_ridge`, `wired_ridge`) and of `results/controls` at the current size (r0, r1, r2, r3, `ridge_cf`,
`kernel_ridge`, W-diff). If it does not, nothing is reported until the cause is found. The MLP's medians are shown
next to the stored ones without being part of the check (CPU here, GPU there).

## Predictions

- **L1.** At the current training size, W-diff beats the best learned map in all four primary directions.
- **L2.** At four times the paired data, the same.
- **L3 (the learned gain stays small).** In no direction and at neither size does an activity-only learned map
  (any candidate variant) gain a quarter of what W-diff gains over no correction, both gains taken as the median
  over channel sets of the difference from r0.
- **L4 (hybrid).** W-diff beats `wired_ridge` (widened grid, clipped) in all four directions at both sizes.

Reported without prediction: every learner's medians in the three variants; W-diff against each learner separately;
the largest learned gain as the median over channel sets and as the paired median over test stimuli (the quantity
that was 0.019); where every search ended and how far each grid was widened; what clipping alone changes.

## What each outcome means

- **L1 holds:** the lead of the wiring correction over learned maps does not depend on narrow grids or on unclipped
  predictions. The claim keeps its sentence, with the new numbers.
- **L1 fails:** the claim's wording about learned maps changes. A learned map tuned on a wide enough grid matches or
  beats the wiring correction on unseen channels in at least one direction; `docs/claim.md` and the paper say which
  one, where, and by how much, the earlier statement is withdrawn, and Ethan is told (a planned prediction failing
  in a way that changes the claim).
- **L2 fails while L1 holds:** the lead holds at the amount of paired data of the main study and not at four times
  as much. The claim is then stated for the amount of paired data tested, and the learning curve is said to be
  closing.
- **L3 fails while L1 holds:** "gain little" is no longer the wording; learned maps then carry over to unseen
  channels to a stated extent, and the claim is about the wiring correction being ahead, not about learned maps
  failing. Whatever L3's outcome, the largest learned gain found here replaces "at most 0.02" wherever it is written.
- **L4 fails:** wiring used as structure for a learned map does as well as the wiring correction. The contrast in
  the claim is then between using the wiring and not using it, not between a forward model and a learned map.
- **A search ends at the cap:** for that learner the grid cannot be called wide enough. The outcome of L1 to L4 is
  reported for the grids searched and the document says so; the cap is not raised afterwards without a new plan.
- **Clipping alone** changes a learner's score by more than widening does: reported as the answer to the audit's
  second point, whichever way it goes.

## Dry run

`bash cluster/job_learners.sbatch dry` tests the code without showing a result of this plan: the unit tests on
synthetic frames, then one direction with one test fold, three learners, at most two widening steps and **the target
stimuli shuffled** (a fixed permutation), so that every score it prints is meaningless. The only thing it computes on
unshuffled data is which setting the frozen grid selects for `ridge_cf` and `kernel_ridge` in fold 0, which
`results/baselines` already records and which it must reproduce.

## Cost

CPU only. Four processes, one per direction, sixteen threads each; an hour or two (the MLP is the slow part).

## Limits known in advance

- Six learners. Widening the grids shows that these learners were not held back by their grids; it does not show
  that no map learned from paired activity could do better.
- One pair of connectomes, touch and taste channels, simulated activity; the four directions share four simulated
  instances and are not independent.
- The ladder rungs keep their grids and their mixed-channel tuning, as in the main analysis; their channel-fold-tuned
  counterparts (`gain_cf`, `ridge_cf`) are the ones widened.
- The MLP stays small and is trained for a fixed number of steps.
- A plateau is judged on the inner cross-validation; a better setting far beyond a plateau would not be found.
