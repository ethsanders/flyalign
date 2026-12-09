# Why BANC's right side is poorly described by its own reduction: a diagnosis (exploratory)

Written by `scripts/banc_diag_report.py` from `results/banc_diag/diag.json` (`scripts/banc_diag.py`). Exploratory: no plan was frozen for it, it makes no prediction and gives no verdict. It uses the existing simulations of `results/threeanimal2` (sign rule, one calibration scalar per animal) and the per-stimulus scores of stream A2 (`results/revision2_stats/explicit_banc_*.npz`); no new simulation was run.

**Outcome. The cause found is a dynamical state of the simulated BANC network, not a documented data error. No new test of BANC was planned or run.** Details and reasoning below.

## 1. BANC switches into a second activity state

A trial is called "on" when more than 1000 neurons are active. In BANC the number of active neurons has a gap: trials have either a few hundred active neurons or about 2,000 to 3,000. The "assembly" of an instance is the set of neurons active in more than 80 % of its on trials and fewer than 5 % of its off trials.

| instance | on trials (of 312) | stimuli on in both trials | stimuli on in one trial only | assembly size |
|---|---|---|---|---|
| flywire left | 0 | 0 | 0 | 0 |
| flywire right | 0 | 0 | 0 | 0 |
| male left | 85 | 41 | 3 | 459 |
| male right | 29 | 13 | 3 | 454 |
| banc left | 90 | 38 | 14 | 1817 |
| banc right | 201 | 91 | 19 | 1405 |

Histogram of active neurons per trial (bins 0, 200, 400, 600, 800, 1000, 1500, 2000, 3000, inf):

- flywire left: [159, 53, 52, 32, 16, 0, 0, 0, 0]
- flywire right: [203, 20, 41, 32, 16, 0, 0, 0, 0]
- male left: [167, 46, 6, 0, 8, 75, 9, 1, 0]
- male right: [190, 66, 15, 1, 11, 29, 0, 0, 0]
- banc left: [138, 32, 50, 2, 0, 1, 1, 70, 18]
- banc right: [36, 51, 6, 2, 16, 9, 12, 143, 37]

Stimuli that switch on in one trial and not the other show the switch is stochastic near a threshold (a bistable regime). No trial in these files tripped the ignition guard of the plans, so the state was not excluded. FlyWire never enters such a state in this library; the male CNS has a smaller one (about 450 neurons) in fewer trials.

## 2. The reduction fails on the on trials, and only there

Median score per stimulus, split by how many of the two BANC trials of that stimulus were on (BANC as target, or as source):

| direction | predictor | off in both | on in one | on in both |
|---|---|---|---|---|
| flywire left -> banc left | r0_anatomical | 0.459 (n 101) | 0.281 (n 14) | 0.112 (n 38) |
| flywire left -> banc left | W_diff | 0.611 (n 102) | 0.441 (n 14) | 0.150 (n 38) |
| flywire left -> banc left | S_forward | 0.910 (n 102) | 0.549 (n 14) | 0.170 (n 38) |
| flywire left -> banc left | S_within_target | 0.889 (n 102) | 0.517 (n 14) | 0.154 (n 38) |
| banc left -> flywire left | r0_anatomical | 0.459 (n 101) | 0.165 (n 14) | 0.109 (n 38) |
| banc left -> flywire left | W_diff | 0.813 (n 103) | 0.662 (n 14) | 0.247 (n 38) |
| banc left -> flywire left | S_forward | 0.888 (n 103) | 0.920 (n 14) | 0.835 (n 38) |
| banc left -> flywire left | S_within_target | 0.927 (n 103) | 0.943 (n 14) | 0.847 (n 38) |
| flywire right -> banc right | r0_anatomical | 0.584 (n 44) | 0.427 (n 19) | 0.258 (n 91) |
| flywire right -> banc right | W_diff | 0.879 (n 44) | 0.614 (n 19) | 0.390 (n 91) |
| flywire right -> banc right | S_forward | 0.827 (n 44) | 0.581 (n 19) | 0.394 (n 91) |
| flywire right -> banc right | S_within_target | 0.852 (n 44) | 0.571 (n 19) | 0.381 (n 91) |
| banc right -> flywire right | r0_anatomical | 0.585 (n 44) | 0.396 (n 19) | 0.259 (n 91) |
| banc right -> flywire right | W_diff | 0.656 (n 46) | 0.549 (n 19) | 0.233 (n 91) |
| banc right -> flywire right | S_forward | 0.841 (n 46) | 0.836 (n 19) | 0.891 (n 91) |
| banc right -> flywire right | S_within_target | 0.879 (n 46) | 0.881 (n 19) | 0.895 (n 91) |
| male left -> banc left | r0_anatomical | 0.482 (n 101) | 0.311 (n 14) | 0.101 (n 38) |
| male left -> banc left | W_diff | 0.809 (n 102) | 0.506 (n 14) | 0.189 (n 38) |
| male left -> banc left | S_forward | 0.905 (n 102) | 0.552 (n 14) | 0.165 (n 38) |
| male left -> banc left | S_within_target | 0.886 (n 102) | 0.521 (n 14) | 0.162 (n 38) |
| banc left -> male left | r0_anatomical | 0.482 (n 101) | 0.246 (n 14) | 0.102 (n 38) |
| banc left -> male left | W_diff | 0.742 (n 103) | 0.419 (n 14) | 0.254 (n 38) |
| banc left -> male left | S_forward | 0.889 (n 103) | 0.895 (n 14) | 0.477 (n 38) |
| banc left -> male left | S_within_target | 0.865 (n 103) | 0.923 (n 14) | 0.517 (n 38) |
| male right -> banc right | r0_anatomical | 0.425 (n 43) | 0.299 (n 18) | 0.234 (n 91) |
| male right -> banc right | W_diff | 0.861 (n 44) | 0.602 (n 19) | 0.397 (n 91) |
| male right -> banc right | S_forward | 0.826 (n 44) | 0.584 (n 19) | 0.407 (n 91) |
| male right -> banc right | S_within_target | 0.859 (n 44) | 0.571 (n 19) | 0.387 (n 91) |
| banc right -> male right | r0_anatomical | 0.425 (n 43) | 0.272 (n 18) | 0.225 (n 91) |
| banc right -> male right | W_diff | 0.654 (n 45) | 0.381 (n 18) | 0.192 (n 91) |
| banc right -> male right | S_forward | 0.900 (n 45) | 0.864 (n 18) | 0.897 (n 91) |
| banc right -> male right | S_within_target | 0.944 (n 45) | 0.907 (n 18) | 0.925 (n 91) |

