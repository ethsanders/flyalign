# Analysis plan: the analysis-only controls repeated for the reduction (stream A1, campaign of 2026-12-09)

**FROZEN 2026-12-09.** Written 2026-12-09, before any quantity defined below is computed on real target activity. Analysis only: it reads
existing spike counts; nothing is simulated. If any part turns out to need a new simulation, that part is stopped and
reported, not run. Script `scripts/r2c_analyze.py` (job wrapper `cluster/job_r2c.sh`), output
`results/revision2_controls/results.json`, report `docs/revision2_controls_results.md` written by
`scripts/r2c_report.py`. Prompted by `docs/review_cold_2026-12-09.md`, major issue M1 and ranked fix 1.

## Question

The paper now leads with the reduction (S-forward: the stimulus-driven, threshold-linear cell-type reduction whose
three scalars, threshold, slope and input gain, are fitted on the source connectome, run through the target's
wiring). Almost every control was run only on the wiring correction (W-diff). Do those controls hold for the
reduction?

## What had been seen when this was written

Already computed and read, for the reduction, in earlier result files: its median score in the main study, the five
further libraries, the central-channel study and the calibration study (`results/controls`, `results/replib/*/controls`,
`results/central/controls`, `results/calib/*/controls`: medians of `S_forward` and `S_forward_source`, and
channel-set tests of S-forward against no correction and of target against source wiring); the Princeton-build D4
medians (`results/syndet`); the change-score medians of "S-forward minus source" and of the "stimulus-only change"
(`results/change`, `results/central/change`; no controls of them); R1 to R3 of `docs/revision_results.md`.

Not computed for the reduction before this plan: the source's other side, the permuted target and the target's other
side (K1a to K1c); the cell-type shuffles; the coarse corrections; the high-confidence types; the units without direct
input (K4); the wrong-wiring and stimulus-specificity controls of the change score; the model classes and the
mismatch variants; and the channel-level test for any of the robustness studies.

## Data and builds (all existing; male source official, side rule `wiring_matched`)

| study | simulations | brains | original analysis and results |
|---|---|---|---|
| main (section 3, matching, change, K4) | `results/crossanimal_official` | FlyWire v783, male CNS calibrated | `xa_controls.py`, `xa_shuffle.py`, `xa_coarse.py`, `xa_matching.py`, `xa_change.py`; `results/{controls,shuffle,coarse,matching,change}` |
| five extra libraries | `results/replib/s20261211` to `s20261215` | as main | `xa_analyze.py`, `xa_controls.py`; `results/replib/*/controls` |
| weight scale | FlyWire of the main study; male from `results/calib/sim_m{0.5,0.7,0.85,1.2,1.4,2.0}` | as main; informed reading: male group wiring times the multiplier | `job_calib.sbatch`; `results/calib/m*_{nominal,informed}/controls` |
| mismatch | `results/crossanimal_official_mismatch_{A,B}` | as main (the predictor is not told) | `xa_analyze.py` |
| model classes | `results/modelclass_{het,het_indep,cond,rate}` | as main (the predictor is not told) | `xa_analyze.py`; all four testable (`results/modelclass_summary.json`) |
| non-sensory drive | `results/central` | as main, central types driven (`FLYALIGN_XA_DRIVEN`) | `xa_controls.py`, `xa_change.py`; `results/central/{controls,change}` |
| Princeton build | `results/syndet` (fwP, fwP1, maleP) with the official fwB, maleB | `sd_common.load` | `sd_analyze.py` D4; `results/syndet` |

## The reduction and its controls (one definition for all studies)

