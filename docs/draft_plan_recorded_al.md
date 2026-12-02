# DRAFT, NOT FROZEN: connectome variation against recorded variation between flies, antennal lobe

Draft of 2026-12-01. Nothing here may be run on recorded responses until this file is replaced by a frozen
`docs/analysis_plan_recorded_al.md`. So far only labels, counts and array shapes of the recordings have been read
(`docs/recorded_activity_datasets.md`, section "Opened"); **no response value has been analysed.** The wiring of the
three connectomes has been inventoried (`scripts/al_inspect.py`, `results/antennal_lobe/inspect.json`; exploratory).

## The question

No fly has both a connectome and recordings, so nothing can be predicted for one fly. The question that remains is
about the population: are the glomeruli whose receptor-to-projection-neuron wiring differs most between
reconstructed animals the glomeruli whose projection-neuron responses differ most between recorded flies?

## What the inspection found, and why the test is weaker than hoped

1. **Units exist.** All three connectomes type receptor neurons (`ORN_<glomerulus>`, 53 types) and uniglomerular
   projection neurons by glomerulus; 42 glomeruli have both, with synapses between them, on both sides in all three.
2. **Receptor-neuron reconstruction is uneven, and that is not biology.** Receptor neurons by side (left / right):
   FlyWire 1,114 / 1,132; male CNS 883 / 1,343 with 409 more carrying no side; BANC 1,544 / 1,349. Single glomeruli in
   BANC: DL3 89 / 3, D 17 / 2, DA4l 0 / 13, and the right projection neuron of DL5 is absent. Raw synapse counts from
   receptor to projection neurons would therefore measure how completely an antennal nerve was reconstructed as much
   as how the animal is wired. Any wiring measure has to be normalised within a lobe, and incomplete glomeruli excluded
   by a rule fixed beforehand.
3. **Few animals.** Three reconstructed animals (four if the hemibrain table in the Churgin archive passes its own
   check; right lobe only, several glomeruli truncated). A spread estimated from three or four values is very noisy.
4. **Few recorded glomeruli.** Projection-neuron recordings name 6 glomeruli in at least 50 flies, 7 in at least 40,
   13 in at least 18 and 20 in at least 10 (Churgin et al.); Honegger et al. name up to 15 in 18 flies.
5. **Power, simulated** (`scripts/al_power.py`, `results/antennal_lobe/power.json`; no data read). Chance of a
   one-sided rank test at 0.05 detecting a true rank relation of strength rho between wiring spread and recorded
   spread, when the wiring spread is estimated from K animals; the range is over the two assumed spreads between
   glomeruli (0.3 and 0.5 in log units):

| glomeruli | animals | true rho 0.5 | true rho 0.7 | true rho 0.9 |
|---|---|---|---|---|
| 7 | 3 | 0.11 to 0.15 | 0.13 to 0.23 | 0.18 to 0.33 |
| 13 | 3 | 0.14 to 0.24 | 0.22 to 0.39 | 0.29 to 0.57 |
| 20 | 3 | 0.19 to 0.33 | 0.29 to 0.54 | 0.40 to 0.76 |
| 20 | 4 | 0.23 to 0.40 | 0.36 to 0.65 | 0.54 to 0.88 |
| 42 | 4 | 0.41 to 0.68 | 0.62 to 0.92 | 0.83 to 1.00 |

   With what exists (at most 20 glomeruli, three or four animals) a true relation of strength 0.7 would be detected
   in 29 to 65 % of cases, and with the 7 well-sampled glomeruli in 13 to 23 %. **A null result would say nothing. A positive result would be suggestive and no more.**
   Recordings of some 40 glomeruli, or more reconstructed animals, are what would make this a real test.

## Design, if it is run (to be fixed before freezing)

- **Recordings.** Churgin et al., `PN_analysis` per-recording files; response of a named glomerulus to an odour =
  mean dF/F over the authors' response window; variance components per glomerulus and odour: repeat in the same lobe,
  lobe within fly, fly. Recorded spread = the between-fly component, relative to the mean response. Honegger et al.
  as an independent replication if the open points below are settled.
- **Wiring.** Per lobe and glomerulus: synapses from all receptor neurons of the glomerulus onto its projection
  neurons, per projection neuron, as a fraction of the lobe's total over the included glomeruli (removes the
  synapse-detection scale and overall completeness). Wiring spread = spread of that value between animals (lobes
  averaged within an animal); second measure, the left-right difference within an animal.
- **Inclusion,** decided from wiring and label counts only: a glomerulus counts if every included lobe has its
  projection neurons and at least 5 receptor neurons from each antenna, and at least 10 recorded flies name it.
- **Primary test.** Spearman rank correlation over glomeruli between wiring spread and recorded spread, one-sided,
  0.05. Controls for what else differs between glomeruli: response amplitude and glomerulus size (larger and
  stronger glomeruli are measured with less noise).
- **Secondary.** The same for the left-right components: wiring difference between the lobes of one brain against
  response difference between the lobes of one fly.
- **Stated in advance:** the power above; that a null is uninformative; that Churgin et al. 2025 already related
  variation between flies to an antennal-lobe model with wiring resampled from one connectome, so this would be the
  step from resampled to measured wiring differences, and not a first.

## Open before freezing

- Honegger et al.: which cells carry the indicator, which lobe, and the 15 against 16 glomerulus positions.
- Whether the hemibrain table in the Churgin archive can serve as a fourth animal (which glomeruli are truncated).
- The 74 `PN_analysis` label files whose folder names were not parsed.
- Licences of both datasets.
- Whether a region-level comparison with whole-brain auditory recordings (Pacheco et al. 2021; Johnston's-organ
  stimuli, which the model can simulate) offers more units than the antennal lobe does. Not yet opened: the data
  page refused an automated request.

## What this could not show in any case

Calcium in a glomerulus is not the spike rate of a cell type; flies differ in expression, preparation and imaging
depth as well as in wiring; the three connectomes differ in sex, imaging and reconstruction as well as in the
animal. A rank relation between two spreads is consistent with the wiring explanation and does not establish it.
