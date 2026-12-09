# Recorded female-versus-male activity differences the model could be tested on (stream E, 2026-12-09)

Question: are there published recordings (calcium imaging or electrophysiology) that compare the **same identified
cell type** responding to the **same stimulus** in female and male *Drosophila*, which the model's predicted sex
differences (`docs/sexpred_predictions.md`, frozen plan `docs/analysis_plan_sexpred.md`) could be tested against
in a pre-registered way?

How this was done. PubMed (NCBI E-utilities) and web searches, 2026-12-09. Bibliographic fields of every cited work
were checked against its Crossref record; claims about findings rest on the PubMed abstract unless stated. Full
texts on cell.com and sciencedirect.com refused automated fetches (HTTP 403); PMC, Europe PMC and bioRxiv were not
used, by the rules of this stream. **So no effect size or n below comes from a full text; where the table says "not
verified", the number is not known to this document.** Nothing was downloaded to this PC (one fetch of an
accepted-manuscript PDF on par.nsf.gov was saved automatically by the fetch tool; it was deleted unread).

## What the model can drive (constraints on any test)

- The main study's 25 channels (`results/crossanimal_official/library.json`) are head-bristle mechanosensory types
  (BM_InOm, BM_MaPa, BM_Taste, BM_Vib, BM_vOcci_vPoOr), Johnston's organ types (13 JO-* types, including JO-B1_a/b),
  taste-peg GRNs (claw_tpGRN, dorsal_tpGRN), pharyngeal and labellar mechanosensory types (TPMN1, TPMN2, aPhM1,
  LB1c). All 23 positive sex-difference predictions come from five of these channels (BM_InOm 11, BM_Vib 7,
  dorsal_tpGRN 2, BM_vOcci_vPoOr 2, JO-ED2_a 1).
- **Leg chemosensory neurons cannot be driven.** ppk23/ppk25/Gr32a/Gr68a pheromone-sensing neurons of the forelegs
  terminate in the ventral nerve cord; FlyWire has no nerve cord and the male CNS build removes nerve-cord neurons.
  Their brain targets (P1/pC1 via vAB3; mAL; PPN1) are reached through nerve-cord ascending neurons, which the model
  keeps only as their brain-side arbors (AN_* types) with no input from the legs. A test would have to drive those
  ascending types directly, which is not a sensory stimulus and was not planned.
- **Olfaction ignites the model.** In the modalities pilot 46 to 49 of 51 olfactory channels tripped the ignition
  guard at 100 Hz in every instance; only ORN_DA3 never did (`docs/manuscript.md`, supplementary note). The cVA
  pathway (Or67d ORNs, DA1) is therefore not testable in the current regime.
- **Matched cell types only.** The sex-prediction readout uses cell types matched by name between FlyWire and the
  male CNS. Berg et al. (2026) report 8,069 isomorphic, 138 dimorphic, 289 male-specific and 71 female-specific types
  (abstract). Male- or female-specific types (for example P1 in the male) have no counterpart, and dimorphic types
  may carry different names in the two datasets, so each candidate below needs its correspondence checked against
  the male CNS annotations (Berg et al. 2026) and the FlyWire Fru/Dsx labels (Deutsch et al. 2025, shared in FlyWire
  Codex as gene==Fruitless/Doublesex). **None of the name mappings below was checked against the data in this
  stream** (the data are on the clusters and this stream runs no compute).
- The model gives firing rates for Poisson drive at fixed rates; it cannot represent song temporal structure,
  pheromone chemistry or calcium. A test can only compare the **direction** (or absence) of a sex difference.

## A. Same cell type, same stimulus, both sexes recorded in one study

