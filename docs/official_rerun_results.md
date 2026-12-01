# Rerun of the two-animal study from the official male CNS files: results

Plan: `docs/analysis_plan_official_rerun.md` (frozen before any simulation on the official rebuild). This document is written by `scripts/xa_official_report.py` from the result files in `results/crossanimal_official*/` and `results/crossanimal*/`; the verdicts and the summary numbers are also in `results/crossanimal_official/rerun_summary.json`.

**Outcome. R1 held: the largest change among the 16 medians of the primary new-channel table is 0.0000 (FlyWire left -> male left, r0: 0.6767 before, 0.6767 now; limit 0.01). R2 held: the verdicts on P1 to P5 and M1 to M3 are unchanged.** From here on the official-file numbers are the ones to report; the prebuilt-based numbers in `docs/crossanimal_results.md` and `docs/mismatch_results.md` are superseded.

## What was run

- Male brain from the official flat files (`Brain.malecns_official`): 146,221 neurons, 21,884,935 connections, 101,220,515 synapses. Used before (`Brain.malecns_prebuilt`): 146,221 neurons, 21,884,935 connections, 101,216,238 synapses.
- Calibration scalar, same wiring-only rule: **0.5583** (before: 0.5583; unrounded 0.5583333333333333 and 0.5583333333333333; 6949 types now, 6949 before).
- Pilot rule, unchanged. Dropped now: {'LB1e': ['male_left']}. Dropped before: {'LB1e': ['male_left']}. The library is identical, so it was copied and the FlyWire runs were reused.
- Runner for all male simulations here: the GPU runner (`scripts/gpu_run.py`, NVIDIA H200, torch 2.15.0+cu132, delivery `integer`, batch 128). The prebuilt-based results were made with the NumPy runner.
- Ignition guard in the main study, stimuli tripped (male left, male right): now 2, 1; before 2, 1. Total spikes (male left, male right): now 1,273,104, 1,147,878; before 1,269,233, 1,138,266.
- Eligible cell types: 6949 now, 6949 before.

## Checks that make the comparison mean something

- **Runner.** The GPU runner was run on the *prebuilt* male brain over the whole library and compared, stimulus by stimulus, with the NumPy results in the repository (`results/gpu_check_prebuilt/`): main 178 + 179 stimuli compared, 0 differ; mismatch A 180 + 180 stimuli compared, 0 differ; mismatch B 139 + 154 stimuli compared, 0 differ. In total 1010 compared, 0 differ. So a difference between the old and the new spike counts below comes from the connectome, not from the change of runner. Stimuli that trip the guard in either run are compared only for whether they trip it.
- **Analysis.** `xa_analyze.py` rerun on this machine on the prebuilt-based files reproduces the `results.json` in the repository: largest absolute difference over all numbers 0 (`results/crossanimal_prebuilt_reanalysis/results.json`).
- **Verdict rules.** The rules coded in this script give, on the prebuilt-based result files, the same verdicts as the earlier documents (P1 to P5 held; M1 held in both variants; M2 failed in A and held in B; M3 held in A and failed in B).

## How many stimuli changed at the level of spikes

A stimulus counts as changed if the spike count of any neuron in any trial differs. Only stimuli that trip the guard in neither run are compared.

