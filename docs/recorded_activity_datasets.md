# Recorded activity across individual flies: what exists (queue item 6)

Status 2026-12-01: a first pass, eight web searches, not a systematic review. Everything below comes from search
summaries of the papers and repository pages; **no dataset has been opened**, and no file content, fly count or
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
