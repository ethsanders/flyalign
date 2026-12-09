# Hemibrain (female) against FlyWire (female), central channels: results

Plan: `docs/analysis_plan_hemibrain.md` (frozen before the mixture simulations; the type match, the draw of candidate channels and the ignition pilot were run before freezing, as the campaign rules allow). Written by `scripts/hb_report.py` from `results/hemibrain/analysis/results.json`, `results/hemibrain/library.json` and `results/hemibrain/driven_types.json`. No number here is typed by hand.

## Outcome

| | prediction (all four primary directions, channel-level test unless stated) | outcome |
|---|---|---|
| Z0a | W-diff beats no correction | **held** |
| Z0b | W-diff beats the best learned map | **held** |
| Z1a | W-diff with the target's wiring beats W-diff with a restricted permutation of it (wrong wiring) | **held** |
| Z1b | W-diff with the target's wiring beats W-diff with the male CNS wiring (wrong animal) | **held** |
| R1a | transfer loss of the reduction (within target minus across) below 0.03, median over stimuli | **not held** |
| R1b | the reduction with the target's wiring beats the reduction with the source's wiring, scored on the target | **held** |
| C1 | the change predicted by W-diff correlates positively with the simulated change | **held** (reported after the post hoc dry diagnostic, see below) |
| C2a | the change score is higher with the target's wiring than with a restricted permutation | **held** (reported after the post hoc dry diagnostic, see below) |
| C2b | the change score is higher with the target's wiring than with the male CNS wiring | **held** (reported after the post hoc dry diagnostic, see below) |
| C3 | the predicted change is specific to the stimulus | **held** (reported after the post hoc dry diagnostic, see below) |
| CMP | the FlyWire-hemibrain difference is smaller than the FlyWire-male CNS difference (no correction, same units, stimuli and channels) | **hemibrain pair less similar** |

## Data, match and model

- Hemibrain v1.2 public files (no login; `storage.googleapis.com/hemibrain/v1.2`): 93629 bodies in the all-traced table, 21738 of them not cropped; 22655 typed (19723 not cropped), 18539 with a type matched to FlyWire. 6411692 connections, 21594783 synapses.
- Side from the instance name: 15257 right, 3852 left, 74520 without a side.
- Match through the FlyWire `hemibrain_type` column: 4222 of 5620 hemibrain types matched; 4156 labels (connected components), 3437 one to one, largest component 12 types.
- Calibration (wiring only, median ratio of mean input synapses over 3607 shared labels whose hemibrain neurons are all inside the volume): hemibrain weight scale 0.946 (IQR 0.660 to 1.319); male CNS 0.558 as in the main study.
- Truncation: a cropped neuron is simulated with its synapses inside the volume only; only labels whose hemibrain neurons are all non-cropped can be units or channels.
- Candidates: 80 eligible central labels, 40 drawn (seed 20261209); dropped for ignition in the pilot: 6 (CB3194|CB3458|CB3777|CB3778 (1 instances), KCa'b'-ap1|KCapbp-ap1 (1 instances), KCapbp-ap2 (1 instances), KCg-d (1 instances), KCg-m (2 instances), lLN1_bc (4 instances)); **34 channels**, 198 stimuli.
- Units: 879 labels on the stimulated side (eligible 3217); stimuli analysed 190 of 198 (guard tripped: FlyWire left 2, FlyWire right 6, hemibrain right 0, male right 0).

## Medians over stimuli (held-out channel folds)

### Primary: FlyWire and hemibrain

