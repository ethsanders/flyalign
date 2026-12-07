# Citation check of works not read in full (2026-12-07)

Scope: every work in the table "References, with how far each was read" of `docs/paper_draft.md` that is not marked
"read in full", and that the draft cites in its text (lines 1-1431). Bibliographic details and DOIs are those of
`docs/references.md`. Line numbers refer to `docs/paper_draft.md` as of this check.

How sources were read. Nature articles were fetched from nature.com; Dorkenwald, Shiu, Randi and Bates/Phelps carry a
Creative Commons licence there (open access) and were read in full. Beiran and Litwin-Kumar and Buhmann et al. are
not open access: the network the fetch ran from has subscription access, but by the rules of this check only the
abstracts were used. Cell (Berg, Eckstein) and MIT Press (Feilong) pages refused automated fetches (HTTP 403); the
PubMed abstract was used instead. Tobin et al. was read in full through the public eLife API. Yu et al. (bioRxiv) was
not fetched from bioRxiv; its abstract was read from the Crossref record. PMC, Europe PMC and bioRxiv were not used.
No sign-in, no accounts, no personal information in any query.

Out of scope: Lappalainen et al. 2024 is in `docs/references.md` but is not cited in the draft text. Muñoz Arias 2026
is marked "full text read" and Churgin, Haxby, Wang, Schlegel, Pacheco and Yad and Nabila are marked "read"; they are
not checked here. The other entries of `docs/references.md` (Azevedo, Gerstner, Heinrich, Lin, Linneweber, Marin,
Matsliah, Ostojic, Pospisil, Safaie, Scheffer, Stimberg, Takemura, Winding, Witvliet, amthedev) are not cited by
surname in the draft text.

Verdicts: SUPPORTED; NOT SUPPORTED / OVERSTATED; CANNOT CHECK (only the abstract was available and it does not
cover the claim).

---

## Shiu et al. 2024, Nature 634:210-219

Source: https://www.nature.com/articles/s41586-024-07763-9 , full text (open access, CC BY).

| Draft line | Quoted sentence (short) | Verdict | Note / suggested wording |
|---|---|---|---|
| 30 | "one leaky integrate-and-fire model (Shiu et al. 2024)" | SUPPORTED | The paper builds a leaky integrate-and-fire model of the whole fly brain from FlyWire connectivity and predicted transmitters. |
| 52-54 | "built on FlyWire, with signs taken from predicted transmitters and one free parameter, predicted the outcome of feeding and grooming experiments" | SUPPORTED | Methods: all biophysical parameters come from earlier work except W_syn, "the single free parameter"; weights are FlyWire counts times +1 or -1 by predicted transmitter. Results: predictions for sugar/water feeding and antennal grooming circuits, several tested by calcium imaging, optogenetics and behaviour. |
| 63 | "now used to propose circuit mechanisms and to choose neurons for experiments (Shiu et al. 2024)" | SUPPORTED | The paper uses the model to predict neurons that drive MN9 and validates them optogenetically; the abstract presents the model as generating testable hypotheses. (One paper supports "used to"; "now used" as a general trend rests on it alone.) |
| 81 | "Running two connectomes through the Shiu et al. model has been done" | SUPPORTED (as attribution) | Names the model only; the claim itself rests on Muñoz Arias, outside scope. |
| 671 | "In the Shiu et al. model, ..." | SUPPORTED (as attribution) | Names the model only. |
| 836-840 | "model of Shiu et al. (2024) with its published parameters ... threshold -45 mV, membrane time constant 20 ms, refractory period 2.2 ms, synaptic delay 1.8 ms; resting and reset ... -52 mV, synaptic time constant 5 ms and integration step 0.1 ms" | SUPPORTED, one detail CANNOT CHECK | Methods list V_rest = V_reset = -52 mV, threshold -45 mV, refractory 2.2 ms, synapse decay 5 ms, delay 1.8 ms, W_syn 0.275 mV, sign +1/-1. The 20 ms is not stated as such but follows from the stated R (10 kOhm cm2) times C (2 uF/cm2). The 0.1 ms step is not in the paper's text (it comes from the released code; the draft attributes it to `params.py` and "the published model", which is accurate if "model" means the code). |
| 1024 | "FlyWire v783 as distributed with the Shiu et al. model" | SUPPORTED (as attribution) | Refers to the repository, which is correct as worded. Note for readers: the paper's Methods say it used FlyWire public materialization v630; v783 is what the repository now ships. Consider saying so once in Methods. |
| 1107 | "set by Shiu et al. so that sugar input at 100 Hz gives about 80 % of the maximal firing of the motor neuron MN9" | SUPPORTED | Methods: W_syn was chosen so that 100 Hz sugar GRN activation gave roughly 80 % of maximal MN9 firing (two earlier papers cited for the maximum). |

