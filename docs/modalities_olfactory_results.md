# The two-connectome result on olfactory channels: results

Plan: `docs/analysis_plan_modalities.md` (frozen before the pilot). Written by `scripts/mod_pilot_report.py` from `results/modalities_olfactory/` and, for the exploratory part, `results/modalities_olfactory_dose/`.

**Outcome: not testable.** The plan says: "If fewer than ten channels survive the pilot in a study, that study is not testable and is reported as such." 1 of 51 candidate channels survived (ORN_DA3). No library was simulated and M0, M1 and M4 were not tested.

## The pilot fixed in advance

Each of the 51 candidate channels (olfactory receptor neuron types) alone at 100 Hz, 0.5 s, 2 trials, guard 2,000 spikes plus twice the number of stimulated neurons, per 10 ms.

| instance | weight scale | channels tripping the guard | channels not tripping it | median time of the stop (ms) | which channels do not trip it |
|---|---|---|---|---|---|
| FlyWire left | 1.0000 | 47 | 4 | 40 | ORN_DA3, ORN_DA4l, ORN_VA7m, ORN_VM5v |
| FlyWire right | 1.0000 | 47 | 4 | 40 | ORN_DA2, ORN_DA3, ORN_VA7l, ORN_VA7m |
| male left | 0.5583 | 46 | 5 | 50 | ORN_DA3, ORN_DA4l, ORN_VA7l, ORN_VA7m, ORN_VM7v |
| male right | 0.5583 | 49 | 2 | 50 | ORN_DA3, ORN_DC4 |

A channel is dropped when it trips the guard in any of the four instances. Dropped: 50 of 51; of these, 43 tripped it in 4 of 4 instances, 4 tripped it in 3 of 4 instances, 2 tripped it in 2 of 4 instances, 1 tripped it in 1 of 4 instances.

## Exploratory, after the outcome was known

Nothing below was planned and nothing below tests a prediction. No comparison between the two connectomes has been computed on any olfactory simulation. What was run and why is recorded in `docs/exploratory_olfactory_dose.md`, written before the run.

### What had fired at 100 Hz (`pilot_look.json`)

"Other neurons" are all neurons except the stimulated ones; counts are summed over the two trials; a stopped instance keeps its spikes up to the stop. Classes are the FlyWire cell class and the male CNS superclass, which are not the same vocabulary.

| instance | channels tripping the guard | median time of the stop (ms) | median spikes of other neurons by then | median number of other neurons that had fired | their spikes by annotated class (summed over channels; five largest) | channels not tripping it | median number of other neurons that fired | largest number |
|---|---|---|---|---|---|---|---|---|
| FlyWire left | 47 | 40 | 8,412 | 3,418 | (no class) 97,497, Kenyon_Cell 86,057, ALLN 80,610, ALPN 76,057, LHLN 41,698 | 4 | 14 | 20 |
| FlyWire right | 47 | 40 | 8,193 | 3,430 | (no class) 98,519, ALLN 81,297, Kenyon_Cell 78,504, ALPN 76,225, LHLN 42,130 | 4 | 12 | 15 |
| male left | 46 | 50 | 8,616 | 2,586 | cb_intrinsic 372,253, cb_sensory 7,796, descending_neuron 5,263, ascending_neuron 933, visual_projection 324 | 5 | 19 | 24 |
| male right | 49 | 50 | 8,916 | 2,555 | cb_intrinsic 419,110, cb_sensory 9,089, descending_neuron 6,720, ascending_neuron 1,223, visual_projection 457 | 2 | 49 | 92 |

### Lower stimulation rates (single channels, same guard)