| predictor | FlyWire left -> hemibrain right | FlyWire right -> hemibrain right | hemibrain right -> FlyWire left | hemibrain right -> FlyWire right |
|---|---|---|---|---|
| no correction | 0.501 | 0.554 | 0.507 | 0.552 |
| r1 | 0.501 | 0.554 | 0.507 | 0.552 |
| r2 | 0.403 | 0.308 | 0.529 | 0.419 |
| r3 | 0.523 | 0.479 | 0.484 | 0.551 |
| ridge | 0.409 | 0.529 | 0.571 | 0.507 |
| kernel ridge | 0.494 | 0.503 | 0.524 | 0.557 |
| **W-diff** | 0.838 | 0.821 | 0.740 | 0.750 |
| W-diff, no extra passes | 0.797 | 0.796 | 0.712 | 0.713 |
| W-forward | 0.836 | 0.798 | 0.756 | 0.749 |
| W-diff, permuted wiring | 0.170 | 0.116 | 0.242 | 0.214 |
| W-diff, third animal's wiring | 0.600 | 0.615 | 0.583 | 0.558 |
| W-diff, other FlyWire side | 0.519 | 0.551 | 0.644 | 0.627 |
| reduction, across | 0.837 | 0.824 | 0.796 | 0.835 |
| reduction, within source | 0.878 | 0.884 | 0.686 | 0.686 |
| reduction, within target | 0.686 | 0.686 | 0.878 | 0.884 |
| reduction, source wiring on target | 0.564 | 0.663 | 0.517 | 0.622 |
| ceiling (target trial against trial) | 0.989 | 0.989 | 0.987 | 0.987 |
| best learned map | r3_ridge_identity | r1_global_gain | ridge_cf | kernel_ridge |
| third animal (wrong-animal wiring) | male right | male right | male right | male right |

### Same analysis, FlyWire and male CNS (right)

| predictor | FlyWire left -> male right | FlyWire right -> male right | male right -> FlyWire left | male right -> FlyWire right |
|---|---|---|---|---|
| no correction | 0.767 | 0.779 | 0.759 | 0.779 |
| r1 | 0.767 | 0.779 | 0.759 | 0.779 |
| r2 | 0.618 | 0.659 | 0.628 | 0.664 |
| r3 | 0.771 | 0.742 | 0.656 | 0.722 |
| ridge | 0.767 | 0.779 | 0.747 | 0.724 |
| kernel ridge | 0.726 | 0.782 | 0.738 | 0.752 |
| **W-diff** | 0.914 | 0.897 | 0.944 | 0.946 |
| W-diff, no extra passes | 0.903 | 0.889 | 0.923 | 0.924 |
| W-forward | 0.875 | 0.857 | 0.949 | 0.943 |
| W-diff, permuted wiring | 0.326 | 0.312 | 0.178 | 0.141 |
| W-diff, third animal's wiring | 0.713 | 0.701 | 0.577 | 0.634 |
| W-diff, other FlyWire side | 0.770 | 0.777 | 0.777 | 0.762 |
| reduction, across | 0.875 | 0.862 | 0.948 | 0.952 |
| reduction, within source | 0.878 | 0.884 | 0.964 | 0.964 |
| reduction, within target | 0.964 | 0.964 | 0.878 | 0.884 |
| reduction, source wiring on target | 0.713 | 0.730 | 0.790 | 0.794 |
| ceiling (target trial against trial) | 0.989 | 0.989 | 0.987 | 0.987 |
| best learned map | r3_ridge_identity | kernel_ridge | r1_global_gain | r1_global_gain |
| third animal (wrong-animal wiring) | hemibrain right | hemibrain right | hemibrain right | hemibrain right |

### Descriptive pairs (no prediction)

| predictor | FlyWire left -> FlyWire right | FlyWire right -> FlyWire left | hemibrain right -> male right | male right -> hemibrain right |
|---|---|---|---|---|
| no correction | 0.849 | 0.825 | 0.623 | 0.623 |
| r1 | 0.849 | 0.825 | 0.623 | 0.623 |
| r2 | 0.749 | 0.801 | 0.653 | 0.558 |
| r3 | 0.641 | 0.773 | 0.612 | 0.578 |
| ridge | 0.822 | 0.822 | 0.675 | 0.625 |
| kernel ridge | 0.807 | 0.820 | 0.728 | 0.579 |
| **W-diff** | 0.942 | 0.920 | 0.768 | 0.916 |
| W-diff, no extra passes | 0.934 | 0.928 | 0.756 | 0.870 |
| W-forward | 0.888 | 0.880 | 0.776 | 0.938 |
| W-diff, permuted wiring | 0.385 | 0.380 | 0.371 | 0.130 |
| W-diff, third animal's wiring | n/a | n/a | 0.661 | 0.595 |
| reduction, across | 0.894 | 0.861 | 0.785 | 0.934 |
| reduction, within source | 0.878 | 0.884 | 0.686 | 0.964 |
| reduction, within target | 0.884 | 0.878 | 0.964 | 0.686 |
| reduction, source wiring on target | 0.770 | 0.764 | 0.578 | 0.648 |
| ceiling (target trial against trial) | 0.987 | 0.987 | 0.989 | 0.989 |
| best learned map | r1_global_gain | r1_global_gain | kernel_ridge | ridge_cf |
| third animal (wrong-animal wiring) | n/a | n/a | FlyWire right | FlyWire right |

