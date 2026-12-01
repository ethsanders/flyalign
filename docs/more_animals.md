# More animals: which other fly connectomes can be loaded as a `Brain` (queue item 4)

Status 2026-12-01: reading of documentation only. Nothing has been downloaded and none of the statements about file
contents has been checked against a file. Sources are named per item; the two documentation pages were read through
a fetch tool that summarises, so column names and numbers are to be verified on the files before anything is built
on them.

## Why

FlyWire against the male CNS differs by individual, sex, imaging method and reconstruction pipeline at once. A second
female brain gives a female-to-female pair, which separates individual from sex differences (both pairs still differ
in imaging and reconstruction). With three animals there are three pairs, and the result stops resting on one pair.

## What a dataset must provide to become a `Brain`

1. A neuron table with a stable id.
2. Signed connections: presynaptic id, postsynaptic id, synapse count, and a transmitter per presynaptic neuron.
3. Cell types on the same names as FlyWire for a large share of the central brain (the analyses match by cell type).
4. A side per neuron, and which neurons are sensory, with the 25 touch and taste channels of the study present on
   both sides.
5. Coverage comparable to FlyWire: central brain and both optic lobes, proofread.

## BANC (Brain And Nerve Cord), one adult female

Sources: README of github.com/htem/BANC-project; `data/dataset_documentation/banc_data.md` in
github.com/sjcabs/fly_connectome_data_tutorial; paper Bates, Phelps, Kim, Yang et al. 2026, Nature,
doi 10.1038/s41586-026-10735-w.

- Static snapshot "v888" (CAVE materialisation 888, 2026-04-16), 188,259 neurons in the whole CNS. Released under
  CC BY 4.0 on Harvard Dataverse (doi 10.7910/DVN/7WTH1N) and in a Google Cloud bucket,
  `gs://lee-lab_brain-and-nerve-cord-fly-connectome/compiled_data/banc_888/`. The documentation reads the bucket
  directly; whether a login is needed is not stated. The Dataverse page could not be read by the fetch tool.
- `banc_888_meta.feather` (about 49 MB, about 79 columns). Columns reported: `banc_888_id` (primary key),
  `cell_type`, `fafb_cell_type` and `malecns_cell_type` (matched type in the other datasets) with `fafb_match`,
  `malecns_match` flags, `side` (left, right, center), `super_class` (sensory, ascending, descending, intrinsic,
  motor, visceral_circulatory, ascending_visceral_circulatory, optic), `region` (central_brain, optic_lobe,
  ventral_nerve_cord, cervical_connective), `neurotransmitter_predicted` (acetylcholine, dopamine, gaba, glutamate,
  histamine, octopamine, serotonin, tyramine) with a score, `proofread`, `status`.
- `banc_888_edgelist_simple_v2.feather` (about 285 MB, 11,510,975 rows): `pre`, `post`, `count`, `norm`,
  `post_count`, `pre_count`. The paper's analyses use the v2 synapses with at least 5 synapses per connection, the
  same threshold as the Shiu et al. FlyWire files. A v3 edge list from a newer synapse detector also exists.
- Requirement by requirement: 1 yes; 2 yes, raw integer counts (no recovery step as in the prebuilt male files);
  3 a `fafb_cell_type` column exists, **coverage not stated**; 4 `side` and `super_class == sensory` exist,
  **presence of the 25 channels on both sides unknown**; 5 **optic-lobe and central-brain completeness not stated**
  on the pages read. The three open points decide whether BANC is usable and can only be answered from the files.
- It is a third imaging and reconstruction pipeline (GridTape TEM, its own segmentation and synapse detection), so
  BANC against FlyWire is female-to-female but not reconstruction-matched.

## Hemibrain v1.2.1, one adult female

Sources: Janelia hemibrain release notes (dvid.io/blog/release-v1.2); FlyWire annotations of Schlegel et al. carry a
`hemibrain_type` column.

- About half of the central brain of one female, mostly the right side, without optic lobes and with most sensory
  axons cut at the volume boundary.
- Requirement 4 fails for a bilateral design: there is no left side to stimulate or to read out, and the touch and
  taste afferents enter outside or at the edge of the volume. Not usable as a `Brain` for this study's design. It
  could serve a one-sided, central-brain-only comparison, which would be a different study.

## Next steps for this item (plan first, before any simulation)

1. Download the two BANC files to the cluster scratch, record their checksums, and measure the three open points:
   share of central-brain and optic-lobe neurons with a FlyWire-matched type; how many of the 25 channels have at
   least 5 neurons per side; proofreading flags by region.
2. If they pass: `Brain.banc`, with the same sign rule (GABA, glutamate, histamine inhibitory), nerve cord removed
   as for the male, and the wiring-only calibration scalar by the existing rule. Then a frozen plan for
   FlyWire against BANC and male against BANC, same stimuli and predictions as the two-animal study.
3. If they fail: say which requirement failed, with the numbers, and stop.