## Dorkenwald et al. 2024, Nature 634:124-138

Source: https://www.nature.com/articles/s41586-024-07558-y , full text (open access, CC BY).

| Draft line | Quoted sentence (short) | Verdict | Note / suggested wording |
|---|---|---|---|
| 50-51 | "FlyWire, a female brain (Dorkenwald et al. 2024; Schlegel et al. 2024)" | SUPPORTED | Abstract: a whole-brain wiring diagram of 139,255 neurons reconstructed from an adult female *D. melanogaster*. |

Related finding, used under Buhmann below: the paper states that FlyWire's automated synapse detection was done by
Buhmann et al., and that FlyWire draws on synapse predictions by Buhmann et al. and Heinrich et al. and transmitter
predictions by Eckstein et al.

## Berg et al. 2026, Cell 189:5504-5526

Source: PubMed abstract, https://pubmed.ncbi.nlm.nih.gov/42691995/ (the Cell and ScienceDirect pages returned 403).
Abstract only.

| Draft line | Quoted sentence (short) | Verdict | Note / suggested wording |
|---|---|---|---|
| 51 | "the male CNS (Berg et al. 2026)" | SUPPORTED | Abstract: connectome of the entire male central nervous system, 166,700 neurons spanning brain and nerve cord. (Consistent with the draft's 146,221 after nerve-cord neurons are removed, line 860, which the abstract cannot confirm.) |
| 1027 | "the male CNS v1.0 official flat files (connectome weights and body annotations at minimum confidence 0.5, body neurotransmitters; Berg et al. 2026)" | CANNOT CHECK | A data citation; the abstract says nothing of release v1.0, file names or confidence thresholds. Appropriate as a data-source citation. |

## Bates, Phelps et al. 2026, Nature 656:957-970

Source: https://www.nature.com/articles/s41586-026-10735-w , full text (open access, CC BY).

| Draft line | Quoted sentence (short) | Verdict | Note / suggested wording |
|---|---|---|---|
| 51-52 | "BANC, a female brain and nerve cord (Bates, Phelps et al. 2026)" | SUPPORTED | The paper reports an EM volume of the connected brain and nerve cord of an adult female *D. melanogaster*. |
| 1028 | "BANC release 888 (edge list and metadata; Bates, Phelps et al. 2026)" | SUPPORTED | Data availability: CAVE materialization v626 was used for the preprint and v888 (17 April 2026) for the print version. |

## Tobin, Wilson and Lee 2017, eLife 6:e24838

Source: https://elifesciences.org/articles/24838 (full text read through the public eLife API,
https://api.elifesciences.org/articles/24838 ; the HTML page did not render for the fetcher). Full text.

| Draft line | Quoted sentence (short) | Verdict | Note / suggested wording |
|---|---|---|---|
| 86-88 | "In the antennal lobe, wiring variation has been related to functional variation through a model before (Tobin et al. 2017; Churgin et al. 2025)" | SUPPORTED (for Tobin) | EM reconstruction of all ORN axons and PNs of a left-right pair of glomeruli; three kinds of ORN-to-PN wiring variation; compartmental models fitted to the EM and electrophysiological data infer how that variation changes PN voltage responses (for example ipsilateral unitary EPSPs about 27 % larger) and how imprecise wiring lowers a classifier's discrimination. The "functional variation" is modelled PN voltage, constrained by recordings, which the draft's wording allows. |

## Feilong et al. 2023, Imaging Neuroscience 1, imag-1-00032

Source: PubMed abstract, https://pubmed.ncbi.nlm.nih.gov/39449717/ (the MIT Press page returned 403; PMC not used).
Abstract only.

| Draft line | Quoted sentence (short) | Verdict | Note / suggested wording |
|---|---|---|---|
| 234 | "learned alignment reaches new stimuli when the training stimuli are rich (Feilong et al. 2023; Wang et al. 2025)" | CANNOT CHECK (in part SUPPORTED) | The abstract says the individualized neural tuning model accurately predicts individual response patterns to new stimuli, with 10 to 20 minutes of data for many benchmarks, and points to naturalistic paradigms. It does not say that generalisation depends on rich training stimuli, nor compare rich with narrow training sets. Whether the full text does must be read. If it does not, a safer wording would be "learned models of individual functional architecture trained on naturalistic stimuli predict responses to new stimuli (Feilong et al. 2023)". |
| 777-778 | "richer training sets are known to behave differently (Feilong et al. 2023; Wang et al. 2025)" | CANNOT CHECK | The abstract does not contrast training sets. The claim may be carried by Haxby et al. 2011 (read) and Wang et al. 2025 (read); Feilong's part is unverified. |

## Beiran and Litwin-Kumar 2025, Nature Neuroscience 28:2561-2574

Source: https://www.nature.com/articles/s41593-025-02080-4 , abstract only (not open access).

| Draft line | Quoted sentence (short) | Verdict | Note / suggested wording |
|---|---|---|---|
| 121-122 | "A connectome does not fix a network's dynamics when cell parameters are unknown (Beiran and Litwin-Kumar 2025)" | OVERSTATED (mildly) | The abstract says a connectome "often does not substantially constrain the dynamics of recurrent networks" when biophysical parameters differ, and that recordings from a small subset of neurons can remove this degeneracy. The draft drops "often" and the condition. Suggested: "A connectome often does not substantially constrain a recurrent network's dynamics when single-neuron parameters are unknown, unless the activity of some of its neurons is also recorded (Beiran and Litwin-Kumar 2025)". |
| 799 | "A connectome alone does not fix dynamics when cell parameters are unknown (Beiran and Litwin-Kumar 2025)" | OVERSTATED (mildly) | "Alone" covers the recordings condition; "often" is still missing. Suggested: "A connectome alone often does not substantially constrain dynamics when cell parameters are unknown (Beiran and Litwin-Kumar 2025)". |

## Randi et al. 2023, Nature 623:406-414

Source: https://www.nature.com/articles/s41586-023-06683-4 , full text (open access, CC BY).

| Draft line | Quoted sentence (short) | Verdict | Note / suggested wording |
|---|---|---|---|
| 122-123 | "measured signal propagation in *C. elegans* departs from predictions based on anatomy (Randi et al. 2023)" | SUPPORTED | The paper measures signal propagation in 23,433 neuron pairs by optogenetic stimulation and whole-brain imaging and finds it differs from anatomy-based model predictions, partly through extrasynaptic (peptidergic) signalling. |
| 799-801 | "measured signal propagation in *C. elegans* departs from anatomy-based predictions (Randi et al. 2023, of which we have read the abstract only)" | SUPPORTED | Same. The parenthesis is now out of date: the full text is open access and was read for this check. It can be dropped, and the reading table (line 1457) updated. |

## Eckstein et al. 2024, Cell 187:2574-2594

Source: PubMed abstract, https://pubmed.ncbi.nlm.nih.gov/38729112/ (the Cell page returned 403). Abstract only.

| Draft line | Quoted sentence (short) | Verdict | Note / suggested wording |
|---|---|---|---|
| 629 | "Eckstein et al. 2024 report about 94 % correct per neuron" | SUPPORTED | Abstract: a network predicting six transmitters reaches 87 % for single synapses, 94 % for neurons and 91 % for known cell types across a whole brain. |

## Buhmann et al. 2021, Nature Methods 18:771-774

Source: https://www.nature.com/articles/s41592-021-01183-7 , abstract only (not open access); supported by the
Dorkenwald et al. full text (above).

The draft never cites the paper in the text; "Buhmann" names a synapse build.

| Draft line | Quoted sentence (short) | Verdict | Note / suggested wording |
|---|---|---|---|
| 490-491 | "The FlyWire file the model ships with is exactly the Buhmann synapse table with no minimum count" | SUPPORTED (naming); equality CANNOT CHECK | Abstract: an automatic method predicting synaptic partners across a whole-brain fly EM dataset; Dorkenwald et al. state FlyWire's synapse detection is Buhmann et al.'s. The exact equality of the files is a check on project data, not something a paper can confirm. Suggest adding "(Buhmann et al. 2021)" at first use. Note: Dorkenwald et al. say FlyWire draws on synapse predictions by Buhmann et al. and Heinrich et al. (cleft scores); if the shipped table was filtered by cleft score, "the Buhmann synapse table" simplifies, and Heinrich et al. 2018 (already in `references.md`) could be cited alongside. |
| 858 | "This file equals the Buhmann synapse table with no minimum count" | SUPPORTED (naming); equality CANNOT CHECK | As above. |

## Yu et al. 2025, bioRxiv 10.1101/2025.07.11.664377 (preprint)

Source: abstract from the Crossref record, https://api.crossref.org/works/10.1101/2025.07.11.664377 (bioRxiv not
fetched). Abstract only.