## Tests, primary directions

Channel level (plan of revision R3): median over channels of the per-channel mean difference, bootstrap 95 % interval, channels better / worse, Wilcoxon p; bold where it holds (median > 0, p < 0.01). The channel-set and single-channel versions are in the results file.

| comparison | FlyWire left -> hemibrain right | FlyWire right -> hemibrain right | hemibrain right -> FlyWire left | hemibrain right -> FlyWire right |
|---|---|---|---|---|
| Z0a: W_diff - r0 | **+0.224 [+0.154, +0.299] (34/0 of 34, p = 1e-10)** | **+0.218 [+0.140, +0.268] (34/0 of 34, p = 1e-10)** | **+0.129 [+0.104, +0.157] (34/0 of 34, p = 1e-10)** | **+0.131 [+0.103, +0.152] (34/0 of 34, p = 1e-10)** |
| Z0b: W_diff - best learned | **+0.254 [+0.166, +0.318] (30/4 of 34, p = 1e-06)** | **+0.218 [+0.140, +0.268] (34/0 of 34, p = 1e-10)** | **+0.101 [+0.049, +0.120] (28/6 of 34, p = 0.004)** | **+0.083 [+0.045, +0.145] (28/6 of 34, p = 3e-05)** |
| Z1a: W_diff - W_diff with restricted permutation | **+0.489 [+0.419, +0.545] (34/0 of 34, p = 1e-10)** | **+0.442 [+0.386, +0.481] (34/0 of 34, p = 1e-10)** | **+0.325 [+0.257, +0.371] (34/0 of 34, p = 1e-10)** | **+0.350 [+0.289, +0.406] (34/0 of 34, p = 1e-10)** |
| R1b: S_forward (target wiring) - S (source wiring), on target | **+0.188 [+0.108, +0.249] (31/3 of 34, p = 3e-08)** | **+0.168 [+0.112, +0.200] (31/3 of 34, p = 3e-07)** | **+0.247 [+0.200, +0.287] (34/0 of 34, p = 1e-10)** | **+0.232 [+0.198, +0.300] (34/0 of 34, p = 1e-10)** |
| transfer loss: S_within_target - S_forward | -0.069 [-0.092, -0.029] (6/28 of 34, p = 2e-06) | -0.048 [-0.069, -0.018] (6/28 of 34, p = 5e-06) | **+0.053 [+0.045, +0.075] (33/1 of 34, p = 4e-08)** | **+0.030 [+0.023, +0.038] (30/4 of 34, p = 1e-05)** |
| W_diff - S_forward | +0.035 [-0.036, +0.055] (21/13 of 34, p = 0.65) | +0.005 [-0.010, +0.040] (19/15 of 34, p = 0.53) | -0.023 [-0.125, +0.028] (15/19 of 34, p = 0.064) | -0.048 [-0.116, +0.007] (12/22 of 34, p = 0.019) |
| W_forward - S_forward | +0.005 [-0.009, +0.054] (21/13 of 34, p = 0.53) | +0.004 [-0.010, +0.036] (19/15 of 34, p = 0.65) | -0.009 [-0.080, +0.009] (15/19 of 34, p = 0.037) | -0.013 [-0.111, +0.001] (12/22 of 34, p = 0.005) |
| C1: W_diff change score | **+0.624 [+0.552, +0.697] (34/0 of 34, p = 1e-10)** | **+0.599 [+0.537, +0.679] (34/0 of 34, p = 1e-10)** | **+0.546 [+0.421, +0.633] (34/0 of 34, p = 1e-10)** | **+0.528 [+0.465, +0.642] (34/0 of 34, p = 1e-10)** |
| C2a: change, target wiring - restricted permutation | **+0.596 [+0.553, +0.671] (34/0 of 34, p = 1e-10)** | **+0.598 [+0.531, +0.647] (34/0 of 34, p = 1e-10)** | **+0.578 [+0.417, +0.643] (34/0 of 34, p = 1e-10)** | **+0.582 [+0.453, +0.689] (34/0 of 34, p = 1e-10)** |
| C3: specificity rank | **+0.405 [+0.376, +0.427] (34/0 of 34, p = 1e-10)** | **+0.404 [+0.375, +0.419] (34/0 of 34, p = 1e-10)** | **+0.393 [+0.358, +0.429] (34/0 of 34, p = 1e-10)** | **+0.435 [+0.403, +0.458] (34/0 of 34, p = 1e-10)** |
| change: W_diff - raw drive difference | **+0.125 [+0.097, +0.191] (33/1 of 34, p = 2e-09)** | **+0.137 [+0.108, +0.175] (33/1 of 34, p = 6e-10)** | **+0.157 [+0.096, +0.215] (32/2 of 34, p = 4e-09)** | **+0.169 [+0.151, +0.240] (34/0 of 34, p = 1e-10)** |
| change: W_diff - S_change | +0.041 [-0.004, +0.093] (22/12 of 34, p = 0.027) | **+0.047 [+0.033, +0.086] (27/7 of 34, p = 2e-04)** | **+0.117 [+0.072, +0.183] (30/4 of 34, p = 2e-08)** | **+0.096 [+0.073, +0.150] (30/4 of 34, p = 4e-06)** |
| Z1b: W_diff - W_diff with third animal wiring | **+0.133 [+0.121, +0.174] (32/2 of 34, p = 2e-09)** | **+0.137 [+0.107, +0.160] (33/1 of 34, p = 2e-10)** | **+0.082 [+0.058, +0.106] (31/3 of 34, p = 1e-08)** | **+0.089 [+0.069, +0.129] (32/2 of 34, p = 2e-09)** |
| C2b: change, target wiring - third animal | **+0.280 [+0.222, +0.349] (34/0 of 34, p = 1e-10)** | **+0.268 [+0.228, +0.303] (34/0 of 34, p = 1e-10)** | **+0.229 [+0.176, +0.285] (31/3 of 34, p = 3e-09)** | **+0.280 [+0.164, +0.351] (32/2 of 34, p = 4e-09)** |
| W_diff - W_diff with other FlyWire side | **+0.196 [+0.150, +0.259] (33/1 of 34, p = 2e-10)** | **+0.192 [+0.161, +0.246] (33/1 of 34, p = 2e-10)** | **+0.025 [+0.014, +0.060] (29/5 of 34, p = 2e-05)** | **+0.045 [+0.030, +0.073] (29/5 of 34, p = 5e-08)** |
| change: target wiring - other FlyWire side | **+0.412 [+0.341, +0.496] (34/0 of 34, p = 1e-10)** | **+0.387 [+0.350, +0.465] (34/0 of 34, p = 1e-10)** | **+0.087 [+0.041, +0.139] (28/6 of 34, p = 6e-07)** | **+0.126 [+0.093, +0.188] (34/0 of 34, p = 1e-10)** |
| R1a: transfer loss, median over stimuli | -0.048 | -0.033 | +0.050 | +0.029 |

