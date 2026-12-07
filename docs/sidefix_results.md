# Left/right labels of ascending neurons: effect on the main result

Plan: `docs/analysis_plan_sidefix.md` (frozen before the rerun). Written by `scripts/xa_sidefix_report.py` from `results/crossanimal_official/results.json` (published) and `results/crossanimal_official_sidefix/results.json` (male side labels of the flagged types exchanged; same simulations). New channels, across connectomes, primary directions.

Flagged types: 132 of 6935 judged (127 ascending). After relabelling, 22 types still match better exchanged.

| | FlyWire left -> male left | FlyWire right -> male right | male left -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| no correction, published | 0.677 | 0.591 | 0.683 | 0.591 |
| no correction, relabelled | 0.691 | 0.633 | 0.696 | 0.635 |
| W-diff, published | 0.874 | 0.841 | 0.908 | 0.868 |
| W-diff, relabelled | 0.881 | 0.846 | 0.910 | 0.878 |
| gain of W-diff over no correction (median per stimulus), published | 0.164 | 0.213 | 0.183 | 0.235 |
| gain of W-diff over no correction (median per stimulus), relabelled | 0.151 | 0.175 | 0.162 | 0.211 |
| lead over the best learned map, published | +0.163 (r1_global_gain) | +0.223 (r2_gain_per_unit) | +0.176 (r1_global_gain) | +0.234 (r1_global_gain) |
| lead over the best learned map, relabelled | +0.151 (r1_global_gain) | +0.174 (r1_global_gain) | +0.159 (r1_global_gain) | +0.207 (r1_global_gain) |
| units, published; relabelled | 2273; 2260 | 1631; 1619 | 2273; 2260 | 1631; 1619 |

**S1 held** (W-diff above no correction and above the best learned map, median positive and Wilcoxon p < 0.01, in all four directions). Largest change of a headline median: **0.050**.

**By the plan:** a headline median moved by 0.005 or more, so the relabelled analysis replaces the published main numbers, with a note. The main conclusion is unchanged; the gain of W-diff over no correction is smaller, because no correction no longer pays for the mismatched labels, which W-diff, reading the target wiring with its own labels, had absorbed. Every study built on the same labels (controls, change, shuffle, coarse, model classes, libraries, learners, calibration, detector) is to be rerun under the same rule before its numbers are quoted again. The non-sensory study drove AN_AVLP_51, a flagged type, on the opposite male side, and needs new simulations.

## Limits

- The flip list comes from a correlation margin of 0.1 chosen in the plan; the remaining ambiguous types were not relabelled.
- Same simulations; only labels, and so groups, eligibility and wiring per group, change.
