# Model-class test: results

Plan: `docs/analysis_plan_modelclass.md` (frozen before any brain was simulated under these models). Written by `scripts/mc_report.py` from `results/modelclass_*/`; the verdicts are also in `results/modelclass_summary.json`. Both animals run the same model class; the predictor is the one of the main study and is not told the class.

**Outcome. MC1 and MC2 hold in all three named classes (heterogeneous cell types, conductance-based synapses, rate network): in each, the wiring correction beats no correction and the best learned map on new channels in all four primary directions. The model-class condition of the target claim is met.** With unmatched physiology (Hi) they hold as well.

Anchor (the Shiu model through the new code path against `results/crossanimal_official/`): FlyWire left 180 stimuli compared, 0 differ, FlyWire right 180 stimuli compared, 0 differ, male left 178 stimuli compared, 0 differ, male right 179 stimuli compared, 0 differ. **Passed.**

| class | MC1: W-diff beats r0 | MC2: W-diff beats best learned | MC3: learned maps do not carry over | W-diff, primary directions |
|---|---|---|---|---|
| H, heterogeneous cell types (same draw in both animals) | held (4 of 4) | held (4 of 4) | held (4 of 4) | 0.802 to 0.832 |
| Hi, heterogeneous and unmatched (independent draw per animal) | held (4 of 4) | held (4 of 4) | held (4 of 4) | 0.699 to 0.787 |
| C, conductance-based synapses | held (4 of 4) | held (4 of 4) | held (4 of 4) | 0.869 to 0.925 |
| R, rate network | held (4 of 4) | held (4 of 4) | held (4 of 4) | 0.851 to 0.923 |

Main study for comparison (Shiu model, official male brain): W-diff 0.841 to 0.908 in the primary directions.
Prediction that W-diff is lower in Hi than in H in at least three of four directions: lower in 4 of 4, held.

## H, heterogeneous cell types (same draw in both animals)

- Pilot: dropped nothing; 26 channels; library different from the main study's.
- Guard tripped, stimuli of 182: FlyWire left 0, FlyWire right 0, male left 0, male right 0. Total spikes: FlyWire left 1,357,794, FlyWire right 1,207,952, male left 1,637,096, male right 1,247,051. Main study: FlyWire left 1,411,913, FlyWire right 1,236,349, male left 1,273,104, male right 1,147,878.
- **Testable.**

New channels (last column: known channels, ridge / W-diff):

| source -> target | units | ceiling | r0 | r2 gain/unit | r3 ridge | **W-diff** | W-diff better / worse than r0 | W-diff minus best learned rung | known channels: r3 / W-diff |
|---|---|---|---|---|---|---|---|---|---|
| **Across animals, same side (primary)** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male left | 2114 | 0.993 | 0.599 | 0.532 | 0.436 | **0.802** | 162 / 12 (p = 2e-28), 5 of 5 folds | +0.170 (p = 2e-28; best = r1) | 0.925 / 0.732 |
| FlyWire right -> male right | 1934 | 0.990 | 0.610 | 0.581 | 0.539 | **0.816** | 160 / 10 (p = 1e-26), 5 of 5 folds | +0.165 (p = 7e-27; best = r1) | 0.962 / 0.804 |
| male left -> FlyWire left | 2114 | 0.993 | 0.603 | 0.566 | 0.577 | **0.832** | 167 / 7 (p = 2e-29), 5 of 5 folds | +0.163 (p = 2e-29; best = r1) | 0.976 / 0.827 |
| male right -> FlyWire right | 1934 | 0.992 | 0.609 | 0.508 | 0.526 | **0.808** | 153 / 17 (p = 6e-23), 5 of 5 folds | +0.161 (p = 2e-22; best = r1) | 0.977 / 0.772 |
| **Across animals, opposite sides (secondary)** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male right | 1917 | 0.990 | 0.662 | 0.620 | 0.586 | **0.807** | 151 / 20 (p = 8e-24), 5 of 5 folds | +0.092 (p = 8e-24; best = r1) | 0.969 / 0.720 |
| FlyWire right -> male left | 2146 | 0.993 | 0.575 | 0.480 | 0.420 | **0.831** | 172 / 5 (p = 2e-30), 5 of 5 folds | +0.213 (p = 2e-30; best = r1) | 0.920 / 0.802 |
| male left -> FlyWire right | 2146 | 0.992 | 0.578 | 0.496 | 0.526 | **0.756** | 164 / 9 (p = 4e-29), 5 of 5 folds | +0.137 (p = 1e-29; best = r1) | 0.966 / 0.743 |
| male right -> FlyWire left | 1917 | 0.993 | 0.664 | 0.562 | 0.593 | **0.877** | 162 / 9 (p = 6e-27), 5 of 5 folds | +0.141 (p = 6e-27; best = r1) | 0.984 / 0.851 |
| **Within one animal, left vs right** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> FlyWire right | 1235 | 0.992 | 0.849 | 0.727 | 0.785 | **0.914** | 143 / 26 (p = 7e-17), 5 of 5 folds | +0.043 (p = 8e-17; best = r1) | 0.981 / 0.903 |
| FlyWire right -> FlyWire left | 1235 | 0.993 | 0.845 | 0.655 | 0.638 | **0.934** | 168 / 4 (p = 8e-30), 5 of 5 folds | +0.074 (p = 8e-30; best = r1) | 0.988 / 0.934 |
| male left -> male right | 2077 | 0.990 | 0.804 | 0.590 | 0.567 | **0.880** | 147 / 25 (p = 5e-18), 5 of 5 folds | +0.053 (p = 3e-18; best = r1) | 0.962 / 0.863 |
| male right -> male left | 2077 | 0.993 | 0.804 | 0.694 | 0.495 | **0.905** | 169 / 4 (p = 3e-26), 5 of 5 folds | +0.080 (p = 3e-26; best = r1) | 0.946 / 0.909 |