### Change scores (median over test stimuli)

| predicted change | FlyWire left -> hemibrain right | FlyWire right -> hemibrain right | hemibrain right -> FlyWire left | hemibrain right -> FlyWire right |
|---|---|---|---|---|
| W_diff | 0.648 | 0.650 | 0.614 | 0.670 |
| W_diff_0pass | 0.601 | 0.572 | 0.557 | 0.575 |
| raw_drive | 0.457 | 0.442 | 0.369 | 0.309 |
| S_change | 0.561 | 0.536 | 0.450 | 0.495 |
| r3_ridge_identity | 0.021 | 0.003 | 0.117 | 0.090 |
| W_diff_permuted | -0.003 | -0.003 | -0.011 | -0.014 |
| W_diff_third_animal | 0.310 | 0.285 | 0.278 | 0.197 |
| W_diff_other_flywire_side | 0.138 | 0.121 | 0.428 | 0.414 |
| ceiling | 0.960 | 0.962 | 0.956 | 0.954 |
| specificity rank (minus one half) | 0.455 | 0.455 | 0.457 | 0.466 |

## Comparison of interest: same sex against opposite sex

Per stimulus, the no-correction score of the FlyWire-hemibrain pair minus that of the FlyWire-male CNS pair (male right hemisphere in place of the hemibrain), on the same units, stimuli and channels; channel-level test. "More similar" needs a positive median with p < 0.01 in all four; "less similar" a negative one in all four.

