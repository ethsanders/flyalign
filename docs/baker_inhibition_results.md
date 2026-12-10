# Does inhibition from three hub GABAergic types produce the inverted Baker ranking in the model? Results

Plan: `docs/analysis_plan_baker_inhibition.md` (frozen in commit 9a23f35 before any simulation). Written by `scripts/bi_report.py` from `results/baker_inhib/analysis.json` (`scripts/bi_analyze.py`), the simulations of `scripts/bi_run.py` (`results/baker_inhib/sim_*`), `results/baker_inhib/controls.json` and `results/baker_inhib/pacheco_*`.

**Scope.** The three types (CB3911, AN_multi_33, CB3882) were chosen after seeing the exploratory diagnosis, which used the recordings. This tests the **model's** mechanism only. It cannot say whether these neurons are inhibitory in real flies. **No failed test is re-scored:** P1, P2, S1 and S2 of `docs/baker_results.md` and the Pacheco verdicts stand. Every p value below is descriptive.

## Gate

The `baseline` rerun reproduces the scored run `results/pacheco/sim/counts_flywire.npz` exactly: **True** (differing entries: 0).

## Control types (chosen by rule before any modified run)

Of 8845 FlyWire cell types, 1538 are GABAergic by majority, 116 are active in the scored 80 Hz run, 42 are both, and 2 of those make no synapse onto the 293 mapped Baker neurons. So the frozen rule yields **2 control types for 3 hubs**:

| hub | out synapses | rate (Hz) | hop | control | out synapses | rate (Hz) | hop |
|---|---|---|---|---|---|---|---|
| CB3911 | 5871 | 56.0 | 1 | CB0677 | 5514 | 0.5 | 2 |
| AN_multi_33 | 4337 | 12.0 | 1 | CB0527 | 9347 | 0.5 | 2 |
| CB3882 | 4532 | 49.5 | 1 | none left (rule exhausted) | | | |

The control is therefore weaker than planned: two types rather than three, and both are nearly silent in the scored run (0.5 Hz, against 12 to 56 Hz for the hubs). A small control effect (d_C) is expected from this alone, and it makes the specificity condition d_C < d_H / 2 easier to meet. This is a limit of the result, stated here, not a change of rule.

## Outcomes (labels fixed in the plan)

| condition | change | guard trips at 80 Hz | rho (net input, 80 Hz) [95 % CI] | one-sided p (P1 style, descriptive) | change from rho0 | outcome |
|---|---|---|---|---|---|---|
| scored run | none | 0 | -0.677 | (P1: did not hold) | | |
| baseline | none - (0 neurons, 0 synapses) | 0 | -0.677 [-0.862, -0.341] | 1 | +0.000 | gate |
| hubs_remove | remove CB3911, AN_multi_33, CB3882 (4 neurons, 14740 synapses) | 0 | -0.039 [-0.470, +0.411] | 0.575 | +0.638 | PARTIAL (primary) |
| hubs_flip | flip CB3911, AN_multi_33, CB3882 (4 neurons, 14740 synapses) | 0 | +0.075 [-0.398, +0.516] | 0.36 | +0.753 | CONFIRMED (variant ii) |
| control_remove | remove CB0677, CB0527 (4 neurons, 14861 synapses) | 0 | -0.677 [-0.862, -0.341] | 1 | +0.000 | control (i) |

Primary: d_H = +0.638, d_C = +0.000 -> **PARTIAL**. Flip variant: d = +0.752 -> **CONFIRMED** (secondary). First-order estimate for hub removal (diagnosis, rates fixed): -0.087.

**About the control.** The FlyWire spike counts of `control_remove` differ from `baseline` in 0 entries (all neurons, all rates, all trials): the lesion of the two control types changed nothing in the network, so d_C = 0 is guaranteed and the specificity condition is met trivially. The control shows that the shift is not a by-product of the procedure; it does not show that removing a comparably *active* GABAergic input would leave the ranking alone. With the primary label PARTIAL, the result is: in the full model, removing the three hubs moves rho from -0.677 to near zero but not to zero or above; making them excitatory (flip, secondary) takes it just above zero.

## Secondary (descriptive)

| condition | rate | guard trips | rho net input | rho new rates, unmodified connectome | rho class rate | classes below 1 Hz | zero-input classes | mean spikes per trial | mean active neurons |
|---|---|---|---|---|---|---|---|---|---|
| baseline | 20 Hz | 0 | +0.055 | +0.055 | -0.028 | 25 | 7 | 3585 | 364 |
| baseline | 40 Hz | 0 | -0.439 | -0.439 | -0.329 | 24 | 2 | 7307 | 399 |
| baseline | 80 Hz | 0 | -0.677 | -0.677 | -0.223 | 20 | 2 | 15068 | 481 |
| hubs_remove | 20 Hz | 0 | +0.171 | +0.055 | -0.028 | 25 | 11 | 3585 | 364 |
| hubs_remove | 40 Hz | 0 | -0.014 | -0.378 | -0.101 | 24 | 2 | 7317 | 407 |
| hubs_remove | 80 Hz | 0 | -0.039 | -0.467 | -0.130 | 17 | 0 | 15230 | 515 |
| hubs_flip | 20 Hz | 0 | +0.264 | +0.042 | +0.193 | 25 | 6 | 3586 | 365 |
| hubs_flip | 40 Hz | 0 | +0.045 | -0.251 | +0.074 | 21 | 2 | 7388 | 437 |
| hubs_flip | 80 Hz | 0 | +0.075 | -0.167 | +0.126 | 17 | 0 | 15500 | 560 |
| control_remove | 20 Hz | 0 | +0.055 | +0.055 | -0.028 | 25 | 7 | 3585 | 364 |
| control_remove | 40 Hz | 0 | -0.439 | -0.439 | -0.329 | 24 | 2 | 7307 | 399 |
| control_remove | 80 Hz | 0 | -0.677 | -0.677 | -0.223 | 20 | 2 | 15068 | 481 |

