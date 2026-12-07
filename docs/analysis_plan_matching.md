# Analysis plan: does matching error carry the gain? (cell-type matching test)

**FROZEN 2026-12-07**, before any activity is read for this test. Analysis only, on the main study's simulations
(`results/crossanimal_official`, relabelled male side labels, `docs/analysis_plan_sidefix.md`). Script:
`scripts/xa_matching.py`. Prompted by the professional audit (`docs/audit_2026-12-06_professional.md`, weakness 2):
the side-label fix showed that no correction is penalised by mismatched labels that the wiring correction can
absorb, so part of the "wiring difference" predicted may be matching error between the two connectomes.

## Grading of cell types (wiring only; computed before freezing with `--mask-only`, which reads no activity)

Among the main study's 6,949 eligible types, a type is **high-confidence** when all of these hold:

1. its neuron count per side agrees between the connectomes within a factor 0.8 to 1.25 on both sides;
2. it receives enough input to judge (at least 20 synapses per neuron summed over sides, as in `xa_sideflip.py`);
3. its input pattern matches: the correlation of log(1 + input per neuron) by presynaptic (type, ipsi/contra)
   between FlyWire and the male CNS, averaged over sides (`r_same`), is at or above the median over judged types;
4. it is not side-ambiguous (`r_swapped > r_same + 0.1` is false).

Mask counts (from `results/matching/mask.json`): 6,834 types judged; median `r_same` 0.6996; 5,048 pass the count
rule; **2,524 high-confidence types** (74,910 FlyWire and 82,836 male neurons, of 114,355 and 126,871 in eligible
types); 16 side-ambiguous.

## What is computed

For each primary direction, exactly as in `xa_controls.py`: the same units, folds, fitting stimuli, learned maps
(global gain, gain per unit, ridge, ridge tuned on channel folds, kernel ridge) and W-diff, fitted on all units.
Predictions are then scored three ways: on all units (a reproduction check), on the units of high-confidence
types, and on the rest. The best learned map is chosen per subset as the one with the highest median. Tests as in
the main study: differences averaged within distinct channel sets, Wilcoxon signed-rank over sets, holds when the
median is above 0 and p < 0.01. A subset with fewer than 200 units is not testable.

## Reproduction check

The all-units medians of no correction and W-diff must equal those of `results/controls/results.json` to the
fourth decimal in every direction. If not, nothing below is reported until the difference is explained.

## Predictions

- **MT1.** On high-confidence units W-diff beats no correction in all four primary directions.
- **MT2.** On high-confidence units W-diff beats the best learned map in all four primary directions.
- **MT3 (size).** In every direction the median gain over no correction on high-confidence units is at least half
  the gain on all units.

## Rule fixed now

- MT1 to MT3 hold: matching error does not carry the result; the paper says so with the numbers.
- MT1 and MT2 hold but MT3 fails in some direction: the result stands on well-matched types, but part of the gain
  on all units is attributable to doubtful matches; the paper states the high-confidence gain as the conservative
  size of the effect.
- MT1 or MT2 fails in some direction: the headline claim is weakened. Ethan is told (HANDOFF section 8), and the
  abstract and Discussion are revised to say the result is not shown on well-matched types in that direction.
- The rest (low-confidence) is reported descriptively only.

## Limits known in advance

The grading uses the same wiring the correction uses, so a type graded high-confidence is one whose inputs already
agree; this favours no correction on that subset and makes MT3 a conservative test. The median cut and the 0.8 to
1.25 band are chosen here without a sensitivity sweep. Cell types are scored on the units that exist; matching
errors that merge or split types are not detected.