| run | instance | stimuli | guard tripped before / now | guard status changed | compared | changed at all | spikes before | spikes now | sum of absolute count changes | neurons with a changed count | largest change of one count |
|---|---|---|---|---|---|---|---|---|---|---|---|
| pilot (26 single channels) | male left | 26 | 1 / 1 | 0 | 25 | **0** | 151,496 | 151,496 | 0 | 0 | 0 |
| pilot (26 single channels) | male right | 26 | 0 / 0 | 0 | 26 | **0** | 132,735 | 132,735 | 0 | 0 | 0 |
| main study | male left | 180 | 2 / 2 | 0 | 178 | **0** | 1,247,113 | 1,247,113 | 0 | 0 | 0 |
| main study | male right | 180 | 1 / 1 | 0 | 179 | **0** | 1,098,046 | 1,098,046 | 0 | 0 | 0 |
| mismatch A | male left | 180 | 0 / 0 | 0 | 180 | **0** | 979,870 | 979,870 | 0 | 0 | 0 |
| mismatch A | male right | 180 | 0 / 0 | 0 | 180 | **0** | 906,399 | 906,399 | 0 | 0 | 0 |
| mismatch B | male left | 180 | 41 / 41 | 0 | 139 | **0** | 4,147,063 | 4,147,063 | 0 | 0 | 0 |
| mismatch B | male right | 180 | 26 / 26 | 0 | 154 | **0** | 3,464,730 | 3,464,730 | 0 | 0 | 0 |

### Why none (exploratory,`scripts/xa_official_why.py`, written after the result above was seen)

The 763 corrected connections run from 649 presynaptic neurons onto 380 postsynaptic neurons (postsynaptic superclasses: ol_sensory 367, cb_sensory 6, ol_intrinsic 6, cb_endocrine 1). Whether they can matter for these stimuli depends on whether those neurons are active. Spikes are summed over all stimuli and trials of a run, ignited stimuli included:

| run | presynaptic neurons that fire | their spikes | corrected connections with a firing presynaptic neuron | postsynaptic neurons that fire | their spikes | all spikes in the run |
|---|---|---|---|---|---|---|
| pilot, male left | 1 of 649 | 111 | 1 of 763 | 0 of 380 | 0 | 163,744 |
| pilot, male right | 8 of 649 | 1,005 | 8 of 763 | 6 of 380 | 594 | 132,735 |
| main study, male left | 1 of 649 | 1,441 | 1 of 763 | 0 of 380 | 0 | 1,273,104 |
| main study, male right | 8 of 649 | 10,049 | 8 of 763 | 6 of 380 | 6,034 | 1,147,878 |
| mismatch A, male left | 1 of 649 | 1,111 | 1 of 763 | 0 of 380 | 0 | 979,870 |
| mismatch A, male right | 8 of 649 | 9,419 | 8 of 763 | 6 of 380 | 6,098 | 906,399 |
| mismatch B, male left | 2 of 649 | 2,480 | 2 of 763 | 0 of 380 | 0 | 6,007,380 |
| mismatch B, male right | 9 of 649 | 9,721 | 9 of 763 | 6 of 380 | 4,858 | 4,356,909 |

In the main study 8 corrected connections have a presynaptic neuron that fires. 8 of the 8 end on a neuron of a stimulated sensory type (BM_InOm); the largest correction among them is 1 synapse(s), which is 0.15 mV of synaptic input, against the 68.75 mV that each input event adds to a stimulated neuron. When such a neuron is stimulated its spikes are set by the input events; when it is not, it is silent in these runs (see the table) and one synapse more does not bring it to threshold. All other corrected connections have silent presynaptic neurons. That is why no spike moved; it is a statement about these 25 touch and taste channels, not about the male connectome in general (most corrected connections are in the optic lobe and would matter for visual stimuli).

| presynaptic type | postsynaptic type | postsynaptic superclass | synapses: official / used before | presynaptic spikes (left, right) | postsynaptic spikes (left, right) |
|---|---|---|---|---|---|
| CB0109 | BM_InOm | cb_sensory | -2 / -1 | 1,441, 3,043 | 0, 1,074 |
| BM_Vib | BM_InOm | cb_sensory | 2 / 1 | 0, 706 | 0, 1,041 |
| BM_InOm | BM_InOm | cb_sensory | 2 / 1 | 0, 1,080 | 0, 1,074 |
| BM_InOm | BM_InOm | cb_sensory | 2 / 1 | 0, 1,026 | 0, 1,038 |
| BM_InOm | BM_InOm | cb_sensory | 2 / 1 | 0, 1,028 | 0, 1,038 |
| BM_InOm | BM_InOm | cb_sensory | 2 / 1 | 0, 1,060 | 0, 1,074 |
| BM_InOm | BM_InOm | cb_sensory | 2 / 1 | 0, 1,068 | 0, 1,055 |
| BM_InOm | BM_InOm | cb_sensory | 2 / 1 | 0, 1,038 | 0, 1,055 |

