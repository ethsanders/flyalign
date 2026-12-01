# Stress tests of the wiring result, and the first stimulation rung: results

Plans: `docs/analysis_plan_stress.md` (commit a1e4b67) and `docs/analysis_plan_stim.md` (commit 62885e6),
both frozen before their analyses. Numbers: `results/mixtures/wiring_results*.json`,
`results/mixtures_litsigns/`, `results/stim/stim_results.json`.

## S2. Input-population size versus wiring pattern (unknown channels, W-diff median)

| Target wiring given to the predictor | L to R | R to L |
|---|---|---|
| none (anatomical matching, rung 0) | 0.750 | 0.769 |
| size-only | 0.775 (16% of the gain) | 0.769 (0%) |
| pattern-only | 0.879 (83%) | 0.857 (70%) |
| full | 0.905 | 0.895 |

By the reading fixed in advance, pattern-only recovers most of the gain in both directions (more than two
thirds), so the gain comes from differences in connectivity pattern. The stated expectation (size explains
a substantial minority) was wrong.

## S3. Single-channel versus multi-channel unknown mixtures (rung 0 to W-diff)

| Subset | L to R | R to L |
|---|---|---|
| k = 1 | 0.794 to 0.920, 9 better / 5 worse of 14, p = 0.19 | 0.812 to 0.903, 11 / 4 of 15, p = 0.010 |
| k >= 2 | 0.736 to 0.905, 32 / 3 of 35, p = 9.8e-9 | 0.741 to 0.889, 31 / 4 of 35, p = 3.1e-8 |

Expectation (larger gain for k >= 2, still positive for k = 1) held in size; the k = 1 subset is too small
to be significant in one direction.

## S1. Literature-corrected transmitter signs

All 360 mixtures were re-simulated on both sides with corrected signs (2,890 neurons flipped) and the
group wiring matrix was rebuilt from the same signs. No mixture ignited. W-diff on unknown channels: 0.905
and 0.895 (41 better / 8 worse, p = 1.5e-8; 42 / 8, p = 3.1e-10); rung 0 unchanged at 0.750 and 0.769;
learned ridge 0.842 and 0.701. The pre-set survival criterion is met.

This is a weak test. 1,329 of the 1,440 simulated runs are spike-count identical to the released-sign runs
and the other 111 differ by a median of 1.7% of their spikes
(`results/mixtures_litsigns/compare_with_released.json`): the corrected neurons are largely outside the
gustatory and mechanosensory circuits these stimuli drive. A real test needs stimuli that reach them.

## Stimulation rung (open loop, unknown-channel mixtures, right hemisphere stimulated towards the left's response)

| Condition | Median agreement with target | Improved / worsened vs no stimulation | Median neurons stimulated | Median summed drive (mV of g per s) |
|---|---|---|---|---|
| No stimulation | 0.756 | | 0 | 0 |
| Wiring-chosen | 0.961 | 48 / 0 (p = 8.0e-10) | 23 | 10,333 |
| Shuffled units, same drive values | 0.738 | 4 / 18 (p = 2.0e-4, worse) | 24 | 11,554 |
| Oracle (measured mismatch) | 0.913 | 45 / 4 (p = 1.9e-9) | 21 | 14,561 |
| Ceiling (target's two trials) | 0.987 | | | |

51 of 60 mixtures have a defined correlation in every condition. Wiring-chosen beats shuffled in 48 of 48
non-tied mixtures. No stimulation run ignited. About half of the wiring-chosen drive is inhibitory (53% by
summed drive).

Against the expectations written in advance: the oracle improves (held); wiring-chosen improves on none
and on shuffled (held) but by MORE than the oracle, not less (the stated expectation was wrong); shuffled
does not improve (held; it is slightly harmful).

Exploratory, added after seeing the result:
- Dose. Oracle at 0.25x and 0.5x dose: 0.875 and 0.943. Wiring-chosen at 0.5x and 2x: 0.889 and 0.884. The
  oracle overshoots at full dose; the conversion from wanted rate to drive (one linear gain) is crude and
  there is a dose optimum that was not tuned. The oracle is therefore not an upper bound.
- Unstimulated units only. Excluding the stimulated units from the correlation, agreement rises from
  0.608 to 0.757 (26 better / 8 worse of 36 mixtures with defined values, p = 8.3e-4). On the stimulated
  units the median absolute error falls from 7.8 to 1.8 Hz. So part of the gain is direct correction of the
  stimulated cells and part reaches other cells.

Limits: one direction; one dose in the plan; a constant drive on g that no experiment could deliver so
exactly; the model stimulating itself; gustatory and mechanosensory stimuli only.