With BANC as target, the reduction (within target, and across) and W-diff score about as well on off trials as in the FlyWire and male pair, and poorly on on trials. BANC right has more on trials than BANC left, which is why its own-reduction median (0.538 and 0.5439 in part 3 of `docs/revision2_stats_results.md`) is low. With BANC as source the reduction is barely affected, because it uses only the nominal input and the target wiring. The reduction is a feed-forward, three-step threshold-linear map; a self-sustained recurrent state is outside what it can describe.

## 3. What the assembly is

Neurons in the assembly of both BANC instances: 1318 (left instance 1817, right instance 1405).

- Region: {'central_brain': 1187, 'optic_lobe': 77, 'ventral_nerve_cord': 54} (BANC base rate: {'optic_lobe': 0.6548, 'central_brain': 0.3262, 'ventral_nerve_cord': 0.019}).
- Super class: {'central_brain_intrinsic': 1044, 'descending': 95, 'optic_lobe_intrinsic': 59, 'ascending': 54, 'visual_centrifugal': 39, 'visual_projection': 18, 'motor': 9}.
- Cell class: {'': 557, 'central_complex_intrinsic_neuron': 190, 'central_complex_input_neuron': 169, 'central_complex_output_neuron': 130, 'descending_neuron': 96, 'ascending_neuron': 54, 'proximal_medulla': 22, 'centrifugal_lobula': 14, 'lobula_intrinsic': 13, 'medulla_medulla': 9, 'centrifugal_medulla': 9, 'optic_anterior': 7}.
- Side: {'right': 673, 'left': 645}. The assembly is bilateral and balanced; it is largely the same set of neurons whichever side is stimulated.
- Cell type source: {'flywire_matched': 1308, 'own': 9, 'none': 1}. Reached by the sign rule: 1248; sign changed by the rule: 93; excitatory under the rule: 716.
- Most frequent types: {'Delta7': 42, 'EPG': 40, 'hDeltaK': 31, 'PFR': 22, 'PEN_b(PEN2)': 22, 'PEG': 19, 'hDeltaB': 18, 'PFGs': 17, 'hDeltaC': 16, 'IbSpsP': 13, 'vDeltaC': 12, 'LAL096,LAL097': 9, 'PFNv': 9, 'PFR_a': 8, 'FB6A': 8, 'PFL2': 8, 'CB1042': 7, 'PS087': 7, 'auto:Pm10': 6, 'FB7G,FB7I': 6}.
- Share of a member's excitatory input that comes from the assembly: 0.395 (IQR 0.210 to 0.628).
- Total input per member (scaled synapses): 1495.472 (IQR 905.730 to 2435.095); all BANC neurons 168.945 (IQR 87.601 to 331.632).

It is mainly the central complex (its ring and fan-shaped body types: Delta7, EPG, PEN, PEG, hDelta, PFR, ...) and descending neurons, a strongly recurrent circuit.

Whole cell types with at least one neuron in the assembly (554 types; some, such as LC12 and Li17, have only a few of their neurons in it), compared with the same types in FlyWire (after the single calibration scalar, which sets the median over all shared types to 1): scaled input per neuron BANC/FlyWire 1.262 (IQR 0.977 to 1.648); excitatory share of input BANC 0.607 (IQR 0.537 to 0.668), FlyWire 0.576 (IQR 0.516 to 0.650). Neurons of these types: BANC 3621 (left 1808, right 1813), FlyWire 3511.