| # | Citation (verified) | Cell type(s); mapping to FlyWire / male CNS | Stimulus; method | Reported female-vs-male result | Drivable by the model? |
|---|---|---|---|---|---|
| A1 | Kohl, J., Ostrovsky, A. D., Frechter, S. & Jefferis, G. S. X. E. A bidirectional circuit switch reroutes pheromone signals in male and female brains. *Cell* **155**(7), 1610–1623 (2013). https://doi.org/10.1016/j.cell.2013.11.025 | Or67d ORNs and DA1 projection neurons (FlyWire and male CNS: ORN_DA1, DA1 lPN/vPN types, matched in both); third-order fru+ lateral horn clusters aSP-f and aSP-g (mapping to FlyWire/male CNS types **not checked**; dimorphic, should be among Berg et al.'s dimorphic types) | cVA; in vivo whole-cell recording | Abstract: first- and second-order neurons respond identically in the two sexes; of two third-order clusters present in both sexes, one responds in females and the other in males; fru-dependent dendrite position connects one and disconnects the other from pheromone input. Magnitude and n: **not verified** (full text not read). | **No** in the current regime: olfactory drive ignites (DA1 not among the channels that stay below the guard). A wiring-only check is possible without simulation (below). |
| A2 | Datta, S. R., Vasconcelos, M. L., Ruta, V. et al. The *Drosophila* pheromone cVA activates a sexually dimorphic neural circuit. *Nature* **452**(7186), 473–477 (2008). https://doi.org/10.1038/nature06808 | DA1 projection neurons | cVA; imaging/recording and photoactivation tracing | Abstract: a male-specific DA1 PN axon arbor in the lateral horn (anatomy). The equal PN responses in both sexes are stated in Kohl et al.'s abstract, which cites this line of work; which paper measured them was **not verified**. | No (olfactory). A natural **null** (no sex difference at PNs) if olfaction becomes testable. |
| A3 | Deutsch, D., Clemens, J., Thiberge, S. Y., Guan, G. & Murthy, M. Shared song detector neurons in *Drosophila* male and female brains drive sex-specific behaviors. *Curr. Biol.* **29**(19), 3200–3215.e5 (2019). https://doi.org/10.1016/j.cub.2019.08.008 ; correction *Curr. Biol.* **33**(17), 3796–3800 (2023). https://doi.org/10.1016/j.cub.2023.08.006 | pC2l (dsx+; also pC2m) — dimorphic in number; FlyWire Dsx label and male CNS type names **not checked** | courtship song features (pulse, sine) through the antenna; two-photon calcium imaging in both sexes | Abstract: behavioural feature tuning similar in the two sexes; pC2 neurons tuned to pulse song drive sex-specific behaviour. Search-result excerpts of the paper (not the full text) say pC2l tuning to pulse song matched behavioural tuning **in both sexes**. A quantitative sex comparison of response size, and n per sex: **not verified**. | **Partly.** Song reaches the brain through JO-A/JO-B neurons; JO-B1_a/b are main-study channels and the Pacheco study drove JO-A/JO-B at 80 Hz without ignition (`docs/pacheco_results.md`). The model can compare pC2l rates under JO drive between the connectomes; it cannot represent pulse versus sine. |
| A4 | Pacheco, D. A., Thiberge, S. Y., Pnevmatikakis, E. & Murthy, M. Auditory activity is diverse and widespread throughout the central brain of *Drosophila*. *Nat. Neurosci.* **24**(1), 93–104 (2021; online 2020). https://doi.org/10.1038/s41593-020-00743-y | Pan-neuronal; regions of interest by neuropil, not cell types | song and sound features; pan-neuronal calcium imaging; 33 flies, 17 female and 16 male (counted from the released data, `docs/recorded_activity_datasets.md`) | Authors: auditory maps "largely similar" between sexes, response types show "only minor differences" (quoted in `docs/recorded_activity_datasets.md` from the full text read earlier); sexes pooled. | **Yes, already used** (`docs/analysis_plan_pacheco.md`, `docs/pacheco_results.md`), at neuropil level. Not a cell-type test. |
| A5 | Nojima, T., Rings, A., Allen, A. M., Otto, N., Verschut, T. A., Billeter, J.-C., Neville, M. C. & Goodwin, S. F. A sex-specific switch between visual and olfactory inputs underlies adaptive sex differences in behavior. *Curr. Biol.* **31**(6), 1175–1191.e6 (2021). https://doi.org/10.1016/j.cub.2020.12.047 | aDN (dsx+, two per hemisphere, anterior SLP); FlyWire / male CNS names **not checked** | visual versus olfactory input; imaging in both sexes (method details **not verified**) | Secondary sources (institutional pages, search excerpts): male aDN input visual (via LC10), female aDN input mainly olfactory. The PubMed lay-summary wording appears to swap the sexes; direction to be confirmed from the full text. | Not with the main channels. Vision is stream B's question; olfaction ignites. |
| A6 | Meunier, N., Ferveur, J.-F. & Marion-Poll, F. Sex-specific non-pheromonal taste receptors in *Drosophila*. *Curr. Biol.* **10**(24), 1583–1586 (2000). https://doi.org/10.1016/S0960-9822(00)00860-5 | foreleg tarsal taste sensilla (peripheral) | salts, sugars, water; extracellular tip recording | Abstract: three tarsal sensillum types in females, two in males; the female-specific type responds to sugar and is absent in males unless male gustatory neurons are feminised. | **No**: leg neurons, nerve cord. |
| A7 | Shankar, S., Chua, J. Y., Tan, K. J. et al. The neuropeptide tachykinin is essential for pheromone detection in a gustatory neural circuit. *eLife* **4**, e06914 (2015). https://doi.org/10.7554/eLife.06914 | Gr68a foreleg GRNs; tachykinin SEZ neurons | anti-aphrodisiac CH503; calcium imaging | Abstract: Gr68a foreleg neurons show a "sexually dimorphic physiological response" to CH503. Direction, magnitude, n **not verified**. | **No**: leg neurons, nerve cord. |

