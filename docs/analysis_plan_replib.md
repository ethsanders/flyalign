# Plan: the main result on further stimulus libraries

Written 2026-12-03, before any library of this plan was built or simulated. Scripts: `scripts/rl_library.py` (new),
`scripts/gpu_run.py`, `xa_analyze.py`, `xa_controls.py`, `xa_controls_report.py` (all unchanged), `scripts/rl_report.py`
(new), `cluster/job_replib.sbatch`. Output `results/replib/s<seed>/`, `docs/replib_s<seed>_results.md` and
`docs/replib_results.md`.

## Question

The main result (`docs/official_rerun_results.md`, `docs/controls_results.md`) rests on one stimulus library: 180
stimuli over 25 touch and taste channels, drawn with one seed, with one partition of the channels into five folds.
Does it hold on libraries drawn with other seeds, that is, with other partitions into folds, other mixtures and
other rates?

## What had been seen when this was written

Every result to date, all on the one library (seed 20261202) or on variants of the brains simulated with it. Nothing
from the libraries of this plan: they did not exist.

## Stimuli and simulations

- Five libraries from `xa_common.build_library` with the main study's 25 channels
  (`results/crossanimal_official/library.json`) and the seeds 20261211, 20261212, 20261213, 20261214, 20261215.
  Everything else as in the main study: five folds of five channels, each channel alone twice, 26 mixtures of two or
  three channels per fold of which the last six are reserved, rates uniform between 20 and 100 Hz; 180 stimuli each.
- The pilot is not repeated: the channel list is the main study's.
- Simulations as in the official rerun: FlyWire and the male CNS from the official files, both sides, the male
  weight scale from the calibration rule, 0.5 s, two trials, the same guard and seeding rule, `gpu_run.py`.

## Analysis

`xa_analyze.py` and `xa_controls.py`, unchanged, on each library by itself. Statistic: channel sets, as in the
controls study; a comparison holds in a direction when the median over channel sets is above zero and p < 0.01; it
holds in a library when that is so in all four primary directions. A library in which fewer than 90 of the 180
stimuli can be analysed in some direction (guard trips) is not testable and does not count as held.

- **N1.** In each of the five libraries, W-diff beats no correction and beats the best learned map on unseen
  channels (K0).
- **N2.** In each of the five libraries, the gain needs the target's wiring: W-diff with the true target beats
  W-diff given the source's other side, and beats the restricted permutation (K1a, K1b).
- **Reported without prediction:** K2, K3, K4 and K5 in each library; for every median its range over the six
  libraries (the original and the five); guard trips.

## What each outcome means

- N1 and N2 hold: the result does not depend on the library it was first found on. The paper gives the range over
  six libraries in place of the numbers of one.
- N1 fails in some library: reported with the same weight as the original result. The claim then says in how many
  of six libraries the wiring correction beat no correction, and in how many it beat the best learned map; these
  are stated separately because the first is the core of the claim and the second is the statement about learned
  maps.
- N2 fails in some library: the statement that the gain needs the right wiring is given with that count.

## Cost

Twenty simulation runs of about seven minutes on one GPU each, as a job array with at most three running at once;
the analyses take minutes on CPU.

## Limits known in advance

The five libraries share the channels, the connectomes, the model and the calibration with the original, and each
other. They test dependence on the folds, the mixtures and the rates, and on nothing else. Agreement across them is
not five independent confirmations of the claim.
