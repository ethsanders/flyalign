# The main result on further stimulus libraries: results

Plan: `docs/analysis_plan_replib.md` (frozen before these libraries were built). Written by `scripts/rl_report.py` from `results/replib/`. Ranges are over the four primary directions; medians over stimuli; tests over channel sets. The first row is the original library (`docs/controls_results.md`). One results document per library: `docs/replib_s<seed>_results.md`.

**N1 (in each of the five libraries the wiring correction beats no correction and the best learned map in all four directions): held.** Beats no correction in all four directions: 5 of 5 libraries; beats the best learned map in all four: 5 of 5.

**N2 (in each of the five libraries the gain needs the target's wiring): held.** True target beats the source's other side in all four directions: 5 of 5 libraries; beats the restricted permutation in all four: 5 of 5.

| library (seed) | stimuli tripping the guard (FlyWire left, right; male left, right; of 180) | stimuli analysed | no correction (r0) | **W-diff** | stimulus-only | W-diff minus r0 over channel sets; directions holding | W-diff minus best learned; directions holding | W-diff given the source's other side; true target better (K1a) | W-diff, restricted permutation; true target better (K1b) | forward model needs the target's wiring (K2) | units with no direct input: W-diff beats r0 (K4) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 20261202 (the original) | 0, 0, 2, 1 | 178 to 179 | 0.633 to 0.696 | **0.846 to 0.910** | 0.890 to 0.906 | +0.155 to +0.195; 4 of 4 | +0.145 to +0.195; 4 of 4 | 0.687 to 0.728; 4 of 4 | 0.298 to 0.357; 4 of 4 | 4 of 4 | 4 of 4 |
| 20261211 | 0, 0, 0, 1 | 179 to 180 | 0.642 to 0.688 | **0.844 to 0.910** | 0.896 to 0.909 | +0.163 to +0.200; 4 of 4 | +0.146 to +0.190; 4 of 4 | 0.672 to 0.718; 4 of 4 | 0.262 to 0.374; 4 of 4 | 4 of 4 | 4 of 4 |
| 20261212 | 0, 0, 1, 0 | 179 to 180 | 0.629 to 0.671 | **0.868 to 0.906** | 0.889 to 0.902 | +0.146 to +0.214; 4 of 4 | +0.148 to +0.183; 4 of 4 | 0.673 to 0.705; 4 of 4 | 0.245 to 0.343; 4 of 4 | 4 of 4 | 4 of 4 |
| 20261213 | 0, 0, 0, 0 | 180 to 180 | 0.667 to 0.686 | **0.866 to 0.904** | 0.889 to 0.910 | +0.147 to +0.189; 4 of 4 | +0.130 to +0.180; 4 of 4 | 0.664 to 0.711; 4 of 4 | 0.275 to 0.409; 4 of 4 | 4 of 4 | 4 of 4 |
| 20261214 | 0, 0, 1, 2 | 178 to 179 | 0.642 to 0.681 | **0.858 to 0.904** | 0.896 to 0.905 | +0.150 to +0.198; 4 of 4 | +0.144 to +0.169; 4 of 4 | 0.682 to 0.721; 4 of 4 | 0.263 to 0.349; 4 of 4 | 4 of 4 | 4 of 4 |
| 20261215 | 0, 0, 1, 0 | 179 to 180 | 0.694 to 0.724 | **0.875 to 0.914** | 0.900 to 0.919 | +0.154 to +0.182; 4 of 4 | +0.147 to +0.182; 4 of 4 | 0.689 to 0.730; 4 of 4 | 0.303 to 0.349; 4 of 4 | 4 of 4 | 4 of 4 |

Over the 6 libraries analysed, the original included: no correction 0.629 to 0.724; W-diff 0.844 to 0.914; stimulus-only predictor 0.889 to 0.919; W-diff minus no correction over channel sets +0.146 to +0.214; W-diff minus the best learned map +0.130 to +0.195.

## By the plan

- N1 held: the result does not depend on the library it was first found on.
- N2 held: in every library the gain needs the right wiring.

## Limits

- The libraries share the channels, the connectomes, the model and the calibration. They test dependence on the folds, the mixtures and the rates, and on nothing else; they are not independent confirmations.

## Deviations from the plan

- None.
