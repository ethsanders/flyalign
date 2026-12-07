# How the main result depends on the male brain's weight scale: results

Plan: `docs/analysis_plan_calib.md` (frozen before these simulations). Written by `scripts/cs_report.py` from `results/calib/`. Ranges are over the four primary directions; medians over stimuli. The guard-trip counts in the row at multiplier 1 are those of the official rerun.

**C1 (told the scale it was simulated with, the wiring correction beats no correction in all four directions at multipliers 0.7, 0.85, 1.2, 1.4): held.** Testable multipliers (at least half of the stimuli analysed in every direction): 0.7, 0.85, 1.2, 1.4.

## Informed reading: the analysis uses the weight scale the male brain was simulated with

| multiplier of the male weight scale | male stimuli tripping the guard (left, right; of 180) | stimuli analysed | no correction (r0) | **W-diff** | stimulus-only | W-diff minus r0 over channel sets; directions holding | W-diff minus best learned; directions holding | true target beats the source's other side (K1a) |
|---|---|---|---|---|---|---|---|---|
| 0.5 | 0, 0 | 180 to 180 | 0.625 to 0.657 | **0.773 to 0.943** | 0.867 to 0.951 | +0.130 to +0.327; 4 of 4 | +0.130 to +0.314; 4 of 4 | 4 of 4 |
| 0.7 | 0, 0 | 180 to 180 | 0.666 to 0.706 | **0.826 to 0.940** | 0.900 to 0.951 | +0.122 to +0.258; 4 of 4 | +0.122 to +0.249; 4 of 4 | 4 of 4 |
| 0.85 | 0, 0 | 180 to 180 | 0.657 to 0.699 | **0.858 to 0.926** | 0.900 to 0.925 | +0.138 to +0.232; 4 of 4 | +0.134 to +0.232; 4 of 4 | 4 of 4 |
| 1 (the main study) | 2, 1 | 178 to 179 | 0.633 to 0.696 | **0.846 to 0.910** | 0.890 to 0.906 | +0.155 to +0.195; 4 of 4 | +0.145 to +0.195; 4 of 4 | 4 of 4 |
| 1.2 | 11, 11 | 169 to 169 | 0.571 to 0.627 | **0.797 to 0.843** | 0.855 to 0.884 | +0.141 to +0.206; 4 of 4 | +0.112 to +0.199; 4 of 4 | 4 of 4 |
| 1.4 | 45, 23 | 135 to 157 | 0.443 to 0.520 | **0.629 to 0.773** | 0.783 to 0.864 | +0.096 to +0.206; 4 of 4 | -0.005 to +0.184; 2 of 4 | 4 of 4 |
| 2.0 | 168, 143 | 12 to 37 | 0.570 to 0.614 | **0.547 to 0.943** | 0.659 to 0.939 | -0.025 to +0.322; 2 of 4 | +0.056 to +0.322; 2 of 4 | 3 of 4 |

**C2 (not told, with the scale wrong by the factor shown, the wiring correction still beats no correction in all four directions at multipliers 0.85, 1.2): held.** Testable multipliers: 0.85, 1.2.

## Nominal reading: the analysis uses the calibrated scale whatever the simulation used

| multiplier of the male weight scale | male stimuli tripping the guard (left, right; of 180) | stimuli analysed | no correction (r0) | **W-diff** | stimulus-only | W-diff minus r0 over channel sets; directions holding | W-diff minus best learned; directions holding | true target beats the source's other side (K1a) |
|---|---|---|---|---|---|---|---|---|
| 0.5 | 0, 0 | 180 to 180 | 0.625 to 0.657 | **0.752 to 0.829** | 0.746 to 0.860 | +0.117 to +0.175; 4 of 4 | +0.117 to +0.159; 4 of 4 | 4 of 4 |
| 0.7 | 0, 0 | 180 to 180 | 0.666 to 0.706 | **0.825 to 0.899** | 0.841 to 0.917 | +0.143 to +0.190; 4 of 4 | +0.134 to +0.191; 4 of 4 | 4 of 4 |
| 0.85 | 0, 0 | 180 to 180 | 0.657 to 0.699 | **0.867 to 0.918** | 0.891 to 0.925 | +0.158 to +0.225; 4 of 4 | +0.138 to +0.225; 4 of 4 | 4 of 4 |
| 1 (the main study) | 2, 1 | 178 to 179 | 0.633 to 0.696 | **0.846 to 0.910** | 0.890 to 0.906 | +0.155 to +0.195; 4 of 4 | +0.145 to +0.195; 4 of 4 | 4 of 4 |
| 1.2 | 11, 11 | 169 to 169 | 0.571 to 0.627 | **0.800 to 0.859** | 0.849 to 0.874 | +0.117 to +0.189; 4 of 4 | +0.117 to +0.163; 4 of 4 | 4 of 4 |
| 1.4 | 45, 23 | 135 to 157 | 0.443 to 0.520 | **0.641 to 0.741** | 0.772 to 0.869 | +0.087 to +0.139; 4 of 4 | +0.007 to +0.122; 0 of 4 | 4 of 4 |
| 2.0 | 168, 143 | 12 to 37 | 0.570 to 0.614 | **0.573 to 0.822** | 0.570 to 0.830 | -0.045 to +0.238; 0 of 4 | -0.109 to +0.238; 0 of 4 | 0 of 4 |

## By the plan

- C1 held: the result does not need the male brain to sit at exactly the calibrated scale, as long as the wiring model is given the scale in use.
- C2 held: a calibration error of 15 to 20 % does not remove the result.

## Limits

- One parameter (the overall weight scale of one brain) is varied; nothing else about the calibration rule is.
- Touch and taste stimuli, the library of the official rerun.

## Deviations from the plan

- None.
