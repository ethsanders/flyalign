# Plan: corrected sensory grouping in the second three-animal analysis (post hoc)

Written 2026-12-02, before the corrected analysis is run. **This is a correction made after the results were seen.**
It cannot count as a planned test and will not be reported as one. The frozen verdict of the second attempt
(`docs/threeanimal2_results.md`: not shown in a second pair of animals) is not replaced by anything below.

## What was found

An independent read-only audit of the analysis code (2026-12-02) found a flaw in how I set up the three-animal
analysis, and I confirmed it in the code and in the annotations.

- The three-animal study stimulates by channel name. For Johnston's-organ neurons the channel is the zone
  (`JO-A`, `JO-B`, `JO-C`, `JO-E`, `JO-F`; `scripts/x3_common.py`, `channel_name`), because BANC names these neurons
  by zone and FlyWire and the male brain by subtype (`JO-B1_a`, `JO-EV1`, ...).
- The analysis (`scripts/x3_analyze.py`, line 19) builds its groups from the exact cell type. The wiring correction
  sends the source's group activity through the target's group wiring. Where the stimulated neurons carry different
  type names in the two animals, the source's sensory activity meets rows of the target's wiring that are empty.
- Measured from the annotations only (`scripts/x3_sensory_match.py`, `results/threeanimal2/sensory_match.json`;
  counts are stimulated source neurons whose cell type has a neuron on that side in the target, summed over
  directions):

| channel | FlyWire and male | pairs with BANC |
|---|---|---|
| JO-A | 85 of 149 | 69 of 333 |
| JO-B | 326 of 347 | 430 of 1,181 |
| JO-C | 160 of 164 | 107 of 270 |
| JO-E | 597 of 604 | 0 of 1,412 |
| the other nine channels | all | all |

  Per direction the share is 0.95 to 1.00 between FlyWire and male, and 0.61 to 0.83 in the directions with BANC.
- Only the wiring-based predictors use sensory groups. No correction (r0) and the learned maps see the analysed
  units only, so the flaw handicaps the wiring correction and nothing else, and mostly in the pairs with BANC.
- The first three-animal plan and the second inherited the grouping from the two-animal study, where both animals
  use the same names. I introduced channel names for stimulation and did not carry them into the analysis. That is
  my error in the design, not a deviation from the frozen plans: the plans did not say how sensory neurons are
  grouped.

## What had been seen when this was written

All results of the second attempt (`docs/threeanimal2_results.md`), including that the failed directions involve
BANC's right side; the audit's remark that with BANC as source the gain of the wiring correction in the fold holding
JO-B and JO-E is near zero; the table above. No corrected analysis has been run, in whole or in part.

## The one change

In the analysis, a sensory neuron's group is its channel name (`channel_name(cell_type)`), the name under which it is
stimulated. Non-sensory neurons keep their cell type. It applies to all three animals and all three pairs.

Everything else is identical: the same simulations (nothing is simulated again), stimulus library, folds, units,
ignition guard, predictors, learners and their tuning, seeds, scores, and the rules T1 to T3 exactly as computed by
`scripts/x3_report.py`. Output goes to `results/threeanimal2_sensory/`; the original result files are not touched.

## Sanity condition

No correction (r0) and the learned maps do not use sensory groups, so their medians must come out as in the original
analysis (within 0.001 in every direction). If they do not, the change did more than intended; the corrected numbers
are then not reported until the cause is understood.

## Reporting, fixed now

`docs/threeanimal2_sensory_results.md`, written by a script from the two sets of result files, shows the original and
the corrected analysis side by side for every primary direction: r0, the wiring correction, the best learned map,
and T1 and T2. It is headed as a post hoc correction.

- A pair with BANC passes T1 and T2 in all four primary directions under the correction: the document says that the
  frozen analysis understated the wiring correction in pairs with BANC because of my flaw, and that this is post hoc.
  "Several fly brains" is not claimed from it. I recommend to Ethan a confirmatory run: a new stimulus library, the
  corrected grouping fixed in advance, a new frozen plan.
- No pair with BANC passes under the correction: the negative result stands, with the flaw and its size recorded.
- FlyWire and male fail T1 or T2 in any primary direction under the correction: the claim is re-examined and Ethan
  is told.
- T3 is reported as before but is not counted as evidence: the audit showed that the "same wiring" control returns
  r0 by construction and that the "permuted types" control also permutes the sensory rows. Stronger controls need
  their own plan.

## Not in this plan

The audit's other findings (controls that cannot fail, unequal numbers of stimulated neurons per animal, a
stimulus-only forward predictor, the stimulus-level p-values) are recorded in `docs/audit_2026-12-02.md` and are not
addressed here.
