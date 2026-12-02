# Recorded activity across individual flies: what exists (queue item 6)

Status 2026-12-01, evening: the two olfactory datasets have now been downloaded and opened; what they hold is in the
section "Opened" at the end, which supersedes the table rows for them. The rest is as first written: a first pass, eight web searches, not a systematic review. For every other entry below everything comes from search
summaries of the papers and repository pages; **no other dataset has been opened**, and no file content, fly count or
licence has been checked at the source. The task as Ethan set it: find public fly calcium-imaging datasets recorded
across individuals, say whether any can test the model's predicted between-brain variability, report what exists
before proposing an analysis, and do not assume a dataset is suitable. No analysis is proposed here.

## What the model predicts, and what a dataset would need

The model's statement is about cell types: for a given sensory channel, how the response of each (cell type, side)
group differs between two brains, and that these differences follow from wiring differences. To test that on
recordings a dataset would need, in order of importance:

1. Several individuals, with per-individual responses kept (not only the average).
2. Defined sensory stimuli that can be mapped to sensory channels of the model. The study's channels are touch and
   taste; smell is blocked in the FlyWire model by a known transmitter error and vision is untested.
3. Responses that can be assigned to cell types, or at least to brain regions onto which the model's cell-type
   activity can be projected.
4. Ideally the wiring of the same individuals. **No dataset has this**: no animal has both a connectome and
   recorded activity. So no dataset can test a prediction for a particular individual. What remains testable in
   principle is distributional: whether the cell types or regions that differ most between connectomes in the model
   are the ones that vary most across recorded individuals.

## Candidates