## R1: the primary new-channel table, before and now

| source -> target | r0: before / now (change) | r2 gain/unit: before / now (change) | r3 ridge: before / now (change) | W-diff: before / now (change) |
|---|---|---|---|---|
| FlyWire left -> male left | 0.6767 / 0.6767 (+0.0000) | 0.6265 / 0.6265 (+0.0000) | 0.5936 / 0.5936 (+0.0000) | 0.8735 / 0.8735 (+0.0000) |
| FlyWire right -> male right | 0.5911 / 0.5911 (+0.0000) | 0.5983 / 0.5983 (+0.0000) | 0.4178 / 0.4178 (+0.0000) | 0.8410 / 0.8410 (+0.0000) |
| male left -> FlyWire left | 0.6830 / 0.6830 (+0.0000) | 0.5548 / 0.5548 (+0.0000) | 0.5850 / 0.5850 (+0.0000) | 0.9081 / 0.9081 (+0.0000) |
| male right -> FlyWire right | 0.5914 / 0.5914 (+0.0000) | 0.5584 / 0.5584 (+0.0000) | 0.5109 / 0.5109 (+0.0000) | 0.8679 / 0.8679 (+0.0000) |

Largest change of any median in any pair, predictor and stimulus set of the main study: 0.0000 (male right -> male left, new channels, `r3_ridge_identity`: 0.6037 before, 0.6037 now).

## New channels (no channel of the test stimulus was ever used in fitting)

Official files (reported from now on):

| source -> target | units | ceiling | r0 | r2 gain/unit | r3 ridge | **W-diff** | W-diff better / worse than r0 | folds positive | channels better / worse (p) |
|---|---|---|---|---|---|---|---|---|---|
| **Across animals, same side (primary)** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male left | 2273 | 0.993 | 0.677 | 0.626 | 0.594 | **0.874** | 161 / 12 (p = 1e-27) | 5 of 5 | 20 / 3 (1e-05) |
| FlyWire right -> male right | 1631 | 0.989 | 0.591 | 0.598 | 0.418 | **0.841** | 158 / 4 (p = 3e-28) | 5 of 5 | 20 / 1 (2e-06) |
| male left -> FlyWire left | 2273 | 0.993 | 0.683 | 0.555 | 0.585 | **0.908** | 159 / 10 (p = 2e-24) | 5 of 5 | 19 / 4 (0.009) |
| male right -> FlyWire right | 1631 | 0.991 | 0.591 | 0.558 | 0.511 | **0.868** | 153 / 10 (p = 2e-26) | 5 of 5 | 20 / 1 (1e-05) |
| **Across animals, opposite sides (secondary)** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male right | 1661 | 0.989 | 0.649 | 0.616 | 0.559 | **0.806** | 153 / 11 (p = 2e-25) | 5 of 5 | 18 / 4 (5e-04) |
| FlyWire right -> male left | 2237 | 0.993 | 0.652 | 0.584 | 0.449 | **0.900** | 169 / 0 (p = 2e-29) | 5 of 5 | 23 / 0 (2e-07) |
| male left -> FlyWire right | 2237 | 0.991 | 0.654 | 0.518 | 0.491 | **0.861** | 162 / 7 (p = 5e-28) | 5 of 5 | 21 / 2 (6e-06) |
| male right -> FlyWire left | 1661 | 0.993 | 0.649 | 0.621 | 0.564 | **0.913** | 157 / 7 (p = 1e-24) | 5 of 5 | 21 / 1 (1e-06) |
| **Within one animal, left vs right** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> FlyWire right | 1002 | 0.991 | 0.814 | 0.693 | 0.690 | **0.923** | 152 / 17 (p = 1e-17) | 5 of 5 | 19 / 2 (0.002) |
| FlyWire right -> FlyWire left | 1002 | 0.993 | 0.814 | 0.701 | 0.648 | **0.934** | 160 / 7 (p = 3e-27) | 5 of 5 | 18 / 3 (5e-04) |
| male left -> male right | 2199 | 0.989 | 0.762 | 0.641 | 0.580 | **0.892** | 142 / 20 (p = 9e-21) | 5 of 5 | 19 / 3 (0.004) |
| male right -> male left | 2199 | 0.993 | 0.767 | 0.624 | 0.604 | **0.926** | 160 / 4 (p = 1e-27) | 5 of 5 | 20 / 2 (2e-06) |