| Draft line | Quoted sentence (short) | Verdict | Note / suggested wording |
|---|---|---|---|
| 1028-1029 | "the Princeton synapse table for FlyWire v783 (... FlyWire Codex storage ...; Yu et al. 2025)" | SUPPORTED (attribution); file details CANNOT CHECK | Abstract: new networks detected synapses across all of FAFB, called "Princeton synapses", available through Codex; evaluated against Buhmann et al.'s. The file name and storage path are not in the abstract. Suggest also citing Yu et al. 2025 at first use of "Princeton synapses" in Results (line 492). |

## Peng and Li, repository github.com/ParaRose/drosophila-feeding-model-data (unreviewed)

Source: the repository's public README and `data/S2_Table.pdf` (release v7.1), read for this check; the manuscript
itself is not available.

| Draft line | Quoted sentence (short) | Verdict | Note / suggested wording |
|---|---|---|---|
| 76 | "Earlier work states this limit in its own words (... the protocol of Peng and Li)" | CANNOT CHECK | The protocol is archived in Chinese (`docs/MN9_PORTABILITY_PROTOCOL_zh.md`); not read here. |
| 83-84, 89 | "Rescaling one connectome model using synapse counts of matched neurons in another ... (Peng and Li)" | SUPPORTED | S2A lists "homolog normalisation" of the male CNS and BANC to FlyWire v783. |
| 84, 284, 749, 1183-1184 | "much of the gain in agreement remains when the matches are shuffled (0.77 against 0.89)" | SUPPORTED, with a caveat | S2B: shuffled homolog matches give Spearman agreement 0.773 (five seeds) against 0.891 for the full homolog normalisation with predicted transmitters. How much of the gain is "kept" depends on the baseline: from the male CNS primary setting (0.60) the shuffle keeps about three fifths; from the density-scaled setting (0.74) about a fifth; and the full row also changes the sign scheme. Consider naming the baseline once. |
| 620 | "an independent wiring-only estimate gives 0.1594 mV per synapse (Peng and Li)" | SUPPORTED | S2A row "MaleCNS density-scaled", 0.1594 mV. |

