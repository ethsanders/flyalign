# Analysis plan: central cell types as stimulus channels

Frozen before the candidate types are drawn and before any simulation. Scripts: `scripts/xa_central_pick.py`,
`scripts/gpu_run.py`, `xa_library.py`, `xa_analyze.py`, `xa_controls.py`, `xa_change.py` and their report scripts,
all unchanged in what they compute; `cluster/job_central.sbatch`. Output `results/central/`,
`docs/central_results.md`, `docs/central_change_results.md`.

## Question

Every stimulus so far drives sensory neurons (touch and taste). W-diff with no extra passes already predicts most
of what the full predictor does, and a difference in summed input with no fitted parameter predicts much of the
change (`change_results.md`). A reader can fairly ask whether the result is confined to the first steps after
sensory input. Does it hold when the driven neurons are central cell types?

## Stimuli

**Candidate channels (annotations and wiring only).** A cell type is eligible if, in both connectomes: it has a
name without "unclear"; none of its neurons is sensory; every neuron has a side; it has at least five neurons on
each side; and every one of its neurons is net excitatory (the sum of its signed output synapse counts is above
zero), since the model has no spontaneous activity and inhibition alone evokes nothing. From the eligible types, 40
are drawn without replacement with seed 20261204. Nothing about their activity is looked at.

**How they are driven.** Exactly as sensory channels are: the neurons of the type on the stimulated side fire as
Poisson inputs at the nominal rate. After the weight calibration (unchanged; computed before anything is marked)
the driven types' neurons are marked as input neurons, so they are never read out and their types are never units.
Sensory neurons stay excluded from the units as before.

**Pilot, library, simulations.** As in the main study and by the same code: each candidate alone at 100 Hz for
0.5 s, two trials, in both connectomes and sides; a candidate that trips the ignition guard in any of the four
instances is dropped; the library is the same function of the surviving channels and the fixed seed (five folds,
singles twice, 26 mixtures of two or three channels per fold, the last six reserved, rates 20 to 100 Hz); two
trials; same model, guard and seeding.

**Not testable if** fewer than ten channels survive the pilot, or if in any primary direction fewer than half of
the test stimuli have a defined score (a stimulus that evokes no activity in the units has none). Either case is
reported as the outcome.

## Analysis

`xa_analyze.py` and `xa_controls.py` unchanged on the new library, then `xa_change.py`. Channel sets as the unit, as
in the controls study; the change analysis also requires single channels, as in its plan. "Holds" means in all
four primary directions.

- **Z0 (as K0).** W-diff beats no correction and beats the best learned map on unseen channels.
- **Z1 (as K1).** The gain needs the target's wiring: W-diff with the true target beats W-diff given the source's
  other side, and beats the restricted permutation.
- **Z2 (as C1 to C3).** The change predicted by W-diff is above zero, higher with the target's wiring than with the
  source's other side, and specific to the stimulus.

No direction of outcome is assumed. The transfer function is fitted again on this library's fitting folds, as in
every other study.

## What each outcome means

- Z0 to Z2 hold: the result is not confined to sensory input; the paper says so, with the limits below.
- Z0 fails against no correction: the result is limited to sensory channels, and the paper says that in the
  abstract and the Limits, with the numbers.
- Z0 holds against no correction but not against the best learned map, or Z1 or Z2 fail: reported as a partial
  result, as for the third connectome.
- Not testable: reported as such, with the pilot numbers.

## Checks before the real analysis

The change analysis is first run with `--dry` (target responses reassigned to other stimuli) on this library; none
of C1 to C3 may hold there. If one does, the analysis is not reported until the cause is understood.

## Limits known in advance

Forcing central neurons to fire as Poisson inputs is not a physiological stimulus. Types with at least five neurons
per side that are purely excitatory are not a random sample of central types. One draw of 40 candidates, one
library, one pair of connectomes, the same model and calibration. Channels that survive the pilot are those that do
not ignite the model, which selects for weak or local effects.