| hemibrain pair | male pair | no correction, hemibrain pair | no correction, male pair | difference | W-diff, hemibrain pair | W-diff, male pair | W-diff difference (descriptive) |
|---|---|---|---|---|---|---|---|
| FlyWire left -> hemibrain right | FlyWire left -> male right | 0.501 | 0.767 | -0.151 [-0.193, -0.060] (6/28 of 34, p = 4e-06) | 0.838 | 0.914 | -0.071 [-0.117, -0.037] (10/24 of 34, p = 0.005) |
| FlyWire right -> hemibrain right | FlyWire right -> male right | 0.554 | 0.779 | -0.067 [-0.146, +0.015] (12/22 of 34, p = 0.002) | 0.821 | 0.897 | -0.035 [-0.103, -0.004] (11/23 of 34, p = 0.023) |
| hemibrain right -> FlyWire left | male right -> FlyWire left | 0.507 | 0.759 | -0.148 [-0.201, -0.068] (6/28 of 34, p = 6e-06) | 0.740 | 0.944 | -0.178 [-0.303, -0.062] (5/29 of 34, p = 8e-07) |
| hemibrain right -> FlyWire right | male right -> FlyWire right | 0.552 | 0.779 | -0.070 [-0.157, +0.013] (12/22 of 34, p = 0.003) | 0.750 | 0.946 | -0.088 [-0.193, -0.051] (7/27 of 34, p = 3e-05) |

Outcome: **hemibrain pair less similar**.

## Dry check of the change analysis

