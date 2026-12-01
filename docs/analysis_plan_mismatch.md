# Analysis plan: does the wiring correction survive when the two animals do not share a neuron model?

Frozen 2026-12-01, after `docs/crossanimal_results.md`, before any simulation with altered parameters.

## Why

The strongest objection to the two-animal result: both brains run in the same neuron model and the correction is
computed from the same wiring that generates the activity. Real animals differ in more than wiring. This test keeps
FlyWire as it is and changes the neuron model of the male brain only. The wiring correction is not told: it still
uses a transfer function fitted on the source animal and the same group-level drive. Learned maps, which see paired
activity, can absorb the mismatch on channels they are fitted on.

## Variants of the male brain (FlyWire unchanged; same stimuli, same input spike trains as the main study)

- **A, less excitable**: threshold raised so the distance from rest to threshold is 25 % larger
  (`v_th` = -43.25 mV instead of -45 mV).
- **B, more excitable and faster**: recurrent synapse weight x 1.25 on top of the calibration, membrane time
  constant 16 ms instead of 20 ms.

The sizes (25 %, 20 %) are arbitrary round numbers; nothing is known to me about how much these quantities differ
between individual flies. Each variant is run once. If more than 25 % of the stimuli trip the ignition guard in a
variant, that variant is reported as not testable and is not replaced by a milder one.

## Analysis

`scripts/xa_analyze.py`, unchanged, on a results folder holding the FlyWire files of the main study and the male
files of the variant. Only pairs across animals are interpreted (the within-male pairs replicate P5 under another
parameter set and are reported). The predictor's wiring matrices are the same as in the main study in both variants
(the x 1.25 of variant B is part of the hidden neuron model, not of the wiring the predictor sees).

## Predictions

- M1. In both variants and all four primary directions, W-diff beats r0 on new channels (Wilcoxon p < 0.01, positive
  in at least 4 of 5 folds).
- M2. W-diff is lower than in the matched-model study in most directions (the mismatch costs something).
- M3. On known channels the learned ridge map stays above 0.9 (it can absorb a mismatch it has seen).

If M1 fails in a variant, the paper's claim must be limited to animals sharing one neuron model, and the abstract
must say so.