| primary direction | MC1 | MC2 | MC3 | W-diff here | W-diff in the main study | best learned gain: new / known |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | held | held | held | 0.802 | 0.874 | +0.000 / +0.347 |
| FlyWire right -> male right | held | held | held | 0.816 | 0.841 | +0.000 / +0.334 |
| male left -> FlyWire left | held | held | held | 0.832 | 0.908 | +0.000 / +0.394 |
| male right -> FlyWire right | held | held | held | 0.808 | 0.868 | +0.000 / +0.350 |

## Hi, heterogeneous and unmatched (independent draw per animal)

- Pilot: dropped nothing; 26 channels; library different from the main study's.
- Guard tripped, stimuli of 182: FlyWire left 0, FlyWire right 0, male left 0, male right 0. Total spikes: FlyWire left 1,321,868, FlyWire right 1,166,217, male left 1,378,925, male right 1,227,461. Main study: FlyWire left 1,411,913, FlyWire right 1,236,349, male left 1,273,104, male right 1,147,878.
- **Testable.**

New channels (last column: known channels, ridge / W-diff):

| source -> target | units | ceiling | r0 | r2 gain/unit | r3 ridge | **W-diff** | W-diff better / worse than r0 | W-diff minus best learned rung | known channels: r3 / W-diff |
|---|---|---|---|---|---|---|---|---|---|
| **Across animals, same side (primary)** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male left | 2561 | 0.990 | 0.565 | 0.503 | 0.391 | **0.772** | 151 / 22 (p = 5e-26), 5 of 5 folds | +0.158 (p = 4e-26; best = r1) | 0.944 / 0.753 |
| FlyWire right -> male right | 2088 | 0.990 | 0.509 | 0.405 | 0.388 | **0.751** | 163 / 7 (p = 4e-29), 5 of 5 folds | +0.156 (p = 4e-29; best = r1) | 0.943 / 0.724 |
| male left -> FlyWire left | 2561 | 0.993 | 0.568 | 0.581 | 0.564 | **0.787** | 156 / 17 (p = 1e-23), 5 of 5 folds | +0.216 (p = 2e-15; best = r2) | 0.973 / 0.818 |
| male right -> FlyWire right | 2088 | 0.990 | 0.509 | 0.405 | 0.439 | **0.699** | 134 / 36 (p = 8e-17), 5 of 5 folds | +0.132 (p = 9e-17; best = r1) | 0.963 / 0.734 |
| **Across animals, opposite sides (secondary)** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male right | 2077 | 0.990 | 0.528 | 0.544 | 0.507 | **0.697** | 133 / 37 (p = 4e-17), 4 of 5 folds | +0.126 (p = 3e-15; best = r2) | 0.949 / 0.585 |
| FlyWire right -> male left | 2556 | 0.990 | 0.576 | 0.459 | 0.377 | **0.824** | 174 / 4 (p = 1e-29), 5 of 5 folds | +0.211 (p = 6e-30; best = r1) | 0.944 / 0.819 |
| male left -> FlyWire right | 2556 | 0.990 | 0.571 | 0.534 | 0.524 | **0.685** | 137 / 39 (p = 1e-15), 5 of 5 folds | +0.098 (p = 3e-16; best = r1) | 0.968 / 0.726 |
| male right -> FlyWire left | 2077 | 0.993 | 0.533 | 0.515 | 0.567 | **0.786** | 147 / 25 (p = 6e-22), 5 of 5 folds | +0.217 (p = 8e-16; best = r3) | 0.980 / 0.831 |
| **Within one animal, left vs right** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> FlyWire right | 1487 | 0.990 | 0.833 | 0.677 | 0.689 | **0.906** | 152 / 18 (p = 2e-21), 5 of 5 folds | +0.040 (p = 6e-20; best = r1) | 0.972 / 0.932 |
| FlyWire right -> FlyWire left | 1487 | 0.993 | 0.833 | 0.669 | 0.661 | **0.936** | 166 / 5 (p = 1e-28), 5 of 5 folds | +0.088 (p = 9e-29; best = r1) | 0.987 / 0.941 |
| male left -> male right | 2319 | 0.990 | 0.805 | 0.695 | 0.685 | **0.890** | 146 / 25 (p = 4e-20), 5 of 5 folds | +0.076 (p = 1e-20; best = r1) | 0.949 / 0.881 |
| male right -> male left | 2319 | 0.990 | 0.806 | 0.646 | 0.529 | **0.914** | 162 / 11 (p = 2e-25), 5 of 5 folds | +0.093 (p = 1e-25; best = r1) | 0.959 / 0.909 |