## B. Homologous or dimorphic types recorded in one sex per study (cross-study comparisons only)

These do not give a same-stimulus, same-preparation sex comparison; any test against them would compare across labs,
drivers and preparations.

| Citation (verified) | Sex | Cell type; stimulus; result (abstract) |
|---|---|---|
| Zhou, C., Pan, Y., Robinett, C. C., Meissner, G. W. & Baker, B. S. Central brain neurons expressing *doublesex* regulate female receptivity in *Drosophila*. *Neuron* **83**(1), 149–163 (2014). https://doi.org/10.1016/j.neuron.2014.05.038 | female | pC1 and pCd respond to cVA; pC1 also to male song. |
| Zhou, C., Franconville, R., Vaughan, A. G., Robinett, C. C., Jayaraman, V. & Baker, B. S. Central neural circuitry mediating courtship song perception in male *Drosophila*. *eLife* **4**, e08477 (2015). https://doi.org/10.7554/eLife.08477 | male | aPN1 → vPN1 → pC1 pathway; vPN1 prefers long-IPI pulse song; pC1 responses match behavioural chaining. Same lab and similar stimuli as Zhou 2014, so the closest cross-study pC1 comparison (song). |
| Vaughan, A. G., Zhou, C., Manoli, D. S. & Baker, B. S. Neural pathways for the detection and discrimination of conspecific song in *D. melanogaster*. *Curr. Biol.* **24**(10), 1039–1049 (2014). https://doi.org/10.1016/j.cub.2014.03.048 | both (behaviour); physiology sex not stated in abstract | aPN1 and aLN(al) needed for song responses in both sexes; aPN1 recordings integrate pulse rate. |
| Kallman, B. R., Kim, H. & Scott, K. Excitation and inhibition onto central courtship neurons biases *Drosophila* mate choice. *eLife* **4**, e11188 (2015). https://doi.org/10.7554/eLife.11188 | male | female-pheromone ppk23 neurons → nerve-cord vAB3 → P1 excitation; male and female pheromones → mAL → P1 inhibition. |
| Clowney, E. J., Iguchi, S., Bussell, J. J., Scheer, E. & Ruta, V. Multimodal chemosensory circuits controlling male courtship in *Drosophila*. *Neuron* **87**(5), 1036–1049 (2015). https://doi.org/10.1016/j.neuron.2015.07.025 | male | gustatory and olfactory pheromone pathways converge on P1; inhibition tempers P1 even for courtship-promoting pheromones. |
| Ruta, V., Datta, S. R., Vasconcelos, M. L., Freeland, J., Looger, L. L. & Axel, R. A dimorphic pheromone circuit in *Drosophila* from sensory input to descending output. *Nature* **468**(7324), 686–690 (2010). https://doi.org/10.1038/nature09554 | male (anatomy of both) | four-neuron cVA circuit to descending neurons; three neurons overtly dimorphic. |
| Yun, M., Kim, D. H., Ha, T. S. et al. Male cuticular pheromones stimulate removal of the mating plug and promote re-mating through pC1 neurons in *Drosophila* females. *eLife* **13**, RP96013 (2024). https://doi.org/10.7554/eLife.96013 | female | 7-T (via ppk23) and 2-MC (via Or47b) raise cAMP in female pC1. |
| Thistle, R., Cameron, P., Ghorayshi, A., Dennison, L. & Scott, K. Contact chemoreceptors mediate male-male repulsion and male-female attraction during *Drosophila* courtship. *Cell* **149**(5), 1140–1151 (2012). https://doi.org/10.1016/j.cell.2012.03.045 ; Toda, H., Zhao, X. & Dickson, B. J. *Cell Rep.* **1**(6), 599–607 (2012). https://doi.org/10.1016/j.celrep.2012.05.007 ; Vijayan, V., Thistle, R., Liu, T., Starostina, E. & Pikielny, C. W. *PLoS Genet.* **10**(3), e1004238 (2014). https://doi.org/10.1371/journal.pgen.1004238 | male (imaging); female role behavioural | ppk23 F and M cells respond to female or male pheromones; ppk25 neurons promote male courtship and female receptivity. No female imaging of the same cells was found. |

