# Plan: cell-type matches shuffled between the two connectomes

Written 2026-12-04, before any of the analyses below was run on the real target activity. Analysis only, on the
simulations of the official rerun (`results/crossanimal_official`), the main study's 25 channels and library.

## Why

The closest prior work (Peng and Li, unreviewed repository; `docs/related_work_closest.md`, caution 5) normalises
one connectome's inputs by a matched connectome's synapse counts and reports that with the matches shuffled much
of the gain in agreement remains (0.77 against 0.89). Part of their correction's effect is therefore normalisation
as such, not the specific matching. A referee will ask the same of the wiring correction here.

## What had been seen when this was written

- The controls study (`docs/controls_results.md`, K1b): with one permutation (seed 11) of all eligible types of the
  target's wiring, W-diff scores 0.256 to 0.352, far below no correction (0.591 to 0.683) and below the true target
  (0.841 to 0.908) in 4 of 4 directions. So a complete shuffle is already known to destroy the result, for one seed.
- Not seen: any other seed; any shuffle that keeps coarse properties of a cell type; any partial shuffle.
- The draft paper said this control "has not been run". That was too strong: K1b is one instance of it. What has not
  been run is what follows.

## What is computed (`scripts/xa_shuffle.py`)

Exactly the predictor and scoring of the controls study: W-diff with two further propagation passes, the transfer
function fitted on the source for each test fold, scores on the held-out fold, the same units, the same exclusion
of stimuli that tripped the guard, tests over distinct channel sets (Wilcoxon signed-rank; a comparison holds in a
direction when the median is positive and p < 0.01). The only change is the target wiring given to W-diff: its
eligible cell types are relabelled by a permutation, as in K1b. The target's activity and the scoring keep the
true matching. Sensory groups are not eligible and stay in place.

Shuffle levels (seeds 1 to 20 for A, B, C; seeds 1 to 10 for each fraction of D):

- **A, complete**: all eligible types permuted among themselves (K1b with other seeds).
- **B, within class**: permuted only among types of the same FlyWire `cell_class` (majority class of the type's
  FlyWire neurons; types with no class form one stratum).
- **C, within class and size**: as B, and also the same size bin, by the number of FlyWire neurons of the type
  (1 to 2, 3 to 6, 7 to 20, 21 or more). Strata with one type stay in place; the share of types moved is reported.
- **D, partial**: a random 10 %, 25 % or 50 % of the eligible types permuted among themselves, the rest in place.
  Descriptive only.

Check before anything is read: level A with seed 11 drawn exactly as in `scripts/xa_controls.py` must reproduce the
K1b medians of `results/controls/results.json` to four decimals in all four directions.

## Predictions

- **H1 (the matching matters).** At each of the levels A, B and C, W-diff with the true target beats W-diff with
  the shuffled target in all four primary directions, for every one of the 20 seeds.
- **H2 (it is not coarse normalisation).** At level C, the strictest shuffle, the shuffled W-diff keeps less than
  half of the true W-diff's gain over no correction: in every direction, the median over the 20 seeds of
  (shuffled W-diff minus no correction, median over channel sets) is below half of (true W-diff minus no
  correction, median over channel sets).

## What each outcome means

- H1 and H2 hold: the gain depends on which cell type is which, beyond class and size. The paper says so and gives
  the numbers of level C.
- H1 holds and H2 fails: the right matching is better than a shuffled one, but a class-and-size-preserving shuffle
  keeps half or more of the gain. Then part of the result is coarse normalisation, as in Peng and Li; the paper
  says so with the fraction kept, and the claim's sentence "the gain needs that connectome's wiring" is narrowed to
  what K1a and this study support.
- H1 fails at B or C for some seeds: reported per level with the number of seeds; the same narrowing applies.
- Level D and the fraction of the gain kept at levels A and B are reported whatever they show.

## Limits stated in advance

One pair of connectomes, four simulated instances, 25 touch and taste channels; the four directions are not
independent. The strata use FlyWire's class annotation and FlyWire neuron counts. A shuffle within class and size
is one definition of "coarse properties kept"; others (input counts, neuropil) are not tried. Only the wiring given
to the predictor is shuffled; shuffling which unit is scored against which is a different control and is not run.

## Before freezing

A dry run with `--dry` (the target's responses reassigned to other stimuli, so no real score exists) to show that
the code runs and the output has the planned shape. The reproduction check is skipped in the dry run.

## Dry run (2026-12-04, job 24224 on <cluster-login-host>, before freezing)

`--dry --seeds 2`: ran in 75 s; 6,949 eligible types; 39 strata at level B, 86 at level C; output of the planned shape.
With the target responses reassigned to other stimuli the code still printed H1 True and H2 True. So H1 can hold
for a reason that has nothing to do with stimulus-specific prediction: a shuffled wiring may simply give a worse
pattern against any response of the target. This was seen before any real score and changes no prediction, but it
is said here so that H1, above all at level A, is not read as more than it is. The comparison that carries weight
is level C and the fraction of the gain kept there; level D shows how fast the gain falls as matches are broken.

**Frozen 2026-12-04.** The analysis is run by `cluster/job_shuffle.sbatch analyze`; the results document is written
by `scripts/xa_shuffle_report.py`.
