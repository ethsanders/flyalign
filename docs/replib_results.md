# The main result on further stimulus libraries: results

Plan: `docs/analysis_plan_replib.md` (frozen before these libraries were built). Written by `scripts/rl_report.py` from `results/replib/`. Ranges are over the four primary directions; medians over stimuli; tests over channel sets. The first row is the original library (`docs/controls_results.md`). One results document per library: `docs/replib_s<seed>_results.md`.

**N1 (in each of the five libraries the wiring correction beats no correction and the best learned map in all four directions): held.** Beats no correction in all four directions: 5 of 5 libraries; beats the best learned map in all four: 5 of 5.

**N2 (in each of the five libraries the gain needs the target's wiring): held.** True target beats the source's other side in all four directions: 5 of 5 libraries; beats the restricted permutation in all four: 5 of 5.

| library (seed) | stimuli tripping the guard (FlyWire left, right; male left, right; of 180) | stimuli analysed | no correction (r0) | **W-diff** | stimulus-only | W-diff minus r0 over channel sets; directions holding | W-diff minus best learned; directions holding | W-diff given the source's other side; true target better (K1a) | W-diff, restricted permutation; true target better (K1b) | forward model needs the target's wiring (K2) | units with no direct input: W-diff beats r0 (K4) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 20261202 (the original) | 0, 0, 2, 1 | 178 to 179 | 0.591 to 0.683 | **0.841 to 0.908** | 0.890 to 0.905 | +0.168 to +0.223; 4 of 4 | +0.157 to +0.201; 4 of 4 | 0.657 to 0.688; 4 of 4 | 0.256 to 0.352; 4 of 4 | 4 of 4 | 4 of 4 |
| 20261211 | 0, 0, 0, 1 | 179 to 180 | 0.606 to 0.670 | **0.843 to 0.909** | 0.897 to 0.909 | +0.164 to +0.229; 4 of 4 | +0.164 to +0.216; 4 of 4 | 0.640 to 0.710; 4 of 4 | 0.240 to 0.369; 4 of 4 | 4 of 4 | 4 of 4 |
| 20261212 | 0, 0, 1, 0 | 179 to 180 | 0.597 to 0.640 | **0.852 to 0.908** | 0.888 to 0.905 | +0.156 to +0.241; 4 of 4 | +0.165 to +0.202; 4 of 4 | 0.619 to 0.676; 4 of 4 | 0.211 to 0.323; 4 of 4 | 4 of 4 | 4 of 4 |
| 20261213 | 0, 0, 0, 0 | 180 to 180 | 0.612 to 0.656 | **0.864 to 0.902** | 0.889 to 0.910 | +0.150 to +0.230; 4 of 4 | +0.147 to +0.212; 4 of 4 | 0.619 to 0.689; 4 of 4 | 0.218 to 0.404; 4 of 4 | 4 of 4 | 4 of 4 |
| 20261214 | 0, 0, 1, 2 | 178 to 179 | 0.605 to 0.649 | **0.853 to 0.902** | 0.895 to 0.905 | +0.154 to +0.223; 4 of 4 | +0.140 to +0.191; 4 of 4 | 0.643 to 0.672; 4 of 4 | 0.245 to 0.338; 4 of 4 | 4 of 4 | 4 of 4 |
| 20261215 | 0, 0, 1, 0 | 179 to 180 | 0.631 to 0.707 | **0.869 to 0.911** | 0.900 to 0.919 | +0.169 to +0.218; 4 of 4 | +0.161 to +0.202; 4 of 4 | 0.678 to 0.705; 4 of 4 | 0.246 to 0.338; 4 of 4 | 4 of 4 | 4 of 4 |

Over the 6 libraries analysed, the original included: no correction 0.591 to 0.707; W-diff 0.841 to 0.911; stimulus-only predictor 0.888 to 0.919; W-diff minus no correction over channel sets +0.150 to +0.241; W-diff minus the best learned map +0.140 to +0.216.

## By the plan

- N1 held: the result does not depend on the library it was first found on.
- N2 held: in every library the gain needs the right wiring.

## Limits

- The libraries share the channels, the connectomes, the model and the calibration. They test dependence on the folds, the mixtures and the rates, and on nothing else; they are not independent confirmations.

## Deviations from the plan

- None.