| primary direction | MC1 | MC2 | MC3 | W-diff here | W-diff in the main study | best learned gain: new / known |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | held | held | held | 0.772 | 0.874 | +0.000 / +0.407 |
| FlyWire right -> male right | held | held | held | 0.751 | 0.841 | +0.000 / +0.434 |
| male left -> FlyWire left | held | held | held | 0.787 | 0.908 | +0.013 / +0.434 |
| male right -> FlyWire right | held | held | held | 0.699 | 0.868 | +0.000 / +0.453 |

## C, conductance-based synapses

- Pilot: dropped nothing; 26 channels; library different from the main study's.
- Guard tripped, stimuli of 182: FlyWire left 0, FlyWire right 0, male left 0, male right 0. Total spikes: FlyWire left 1,228,069, FlyWire right 1,087,832, male left 989,902, male right 882,778. Main study: FlyWire left 1,411,913, FlyWire right 1,236,349, male left 1,273,104, male right 1,147,878.
- **Testable.**

New channels (last column: known channels, ridge / W-diff):

| source -> target | units | ceiling | r0 | r2 gain/unit | r3 ridge | **W-diff** | W-diff better / worse than r0 | W-diff minus best learned rung | known channels: r3 / W-diff |
|---|---|---|---|---|---|---|---|---|---|
| **Across animals, same side (primary)** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male left | 1239 | 0.994 | 0.671 | 0.595 | 0.576 | **0.907** | 168 / 3 (p = 8e-29), 5 of 5 folds | +0.171 (p = 4e-29; best = r1) | 0.960 / 0.894 |
| FlyWire right -> male right | 1093 | 0.990 | 0.641 | 0.585 | 0.568 | **0.869** | 157 / 8 (p = 3e-26), 5 of 5 folds | +0.161 (p = 3e-24; best = r1) | 0.957 / 0.861 |
| male left -> FlyWire left | 1239 | 0.994 | 0.666 | 0.598 | 0.572 | **0.925** | 152 / 20 (p = 2e-22), 5 of 5 folds | +0.166 (p = 1e-22; best = r1) | 0.969 / 0.916 |
| male right -> FlyWire right | 1093 | 0.992 | 0.641 | 0.577 | 0.618 | **0.903** | 149 / 16 (p = 4e-21), 5 of 5 folds | +0.169 (p = 9e-21; best = r1) | 0.974 / 0.910 |
| **Across animals, opposite sides (secondary)** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male right | 1149 | 0.990 | 0.682 | 0.630 | 0.585 | **0.848** | 158 / 8 (p = 7e-27), 5 of 5 folds | +0.116 (p = 3e-27; best = r1) | 0.972 / 0.846 |
| FlyWire right -> male left | 1190 | 0.994 | 0.659 | 0.548 | 0.579 | **0.921** | 169 / 1 (p = 1e-29), 5 of 5 folds | +0.229 (p = 9e-30; best = r1) | 0.947 / 0.911 |
| male left -> FlyWire right | 1190 | 0.992 | 0.658 | 0.565 | 0.459 | **0.871** | 149 / 21 (p = 1e-22), 5 of 5 folds | +0.127 (p = 4e-23; best = r1) | 0.967 / 0.862 |
| male right -> FlyWire left | 1149 | 0.994 | 0.682 | 0.569 | 0.631 | **0.935** | 154 / 14 (p = 5e-22), 5 of 5 folds | +0.169 (p = 5e-22; best = r1) | 0.987 / 0.940 |
| **Within one animal, left vs right** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> FlyWire right | 673 | 0.992 | 0.878 | 0.754 | 0.732 | **0.935** | 149 / 17 (p = 2e-19), 5 of 5 folds | +0.041 (p = 1e-19; best = r1) | 0.981 / 0.933 |
| FlyWire right -> FlyWire left | 673 | 0.994 | 0.870 | 0.589 | 0.585 | **0.954** | 161 / 6 (p = 5e-28), 5 of 5 folds | +0.074 (p = 5e-28; best = r1) | 0.989 / 0.948 |
| male left -> male right | 1224 | 0.990 | 0.807 | 0.736 | 0.606 | **0.919** | 148 / 19 (p = 1e-19), 5 of 5 folds | +0.082 (p = 7e-20; best = r1) | 0.965 / 0.918 |
| male right -> male left | 1224 | 0.994 | 0.812 | 0.690 | 0.686 | **0.947** | 165 / 2 (p = 2e-27), 5 of 5 folds | +0.119 (p = 1e-26; best = r1) | 0.939 / 0.941 |

