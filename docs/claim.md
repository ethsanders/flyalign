# The claim, its evidence and what is missing (repository copy, 2026-12-01)

The live page is a private working page . This file is the copy to keep current from now
on; if the two disagree, this file wins.

## The claim

**Recommended (medium).** When two fly brains are run through the same whole-brain model, a map learned from their
paired activity translates the stimuli it was trained on and any difference that is the same for every stimulus. A
correction computed from the two wiring diagrams, using no activity from the target brain, also translates
stimulus-specific differences on stimuli the pair never shared. This holds between a female and a male brain and
between the two halves of each.

**Strong (not supported, do not use).** "Wiring is enough to translate neural activity between individuals." Both
brains are simulated; nothing here touches recorded activity.

**Safe (fallback).** In the Shiu et al. model, wiring differences at the level of cell types account for most of the
difference between two brains' responses to new stimuli, and linear maps learned from paired activity do not
generalise across stimulus channels.

**Ethan's decision (2026-12-01).** Work toward the medium claim, provisionally. It stands only if (a) the rerun
from the official male files holds and (b) stronger learned baselines still fail on new channels. If (b) fails, the
paper falls back to the safe version and he is told. **Condition (a) is met** (`docs/official_rerun_results.md`:
R1 and R2 held). Condition (b) is open.

**Target beyond medium, to be earned digitally (same decision).** If the result survives a model-class test (rate
model, conductance-based model, randomised per-cell-type parameters) and a second pair of animals, the claim
becomes: "Across connectome-constrained models and several fly brains, wiring-derived translation generalises to
unseen stimuli where learned translation does not." If it fails the model-class test, that is said plainly and the
claim stays model-specific.

**Off the table.** Any claim about real individuals: no pair of animals has both a connectome and recorded activity.

## Evidence (numbers are in the named documents, generated from result files)

| Result | Where | Status |
|---|---|---|
| Simulator identical to Brian2, spike for spike | `docs/phase0_report.md` | tested |
| Left/right halves of FlyWire differ; learned ladder; wiring predictor | `docs/ladder_results.md`, `docs/wiring_results.md` | planned |
| Stress tests, synthetic individuals, first stimulation rung (one direction) | `docs/stress_stim_results.md` | planned; stimulation dose not robust |
| Two animals, new channels: 0.59-0.68 uncorrected, 0.42-0.59 learned, 0.84-0.91 wiring | `docs/official_rerun_results.md` (supersedes `docs/crossanimal_results.md`; numbers identical) | planned, all five predictions held; confirmed on the male brain built from the official files |
| Size versus pattern (62-89 % pattern) | same | exploratory |
| Model mismatch: wiring still beats no correction; 0.62-0.73 under the harsher variant | `docs/official_rerun_results.md` (supersedes `docs/mismatch_results.md`; numbers identical) | planned; two of three predictions failed in one variant each |
| GPU simulator equals the NumPy reference on an H200 | `results/validate_gpu/` (pilot, four instances), `results/gpu_check_prebuilt/` (whole library, main study and both mismatch variants: 1,010 stimuli, 0 differ) | validated |
| Rerun from the official male files: no spike count changed, calibration scalar unchanged, all verdicts unchanged | `docs/official_rerun_results.md` | planned, both predictions (R1, R2) held |

## Referee objections

1. One brain, left against right: answered by the two-animal study.
2. Circularity (same model generates and corrects): open, the most serious. Bounded by the mismatch test, not removed.
   A full answer needs recorded activity from two animals.
3. Reconstruction differences, not individuality (arXiv 2610.29205): open. FlyWire v630 against v783 would bound it.
4. Ridge is a weak learned baseline: open. Needs non-linear and low-rank learners and a learning curve.
5. "The other animal just has fewer sensory neurons": answered only by an exploratory analysis; make it planned.
6. Calibration scalar: rule-based, one number; sensitivity curve missing.
7. Narrow stimulus set (25 touch and taste channels): true. Smell is blocked in FlyWire by a known transmitter error
   (philshiu/Drosophila_brain_model issue 11); vision untested.
8. Correlation rewards a few loud units: log-rate and per-unit error not yet reported for the two-animal study.
9. Cell-type matching taken on trust: true.
10. Male data from a third-party copy: answered. 763 connections differed; the study was rerun from the official
    files and nothing changed, because for these touch and taste stimuli the corrected connections either have
    silent presynaptic neurons or end on stimulated sensory neurons (`docs/official_rerun_results.md`). This is a
    statement about these 25 channels: most corrected connections are in the optic lobe and would matter for vision.

## Prior work found so far (two searches, not a review)

- Shiu et al. 2024 (the model). philshiu/Drosophila_brain_model issue 11 reports the brain-wide "ignition" state first.
- arXiv 2610.29205, Yad and Nabila: networks trained on one compass-circuit connectome fail on every other; synapse
  detection differences within one fly are more than half the smallest between-fly difference.
- arXiv 2611.31644, "The cyborg fly": Shiu-type model on two connectomes with a per-dataset synapse weight chosen by
  an activity criterion (0.18 mV for the male CNS; our wiring-only rule gives 0.275 x 0.558 = 0.154 mV).
- Several public repositories simulate the male CNS and FlyWire side by side. None found that tests translation of
  activity between them on held-out stimuli.
- Berg et al. 2026 (male CNS), Schlegel et al. 2024 (FlyWire annotations and cell typing).

## Still missing, in priority order (Ethan's order of 2026-12-01; the full list is in the project's internal notes)

1. ~~Rerun from the official male files.~~ Done 2026-12-01, `docs/official_rerun_results.md`. Condition (a) of the
   decision is met.
2. Model-class test: does the wiring correction still beat learned maps on new channels under a rate model, a
   conductance-based model and randomised per-cell-type parameters? Needed for the target claim.
3. Stronger learned baselines and a learning curve. Condition (b) of the decision.
4. More animals: which other public connectomes (hemibrain, BANC) load as a `Brain` with matched cell types, for a
   female-to-female pair that separates individual from sex differences. Needed for the target claim.
5. Stimulation across animals, both directions, dose rule fixed beforehand, read out from unstimulated cells only.
6. Literature task: public fly calcium-imaging datasets recorded across individuals, and whether any can test the
   model's predicted between-brain variability. Report what exists before proposing an analysis.
7. Reconstruction-only pair (FlyWire v630 against v783).
8. Robustness: calibration sensitivity, log-rate metric, size versus pattern as a planned analysis, more mismatch
   variants chosen before running, smell and vision stimuli.
9. Literature review; then a fly neuroscientist reader (Ethan said to leave this for later).