Prebuilt-based (superseded):

| source -> target | units | ceiling | r0 | r2 gain/unit | r3 ridge | **W-diff** | W-diff better / worse than r0 | folds positive | channels better / worse (p) |
|---|---|---|---|---|---|---|---|---|---|
| **Across animals, same side (primary)** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male left | 2273 | 0.993 | 0.677 | 0.626 | 0.594 | **0.874** | 161 / 12 (p = 1e-27) | 5 of 5 | 20 / 3 (1e-05) |
| FlyWire right -> male right | 1631 | 0.989 | 0.591 | 0.598 | 0.418 | **0.841** | 158 / 4 (p = 3e-28) | 5 of 5 | 20 / 1 (2e-06) |
| male left -> FlyWire left | 2273 | 0.993 | 0.683 | 0.555 | 0.585 | **0.908** | 159 / 10 (p = 2e-24) | 5 of 5 | 19 / 4 (0.009) |
| male right -> FlyWire right | 1631 | 0.991 | 0.591 | 0.558 | 0.511 | **0.868** | 153 / 10 (p = 2e-26) | 5 of 5 | 20 / 1 (1e-05) |
| **Across animals, opposite sides (secondary)** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male right | 1661 | 0.989 | 0.649 | 0.616 | 0.559 | **0.806** | 153 / 11 (p = 2e-25) | 5 of 5 | 18 / 4 (5e-04) |
| FlyWire right -> male left | 2237 | 0.993 | 0.652 | 0.584 | 0.449 | **0.900** | 169 / 0 (p = 2e-29) | 5 of 5 | 23 / 0 (2e-07) |
| male left -> FlyWire right | 2237 | 0.991 | 0.654 | 0.518 | 0.491 | **0.861** | 162 / 7 (p = 5e-28) | 5 of 5 | 21 / 2 (6e-06) |
| male right -> FlyWire left | 1661 | 0.993 | 0.649 | 0.621 | 0.564 | **0.913** | 157 / 7 (p = 1e-24) | 5 of 5 | 21 / 1 (1e-06) |
| **Within one animal, left vs right** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> FlyWire right | 1002 | 0.991 | 0.814 | 0.693 | 0.690 | **0.923** | 152 / 17 (p = 1e-17) | 5 of 5 | 19 / 2 (0.002) |
| FlyWire right -> FlyWire left | 1002 | 0.993 | 0.814 | 0.701 | 0.648 | **0.934** | 160 / 7 (p = 3e-27) | 5 of 5 | 18 / 3 (5e-04) |
| male left -> male right | 2199 | 0.989 | 0.762 | 0.641 | 0.580 | **0.892** | 142 / 20 (p = 9e-21) | 5 of 5 | 19 / 3 (0.004) |
| male right -> male left | 2199 | 0.993 | 0.767 | 0.624 | 0.604 | **0.926** | 160 / 4 (p = 1e-27) | 5 of 5 | 20 / 2 (2e-06) |

## Known channels (reserved mixtures of channels used in fitting)

Official files:

| source -> target | r0 | r3 ridge | W-diff | W-diff minus best learned rung (p) |
|---|---|---|---|---|
| FlyWire left -> male left | 0.612 | 0.969 | 0.854 | -0.067 (0.003; best = r3) |
| FlyWire right -> male right | 0.550 | 0.972 | 0.828 | -0.106 (6e-06; best = r3) |
| male left -> FlyWire left | 0.610 | 0.984 | 0.902 | -0.051 (0.001; best = r3) |
| male right -> FlyWire right | 0.545 | 0.973 | 0.885 | -0.083 (0.006; best = r3) |
| FlyWire left -> FlyWire right | 0.815 | 0.980 | 0.931 | -0.041 (6e-05; best = r3) |
| FlyWire right -> FlyWire left | 0.814 | 0.985 | 0.947 | -0.022 (1e-04; best = r3) |
| male left -> male right | 0.732 | 0.970 | 0.910 | -0.061 (0.006; best = r3) |
| male right -> male left | 0.740 | 0.956 | 0.919 | -0.032 (0.4; best = r3) |

Prebuilt-based (superseded):

| source -> target | r0 | r3 ridge | W-diff | W-diff minus best learned rung (p) |
|---|---|---|---|---|
| FlyWire left -> male left | 0.612 | 0.969 | 0.854 | -0.067 (0.003; best = r3) |
| FlyWire right -> male right | 0.550 | 0.972 | 0.828 | -0.106 (6e-06; best = r3) |
| male left -> FlyWire left | 0.610 | 0.984 | 0.902 | -0.051 (0.001; best = r3) |
| male right -> FlyWire right | 0.545 | 0.973 | 0.885 | -0.083 (0.006; best = r3) |
| FlyWire left -> FlyWire right | 0.815 | 0.980 | 0.931 | -0.041 (6e-05; best = r3) |
| FlyWire right -> FlyWire left | 0.814 | 0.985 | 0.947 | -0.022 (1e-04; best = r3) |
| male left -> male right | 0.732 | 0.970 | 0.910 | -0.061 (0.006; best = r3) |
| male right -> male left | 0.740 | 0.956 | 0.919 | -0.032 (0.4; best = r3) |

## Controls and secondary predictors (new channels, across animals, primary pairs)

Official files:

| source -> target | r0 | same wiring | permuted types | W-diff, 0 extra passes | W-forward | W-diff, calibration = 1 |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 0.677 | 0.677 | 0.479 | 0.845 | 0.880 | 0.794 |
| FlyWire right -> male right | 0.591 | 0.591 | 0.477 | 0.794 | 0.860 | 0.774 |
| male left -> FlyWire left | 0.683 | 0.683 | 0.560 | 0.862 | 0.899 | 0.823 |
| male right -> FlyWire right | 0.591 | 0.591 | 0.431 | 0.798 | 0.886 | 0.736 |

Prebuilt-based (superseded):

| source -> target | r0 | same wiring | permuted types | W-diff, 0 extra passes | W-forward | W-diff, calibration = 1 |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | 0.677 | 0.677 | 0.479 | 0.845 | 0.880 | 0.794 |
| FlyWire right -> male right | 0.591 | 0.591 | 0.477 | 0.794 | 0.860 | 0.774 |
| male left -> FlyWire left | 0.683 | 0.683 | 0.560 | 0.862 | 0.899 | 0.823 |
| male right -> FlyWire right | 0.591 | 0.591 | 0.431 | 0.798 | 0.886 | 0.736 |

## R2: verdicts, by the same coded rules on both sets of files