Planned check (every target's responses reassigned to other analysed stimuli by one random permutation): C1 True, C2a True, C2b True, C3 False; none may hold. **Failed.** By the plan the change analysis is not reported until the cause is understood.

| direction | C1, dry: channel level | C1, dry: median over stimuli | C3, dry: channel level |
|---|---|---|---|
| FlyWire left -> hemibrain right | **+0.063 [+0.020, +0.127] (29/5 of 34, p = 1e-07)** | -0.002 | +0.015 [-0.033, +0.057] (21/13 of 34, p = 0.29) |
| FlyWire right -> hemibrain right | **+0.089 [+0.045, +0.116] (30/4 of 34, p = 2e-08)** | -0.002 | +0.001 [-0.037, +0.066] (17/17 of 34, p = 0.97) |
| hemibrain right -> FlyWire left | **+0.057 [+0.030, +0.069] (32/2 of 34, p = 5e-09)** | -0.002 | **+0.058 [+0.021, +0.087] (28/6 of 34, p = 0.001)** |
| hemibrain right -> FlyWire right | **+0.065 [+0.020, +0.081] (30/4 of 34, p = 2e-08)** | -0.003 | **+0.052 [+0.032, +0.084] (28/6 of 34, p = 6e-05)** |
| FlyWire left -> male right | **+0.041 [+0.018, +0.057] (24/10 of 34, p = 2e-05)** | -0.003 | +0.039 [-0.005, +0.067] (21/13 of 34, p = 0.11) |
| FlyWire right -> male right | **+0.020 [+0.000, +0.061] (23/11 of 34, p = 5e-04)** | -0.003 | -0.022 [-0.040, +0.014] (12/22 of 34, p = 0.53) |
| male right -> FlyWire left | **+0.055 [+0.021, +0.085] (29/5 of 34, p = 4e-07)** | -0.002 | **+0.027 [-0.001, +0.078] (22/12 of 34, p = 0.005)** |
| male right -> FlyWire right | **+0.046 [+0.019, +0.087] (27/7 of 34, p = 2e-06)** | -0.003 | **+0.054 [+0.018, +0.094] (26/8 of 34, p = 5e-04)** |

**Post hoc diagnostic (not in the plan).** In the random permutation many stimuli receive the responses of a stimulus that shares a channel with them (every channel is presented alone twice, and the mixtures of a fold share channels), so part of the real response comes back; the channel-level test, a mean per channel, picks up that tail. The diagnostic repeats the dry run with each stimulus reassigned only to a stimulus with no channel in common (seeded random assignment). Result: C1 False, C2a False, C2b False, C3 False. None holds in all four directions, so most of the failure of the planned check came from reassignments that shared channels. Not all of it: in some directions a small positive score remains with responses to stimuli sharing no channel (largest channel-level median of C1 +0.051, of C2a +0.050, against at least +0.528 for C1 on the real data). That part is a change common to all stimuli (the target differs from the source in the same direction whatever is driven), which C1 and C2 do not exclude and C3 does: C3 holds on the real data and not in either dry run. The change results are reported on that basis, as a deviation from the plan; C1 and C2 include that common part and C3 is the test of stimulus-specific change.

| direction | C1, disjoint dry: channel level | C2a, disjoint dry | C3, disjoint dry |
|---|---|---|---|
| FlyWire left -> hemibrain right | **+0.043 [+0.023, +0.065] (32/2 of 34, p = 3e-08)** | **+0.046 [+0.018, +0.071] (30/4 of 34, p = 3e-07)** | +0.003 [-0.032, +0.029] (18/16 of 34, p = 0.93) |
| FlyWire right -> hemibrain right | **+0.051 [+0.032, +0.077] (32/2 of 34, p = 1e-08)** | **+0.050 [+0.037, +0.082] (30/4 of 34, p = 5e-08)** | +0.014 [-0.026, +0.039] (18/16 of 34, p = 0.57) |
| hemibrain right -> FlyWire left | +0.002 [-0.001, +0.005] (22/12 of 34, p = 0.064) | **+0.006 [+0.001, +0.012] (25/9 of 34, p = 3e-04)** | -0.011 [-0.066, +0.022] (16/18 of 34, p = 0.29) |
| hemibrain right -> FlyWire right | +0.000 [-0.006, +0.009] (17/17 of 34, p = 0.26) | +0.004 [-0.002, +0.007] (21/13 of 34, p = 0.067) | -0.030 [-0.097, +0.008] (12/22 of 34, p = 0.020) |
| FlyWire left -> male right | +0.001 [-0.001, +0.006] (21/13 of 34, p = 0.031) | **+0.003 [+0.001, +0.007] (25/9 of 34, p = 0.005)** | -0.004 [-0.044, +0.025] (17/17 of 34, p = 0.48) |
| FlyWire right -> male right | +0.000 [-0.003, +0.003] (17/17 of 34, p = 0.44) | **+0.004 [+0.002, +0.007] (27/7 of 34, p = 7e-04)** | -0.029 [-0.049, +0.001] (12/22 of 34, p = 0.087) |
| male right -> FlyWire left | -0.003 [-0.004, -0.002] (6/28 of 34, p = 2e-04) | +0.001 [-0.001, +0.003] (19/15 of 34, p = 0.60) | -0.026 [-0.053, +0.002] (12/22 of 34, p = 0.075) |
| male right -> FlyWire right | -0.004 [-0.005, -0.003] (3/31 of 34, p = 2e-08) | -0.002 [-0.003, -0.000] (9/25 of 34, p = 0.008) | -0.022 [-0.064, +0.025] (14/20 of 34, p = 0.29) |

## By the plan

- R1a fails: the reduction's transfer loss is reported as a result for this pair.
- Held: Z0a, Z0b, Z1a, Z1b, R1b, C1, C2a, C2b, C3. Not held: R1a.
- CMP: the same-sex pair differs more than the female-male pair. The most likely contributor is the truncation of the hemibrain, which this design cannot separate; the paper may not say from this that sex is a small part of the difference, nor the opposite.

## Limits

- The hemibrain model lacks everything outside its volume, including input to cropped neurons; FlyWire and the male CNS are whole. The FlyWire-hemibrain difference therefore includes truncation as well as individual and pipeline.
- Units and channels are restricted to labels fully inside the volume on the right side: not a random sample of the brain.
- Hemibrain v1.2 (the public bucket), not v1.2.1; transmitter signs from Eckstein et al. 2024, not from the FlyWire predictor.
- One hemibrain hemisphere against two FlyWire hemispheres; the four directions share the hemibrain instance and are not independent. Channels share stimuli; folds share fits.
- Forcing central neurons to fire as Poisson inputs is not a physiological stimulus. One draw of candidates, one library, the same model and calibration rule.

## Deviations from the plan

- A commit made in the cluster working copy from a stale index removed the frozen plan and this script from the branch after the plan was frozen; both were restored unchanged (the plan is byte-identical to its frozen commit). Simulation and analysis code was not affected.
- The planned dry check failed; a post hoc diagnostic (reassignment only to stimuli sharing no channel; `hb_analyze.py --dry --disjoint`) was added to find the cause. The real-data computation was not changed.