Connectome resources that a test would need (all verified): Berg et al. 2026 *Cell* **189**(18), 5504–5526.e15,
https://doi.org/10.1016/j.cell.2026.08.015 (male CNS; dimorphic-type comparison); Deutsch, D., Matsliah, A., Crown, A.
et al. Sexually dimorphic neurons in the *Drosophila* whole-brain connectome. bioRxiv
https://doi.org/10.1101/2025.06.10.658788 (2025; preprint; 91 putative Fru/Dsx types in FlyWire); Rubin, G. M.,
Managan, C. M., Dreher, M. et al. Networks of sexually dimorphic neurons that regulate social behaviors in
*Drosophila*. *Curr. Biol.* **36**(18), 4697–4716.e7 (2026), https://doi.org/10.1016/j.cub.2026.08.013 (48 male
pC1/pC1x connectomic types); Tastekin, I., de Haan Vicente, I., Beresford, R. J. et al. The complete gustatory
connectome of adult *Drosophila* reveals how taste guides feeding, foraging, and social behavior. *Cell* **189**(18),
5527–5551.e5 (2026), https://doi.org/10.1016/j.cell.2026.08.016 (cross-sex gustatory connectome, including GRN
sexual dimorphism); Stürner, T. et al. Comparative connectomics of *Drosophila* descending and ascending neurons.
*Nature* **643**(8070), 158–172 (2025), https://doi.org/10.1038/s41586-025-08925-z (sexually dimorphic DN and AN
populations matched across datasets).

## B'. What was looked for and not found

- No published recording of any of the cell types in the 23 positive predictions (DNge067, PVLP022, CB2065, CB0516,
  DNg59, DNbe001, PVLP019, WED069, AVLP340, AN_AVLP_GNG_4, DNg87, CB0109, AVLP080, LHAD1g1, AN_AVLP_GNG_18, AVLP077,
  AVLP201, CB0542) in both sexes, and no study of head-bristle (interommatidial, vibrissa, occipital) touch responses
  compared between sexes. These types were not searched one by one by name; the statement rests on the topic searches
  above, and most of these types are known only from connectome annotation.
