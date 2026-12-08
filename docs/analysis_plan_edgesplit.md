# Analysis plan: which connections exist, or how strong they are? (synapse-detector split)

**FROZEN 2026-12-08**, before any simulation of the two builds below. Prompted by `docs/review_cold_2026-12-08.md`
(M5): the synapse-detector study (`docs/analysis_plan_syndet.md`, `docs/syndet_results.md`) found that changing only
the detector on identical FlyWire neurons (Buhmann to Princeton) moves simulated activity by an amount comparable to
the difference between FlyWire and the male CNS, but did not separate the two ways the tables differ: which pairs are
connected (13,447,535 pairs in both, 6,323,027 Princeton-only, 1,644,448 Buhmann-only) and how many synapses a shared
pair has. Scripts: builders in `scripts/sd_common.py`, simulation `scripts/sd_run.py --out results/edgesplit`, analysis
`scripts/es_analyze.py`, report `docs/edgesplit_results.md`.

## Builds (FlyWire v783 neurons, types, sides, signs and stimulated neurons throughout)

- **fwB**: the shipped model (Buhmann). **fwP**: Princeton-built, calibrated to fwB (the syndet primary build).
- **fwHw (weights only):** the Buhmann table with the count of every pair present in both tables replaced by its
  Princeton count. Edge set: Buhmann's. fwB to fwHw changes only the strength of shared connections.
- **fwHe (edges only):** the Princeton edge set, with the Buhmann count on every pair present in both tables and the
  Princeton count on Princeton-only pairs; Buhmann-only pairs removed. fwB to fwHe changes only which pairs are
  connected (and the strength of the added ones, which have no Buhmann count).
- Signs: every presynaptic neuron keeps its shipped sign (Princeton-label fallback as in syndet). Both builds are
  calibrated to fwB by the project rule (`Brain.calibrate_to`), as fwP is; the calibration is reported.

New simulations: fwHw and fwHe, both sides, the official stimulus library, two trials, same model, guard and seeding
as syndet (4 runs; about 1 GPU-hour on the L40S node, pinned to its allocated GPU).

## Analysis (descriptive; no prediction is made)

Groups, eligibility, metric, stimuli (those tripping the guard in none of the brains compared) and channel-set and
channel-level statistics as in syndet and `docs/analysis_plan_revision.md` (R3).

- **Check first.** fwB and fwP scores reproduce `results/syndet/results.json` (D1 medians, both sides) to 1e-4; if
  not, nothing else is read.
- **Size of each change.** Score of no correction from fwB to each of fwHw, fwHe, fwP (correlation of fwB's response
  with the other build's trials), both sides; and its shortfall from fwB's own trial-to-trial ceiling.
- **Share.** For fwHw and fwHe: (ceiling - score) / (ceiling - score of fwP), median over stimuli: the share of the
  full detector change that the weights alone or the edges alone produce. The two shares need not sum to one
  (interaction); the sum is reported.
- **Correction.** W-diff from fwB to each build and back, against no correction (channel-level test of R3): does the
  wiring model correct a pure weight change and a pure edge change?

## Reading, fixed now

The larger share names the main source of the detector effect. If both shares are below 0.5, the effect is mostly an
interaction and is reported as such. None of this changes an earlier verdict.