| prediction | rule | prebuilt-based | official files |
|---|---|---|---|
| P1 | r0 across animals below r0 within either animal | held | held |
| P2 | best learned rung gains less than half on new channels of what it gains on known ones | held | held |
| P3 | W-diff beats r0 and the best learned rung in all four primary directions | held | held |
| P4 | same wiring returns r0 within 0.01; permuted types fall below r0 | held | held |
| P5 | W-diff beats r0 within the male, both directions | held | held |
| M1, variant A | W-diff beats r0 in all four primary directions | held | held |
| M2, variant A | W-diff lower than in the matched study in most directions (lower in 1 of 4 before, 1 of 4 now) | FAILED | FAILED |
| M3, variant A | ridge on known channels above 0.9 in all four primary directions | held | held |
| M1, variant B | W-diff beats r0 in all four primary directions | held | held |
| M2, variant B | W-diff lower than in the matched study in most directions (lower in 4 of 4 before, 4 of 4 now) | held | held |
| M3, variant B | ridge on known channels above 0.9 in all four primary directions | FAILED | FAILED |

## Model-mismatch test (`docs/analysis_plan_mismatch.md`) on the official male brain

The matched study each variant is compared with is the main study on the same male brain (official for the first table, prebuilt for the second).

Official files:

| variant | source -> target | stimuli analysed | r0 | r3 ridge | W-diff | W-diff in the matched study | better / worse than r0 (p) | folds positive | channels better / worse (p) | ridge on known channels |
|---|---|---|---|---|---|---|---|---|---|---|
| A: threshold gap +25 % | FlyWire left -> male left | 180 | 0.686 | 0.595 | **0.864** | 0.874 | 159 / 15 (1e-26) | 5 of 5 | 20 / 3 (6e-05) | 0.966 |
| A: threshold gap +25 % | FlyWire right -> male right | 180 | 0.592 | 0.498 | **0.848** | 0.841 | 156 / 2 (2e-27) | 5 of 5 | 20 / 0 (2e-06) | 0.978 |
| A: threshold gap +25 % | male left -> FlyWire left | 180 | 0.683 | 0.507 | **0.915** | 0.908 | 165 / 5 (2e-28) | 5 of 5 | 20 / 3 (1e-04) | 0.982 |
| A: threshold gap +25 % | male right -> FlyWire right | 180 | 0.596 | 0.484 | **0.901** | 0.868 | 156 / 3 (2e-26) | 5 of 5 | 19 / 1 (1e-04) | 0.968 |
| A: threshold gap +25 % | male left -> male right | 180 | 0.771 | 0.607 | **0.918** | 0.892 | 141 / 19 (8e-20) | 5 of 5 | 19 / 2 (2e-04) | 0.964 |
| A: threshold gap +25 % | male right -> male left | 180 | 0.772 | 0.609 | **0.948** | 0.926 | 155 / 5 (1e-26) | 5 of 5 | 18 / 3 (4e-04) | 0.963 |
| B: weight x1.25, membrane 16 ms | FlyWire left -> male left | 139 | 0.505 | 0.293 | **0.733** | 0.874 | 128 / 7 (2e-22) | 5 of 5 | 19 / 1 (6e-06) | 0.865 |
| B: weight x1.25, membrane 16 ms | FlyWire right -> male right | 154 | 0.429 | 0.396 | **0.681** | 0.841 | 142 / 1 (3e-25) | 5 of 5 | 21 / 0 (1e-06) | 0.908 |
| B: weight x1.25, membrane 16 ms | male left -> FlyWire left | 139 | 0.516 | 0.589 | **0.729** | 0.908 | 122 / 9 (7e-22) | 5 of 5 | 18 / 2 (1e-04) | 0.935 |
| B: weight x1.25, membrane 16 ms | male right -> FlyWire right | 154 | 0.428 | 0.533 | **0.624** | 0.868 | 124 / 21 (5e-19) | 5 of 5 | 20 / 1 (1e-05) | 0.870 |
| B: weight x1.25, membrane 16 ms | male left -> male right | 131 | 0.664 | 0.560 | **0.735** | 0.892 | 92 / 30 (6e-12) | 5 of 5 | 15 / 5 (0.01) | 0.830 |
| B: weight x1.25, membrane 16 ms | male right -> male left | 131 | 0.685 | 0.554 | **0.806** | 0.926 | 111 / 15 (5e-18) | 5 of 5 | 15 / 5 (0.009) | 0.795 |