- No same-preparation female-versus-male recording of labellar or taste-peg GRNs or their SEZ targets (recent taste
  imaging, e.g. Snell et al. 2022 *Curr. Biol.* 32:3758; Li et al. 2025 *Curr. Biol.* 35:2391, does not compare sexes
  in its abstract).
- No female imaging of ppk23/ppk25 leg neurons with the same pheromones as in males.

## Conclusion: is a pre-registered test against existing recordings feasible?

**Only in a narrow form, and not for the paper's 23 positive predictions.** None of those has a published
female-versus-male recording. Of the published same-study comparisons, four involve inputs the model cannot drive in
its current form (leg chemosensation: A6, A7; olfaction: A1, A2), one needs vision (A5), one is region-level and
already run (A4). That leaves **one cell type with a published both-sex recording under a stimulus the model's
channels can approximate: pC2l under Johnston's-organ drive (A3)**, plus two olfactory cell types (aSP-f, aSP-g)
with a DA1 projection-neuron null (A1, A2) if an olfactory regime that does not ignite can be found, and aDN (A5) if
stream B makes visual channels usable.

So: **1 cell type now (pC2l), up to 4 more conditionally (aSP-f, aSP-g, DA1 PNs as null, aDN).** With at most five
directional comparisons, a match cannot be statistically significant (all five correct by chance under a fair coin
is p = 0.03 one-sided, and the comparisons are not independent); such a test is a set of case checks, reported as
such, not evidence that the model predicts sex differences in general. The prospective imaging experiment of
`docs/pitch/onepager.md` remains the only real test of the 23 positives.

### What the test would be (to freeze before any model output for these types is looked at)

1. **Matching first (no simulation).** For pC2l, aSP-f, aSP-g, DA1 PNs and aDN, find the type names in FlyWire
   (Codex Fru/Dsx labels; Deutsch et al. 2025) and in the male CNS (Berg et al. 2026 annotations). Record which are
   matched one-to-one, which are dimorphic with a stated correspondence, and which have no counterpart. A type with no
   counterpart is untestable and is reported as such.
2. **Wiring check for the cVA switch (no simulation; feasible now).** Prediction from Kohl et al.: per-neuron
   synapses from DA1 PNs onto the female-responsive cluster are higher in FlyWire than in the male CNS, and onto the
   male-responsive cluster higher in the male CNS than in FlyWire, after the paper's calibration scalar. Both
   directions must hold. This tests whether the two connectomes carry the published switch, which is a precondition
   for the model reproducing it.
3. **pC2l under JO drive (simulation; analysis may reuse the Pacheco study's runs if pC2l is a readout there).**
   Prediction, taken from the recordings: no large sex difference in whether pC2l responds to JO-A/JO-B drive. Test:
   d = ln((male rate + 1)/(female rate + 1)) for pC2l under JO-B drive in both instances, with the sexpred plan's
   null rule (|d| < ln 1.25 in both instances) as "agrees", |d| >= ln 2 in both with the same sign as "disagrees",
   anything else "indeterminate". Also report whether pC2l fires at all (at least 2 Hz) in both connectomes; silence
   in one is a matching question first.
4. **Conditional items.** aSP-f/aSP-g and DA1 PNs only after a frozen olfactory pilot finds a DA1 drive below the
   ignition guard in all four instances; aDN only if stream B's visual channels pass and LC10 types are among them.
   Predictions as in the recordings: DA1 PNs no difference; female-responsive cluster higher in FlyWire, male-responsive
   cluster higher in the male CNS; aDN higher in the male under LC10 drive.
5. **Reporting.** Each item agrees, disagrees, indeterminate or untestable, with the reasons; no pooled statistic.
   Sex remains confounded with individual and reconstruction in the model's single pair; an agreement shows the
   connectomes and model can carry a known sex difference, not that the model's other predictions are right.

Before freezing, the full texts of Kohl et al. 2013 and Deutsch et al. 2019 should be read (n, effect sizes,
which pC2l subsets, which aSP clusters), since the abstracts do not give them.