Per class at 80 Hz (net input in synapses x Hz / mean rate in Hz):

| class | baseline | hubs_remove | hubs_flip | control_remove |
|---|---|---|---|---|
| AVLP_pr01 | -1033.5 / 0.04 | 1262.0 / 1.71 | 2911.8 / 9.61 | -1033.5 / 0.04 |
| AVLP_pr04 | -12.8 / 0.00 | 208.5 / 0.00 | 561.2 / 0.25 | -12.8 / 0.00 |
| AVLP_pr05 | -18.9 / 0.00 | 4.9 / 0.00 | 16.0 / 0.00 | -18.9 / 0.00 |
| AVLP_pr02 | -114.0 / 0.00 | -39.7 / 0.00 | -201.4 / 0.00 | -114.0 / 0.00 |
| WED-VLP | -2087.0 / 0.00 | 482.5 / 0.00 | 1409.5 / 0.72 | -2087.0 / 0.00 |
| IPS_pr01 | 801.8 / 3.14 | 786.8 / 3.14 | 785.1 / 3.21 | 801.8 / 3.14 |
| WED_pr01 | -1038.6 / 0.00 | -1527.2 / 0.00 | -1640.8 / 0.00 | -1038.6 / 0.00 |
| AVLP_pr11 | -10.8 / 0.00 | -3.4 / 0.00 | -2.5 / 0.00 | -10.8 / 0.00 |
| AVLP_pr12 | 0.0 / 0.00 | 2.6 / 0.00 | 5.0 / 0.00 | 0.0 / 0.00 |
| A2 | -1786.0 / 0.50 | 1738.8 / 1.50 | 3998.2 / 14.25 | -1786.0 / 0.50 |
| WED_pr02 | 1439.0 / 3.65 | 2182.4 / 3.81 | 2034.7 / 4.27 | 1439.0 / 3.65 |
| AVLP/PVLP_pr01 | 13.2 / 0.00 | 112.0 / 0.00 | 247.5 / 0.00 | 13.2 / 0.00 |
| GNG_pr01 | -11.2 / 0.00 | -20.9 / 0.00 | -24.4 / 0.00 | -11.2 / 0.00 |
| IPS_pr02 | 6522.8 / 18.25 | 6668.0 / 18.50 | 6650.0 / 19.00 | 6522.8 / 18.25 |
| B1 | 1247.3 / 2.74 | 1366.3 / 2.86 | 1385.9 / 2.92 | 1247.3 / 2.74 |
| AVLP_pr22 | 5.3 / 0.00 | 5.6 / 0.00 | 7.9 / 0.00 | 5.3 / 0.00 |
| AVLP_pr23 | -560.0 / 0.00 | 2927.5 / 3.50 | 3413.0 / 10.50 | -560.0 / 0.00 |
| B2 | 2800.7 / 5.17 | 2537.2 / 5.08 | 2405.1 / 4.92 | 2800.7 / 5.17 |
| IPS/WED_pr01 | -8.6 / 0.00 | -16.8 / 0.00 | -16.6 / 0.00 | -8.6 / 0.00 |
| PVLP_pr03 | 30.7 / 0.00 | 107.9 / 0.00 | 160.0 / 0.00 | 30.7 / 0.00 |
| AVLP_pr31 | -36.0 / 0.00 | 11.2 / 0.00 | 41.5 / 0.00 | -36.0 / 0.00 |
| AVLP_pr32 | 0.0 / 0.00 | -0.5 / 0.00 | 1.0 / 0.00 | 0.0 / 0.00 |
| SAD_pr02 | 325.2 / 0.25 | 536.0 / 0.33 | 538.7 / 0.08 | 325.2 / 0.25 |
| AVLP_pr35 | 21.0 / 0.00 | -97.0 / 0.00 | -246.0 / 0.00 | 21.0 / 0.00 |
| AVLP_pr36 | -6.5 / 0.00 | -5.9 / 0.00 | -12.5 / 0.00 | -6.5 / 0.00 |

## Pacheco, descriptive only (no test, no verdict)

The Pacheco recordings played no role in choosing the types. `scripts/pa_analyze.py`, unchanged, on each condition (FlyWire and male CNS with the same types changed):

| condition | rate used | P1 | V1 |
|---|---|---|---|
| committed | 80.0 Hz | +0.366 | -0.580 |
| hubs_remove | 80.0 Hz | +0.351 | -0.549 |
| hubs_flip | 80.0 Hz | +0.345 | -0.349 |
| control_remove | 80.0 Hz | +0.366 | -0.580 |

Male CNS neurons changed (by FlyWire type name): hubs_remove: 4 ({'CB3911': 1, 'AN_multi_33': 2, 'CB3882': 1}); hubs_flip: 4 ({'CB3911': 1, 'AN_multi_33': 2, 'CB3882': 1}); control_remove: 4 ({'CB0677': 2, 'CB0527': 2}).

## Deviations from the plan

- Control (i): the frozen eligibility rule leaves only 2 eligible types, so CB3882 has no control and `control_remove` removes 2 types (CB0677, CB0527). The rule was applied as written, not relaxed.
- `cluster/job_bakerinhib.sh` was added to run the two stages; the results folder is `results/baker_inhib/` as named in the plan.