| type | neurons BANC | neurons FlyWire | mean input BANC | mean input FlyWire | excitatory share BANC | FlyWire |
|---|---|---|---|---|---|---|
| LC12 | 452 | 380 | 257 | 333 | 0.623 | 0.676 |
| PFNp | 328 | 244 | 177 | 89 | 0.540 | 0.564 |
| Li17 | 132 | 89 | 791 | 1612 | 0.808 | 0.794 |
| vDeltaA_b | 72 | 26 | 128 | 116 | 0.500 | 0.453 |
| PFNa | 58 | 55 | 613 | 432 | 0.474 | 0.527 |
| vDeltaE | 50 | 16 | 376 | 336 | 0.682 | 0.700 |
| FC2C | 48 | 40 | 339 | 549 | 0.453 | 0.465 |
| ER2 | 47 | 43 | 1124 | 706 | 0.115 | 0.185 |
| EPG | 45 | 47 | 2050 | 1382 | 0.332 | 0.271 |
| FS2 | 44 | 38 | 208 | 365 | 0.584 | 0.506 |
| Delta7 | 42 | 42 | 1134 | 189 | 0.430 | 0.602 |
| PFNd | 39 | 40 | 863 | 433 | 0.359 | 0.441 |
| PFR | 37 | 30 | 914 | 1353 | 0.650 | 0.657 |
| PVLP004,PVLP005 | 37 | 30 | 943 | 1108 | 0.726 | 0.772 |
| vDeltaC | 35 | 19 | 227 | 220 | 0.610 | 0.529 |

## 4. The candidate causes the brief named, checked

| candidate | what the data show | a documented data issue that explains the poor fit? |
|---|---|---|
| Side asymmetry in BANC | BANC has 56,813 neurons labelled left and 68,130 right; central brain 20,215 / 20,545, optic lobes 35,442 / 46,373. Input synapses left / right 20,602,008 / 26,617,316. Per bilateral type, mean input right/left 1.125 (IQR 0.904 to 1.419), spread of log2 ratio 0.6909 (FlyWire 1.099 (IQR 0.958 to 1.277), 0.4844; male 1.057 (IQR 0.943 to 1.193), 0.3473). | The optic-lobe asymmetry is real and documented (incomplete optic lobes), but the assembly is central and balanced between sides; no link from the optic lobes to the switch was shown. Not established as the cause. |
| Typing and side labels | 1308 of 1318 assembly neurons carry a FlyWire-matched type; the assembly is balanced between sides. | No. |
| Calibration | One scalar (2.0857); the per-type ratio it summarises is wide (IQR 1.44 to 2.98, `docs/analysis_plan_threeanimal2.md`). The assembly types receive more input than in FlyWire after scaling (median ratio 1.262). | A known property of the one-scalar rule, not a data error. Changing it now (per-type or circuit-specific scaling, a lower scalar) would be chosen because it removes the state that hurts the result. |
| Sign rule | 1248 of 1318 assembly neurons are reached by the rule; it changed 93. Rule reach, share of output synapses left / right: [0.7633, 0.7037]; changed: [0.0668, 0.0424]. | No: the assembly takes FlyWire's signs almost everywhere. |
| Channel coverage on the right | Driven neurons per channel differ between BANC's sides (e.g. JO-B 159 left, 258 right; BM_InOm 456, 645; TPMN2 38, 11; BM_vOcci_vPoOr 155, 35; `results/threeanimal2/meta_banc_*.json`). | Annotation asymmetry, documented. It may set how often the switch is triggered from each side, but the failure itself is the on state, which occurs from both sides. Not a fixable cause of the poor fit. |

## 5. Reading

- BANC's right side is poorly described by its own reduction because in most of its trials a bilateral, central-complex-centred assembly switches into a self-sustained state; on off trials the reduction describes BANC (both sides) about as well as the other brains.
- This is a property of the simulated network under the harmonisation used (FlyWire signs, one calibration scalar), not a documented error in BANC's data. The side asymmetries found (optic-lobe neurons, sensory annotation) are real but were not shown to cause it.
- No principled, outcome-independent preprocessing rule follows from this. Every remedy in view (dropping on trials, removing or rescaling the central complex, per-type calibration, a stricter guard that counts the on state as ignition) would be chosen after seeing that this state is what makes BANC fail, and several of them would remove wiring differences the test is meant to probe. So, by the brief, no new BANC test was frozen or run, and the negative result on BANC stands as reported.
- What the paper can add (wording for the coordinator): BANC's partial result coincides with a bistable recurrent state of the central complex in the simulated BANC brain, which the feed-forward reduction cannot describe; off that state the reduction describes BANC as well as the other brains. This is descriptive and post hoc.
- A fair future test would need the regime criterion (for example, "no bistable assembly in any instance") written into a pilot rule for all connectomes before any translation is computed. That can no longer be done blind for this library.

## Limits

- The on threshold (1000 active neurons) and the assembly criterion (80 % / 5 %) were chosen after looking at the histograms; in BANC left almost no trial falls between 600 and 1500 active neurons; in BANC right about one trial in ten falls between 800 and 2000, so the split there is less sharp.
- Exploratory: no correction for the number of looks. The scores split by state come from the existing fits; nothing was refitted.