Prebuilt-based (superseded):

| variant | source -> target | stimuli analysed | r0 | r3 ridge | W-diff | W-diff in the matched study | better / worse than r0 (p) | folds positive | channels better / worse (p) | ridge on known channels |
|---|---|---|---|---|---|---|---|---|---|---|
| A: threshold gap +25 % | FlyWire left -> male left | 180 | 0.686 | 0.595 | **0.864** | 0.874 | 159 / 15 (1e-26) | 5 of 5 | 20 / 3 (6e-05) | 0.966 |
| A: threshold gap +25 % | FlyWire right -> male right | 180 | 0.592 | 0.498 | **0.848** | 0.841 | 156 / 2 (2e-27) | 5 of 5 | 20 / 0 (2e-06) | 0.978 |
| A: threshold gap +25 % | male left -> FlyWire left | 180 | 0.683 | 0.507 | **0.915** | 0.908 | 165 / 5 (2e-28) | 5 of 5 | 20 / 3 (1e-04) | 0.982 |
| A: threshold gap +25 % | male right -> FlyWire right | 180 | 0.596 | 0.484 | **0.901** | 0.868 | 156 / 3 (2e-26) | 5 of 5 | 19 / 1 (1e-04) | 0.968 |
| A: threshold gap +25 % | male left -> male right | 180 | 0.771 | 0.607 | **0.918** | 0.892 | 141 / 19 (8e-20) | 5 of 5 | 19 / 2 (2e-04) | 0.964 |
| A: threshold gap +25 % | male right -> male left | 180 | 0.772 | 0.609 | **0.948** | 0.926 | 155 / 5 (1e-26) | 5 of 5 | 18 / 3 (4e-04) | 0.963 |
| B: weight x1.25, membrane 16 ms | FlyWire left -> male left | 139 | 0.505 | 0.293 | **0.733** | 0.874 | 128 / 7 (2e-22) | 5 of 5 | 19 / 1 (6e-06) | 0.865 |
| B: weight x1.25, membrane 16 ms | FlyWire right -> male right | 154 | 0.429 | 0.396 | **0.681** | 0.841 | 142 / 1 (3e-25) | 5 of 5 | 21 / 0 (1e-06) | 0.908 |
| B: weight x1.25, membrane 16 ms | male left -> FlyWire left | 139 | 0.516 | 0.589 | **0.729** | 0.908 | 122 / 9 (7e-22) | 5 of 5 | 18 / 2 (1e-04) | 0.935 |
| B: weight x1.25, membrane 16 ms | male right -> FlyWire right | 154 | 0.428 | 0.533 | **0.624** | 0.868 | 124 / 21 (5e-19) | 5 of 5 | 20 / 1 (1e-05) | 0.870 |
| B: weight x1.25, membrane 16 ms | male left -> male right | 131 | 0.664 | 0.560 | **0.735** | 0.892 | 92 / 30 (6e-12) | 5 of 5 | 15 / 5 (0.01) | 0.830 |
| B: weight x1.25, membrane 16 ms | male right -> male left | 131 | 0.685 | 0.554 | **0.806** | 0.926 | 111 / 15 (5e-18) | 5 of 5 | 15 / 5 (0.009) | 0.795 |

Ignition guard in the variants, stimuli tripped of 180 (male left, male right): variant A: now 0, 0, before 0, 0; variant B: now 41, 26, before 41, 26. The rule in the mismatch plan (a variant with more than 25 % of the stimuli tripping the guard is not testable) was read per instance in `docs/mismatch_results.md`; per instance the largest share now is 23% (variant B).

## Exploratory: size versus pattern (`scripts/xa_exploratory.py`, not part of any plan)

Official files:

| source -> target | r0 | W-diff | size only | pattern only | share: size | share: pattern | drive model on source itself |
|---|---|---|---|---|---|---|---|
| FlyWire left -> FlyWire right | 0.813 | 0.921 | 0.855 | 0.878 | 0.39 | 0.60 | 0.919 |
| FlyWire left -> male left | 0.679 | 0.874 | 0.716 | 0.800 | 0.19 | 0.62 | 0.919 |
| FlyWire right -> FlyWire left | 0.812 | 0.933 | 0.883 | 0.876 | 0.59 | 0.53 | 0.912 |
| FlyWire right -> male right | 0.591 | 0.840 | 0.634 | 0.776 | 0.17 | 0.74 | 0.913 |
| male left -> FlyWire left | 0.678 | 0.907 | 0.741 | 0.839 | 0.27 | 0.70 | 0.937 |
| male left -> male right | 0.761 | 0.894 | 0.791 | 0.830 | 0.22 | 0.52 | 0.938 |
| male right -> FlyWire right | 0.591 | 0.867 | 0.608 | 0.835 | 0.06 | 0.89 | 0.928 |
| male right -> male left | 0.768 | 0.926 | 0.835 | 0.851 | 0.42 | 0.52 | 0.929 |

Prebuilt-based (superseded):

| source -> target | r0 | W-diff | size only | pattern only | share: size | share: pattern | drive model on source itself |
|---|---|---|---|---|---|---|---|
| FlyWire left -> FlyWire right | 0.813 | 0.921 | 0.855 | 0.878 | 0.39 | 0.60 | 0.919 |
| FlyWire left -> male left | 0.679 | 0.874 | 0.716 | 0.800 | 0.19 | 0.62 | 0.919 |
| FlyWire right -> FlyWire left | 0.812 | 0.933 | 0.883 | 0.876 | 0.59 | 0.53 | 0.912 |
| FlyWire right -> male right | 0.591 | 0.840 | 0.634 | 0.776 | 0.17 | 0.74 | 0.913 |
| male left -> FlyWire left | 0.678 | 0.907 | 0.741 | 0.839 | 0.27 | 0.70 | 0.937 |
| male left -> male right | 0.761 | 0.894 | 0.791 | 0.830 | 0.22 | 0.52 | 0.938 |
| male right -> FlyWire right | 0.591 | 0.867 | 0.608 | 0.835 | 0.06 | 0.89 | 0.928 |
| male right -> male left | 0.768 | 0.926 | 0.835 | 0.851 | 0.42 | 0.52 | 0.929 |

## Additions to the plan and deviations from it

- Added, not in the plan: the runner check and the analysis check described above. They change no planned number; they are there so that the before/now comparison isolates the connectome.
- Plan step 1 says the loader test should show that the official brain equals the prebuilt one except for the listed connections. The test (`tests/test_malecns_official.py`) also compares neuron ids, cell types, sides, the sensory flag and the superclass. The side rule (somaSide, else rootSide) is not stated in the official files or in the plan; it was found by matching the prebuilt labels and reproduces them for every annotated body.
- `scripts/gpu_run.py` gained `--set` and `--w-mult` (the options `xa_run.py` already had) so that the mismatch variants could be run with the GPU runner. The plan allows either runner.
- `scripts/xa_analyze.py` and `scripts/xa_exploratory.py` were run unchanged; data paths, the male source and the results folder are passed through environment variables read in `scripts/xa_common.py`.
- Counts of ignited stimuli can differ between the two runners in what is stored for an ignited stimulus (the NumPy runner stops all trials of the stimulus, the GPU runner freezes the trial that ignited); such stimuli are excluded from the analysis by rule in both cases.
- The first analysis job (19025) ran five analyses in parallel in 48 GB, one of them was killed for lack of memory, and the stage was run again with 200 GB (job 19028). Nothing else differed between the two attempts.
- The section "Why none" is exploratory and was added after the result was seen.
- No other deviations.