| primary direction | MC1 | MC2 | MC3 | W-diff here | W-diff in the main study | best learned gain: new / known |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | held | held | held | 0.907 | 0.874 | +0.000 / +0.311 |
| FlyWire right -> male right | held | held | held | 0.869 | 0.841 | +0.000 / +0.293 |
| male left -> FlyWire left | held | held | held | 0.925 | 0.908 | +0.000 / +0.320 |
| male right -> FlyWire right | held | held | held | 0.903 | 0.868 | +0.000 / +0.302 |

## R, rate network

- Pilot: dropped {'BM_InOm': ['male_left', 'male_right'], 'BM_Vib': ['male_left'], 'JO-EV1': ['male_left'], 'JO-EV2': ['male_left'], 'JO-EV3': ['male_left'], 'JO-EV5': ['male_left'], 'LB1c': ['male_left', 'male_right'], 'LB1e': ['male_left', 'male_right'], 'TPMN1': ['male_left', 'male_right'], 'claw_tpGRN': ['male_left', 'male_right'], 'JO-FV': ['male_right']}; 15 channels; library different from the main study's.
- Guard tripped, stimuli of 160: FlyWire left 0, FlyWire right 0, male left 0, male right 1. Total spikes: FlyWire left 725,850, FlyWire right 432,563, male left 447,735, male right 427,482. Main study: FlyWire left 1,411,913, FlyWire right 1,236,349, male left 1,273,104, male right 1,147,878.
- **Testable.**

New channels (last column: known channels, ridge / W-diff):

