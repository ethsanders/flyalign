# Second three-animal analysis with corrected sensory grouping: results (post hoc)

Plan: `docs/analysis_plan_threeanimal2_sensory.md`, written before this analysis was run and **after the results of the second attempt were seen**. This is a correction of a flaw in my analysis, not a planned test. The frozen verdict in `docs/threeanimal2_results.md` (not shown in a second pair of animals) is not replaced. Written by `scripts/x3_sensory_report.py` from `results/threeanimal2/` and `results/threeanimal2_sensory/`. Nothing was simulated again.

The one change: a sensory neuron is grouped under the name it is stimulated by (Johnston's-organ neurons by zone), not under its exact cell type. Before, the wiring correction in pairs with BANC sent sensory activity into empty rows of the other animal's wiring.

Sanity condition of the plan (no correction and the learned maps unchanged, within 0.001): **holds** (largest difference of a median 0.0000).

| animal pair | T1, original | T1, corrected | T2, original | T2, corrected | W-diff, original | W-diff, corrected |
|---|---|---|---|---|---|---|
| FlyWire (female) and male CNS | 4 of 4 | 4 of 4 | 4 of 4 | 4 of 4 | 0.763 to 0.900 | 0.763 to 0.900 |
| FlyWire (female) and BANC (female) | 4 of 4 | 4 of 4 | 2 of 4 | 2 of 4 | 0.371 to 0.784 | 0.485 to 0.784 |
| male CNS and BANC (female) | 3 of 4 | 4 of 4 | 2 of 4 | 2 of 4 | 0.283 to 0.601 | 0.337 to 0.644 |

T1: W-diff beats no correction (r0). T2: W-diff beats the best learned map. Counted over the four primary directions, by the rules of the second plan.

**Outcome by the plan: no pair with BANC passes T1 and T2 in all four primary directions under the correction either. The negative result of the second attempt stands, with the flaw and its size recorded.**

FlyWire and male under the correction: passes T1 and T2 in all four primary directions.

Folds (channels): 1: BM_InOm, LB1e, aPhM1; 2: BM_MaPa, JO-C, TPMN2; 3: BM_vOcci_vPoOr, JO-A, claw_tpGRN; 4: BM_Taste, BM_Vib; 5: JO-B, JO-E.

## FlyWire (female) and male CNS

| source -> target | r0 | best learned | W-diff, original | W-diff, corrected | W-diff minus best learned, original | corrected | T1 / T2, original | T1 / T2, corrected | W-diff minus r0 by fold, original | corrected |
|---|---|---|---|---|---|---|---|---|---|---|
| FlyWire left -> male left | 0.500 | 0.516 | 0.763 | **0.763** | +0.176 (p = 1e-25) | **+0.177** (p = 1e-25) | yes / yes | **yes / yes** | +0.29 +0.27 +0.19 +0.03 +0.17 | +0.29 +0.27 +0.19 +0.03 +0.17 |
| FlyWire right -> male right | 0.575 | 0.642 | 0.877 | **0.877** | +0.243 (p = 3e-26) | **+0.243** (p = 3e-26) | yes / yes | **yes / yes** | +0.16 +0.28 +0.28 +0.21 +0.32 | +0.16 +0.28 +0.28 +0.21 +0.32 |
| male left -> FlyWire left | 0.502 | 0.645 | 0.900 | **0.900** | +0.226 (p = 3e-26) | **+0.226** (p = 3e-26) | yes / yes | **yes / yes** | +0.53 +0.38 +0.25 +0.21 +0.24 | +0.53 +0.38 +0.25 +0.21 +0.24 |
| male right -> FlyWire right | 0.571 | 0.650 | 0.886 | **0.892** | +0.209 (p = 5e-27) | **+0.213** (p = 5e-27) | yes / yes | **yes / yes** | +0.53 +0.25 +0.20 +0.22 +0.40 | +0.53 +0.25 +0.24 +0.22 +0.42 |

## FlyWire (female) and BANC (female)

| source -> target | r0 | best learned | W-diff, original | W-diff, corrected | W-diff minus best learned, original | corrected | T1 / T2, original | T1 / T2, corrected | W-diff minus r0 by fold, original | corrected |
|---|---|---|---|---|---|---|---|---|---|---|
| FlyWire left -> BANC left | 0.352 | 0.360 | 0.371 | **0.526** | +0.044 (p = 1e-08) | **+0.059** (p = 1e-11) | yes / yes | **yes / yes** | -0.02 +0.16 +0.09 +0.03 +0.06 | -0.02 +0.16 +0.49 +0.03 +0.04 |
| FlyWire right -> BANC right | 0.354 | 0.574 | 0.460 | **0.573** | -0.107 (p = 1e-04) | **-0.005** (p = 0.6) | yes / no | **yes / no** | +0.14 +0.07 +0.04 +0.17 +0.02 | +0.14 +0.11 +0.29 +0.17 +0.20 |
| BANC left -> FlyWire left | 0.350 | 0.473 | 0.784 | **0.784** | +0.161 (p = 1e-09) | **+0.161** (p = 1e-17) | yes / yes | **yes / yes** | +0.39 +0.34 +0.28 +0.48 +0.01 | +0.39 +0.34 +0.28 +0.48 +0.11 |
| BANC right -> FlyWire right | 0.347 | 0.572 | 0.395 | **0.485** | -0.099 (p = 2e-12) | **-0.031** (p = 3e-05) | yes / no | **yes / no** | +0.15 +0.00 +0.06 -0.05 +0.01 | +0.15 +0.04 +0.06 -0.05 +0.14 |

## male CNS and BANC (female)

| source -> target | r0 | best learned | W-diff, original | W-diff, corrected | W-diff minus best learned, original | corrected | T1 / T2, original | T1 / T2, corrected | W-diff minus r0 by fold, original | corrected |
|---|---|---|---|---|---|---|---|---|---|---|
| male left -> BANC left | 0.369 | 0.397 | 0.501 | **0.581** | +0.174 (p = 2e-10) | **+0.292** (p = 3e-16) | yes / yes | **yes / yes** | +0.03 +0.23 -0.00 +0.18 +0.06 | +0.03 +0.22 +0.36 +0.18 +0.08 |
| male right -> BANC right | 0.307 | 0.551 | 0.527 | **0.567** | +0.009 (p = 0.6) | **+0.042** (p = 0.2) | yes / no | **yes / no** | +0.17 +0.04 +0.39 +0.12 +0.33 | +0.17 +0.07 +0.40 +0.12 +0.39 |
| BANC left -> male left | 0.314 | 0.419 | 0.601 | **0.644** | +0.193 (p = 9e-10) | **+0.228** (p = 8e-17) | yes / yes | **yes / yes** | +0.22 +0.26 +0.13 +0.25 +0.00 | +0.22 +0.30 +0.18 +0.25 +0.12 |
| BANC right -> male right | 0.306 | 0.546 | 0.283 | **0.337** | -0.145 (p = 3e-09) | **-0.070** (p = 9e-06) | no / no | **yes / no** | +0.03 +0.01 +0.17 -0.10 -0.00 | +0.03 +0.02 +0.17 -0.10 +0.16 |

## Limits

- Post hoc. The correction was chosen after the results were seen, on the advice of an audit that had also seen them.
- T3 is not shown: the audit found that the "same wiring" control returns r0 by construction (`docs/audit_2026-12-02.md`).
- The other audit findings (unequal numbers of stimulated neurons, a stimulus-only predictor, stimulus-level p-values) apply to these numbers as to the original ones.