| Dataset | Stimuli | Individuals | Resolution | Public data | Fits requirements |
|---|---|---|---|---|---|
| Pacheco, Thiberge, Pnevmatikakis, Murthy 2021, Nat. Neurosci. 24:93 (auditory activity across the central brain) | courtship song and sound features (drive Johnston's organ, which is among the study's channels) | several, both sexes; the record names files for "inter-animal variability" flies; count not checked | pan-neuronal, voxels or ROIs registered to an in vivo atlas; not cell types | Princeton DataSpace, doi 10.34770/gv6w-5351 (per-trial and median responses, MATLAB and HDF5) | 1 yes; 2 partly (sound to Johnston's-organ subtypes is not one-to-one); 3 regions only; 4 no |
| Churgin, Lavrentovich, Smith, Gao, Boyden, de Bivort 2025, eLife 10.7554/eLife.90511 (individual odour preference) | odours | many individual flies | identified glomeruli in receptor neurons and projection neurons, i.e. cell types | Zenodo record 7696688 (one 5.7 GB archive; whether it holds per-fly traces was not checked) | 1 yes; 2 **no for now** (smell ignites in the FlyWire model); 3 yes; 4 no |
| Honegger, Smith et al. 2019/2020, PNAS (idiosyncratic olfactory coding) | odours | individual flies | glomeruli | Zenodo record 3365688, per the search summary | as above |
| Brezovec et al. whole-brain two-photon data and the Functional Drosophila Atlas (BIFROST, PNAS 2024) | behaviour; visual stimuli not confirmed | 8 or 9 flies in the reanalysis below | voxels registered to an atlas that connectomes have been bridged to | Dryad doi 10.5061/dryad.8pk0p2nx1 (atlas and bridging files, about 41 GB); the functional recordings' location not confirmed | 1 yes; 2 no (not stimulus-evoked, as far as found); 3 regions; 4 no |
| Aimon et al. 2019, PLoS Biol. (CRCNS fly-1) | odour, light, behaviour | about 5 flies per condition | light-field, near-whole-brain, coarse; atlas registration not confirmed | CRCNS, CC BY 4.0 | 1 yes; 2 no; 3 coarse regions; 4 no |
| Mann, Gallen, Clandinin 2017, Curr. Biol. | none (darkness) | several | atlas regions | not checked | fails 2 |
| Schaffer et al. 2023, Nat. Commun. 10.1038/s41467-023-41261-2 (SCAPE) | behaviour | several | single cells in the dorsal third of the brain, not identified | not checked | fails 2 and 3 |
| Harris, Kallman, Mullaney, Scott 2015, Neuron (taste representations in the SEZ) | sweet, bitter, water | several | cells in the SEZ, not identified across flies | no deposit found | 2 yes (taste); fails on public data and on 3 |

## Closest prior work on the question itself

Okuno et al., eLife reviewed preprint 107990, "Functional connectivity, structural connectivity, and
inter-individual variability in Drosophila melanogaster": reanalyses the Brezovec whole-brain data against the
hemibrain and FlyWire connectomes, reports that functional connectivity varies across the eight flies, and argues
that the differences between the two connectomes look more like data processing than individuality; a reviewer
questioned the alignment precision (about 5 micrometres) for cell-level claims. This is resting or behaving
functional connectivity, not stimulus-evoked translation, but it is the nearest published attempt to relate
between-individual functional variability to connectome differences and must be cited and read in full.

## Assessment

- **No dataset found can test the claim as stated** (cell-type responses of one individual predicted from another's
  through wiring). Requirement 4 fails everywhere and will keep failing until an animal is both imaged and
  reconstructed.
- **Best match in stimuli and coverage: Pacheco et al. 2021.** Auditory stimuli act through Johnston's organ, the
  data are per individual, registered to a common space, public, and the paper itself analyses variability across
  animals. Limits: activity is by region, not cell type; the pan-neuronal signal mixes cell types; calcium is not
  spike rate; which Johnston's-organ subtypes a sound drives, and how strongly, would have to be assumed. At best it
  could support a region-level, distributional comparison.
- **Best match in cell-type identity: the olfactory glomerulus datasets** (Churgin et al.; Honegger et al.). They
  have exactly the unit the model speaks about, in many individuals. They cannot be used until the model can be
  driven with odours without igniting (queue item 9), and they cover two cell classes in one neuropil, not the brain.
- The taste study that matches the study's channels best (Harris et al. 2015) has no public deposit that was found.
- Open before any analysis is proposed: open the Pacheco and Churgin records and verify fly counts, what is stored
  per fly, and the licence; read Okuno et al. and the Pacheco variability analysis in full; search DANDI and
  figshare, which these searches did not cover; ask whether a region-level projection of the model is meaningful
  at all (a methods question for the fly-neuroscientist reader Ethan deferred).

## Opened 2026-12-01: what the two olfactory datasets hold

Both archives are on the cluster under `$DATA/recorded/` and were read in place (file names, array shapes, label
strings, the authors' scripts and readme files). **No response value has been analysed**: nothing below says how much
any glomerulus varies between flies, and nothing about that has been looked at. Licences were not checked.

### Honegger, Smith et al. (`honegger2019/2p-imaging-master.zip`, 2,679,730 bytes, md5 383304041a557176274b8b8fddf08f52)

- 18 control flies (`controlVol_partI` 10, `controlVol_partII` 8) and 7 flies fed alpha-MW.
- Per fly: up to 15 glomeruli (named in `qwkGlomeruliViewer.m`: DA1, DL3, DL1, DL5, DM3, DM6, DA2, DA4l, D, DM5, DM2,
  DM1, DM4, DP1m, DL4), 12 odours, 20 time points of dF/F, the odour panel presented twice. A glomerulus that was not
  found in a fly is stored as NaN. The three-dimensional mask of every identified glomerulus is included.
- Not settled from the files: which lobe was imaged; which cells carry the indicator (to be taken from the paper);
  why the authors' analysis script indexes 16 glomerulus positions and drops two of them when the viewer names 15.

### Churgin et al. (`churgin2025/odor-loci-of-individuality.zip`, 5,739,652,303 bytes, md5 b424b5d350690c89ca739035026b28df, as published by Zenodo)

- 8,468 entries, 7.8 GB unpacked: two repositories. `OLOI_experiments` holds the recordings; `OLOI_AL_model` holds the
  authors' antennal-lobe model, including a table of antennal-lobe connectivity from the hemibrain v1.2 and the DoOR
  odour-response tables. (The archive also contains a file with an access token for the hemibrain server. It was not
  opened and will not be used.)
- One folder per recording, named date, fly number, lobe (l or r) and repeat (1 or 2). Each has the responses
  (13 odours x segmented clusters x 20 time points), the cluster masks, and a file of manual glomerulus labels; clusters
  that could not be named carry a number.
- 13 odours: air, 3-octanol, 1-hexanol, ethyl lactate, citronella, 2-heptanone, 1-pentanol, ethanol, geranyl acetate,
  hexyl acetate, 4-methylcyclohexanol, pentyl acetate, 1-butanol.
- Counted from the label files (script kept outside the repository; flies identified by date and fly number):

| folder | flies | both lobes recorded | a lobe recorded twice | glomeruli labelled, as number of flies |
|---|---|---|---|---|
| `PN_analysis` (projection neurons, odour against odour) | 69 (74 of 570 label files have folder names my pattern did not parse and are not counted) | 55 | 68 | DM3 69, DC2 68, DM2 66, DL5 62, D 62, DM1 50, DL1 40, DP1m 25, VM2 25, VL2p 22, DM4 19, VL2a 18, DM6 18, VL1 14, VA5 14, DC3 13, DL3 11, DA1 10, VC1 10, DM5 10; thirteen more in fewer than 10 flies |
| `PN_analysis_oct_vs_air_choice` | 53 | 40 | 49 | DM3 52, DC2 51, DM2 49, D 41, DL5 39, DM1 26 |
| `ORN_analysis` (receptor neurons) | 35 | 29 | 32 | DM2 35, DM3 33, DM1 28, DL5 25, DC2 16, D 5, DM4 3 |
| `ORN_analysis_oct_vs_air_choice` | 23 (15 of 92 label files not parsed) | 17 | 21 | DM2 23, DM3 20, DM1 20, DL5 20, DC2 16 |
| `ORNvsPN_analysis_ALLDATA` (the pooled set) | 178 (15 of 617 not parsed) | 140 | 168 | DM3 172, DM2 171, DC2 150, DL5 145, DM1 123, D 108, DL1 40, then as in the first row |

- The summary tables the authors' model uses keep five glomeruli (DC2, DL5, DM1, DM2, DM3) x 13 odours, with missing
  values replaced by the mean; the per-recording files are the better source.

### What this allows and what it does not

- The unit the model speaks about (a cell type on one side) exists here: a named glomerulus in one lobe, with the
  response to each odour, in many flies. No other dataset found has that.
- Three levels of variation can be separated in the Churgin recordings, and they are the same three as in the
  simulated study: repeat in the same lobe (noise ceiling), left against right lobe in one fly (within one animal),
  and fly against fly (across animals).
- The number of glomeruli is small: 6 in at least 50 flies, 7 in at least 40, 20 in at least 10 (projection neurons).
  Any statement of the form "glomeruli whose wiring differs more between connectomes vary more between flies" is a
  comparison over at most some 15 to 20 points, and over 6 or 7 if only well-sampled glomeruli count. A rank
  correlation over 7 points is significant at 0.05 only above about 0.79. This has to be faced in the plan, not after.
- No fly here has a connectome, so nothing can be predicted for a particular fly. Churgin et al. themselves compared
  the variation between flies with a model whose wiring was resampled from the hemibrain; a test here would differ in
  using the measured differences between several connectomes, and has to be described as that step and no more.

### Pacheco et al. 2021, from the dataset's readme (file supplied by Ethan 2026-12-01; the data files themselves not opened)

- `median_auditory_responses_wildtype`: 33 wild-type flies; stimuli pulse, sine and white noise; across-trial median
  responses per region of interest (z-scored and dF/F), with for every region of interest its neuropil, fly, sex and a
  response-type label. `auditory_responses_wildtype_per_trial`: the same flies with every trial.
- Smaller sets: 5 flies with natural song added, 2 with a fast-pulse stimulus, 4 flies carrying the iav mutation.
- Licence: the readme states no restrictions. Formats MATLAB and HDF5.
- What this means for a test: the unit is a region of interest inside a neuropil, not a cell type, and there are
  three stimuli, all acting through Johnston's organ. A comparison would be by neuropil (how many neuropils is not in
  the readme), with the model's cell-type activity projected onto neuropils. More units than the antennal lobe
  offers, at the price of a much looser link between unit and wiring. Not judged further yet.

### Outcome of the antennal-lobe analysis

Run 2026-12-01 under `docs/analysis_plan_recorded_al.md`; results in `docs/recorded_al_results.md`. No relation
detected (P1 did not hold), uninformative at the stated power.

### Pacheco et al. 2021: the file opened, and judged as a test (2026-12-02)

Ethan supplied `median_auditory_responses_wildtype.h5`. It was read for its structure only
(`scripts/pacheco_inspect.py`, output `results/pacheco/structure.json`): names, shapes, label values and counts. No
response value was read out, no statistic was computed from the response arrays, and no count was split by sex within
a neuropil. The paper's full text (PMC7783861) was read for methods and for what the authors report on the sexes.

What the file holds:
- 19,036 regions of interest from 33 flies: 17 female, 16 male. Each region carries its fly, sex, neuropil and one of
  18 response-type labels. 4,720 regions have no neuropil.
- Two response arrays (z-scored and dF/F), 183 time points: three stimuli (pulse, sine, white noise), each 61 samples
  at 0.5 s from -10 s to 20 s, stimulus on for 21 samples.
- 41 neuropil or tract names. With sexes pooled, 24 of them (22 neuropils and the tracts mALT and GC) have at least
  five regions in at least ten flies; AMMC and PLP in 31 flies, GNG in 14, LH in 19.

What the paper adds (each from its text):
- The regions are auditory regions only, chosen by a significance criterion; they were 1.2 % to 25.4 % of all
  segmented regions per fly. The total number of segmented regions per neuropil is not in the file.
- Each fly was imaged over one quarter of the central brain (a dorsal or a ventral quadrant), mirrored onto one
  hemisphere. No fly covers all neuropils, and left and right cannot be told apart.
- Pan-neuronal GCaMP6s. Pulse and sine at 5 mm/s, white noise at 2 mm/s, 10 s each.
- On the sexes the authors report that auditory maps are "largely similar between male and female brains" and that
  the response types show "only minor differences between the sexes"; they pooled the sexes for their analyses.
- On individuals: responses are most alike across flies, and across trials, in the early mechanosensory neuropils
  (AMMC, SAD, WED, GNG), and more variable further along the pathway.

Judgement:
1. **It cannot test the claim.** No fly has wiring. The only handle that ties a recorded difference to a wiring
   difference is sex, and the authors found the sexes largely alike. A comparison of the model's FlyWire-minus-male
   difference with the recorded female-minus-male difference would most likely be a comparison against noise, and
   even a match could not separate sex from individual or from dataset, because the model has one brain of each sex.
   Not proposed as a primary test.
2. **It can check the model in the regime the study relies on.** The study's best-behaved channels are Johnston's
   organ types. Whether the model, driven through those neurons, puts activity in the neuropils where auditory
   activity was recorded can be asked across about 22 neuropils. It must be compared against wiring alone (synaptic
   distance from Johnston's organ), because the answer is expected from anatomy. The recorded measure is limited to
   regions that passed the authors' selection.
3. **It allows one comparison that involves the study's own quantity.** The model's between-connectome difference in
   driven activity, by neuropil, against the recorded between-fly variability, by neuropil. Both are expected to grow
   with distance from the periphery for uninteresting reasons, so the comparison only means something beyond that
   baseline, and with about 22 units the power to show that is low. At best suggestive.
4. Either analysis needs the model's cell types placed in neuropils. No file on the cluster has that. The FlyWire
   release on Zenodo (record 10676866, CC-BY 4.0) has per-neuron synapse counts by neuropil in two files of 234 MB and
   17 MB. Not downloaded.

So: worth one small planned analysis (points 2 and 3) as the paper's contact with recorded data, with these limits
stated. It will not carry the claim to real brains.