| source -> target | units | ceiling | r0 | r2 gain/unit | r3 ridge | **W-diff** | W-diff better / worse than r0 | W-diff minus best learned rung | known channels: r3 / W-diff |
|---|---|---|---|---|---|---|---|---|---|
| **Across animals, same side (primary)** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male left | 2497 | 0.994 | 0.577 | 0.422 | 0.403 | **0.923** | 132 / 27 (p = 5e-19), 4 of 5 folds | +0.251 (p = 5e-19; best = r1) | 0.976 / 0.902 |
| FlyWire right -> male right | 3080 | 0.991 | 0.512 | 0.373 | 0.492 | **0.851** | 147 / 4 (p = 3e-24), 5 of 5 folds | +0.296 (p = 1e-24; best = r1) | 0.966 / 0.899 |
| male left -> FlyWire left | 2497 | 0.995 | 0.580 | 0.412 | 0.512 | **0.920** | 150 / 6 (p = 4e-25), 5 of 5 folds | +0.275 (p = 2e-25; best = r1) | 0.989 / 0.923 |
| male right -> FlyWire right | 3080 | 0.993 | 0.510 | 0.411 | 0.415 | **0.922** | 145 / 8 (p = 3e-26), 5 of 5 folds | +0.346 (p = 3e-26; best = r1) | 0.978 / 0.913 |
| **Across animals, opposite sides (secondary)** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> male right | 3182 | 0.991 | 0.516 | 0.387 | 0.405 | **0.752** | 112 / 41 (p = 1e-08), 4 of 5 folds | +0.188 (p = 1e-08; best = r1) | 0.943 / 0.784 |
| FlyWire right -> male left | 2405 | 0.994 | 0.608 | 0.543 | 0.491 | **0.954** | 159 / 0 (p = 5e-28), 5 of 5 folds | +0.279 (p = 5e-28; best = r1) | 0.982 / 0.947 |
| male left -> FlyWire right | 2405 | 0.993 | 0.607 | 0.568 | 0.422 | **0.896** | 150 / 10 (p = 3e-23), 5 of 5 folds | +0.261 (p = 3e-23; best = r1) | 0.985 / 0.912 |
| male right -> FlyWire left | 3182 | 0.995 | 0.514 | 0.378 | 0.437 | **0.929** | 146 / 6 (p = 8e-26), 5 of 5 folds | +0.372 (p = 6e-26; best = r1) | 0.984 / 0.916 |
| **Within one animal, left vs right** |  |  |  |  |  |  |  |  |  |
| FlyWire left -> FlyWire right | 804 | 0.993 | 0.746 | 0.571 | 0.491 | **0.942** | 132 / 26 (p = 1e-11), 4 of 5 folds | +0.086 (p = 1e-11; best = r1) | 0.977 / 0.944 |
| FlyWire right -> FlyWire left | 804 | 0.995 | 0.760 | 0.416 | 0.603 | **0.953** | 153 / 1 (p = 2e-26), 5 of 5 folds | +0.115 (p = 6e-27; best = r1) | 0.991 / 0.970 |
| male left -> male right | 3547 | 0.991 | 0.573 | 0.392 | 0.508 | **0.867** | 146 / 8 (p = 4e-23), 5 of 5 folds | +0.224 (p = 1e-22; best = r1) | 0.969 / 0.899 |
| male right -> male left | 3547 | 0.994 | 0.570 | 0.404 | 0.496 | **0.926** | 152 / 4 (p = 4e-27), 5 of 5 folds | +0.266 (p = 4e-27; best = r1) | 0.977 / 0.924 |

| primary direction | MC1 | MC2 | MC3 | W-diff here | W-diff in the main study | best learned gain: new / known |
|---|---|---|---|---|---|---|
| FlyWire left -> male left | held | held | held | 0.923 | 0.874 | +0.000 / +0.387 |
| FlyWire right -> male right | held | held | held | 0.851 | 0.841 | +0.000 / +0.438 |
| male left -> FlyWire left | held | held | held | 0.920 | 0.908 | +0.000 / +0.399 |
| male right -> FlyWire right | held | held | held | 0.922 | 0.868 | +0.000 / +0.440 |

## What this does and does not show

- All classes are point neurons on the same wiring with the same sign rule; three keep the LIF threshold. A pass says the result is not an artefact of one parameter set, of current-based synapses or of spiking. It is not evidence about recorded activity.
- The rate network is the easy case (stated in the plan): above threshold its transfer function is close to the threshold-linear function the predictor fits.
- MC2 and MC3 compare with the learned rungs of the main study, whose hyper-parameters are tuned on mixed channels. `docs/baselines_results.md` (finished after this plan was frozen) shows that learners tuned by leaving channel folds out do slightly better on new channels in the Shiu model (at most 0.02 over no correction). Those learners were not run in these classes, so MC3 here says that the main study's ladder does not carry over, and no more.
- Each class was run once with constants fixed in advance and not fitted to data.

## Deviations from the plan

- The first analysis job (19055) was marked failed by Slurm although all four analyses had written their results: while it ran, I stashed and restored untracked files in the repository on the cluster, which replaced its log files. The analyses were run again from scratch (job 19118) and this document is generated from that second run; the first run's results are kept in `results/modelclass_first_attempt/` for comparison.
- No other deviations.
