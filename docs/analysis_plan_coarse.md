# Analysis plan: coarse corrections against the full wiring correction

Analysis only, on the simulations of the official rerun. Script `scripts/xa_coarse.py`, job
`cluster/job_coarse.sbatch`. Frozen before it is run on the real target activity.

## Why

The shuffle control (`shuffle_results.md`) gives W-diff a relabelled target wiring. A relabelled wiring is a wrong
wiring: it scores below no correction, so it shows that the right matching is needed, not what a correction built
only from coarse properties would achieve. The closest prior work (Peng and Li) reports that its own correction
keeps most of its effect when matches are shuffled, which suggests coarse normalisation. This analysis builds two
coarse corrections and compares them with the full one.

## The two coarse corrections

Both give W-diff, in place of the target's wiring, the **source's** wiring rescaled with coarse quantities of the
target; group sizes are the source's. Everything else (units, folds, transfer function fitted on the source, two
extra passes, scoring against the true target) is as in `scripts/xa_controls.py`.

- **Input totals.** Every postsynaptic group's incoming weights are scaled by one factor, so that its unsigned
  synaptic input per neuron equals that of the same group in the target. This keeps which partners a cell type
  listens to and in what proportion, and takes from the target only how much input each type receives.
- **Class-and-size blocks.** Groups are assigned to strata by the majority FlyWire cell class of the type, the size
  bin of the type (1 to 2, 3 to 6, 7 to 20, 21 or more FlyWire neurons; types absent from FlyWire form their own
  class) and the half of the frame (stimulated side or the other). Every entry of the source's wiring is scaled by
  the ratio, target over source, of the unsigned input per postsynaptic neuron summed over its (presynaptic stratum,
  postsynaptic stratum) block. This takes from the target only how strongly classes of cells connect.

## Scores and tests

Level score (pattern correlation with the target's response) and change score (the partial score of
`analysis_plan_change.md`), on test stimuli of held-out channels, four primary directions. A comparison holds in a
direction when it holds over distinct channel sets and over single channels, each with a positive median and
Wilcoxon p < 0.01.

- **G1.** The full correction beats each coarse correction on the level score, in all four directions.
- **G2.** Each coarse correction keeps less than half of the full correction's gain over no correction (medians
  over channel sets), in every direction.

Reported without a prediction: whether each coarse correction beats no correction; the change scores; the spread of
the scaling factors.

## What each outcome means

- G1 and G2 hold: the result is not coarse normalisation, in the sense of these two constructions.
- G1 holds, G2 fails for a correction: that coarse property carries half or more of the gain; the paper says which
  and how much, and the claim about cell-type-specific wiring is narrowed to the remainder.
- G1 fails: the full wiring is not shown to add to that coarse correction; the title's "cell-type wiring
  differences" is not supported beyond it and is reworded.

## Reproduction check and dry run

The script recomputes the level scores of no correction and W-diff; the medians must equal
`results/controls/results.json` to four decimals. `--dry` reassigns target responses to other stimuli and is run
before freezing; what it showed is recorded below.

## Limits known in advance

Two constructions of "coarse" among many; strata from FlyWire's annotation. Same pair of connectomes, simulations
and 25 channels as the main study. The coarse corrections use the source's wiring as their base, so they also carry
whatever the source's own cell-type wiring predicts.

## What the dry run showed (target responses reassigned to other stimuli; no real score)

One dry run of about one minute (job 24684). All level and change scores lay between -0.004 and +0.007; G1 did not
hold in any direction for either correction (full minus coarse over single channels: medians 0.000 to +0.001, p
0.03 to 0.89). The "fraction of the gain kept" is a ratio of two numbers near zero there (-0.2 to +2.0) and means
nothing in the dry run; G2 is read only together with a true gain that is itself established. 116 strata per frame
half. The median scaling factors were 0.89 to 0.91 (input totals) and 0.83 to 0.89 (blocks).