---

## Summary

| Verdict | Count |
|---|---|
| SUPPORTED (including "supported as attribution" and those with a minor detail that cannot be checked) | 22 |
| NOT SUPPORTED / OVERSTATED | 2 |
| CANNOT CHECK | 4 |
| Total rows (citing sentences or sentence groups) checked | 28 |

NOT SUPPORTED / OVERSTATED:
- Line 121-122, Beiran and Litwin-Kumar 2025: "does not fix" should be "often does not substantially constrain",
  with the condition that recordings of some neurons remove the ambiguity.
- Line 799, Beiran and Litwin-Kumar 2025: same, "often" missing.

CANNOT CHECK: Feilong et al. lines 234 and 777-778 (the "rich training stimuli" condition is not in the abstract);
Berg et al. line 1027 (data-file details); Peng and Li line 76 (protocol not read).

Other actions suggested by this check, none of them corrections of a wrong statement: drop "of which we have read
the abstract only" at line 800 and mark Randi, Dorkenwald, Shiu and Bates/Phelps as read in full in the reading
table; cite Buhmann et al. 2021 and Yu et al. 2025 where the two synapse builds are first named (lines 490-492);
note in Methods that Shiu et al. used FlyWire v630 and the repository now ships v783; name the baseline of the
Peng and Li shuffle comparison.

2026-12-07 follow-up: both Feilong sentences reworded to what the abstracts of Feilong et al. and Wang et al. state
(models trained on large, naturalistic stimulus sets predict responses to new stimuli); the unverified contrast between
rich and narrow training sets is no longer attributed to them.

2026-12-07 follow-up: Peng and Li protocol (line 76) now SUPPORTED. Read from the public repository
(raw.githubusercontent.com/ParaRose/drosophila-feeding-model-data/main/docs/MN9_PORTABILITY_PROTOCOL_zh.md), section 1,
item 3 ("attribution restraint rule"): with one connectome per modality and sex, individual, sex, EM modality, synapse
detector, proofreading completeness and laboratory are "fully collinear", so cross-modality or cross-sex causal wording
is removed. Berg et al. line 1027 stays a data-source citation (file details checked against the downloaded files).
Remaining CANNOT CHECK: none that carries a claim.