Per direction (source A, target B), per held-out channel fold, everything fitted on A's fitting folds only, exactly as
in `xa_controls.py` and `rv_analyze.py`: threshold and slope of the transfer function (`fit_transfer`), the input
gain (stimulated groups, through the origin), two extra passes. **The reduction** = `s_forward(nominal input of B,
wiring of B)`. A control replaces the target's wiring by another wiring; **the nominal input is always that of the
instance whose wiring is used** (rate times that instance's number of stimulated neurons over its group size),
because the reduction takes both from the target:

- **source wiring** (R1b's reference, K2's analogue): A's wiring and input.
- **K1a, source's other side**: the other side of A, mirrored into the frame, with its input.
- **K1b, restricted permutation**: B's wiring with eligible non-sensory types permuted (seed 11, as in `xa_controls.py`); B's input.
- **K1c, target's other side**: the other side of B, mirrored; its input. No prediction.
- **Shuffles** (`xa_shuffle.py`, identical permutations): A complete, B within class, C within class and size,
  seeds 1 to 20 each; D partial 10, 25, 50 %, seeds 1 to 10 each. B's wiring relabelled, B's input (sensory groups
  are not eligible and stay in place).
- **Coarse corrections** (`xa_coarse.py`, identical construction): A's wiring rescaled to B's unsigned input totals
  per postsynaptic group, or to B's class-and-size block totals; group sizes and input of A (a coarse correction
  takes only coarse wiring quantities from B).

Units, eligibility, the ignition exclusion and the score are those of the original studies; "no correction" (r0) is
A's activity; "best learned" is the best of r1, r2, r3, ridge_cf and kernel_ridge by test median (as K0 and R3; the
model-class and mismatch plans compared with r1 to r3 only; the stricter set of five is used everywhere here).

**Change score** (`xa_change.py`: same partial score given the source, same four trial combinations), for two
predicted changes. *Reduction minus source*: S-forward minus the source trial. *Reduction referenced to the source*:
S-forward with B's wiring minus S-forward with A's wiring (the "stimulus-only change" there). Wrong-wiring control:
the same with K1a's wiring and input in place of B's. Stimulus specificity: the share-based specificity value of
`xa_change.py`, computed with the reduction's predicted change.

**Matching**: the 2,524 high-confidence types of `results/matching/mask.json`; units restricted to those types (and to
the rest); predictors not refitted. **K4**: units of types with no direct synapse from any stimulated group in either
connectome of the direction; not testable below 200 units.

## Test (all predictions)

The channel-level test of `docs/analysis_plan_revision.md` (R3): per-stimulus difference averaged over the analysed
held-out stimuli containing each channel (a mixture counts for each of its channels); Wilcoxon signed-rank over
channels, two-sided; **holds** when the median is above 0 and p < 0.01; bootstrap 95 % interval of the median (10,000
resamples, seed 20261208). The channel-set test is reported next to it for comparison with the original documents. A
prediction holds when its comparison holds in **all four** primary directions (FlyWire left to male left, male left to
FlyWire left, and the same on the right), unless stated. The four directions reuse one pair of connectomes and are not
pooled. For every study and direction the report gives the reduction's median score, the reduction minus each control,
and the reduction minus no correction. Fractions of gain kept use channel-level medians.

## Predictions (mirroring the W-diff predictions of the original plans)

Main study:
- **Q0 (K0).** The reduction beats no correction and beats the best learned map.
- **QK1 (K1).** The reduction with the target's wiring beats it with the source's other side (K1a) and with the
  restricted permutation (K1b). K1c and the source wiring are reported (the latter is R1b, already tested).
- **QH1 (H1).** At shuffle levels A, B and C the reduction with the true target beats it with the shuffled target,
  for every one of the 20 seeds.
- **QH2 (H2).** At level C, the median over the 20 seeds of (shuffled reduction minus no correction) is below half of
  (true reduction minus no correction), in every direction. Level D is descriptive.
- **QG1 (G1).** The reduction with the target's wiring beats each of the two coarse corrections.
- **QG2 (G2).** Each coarse correction keeps less than half of the reduction's gain over no correction, in every direction.
- **QMT1, QMT2 (MT1, MT2).** On units of high-confidence types the reduction beats no correction, and the best
  learned map. **QMT3 (MT3).** In every direction its gain over no correction on those units is at least half its
  gain on all units.
- **QC1 to QC3 (C1 to C3), for each of the two predicted changes.** The change score is above zero (C1); higher with
  the target's wiring than with the source's other side (C2); the specificity value is above zero (C3).
- **QK4 (K4).** On units without direct input the reduction beats no correction and the best learned map.

Robustness:
- **QMC1, QMC2 (MC1, MC2), per model class (H, Hi, C, R).** The reduction beats no correction (QMC1), and the best
  learned map (QMC2). MC1's extra rule, a positive fold median in at least 4 of 5 folds, is reported. MC3 concerns
  learned maps only and has no analogue.
