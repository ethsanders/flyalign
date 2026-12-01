# More animals: which other fly connectomes can be loaded as a `Brain` (queue item 4)

Status 2026-12-01: the documentation was read first (sections below, kept as written), then the two BANC tables
were downloaded and inspected (section "BANC measured"). Where the two disagree the measured section wins. Sources are named per item; the two documentation pages were read through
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
  `post_count`, `pre_count`. The paper's analyses use the v2 synapses with at least 5 synapses per connection (the
  Shiu et al. FlyWire files are not thresholded at 5; see the measured section below). A v3 edge list from a newer
  synapse detector also exists.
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

## BANC measured (2026-12-01, `scripts/banc_inspect.py`, numbers from `results/banc/inspect.json`)

The two tables were downloaded from the public bucket without a login to the cluster scratch
(`banc_888_meta.feather`, 57,550,730 bytes, sha256 60a7c225...6265f; `banc_888_edgelist_simple_v2.feather`,
305,250,378 bytes, sha256 363fdef3...625cb). Exploratory inspection, no simulation.

- **Rows and neurons.** 188,508 rows, ids unique. Brain neurons, defined here as region central_brain or optic_lobe
  with a super_class other than glia: 122,850 (central brain 40,821, optic lobe 82,029; right 67,054, left 55,796).
  FlyWire has 138,639 and the male brain 146,221. In the optic lobe 23,831 rows have no super_class and are left out
  by this rule, and the two sides are unequal, so the optic lobes are not complete in the sense FlyWire's are.
  115,919 of the 122,850 are flagged proofread.
- **Requirement 3, cell types: met for the central brain.** 117,483 of the 122,850 carry a FlyWire-matched type
  (central brain 40,047 of 40,821; optic lobe 77,436 of 82,029). Cell types with a non-sensory neuron on both sides:
  FlyWire 8,492, male 8,274, BANC 6,099; shared by FlyWire and BANC 5,674, by male and BANC 4,949, by all three
  4,932. Of the 6,949 types the two-animal study rests on, 71 % exist on both sides in BANC.
- **Requirement 4, sensory channels: NOT met as the study defines them.** Only 9 of the 26 candidate channels have
  at least 5 sensory neurons on each side in BANC under the same name. The Johnston's-organ channels are typed more
  coarsely in BANC (JO-A, JO-B, JO-E, JO-F, JO-EVM, ...; none of JO-B1_a, JO-ED1, JO-EV1 and so on exists), and some
  channels are present on one side only (TPMN1: 0 left, 26 right; JO-CL: 17 left, 0 right). Present on both sides
  with at least 5: BM_InOm, BM_MaPa, BM_Taste, BM_Vib, BM_vOcci_vPoOr, LB1e, TPMN2, aPhM1, claw_tpGRN.
- **Connections.** 7,721,830 connections among brain neurons at any count; 1,009,668 with at least 5 synapses
  (11,765,831 synapses). The FlyWire files of Shiu et al. used throughout this project hold 15,091,983 connections
  and 54,492,922 synapses, an average below 5 per connection, so they are **not** thresholded at 5; the statement
  above that BANC at 5 matches them was wrong. A BANC `Brain` comparable to the other two would use all counts, and
  the wiring-only calibration scalar would have to absorb a several-fold difference in detected synapses.
- **Requirement 2, signs:** 117,885 of the 122,850 have a predicted transmitter.

**What this means.** BANC can be loaded as a `Brain` (ids, sides, signs, matched types, raw integer counts), and a
female-to-female pair with FlyWire is possible. It cannot be dropped into the existing study: the stimulus set has
to be redefined on channels that exist in all three animals, either the 9 channels above or a coarser grouping of
Johnston's-organ types, and the study then has fewer channels and folds than the two-animal one. That is a new
design and needs its own frozen plan (channel definition by rule, pilot, library, predictions) before anything is
simulated. The incomplete optic lobes matter less for touch and taste than they would for vision, but have to be
stated.

## Next steps for this item (plan first, before any simulation)

1. Download the two BANC files to the cluster scratch, record their checksums, and measure the three open points:
   share of central-brain and optic-lobe neurons with a FlyWire-matched type; how many of the 25 channels have at
   least 5 neurons per side; proofreading flags by region.
2. If they pass: `Brain.banc`, with the same sign rule (GABA, glutamate, histamine inhibitory), nerve cord removed
   as for the male, and the wiring-only calibration scalar by the existing rule. Then a frozen plan for
   FlyWire against BANC and male against BANC, same stimuli and predictions as the two-animal study.
3. If they fail: say which requirement failed, with the numbers, and stop.
