# Model-mismatch test: results

Plan: `docs/analysis_plan_mismatch.md` (frozen before these simulations). The male brain runs with altered neuron
parameters; FlyWire, the stimuli, the input spike trains and the predictor are those of the main two-animal study.
Numbers written by script from `results/crossanimal_mismatch_{A,B}/results.json`.

> **2026-12-01.** These runs used the male brain recovered from a third-party build, which differs from the official
> files in 763 connections. Both variants were rerun on the male brain built from the official files
> (`docs/official_rerun_results.md`): no spike count changed in any analysed stimulus and every number and verdict
> below is unchanged. That document supersedes this one as the source to cite.

New channels, median pattern correlation with the target animal:

| variant | source -> target | stimuli analysed | r0 | r3 ridge | W-diff | W-diff in the matched study | better / worse than r0 (p) | folds positive | channels better / worse (p) | ridge on known channels |
|---|---|---|---|---|---|---|---|---|---|---|
| A: threshold gap +25 % | flywire left -> male left | 180 | 0.686 | 0.595 | **0.864** | 0.874 | 159 / 15 (1e-26) | 5 of 5 | 20 / 3 (6e-05) | 0.966 |
| A: threshold gap +25 % | flywire right -> male right | 180 | 0.592 | 0.498 | **0.848** | 0.841 | 156 / 2 (2e-27) | 5 of 5 | 20 / 0 (2e-06) | 0.978 |
| A: threshold gap +25 % | male left -> flywire left | 180 | 0.683 | 0.507 | **0.915** | 0.908 | 165 / 5 (2e-28) | 5 of 5 | 20 / 3 (0.0001) | 0.982 |
| A: threshold gap +25 % | male right -> flywire right | 180 | 0.596 | 0.484 | **0.901** | 0.868 | 156 / 3 (2e-26) | 5 of 5 | 19 / 1 (0.0001) | 0.968 |
| A: threshold gap +25 % | male left -> male right | 180 | 0.771 | 0.607 | **0.918** | 0.892 | 141 / 19 (8e-20) | 5 of 5 | 19 / 2 (0.0002) | 0.964 |
| A: threshold gap +25 % | male right -> male left | 180 | 0.772 | 0.609 | **0.948** | 0.926 | 155 / 5 (1e-26) | 5 of 5 | 18 / 3 (0.0004) | 0.963 |
| | *ignition guard tripped: male left 0, male right 0 of 180* | | | | | | | | | |
| B: weight x1.25, membrane 16 ms | flywire left -> male left | 139 | 0.505 | 0.293 | **0.733** | 0.874 | 128 / 7 (2e-22) | 5 of 5 | 19 / 1 (6e-06) | 0.865 |
| B: weight x1.25, membrane 16 ms | flywire right -> male right | 154 | 0.429 | 0.396 | **0.681** | 0.841 | 142 / 1 (3e-25) | 5 of 5 | 21 / 0 (1e-06) | 0.908 |
| B: weight x1.25, membrane 16 ms | male left -> flywire left | 139 | 0.516 | 0.589 | **0.729** | 0.908 | 122 / 9 (7e-22) | 5 of 5 | 18 / 2 (0.0001) | 0.935 |
| B: weight x1.25, membrane 16 ms | male right -> flywire right | 154 | 0.428 | 0.533 | **0.624** | 0.868 | 124 / 21 (5e-19) | 5 of 5 | 20 / 1 (1e-05) | 0.870 |
| B: weight x1.25, membrane 16 ms | male left -> male right | 131 | 0.664 | 0.560 | **0.735** | 0.892 | 92 / 30 (6e-12) | 5 of 5 | 15 / 5 (0.01) | 0.830 |
| B: weight x1.25, membrane 16 ms | male right -> male left | 131 | 0.685 | 0.554 | **0.806** | 0.926 | 111 / 15 (5e-18) | 5 of 5 | 15 / 5 (0.009) | 0.795 |
| | *ignition guard tripped: male left 41, male right 26 of 180* | | | | | | | | | |

## Predictions against outcome

- **M1, the wiring correction survives the mismatch: held** in both variants and all four primary directions
  (p far below 0.01, 5 of 5 folds each).
- **M2, the mismatch costs something: failed in variant A, held in variant B.** With the male threshold raised,
  W-diff is as good as in the matched study (higher in three of four directions). The likely reason is that a
  raised threshold mostly scales rates down (male spikes fall from about 1.27 to 0.98 million on the left), and a
  pattern correlation does not see a change of scale. Variant A is therefore a weak test under this metric. In
  variant B the cost is large: W-diff falls from 0.84 to 0.91 down to 0.62 to 0.73.
- **M3, the learned map absorbs a mismatch it has seen: held in A (0.97 to 0.98), failed in two of the four directions of B**
  (0.865 for FlyWire left to male left and 0.870 for male right to FlyWire right; the other two are 0.91 and 0.94).

## What this does and does not show

- The wiring correction still helps when the target animal's neurons are not the ones the correction assumes. It
  helps much less when the mismatch pushes the target brain toward its ignition regime (variant B trips the guard
  in 41 and 26 of 180 stimuli, against 2 and 1 in the matched study).
- In variant B the ridge map beats no correction on new channels in the two male-to-FlyWire directions
  (0.59 against 0.52, 0.53 against 0.43). The statement "learned maps do not carry over at all" is too strong once
  the animals differ in more than wiring: a learned map can pick up a global change that is the same for every
  stimulus. W-diff is still higher in those directions.
- Two arbitrary parameter changes are not a model of how real individuals differ. This bounds the circularity
  objection; it does not remove it.

## Deviations from the plan

- The rule "more than 25 % of stimuli trip the guard in a variant" did not say whether that is per instance or
  across both sides. Per instance, variant B is at 23 % and 14 %; per analysed pair, 41 or 26 of 180 stimuli are
  excluded. It is treated as testable under the per-instance reading. Under a both-sides-combined reading it might
  not be; the reader should weigh variant B with that in mind.