- **QM1 (M1), per mismatch variant (A, B).** The reduction beats no correction. **QM2 (M2, descriptive)**: the number
  of directions in which it scores lower than in the matched-model study. M3 has no analogue.
- **QN1, QN2 (N1, N2), per extra library.** The reduction beats no correction and the best learned map (QN1); the
  target's wiring beats K1a and K1b (QN2).
- **QCal1 (C1 of the calibration plan, informed reading).** The reduction beats no correction at every testable
  multiplier among 0.7, 0.85, 1.2 and 1.4, with at least three testable. **QCal2 (C2, nominal reading).** It does at
  0.85 and 1.2, both testable. Testable: at least 90 of the 180 stimuli in every direction. The whole curve, the best
  learned map and K1a are reported without prediction.
- **QZ0 to QZ2 (Z0 to Z2), non-sensory drive.** As Q0, QK1, and QC1 to QC3 for both predicted changes.
- **QD4 (D4), Princeton build.** fwP and maleB: the reduction beats no correction and the best learned map
  (primary). fwP1 and maleP: the same (secondary). Not testable if fewer than 90 stimuli remain in a direction.

## What each outcome means for the paper

- All hold: the controls that supported W-diff support the reduction; the abstract's sentences on needing the right
  cell-type wiring, on the change score and on robustness may name the reduction.
- QK1, QH1 or QG1 fail: the reduction's gain is not shown to need the target's specific wiring; the abstract may not
  say so of the reduction. Stop and report to the coordinator (campaign rule 6).
- QH2 or QG2 fail: part of the reduction's gain is coarse normalisation or class-and-size structure; the fraction kept
  is reported and the claim narrowed.
- QMT1 to QMT3 fail: the reduction's gain rests on doubtfully matched types; reported and the claim narrowed.
- QC1 fails for a predicted change: the reduction is not shown to predict the change in that form; QC2 or QC3 fail:
  its predicted change is not shown to need the target's wiring, or to be specific to the stimulus. "Picks out the
  cell types that change most" may then be said only of the predictor for which it held.
- QK4 fails: the reduction's result is stated as holding next to the stimulated neurons only.
- A robustness prediction fails: the result for the reduction is limited accordingly (model class, mismatch, library,
  scale, central drive or detector named) and reported with the same weight as the original result.

## Ignition and testability

Stimuli that tripped the ignition guard in either instance of a direction are excluded, as in every original
analysis; the reduction never sees source activity on test stimuli, but the same stimuli are used so that comparisons
stay paired. Not testable: a calibration multiplier or Princeton direction with fewer than 90 analysed stimuli; K4 or
a matching subset with fewer than 200 units. The model classes were all testable under their plan's rules.
Not-testable cases count neither for nor against.

## Validity checks (must pass before anything else is read)

Recomputed medians of r0, W-diff and the reduction (and the reduction with source wiring) equal, to 1e-4:
`results/controls` (main); `results/revision` (S-forward and source wiring); `results/matching` (r0 and W-diff on
high-confidence units); `results/change` (the two predicted changes); each library's and calibration point's
`controls/results.json`; `results/central/controls` and `results/central/change`; the `new_channels` medians of r0 and
W-diff in the mismatch and model-class results; the D4 medians of `results/syndet` (Buhmann, primary, secondary). If a
check fails, nothing from that study is reported until the cause is found.

## Limits known in advance

One pair of connectomes for most studies; four directions not independent; channels of one fold share a fit; the
channel-level test reduces but does not remove dependence. The input given with a control wiring is that instance's
own; the alternative (the target's input with the control wiring) is not tried. The change score inherits the limits
of `docs/analysis_plan_change.md`.

## Dry run (before freezing)

`--dry` reassigns the target's responses to other stimuli (one fixed permutation), so that no real score exists. Run
on <cluster-login-host> (jobs 29619 to 29622, 29657 to 29660) to check the code end to end. What it showed: the main study
(all controls, shuffles, coarse corrections, subsets and change scores) ran in 405 s; the central study with change
scores in 67 s; the Princeton builds in 178 s; the five libraries in 227 s; one calibration point in 57 s; the first
mismatch variant in 53 s (mismatch and model classes use the same code path as the libraries). No reproduction check
is made in a dry run and no score was read; nothing in the plan was changed by it.