| rate (Hz) | tripping the guard, FlyWire left (of 51) | tripping the guard, FlyWire right (of 51) | tripping the guard, male left (of 51) | tripping the guard, male right (of 51) | median time of the stop (ms), range over instances | other neurons that had fired when a channel trips it (median; range over instances) | other neurons that fire when a channel does not (median; range over instances) | channels not tripping it with at least 50 other neurons firing (per instance) | channels tripping it in no instance | of those, at least 10 other neurons firing in every instance |
|---|---|---|---|---|---|---|---|---|---|---|
| 100 (the planned pilot) | 47 | 47 | 46 | 49 | 40 to 50 | 2,555 to 3,430 | 12 to 49 | 0, 0, 0, 1 | 1 | 0 |
| 50 | 40 | 42 | 43 | 50 | 50 to 60 | 2,481 to 3,136 | 3 to 8 | 0, 0, 0, 0 | 1 | 0 |
| 25 | 31 | 34 | 34 | 45 | 60 to 70 | 2,512 to 3,462 | 4 to 8 | 1, 0, 0, 0 | 5 | 0 |
| 12.5 | 17 | 17 | 25 | 37 | 70 to 90 | 2,384 to 3,280 | 2 to 4 | 1, 0, 0, 0 | 12 | 0 |
| 6.25 | 11 | 12 | 14 | 22 | 70 to 105 | 2,586 to 3,929 | 0 to 3 | 0, 1, 0, 0 | 27 | 0 |

### 100 Hz with the guard at 20,000 (left side of each connectome)

The same pilot with the guard ten times higher, to see whether the activity levels off below it.

| instance | channels tripping this guard | channels not tripping it | of those, at least 50 other neurons firing | median spikes of other neurons (two trials of 0.5 s) | that is, per 10 ms | median number of other neurons that fired | largest number |
|---|---|---|---|---|---|---|---|
| FlyWire left | 0 | 51 | 47 | 439,919 | 4,399 | 8,375 | 8,435 |
| male left | 0 | 51 | 46 | 377,014 | 3,770 | 7,875 | 8,121 |

## Reading

- That olfactory input drives the FlyWire model into a state of its own was known: reported by others (philshiu/Drosophila_brain_model issue 11) and seen in this project's first study (`docs/study_design.md`: 50 of 53 olfactory stimuli at 100 Hz, about 8,000 active neurons). The plan for this study should have named that as the expected obstacle and did not; the omission is the plan author's.
- What the pilot adds: the same happens in the male CNS built from the official files, which carries its own transmitter predictions, at its calibrated weight scale.
- Exploratory: lowering the rate does not open a usable range. From 100 to 6.25 Hz the number of channels tripping the guard falls (47, 47, 46, 49 to 11, 12, 14, 22 of 51 in the four instances), but a channel that does not trip it evokes almost nothing downstream (median number of other neurons firing 0 to 49 over all rates and instances), and at no rate is there a channel that stays under the guard in all four instances with at least 10 other neurons firing in each (0, 0, 0, 0, 0 such channels at 100, 50, 25, 12.5, 6.25 Hz). The response is all or none at every rate tested, so no lower-rate study is proposed.
- Exploratory: the guard is not what stands in the way. With the guard at 20,000, 0 and 0 of 51 channels were stopped (FlyWire left and male left); the activity stays below it, averaging about 4,399 and 3,770 spikes per 10 ms over the run, with 8,375 and 7,875 other neurons firing (median over channels; at most 8,435 and 8,121). 47 and 46 of 51 channels recruit at least 50 other neurons, and the median count is close to the largest, so the channels that respond end with about the same number of active neurons. Whether they are the same neurons was not computed here; `docs/study_design.md` found the active sets of two triggers in FlyWire to overlap almost completely.
- The limit "touch and taste stimuli only" therefore stays next to the claim, with the reason: in this model, in both connectomes, input to an olfactory channel gives either next to no downstream response or one state of several thousand neurons, not a response that differs from channel to channel. The cell-type forward model of the main result is not built to predict such a state and was not asked to.

## Deviations from the plan

- The simulation job ended with an error instead of a message when the library had one channel (an empty fold cannot be turned into a stimulus). Nothing was simulated beyond the pilot and no analysis was run.
