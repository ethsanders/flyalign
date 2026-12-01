# Study design: real individuals for whole-brain alignment

Date: 2026-12-01. Status: first measurements done; analysis plan not yet frozen.

## Why the original design fails

The Shiu et al. model has no intrinsic noise. Two instances with the same wiring and the same input raster
emit identical spikes, so "individuals" made by copying the connectome are trivially aligned, and
individuals made by arbitrary random synapse loss are uncalibrated.

## Individuals from real wiring

| Level | The two instances | What differs | Status |
|---|---|---|---|
| 0 | Same wiring, fresh input noise | input only | measured, pattern correlation 0.99 |
| 1 | FlyWire v630 vs v783 | proofreading of one brain | data in hand, neuron matching not built |
| 2 | Left vs right hemisphere (mirror twins) | development + reconstruction error | measured, 0.82 |
| 3 | FlyWire vs male CNS / BANC | a different animal | data not reachable from the sandbox |

Mirror twins: every bilateral sensory cell type is a stimulus. Its left-side neurons are driven in one run,
its right-side neurons in another. Responses are compared in a stimulus-centred frame (per cell type:
stimulated side, other side). Annotations: `flyconnectome/flywire_annotations`, FlyWire v783.

## Results so far (scripts and outputs in `results/twins/`)

Structure (`hemisphere_structure.py`): 4,468 cell types have one neuron per side. Among connections between
those neurons, 38% exist on both sides and carry 89% of synapses. A 1-synapse connection has a mirror image
31% of the time; at 10-19 synapses 96%; at 20-49 synapses 99%, but at half strength or more only 81%.
22% of 8,662 bilateral cell types differ in neuron number between sides.

Function (`twin_run.py`, `twin_analyze.py`; 100 Hz, 1 s, 4 trials per side): for the 30 stimuli with at
least 20 responding cell-type groups, across-hemisphere pattern correlation has median 0.82 (IQR 0.59-0.88)
against 0.994 for the same side with fresh input noise and 0.03 for shuffled cell-type matching. Responding
sets overlap by a median Jaccard of 0.37. Cross-hemisphere stimulus identification: 63% of 52 (chance 2%,
same-side split-half 75%).

Ignition (`twin_pilot.py`, `ignition_sweep.py`): 58 of 110 stimuli (50 of 53 olfactory, all hygro- and
thermosensory, one gustatory) trigger one stereotyped brain-wide state within 1 s at 100 Hz: about 8,000
active neurons including about 3,300 of 5,177 Kenyon cells. Two different triggers give active sets with
Jaccard 0.96. It is all-or-none (thresholds as low as 5-10 Hz for some glomeruli) and six stimuli ignite on
one side only. Removing all synapses onto sensory neurons does not prevent it. It was reported before us
(philshiu/Drosophila_brain_model issue #11; see `docs/ladder_results.md` for the sign-correction tests).

## Correction ladder (done; see `docs/ladder_results.md`)

On held-out mixtures a linear map brings one hemisphere's response to 96-98% of the noise ceiling for
mixtures of channels seen in training, and gives little (0.75 to 0.84) or negative (0.77 to 0.70) benefit
for channels never seen. A stimulus-only lookup scores 0.96 on known channels, so the known-channel result
is not evidence of a general translation.

## Wiring-informed translation (done; see `docs/wiring_results.md`)

Propagating one hemisphere's response through both sides' cell-type wiring and correcting by the
difference gives 0.905 and 0.895 on unknown channels (anatomical matching 0.750 and 0.769; learned ridge
map 0.842 and 0.701). Synthetic individuals from the measured left-right distribution give 0.83-0.87
against the original; 5% synapse loss gives 0.992, i.e. the same brain.

## Stress tests and first stimulation rung (done; see `docs/stress_stim_results.md`)

The wiring result is not an input-size correction (size-only recovers 16% and 0% of the gain, pattern-only
83% and 70%), holds in size for single-channel stimuli, and is unchanged under literature-corrected signs
(a weak test for these stimuli). Open-loop stimulation chosen from the wiring raises the right
hemisphere's agreement with the left's response from 0.756 to 0.961 on unknown-channel mixtures (shuffled
control 0.738), with a dose dependence that was not tuned.

## Planned design

- Stimuli: random mixtures of sensory channels at random rates (a few hundred), whole channels held out.
  Ignition is an outcome variable and is excluded from pattern analyses.
- Readout: cell-type rates in the stimulus-centred frame; single neurons for the 4,468 identified pairs;
  descending and motor neurons separately.
- Correction ladder, each rung on held-out stimuli against the noise ceiling: anatomical matching; one
  gain per stimulus; one gain per cell type; linear map (ridge, reduced-rank); open-loop stimulation with
  cost; closed-loop stimulation.
- Controls: shuffled cell-type matching; shuffled stimulus pairing; synthetic individuals drawn from the
  measured left-right distribution; roles of the two instances swapped.
- Primary metric: held-out pattern correlation as a fraction of the noise ceiling.

## Known threats

- Left-right differences mix biology with reconstruction error (level 1 is there to price this).
- The model's sharp threshold may dominate the differences; conclusions would then be about the model.
- Only gustatory and mechanosensory stimuli are usable until the ignition is understood.
- Literature check so far: five searches, not a systematic review. Closest prior work:
  Yad & Nabila 2026 (arXiv 2610.29205), Schlegel et al. 2024 (Nature 634:139).
