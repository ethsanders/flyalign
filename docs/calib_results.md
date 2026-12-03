# How the main result depends on the male brain's weight scale: results

Plan: `docs/analysis_plan_calib.md` (frozen before these simulations). Written by `scripts/cs_report.py` from `results/calib/`. Ranges are over the four primary directions; medians over stimuli. The guard-trip counts in the row at multiplier 1 are those of the official rerun.

**C1 (told the scale it was simulated with, the wiring correction beats no correction in all four directions at multipliers 0.7, 0.85, 1.2, 1.4): held.** Testable multipliers (at least half of the stimuli analysed in every direction): 0.7, 0.85, 1.2, 1.4.

## Informed reading: the analysis uses the weight scale the male brain was simulated with

| multiplier of the male weight scale | male stimuli tripping the guard (left, right; of 180) | stimuli analysed | no correction (r0) | **W-diff** | stimulus-only | W-diff minus r0 over channel sets; directions holding | W-diff minus best learned; directions holding | true target beats the source's other side (K1a) |
|---|---|---|---|---|---|---|---|---|
| 0.5 | 0, 0 | 180 to 180 | 0.545 to 0.625 | **0.756 to 0.944** | 0.867 to 0.951 | +0.153 to +0.341; 4 of 4 | +0.129 to +0.341; 4 of 4 | 4 of 4 |
| 0.7 | 0, 0 | 180 to 180 | 0.579 to 0.690 | **0.811 to 0.939** | 0.900 to 0.950 | +0.156 to +0.290; 4 of 4 | +0.144 to +0.284; 4 of 4 | 4 of 4 |
| 0.85 | 0, 0 | 180 to 180 | 0.598 to 0.683 | **0.854 to 0.928** | 0.900 to 0.925 | +0.167 to +0.270; 4 of 4 | +0.147 to +0.249; 4 of 4 | 4 of 4 |
| 1 (the main study) | 2, 1 | 178 to 179 | 0.591 to 0.683 | **0.841 to 0.908** | 0.890 to 0.905 | +0.168 to +0.223; 4 of 4 | +0.157 to +0.201; 4 of 4 | 4 of 4 |
| 1.2 | 11, 11 | 169 to 169 | 0.541 to 0.598 | **0.782 to 0.843** | 0.855 to 0.885 | +0.142 to +0.227; 4 of 4 | +0.120 to +0.191; 4 of 4 | 4 of 4 |
| 1.4 | 45, 23 | 135 to 157 | 0.441 to 0.518 | **0.614 to 0.766** | 0.783 to 0.864 | +0.098 to +0.217; 4 of 4 | +0.007 to +0.183; 2 of 4 | 4 of 4 |
| 2.0 | 168, 143 | analysis failed or not run |  |  |  |  |  |  |

**C2 (not told, with the scale wrong by the factor shown, the wiring correction still beats no correction in all four directions at multipliers 0.85, 1.2): held.** Testable multipliers: 0.85, 1.2.

## Nominal reading: the analysis uses the calibrated scale whatever the simulation used

| multiplier of the male weight scale | male stimuli tripping the guard (left, right; of 180) | stimuli analysed | no correction (r0) | **W-diff** | stimulus-only | W-diff minus r0 over channel sets; directions holding | W-diff minus best learned; directions holding | true target beats the source's other side (K1a) |
|---|---|---|---|---|---|---|---|---|
| 0.5 | 0, 0 | 180 to 180 | 0.545 to 0.625 | **0.751 to 0.835** | 0.745 to 0.860 | +0.156 to +0.227; 4 of 4 | +0.140 to +0.233; 4 of 4 | 4 of 4 |
| 0.7 | 0, 0 | 180 to 180 | 0.579 to 0.690 | **0.819 to 0.897** | 0.841 to 0.917 | +0.153 to +0.262; 4 of 4 | +0.130 to +0.242; 4 of 4 | 4 of 4 |
| 0.85 | 0, 0 | 180 to 180 | 0.598 to 0.683 | **0.851 to 0.913** | 0.891 to 0.925 | +0.170 to +0.248; 4 of 4 | +0.142 to +0.225; 4 of 4 | 4 of 4 |
| 1 (the main study) | 2, 1 | 178 to 179 | 0.591 to 0.683 | **0.841 to 0.908** | 0.890 to 0.905 | +0.168 to +0.223; 4 of 4 | +0.157 to +0.201; 4 of 4 | 4 of 4 |
| 1.2 | 11, 11 | 169 to 169 | 0.541 to 0.598 | **0.789 to 0.857** | 0.849 to 0.874 | +0.127 to +0.200; 4 of 4 | +0.127 to +0.173; 4 of 4 | 4 of 4 |
| 1.4 | 45, 23 | 135 to 157 | 0.441 to 0.518 | **0.631 to 0.727** | 0.772 to 0.870 | +0.102 to +0.154; 4 of 4 | +0.020 to +0.122; 0 of 4 | 4 of 4 |
| 2.0 | 168, 143 | analysis failed or not run |  |  |  |  |  |  |

## By the plan

- C1 held: the result does not need the male brain to sit at exactly the calibrated scale, as long as the wiring model is given the scale in use.
- C2 held: a calibration error of 15 to 20 % does not remove the result.

## Limits

- One parameter (the overall weight scale of one brain) is varied; nothing else about the calibration rule is.
- Touch and taste stimuli, the library of the official rerun.

## Deviations from the plan

- None.
