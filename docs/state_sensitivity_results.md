# Second-state sensitivity of the primary brain pair (exploratory)

Written by `scripts/state_sensitivity.py` from `results/state_sensitivity/results.json`. Plan: `docs/analysis_plan_state_sensitivity.md`, frozen at commit 628304a before any computation. **Exploratory throughout**: it changes no planned verdict. Data: `results/crossanimal_official` (the simulations behind the published primary numbers); no new simulation was run. The official pipeline was reused: the setup and predictor functions of `scripts/xa_controls.py` were executed unchanged from that file, and the medians were taken with `flyalign.translate.summarise` as in the published analysis.

**Outcome under the plan's rule: at least one median moves by 0.02 or more.** Largest absolute change 0.0275. Medians moving by 0.02 or more: flywire_right -> male_right r0_anatomical +0.0275; male_left -> flywire_left r0_anatomical +0.0204.

## 1. Activity states per instance

A trial is "on" when more than 1000 neurons are active (definition of `docs/banc_diagnosis.md`; active = at least one spike in the trial). Two trials per stimulus.

| instance | on trials | of trials | stimuli on in both trials | stimuli on in one trial only | on trials among single-channel trials | among multi-channel | among reserved | stimuli excluded by the ignition guard | max active neurons |
|---|---|---|---|---|---|---|---|---|---|
| flywire left | 0 | 360 | 0 | 0 | 0 of 100 | 0 of 200 | 0 of 60 | 0 | 879 |
| flywire right | 0 | 360 | 0 | 0 | 0 of 100 | 0 of 200 | 0 of 60 | 0 | 897 |
| male left | 31 | 360 | 14 | 3 | 5 of 100 | 18 of 200 | 8 of 60 | 2 | 2467 |
| male right | 23 | 360 | 10 | 3 | 2 of 100 | 14 of 200 | 7 of 60 | 1 | 3517 |

Histogram of active neurons per trial (bins 0, 200, 400, 600, 800, 1000, 1500, 2000, 3000, inf):

- flywire left: [277, 49, 0, 19, 15, 0, 0, 0, 0]
- flywire right: [309, 17, 0, 14, 20, 0, 0, 0, 0]
- male left: [277, 39, 9, 2, 2, 29, 0, 2, 0]
- male right: [287, 35, 12, 1, 2, 22, 0, 0, 1]

## 2. Check: reproduction of the published medians

Published r0 and W-diff medians: `results/crossanimal_official/results.json` (new channels); S-forward: `results/controls/results.json` (same simulations and pipeline). Required: equality at the published precision (4 decimals). **Result: all 12 match exactly.**

| direction | predictor | reproduced | published | n | units |
|---|---|---|---|---|---|
| flywire_left -> male_left | r0_anatomical | 0.6909 | 0.6909 | 173 | 2260 |
| flywire_left -> male_left | W_diff | 0.8811 | 0.8811 | 176 | 2260 |
| flywire_left -> male_left | S_forward | 0.8984 | 0.8984 | 176 | 2260 |
| flywire_right -> male_right | r0_anatomical | 0.6328 | 0.6328 | 162 | 1619 |
| flywire_right -> male_right | W_diff | 0.8463 | 0.8463 | 164 | 1619 |
| flywire_right -> male_right | S_forward | 0.8905 | 0.8905 | 164 | 1619 |
| male_left -> flywire_left | r0_anatomical | 0.6955 | 0.6955 | 169 | 2260 |
| male_left -> flywire_left | W_diff | 0.9097 | 0.9097 | 169 | 2260 |
| male_left -> flywire_left | S_forward | 0.9056 | 0.9056 | 169 | 2260 |
| male_right -> flywire_right | r0_anatomical | 0.6354 | 0.6354 | 163 | 1619 |
| male_right -> flywire_right | W_diff | 0.8778 | 0.8778 | 171 | 1619 |
| male_right -> flywire_right | S_forward | 0.8908 | 0.8908 | 171 | 1619 |

## 3. Medians on unaffected stimuli

A stimulus is affected if any of its trials is on in the source or the target instance of the direction. The fitted predictors are those of the published analysis (fits use all non-ignited stimuli, as published); only the set of stimuli over which the median is taken changes. Difference = unaffected minus all, from the medians rounded to 4 decimals.

| direction | predictor | n all | n unaffected | median all | median unaffected | difference |
|---|---|---|---|---|---|---|
| flywire_left -> male_left | r0_anatomical | 173 | 158 | 0.6909 | 0.7065 | +0.0156 |
| flywire_left -> male_left | W_diff | 176 | 161 | 0.8811 | 0.8921 | +0.0110 |
| flywire_left -> male_left | S_forward | 176 | 161 | 0.8984 | 0.9054 | +0.0070 |
| flywire_right -> male_right | r0_anatomical | 162 | 150 | 0.6328 | 0.6603 | +0.0275 |
| flywire_right -> male_right | W_diff | 164 | 152 | 0.8463 | 0.8527 | +0.0064 |
| flywire_right -> male_right | S_forward | 164 | 152 | 0.8905 | 0.8987 | +0.0082 |
| male_left -> flywire_left | r0_anatomical | 169 | 154 | 0.6955 | 0.7159 | +0.0204 |
| male_left -> flywire_left | W_diff | 169 | 154 | 0.9097 | 0.9136 | +0.0039 |
| male_left -> flywire_left | S_forward | 169 | 154 | 0.9056 | 0.9099 | +0.0043 |
| male_right -> flywire_right | r0_anatomical | 163 | 151 | 0.6354 | 0.6552 | +0.0198 |
| male_right -> flywire_right | W_diff | 171 | 159 | 0.8778 | 0.8740 | -0.0038 |
| male_right -> flywire_right | S_forward | 171 | 159 | 0.8908 | 0.8952 | +0.0044 |

Affected stimuli per direction (of 180; in brackets those not already excluded by the ignition guard): flywire_left -> male_left 17 (15); flywire_right -> male_right 13 (12); male_left -> flywire_left 17 (15); male_right -> flywire_right 13 (12).

## Outcome under the plan

Rule (frozen): if any median in step 3 moves by 0.02 or more, the abstract's range and the Limits section say so, giving both values; otherwise one sentence in Results section 1 and one in Limits give the size of the change. In every case the manuscript states that the simulated male CNS enters the second state, with the counts of section 1.

- At least one median moves by 0.02 or more: flywire_right -> male_right r0_anatomical +0.0275; male_left -> flywire_left r0_anatomical +0.0204.
- No correction (r0, the between-connectome difference) on all stimuli: 0.6328 to 0.6955; on unaffected stimuli: 0.6552 to 0.7159.
- W_diff: largest absolute change 0.0110.
- S_forward: largest absolute change 0.0082.

All of the above is exploratory.
