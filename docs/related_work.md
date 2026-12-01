# Related work (literature review, 2026-12-01)

Status: one session of web search and page reading (about 60 searches, about 55 page reads), not a systematic review.
Evidence tags: **[read]** = the paper, its abstract page or the repository page was opened in this session and the
statement comes from it (full texts were read through a fetch tool that summarises, usually the first 100,000
characters only); **[summary]** = only a search-result summary was seen; **[unverified]** = could not be confirmed.
Preprints and repositories are marked as such; none of the 2026 arXiv items below is peer reviewed.

## What this means for the claim

1. Novelty: no paper, preprint or repository was found that translates activity between two connectome models on held-out stimuli, or that tests learned paired-activity maps against a wiring-derived correction. As far as this search reached, the comparison is new.
2. Closest prior work (a): Yad and Nabila, arXiv 2610.29205: trained compass-circuit rate models moved between four fly connectomes fail without retraining; refitting about 30 cell-type gains repairs part. They transfer parameters, not activity, and try no wiring-only correction.
3. Closest (b): Muñoz Arias, arXiv 2611.31644: the same LIF model on BANC and the male CNS, same stimuli, outcome-level comparison, differences traced to specific wiring. No translation, no per-cell-type agreement measure.
4. Closest (c): an unreviewed repository (Peng and Li, "cross-connectome transfer of a spiking feeding model") runs FlyWire v630/v783, BANC and male CNS with "homolog calibration" and wiring-only three-hop baselines. No manuscript could be found; it must be checked before submission.
5. Side-by-side male/female Shiu-type simulations are now common in public repositories (flymsg, ask-the-fly, Hearing-lab, boat.horse, flyconn). "First to simulate two connectomes in one model" must NOT be claimed.
6. The learned-map half of the claim has a well-known human analogue: hyperalignment fitted on a narrow stimulus set does not generalise to other stimuli (Haxby et al. 2011). Present it as consistent with that, not as a surprise; 25 touch/taste channels is a narrow training set.
7. The wiring half has analogues that must be cited: Tobin et al. 2017 and Churgin et al. 2025 (wiring variation to functional variation through a model, antennal lobe); Saygin 2012 / Osher 2016 and Melozzi 2019 (individual structure predicts individual function, mammals).
8. Reword "individuals" and "between brains": the pairs differ by animal, sex, imaging and reconstruction at once, and reconstruction differences rival individual ones (Yad and Nabila; Schlegel et al. 2024: weight differences up to about 30 % can be technical noise). Say "connectome datasets" or "reconstructed brains".
9. Reword toward the circularity limit: Beiran and Litwin-Kumar 2025 show a connectome alone does not fix dynamics when cell parameters are unknown; Randi et al. 2023 show measured propagation departs from anatomy. The wiring correction works here because both brains share one known model; say so in the claim sentence.
10. Must cite: Shiu 2024; Dorkenwald 2024; Schlegel 2024; Berg 2026 (Cell, not Nature); Bates, Phelps 2026; Yad and Nabila; Muñoz Arias; Lappalainen 2024; Pospisil 2024; Beiran 2025; Randi 2023; Haxby 2011; Safaie 2023; Tobin 2017; Churgin 2025; issue 11.
11. Could NOT establish: the content of the Peng and Li manuscript; whether the Cell version of Berg et al. contains any simulation (the preprint text read does not); what the Asis preprint does about transmitter signs; anything in bioRxiv full texts (rate-limited) or in conference abstracts.
12. The negative stimulation result fits known limits of structure-based control (section E), but no prior work testing exactly that in a connectome model was found, in either direction.

## Checks on the references given in the project notes

- arXiv 2611.31644 exists: "The cyborg fly: reflexes survive engineered actuators, coordination needs stand-ins", sole
  author Mauricio Muñoz Arias, submitted 23 Nov 2026. It uses **BANC and the male CNS**, not FlyWire. The weights are
  0.275 mV (BANC) and 0.18 mV (male CNS), chosen by an activity criterion on the sugar response, as `claim.md` says.
- arXiv 2610.29205 exists: Md Ali Ashraf Yad and Nazifa Tabassum Nabila, submitted 21 Oct 2026, revised 26 Oct 2026.
- arXiv 2611.09930 exists: "Specific, cumulative and reversible odour learning in a whole-brain connectome model of
  Drosophila", sole author Daniel F. Asis. The fetch tool reported a submission date of 29 Sep 2026, which does not fit
  an identifier beginning 2611; the date is therefore unconfirmed.
- Berg et al. 2026 is in **Cell** (doi 10.1016/j.cell.2026.08.015, online 3 Sep 2026), not Nature. Volume and pages
  (189, 5504-5526) were seen only in a third-party README.
- Lappalainen et al. 2024: the published title is "Connectome-constrained networks predict neural activity across the
  fly visual system"; "deep mechanistic networks" was the preprint title.
- Okuno et al., eLife reviewed preprint 107990: the title was changed after review and no longer mentions
  inter-individual variability (see section C). `recorded_activity_datasets.md` cites the old title.
- GitHub issue 11 of philshiu/Drosophila_brain_model exists, opened 28 Sep 2026, still open, no maintainer reply.

## A. Novelty: has this been done?

### (i) Two or more fly connectomes in one model, activity compared

- Muñoz Arias 2026, arXiv preprint 2611.31644, https://arxiv.org/abs/2611.31644 **[read: abstract and HTML]**. LIF
  networks of about 160,000 neurons on BANC and on the male CNS, closed in a loop with simulated bodies; five levels of
  shuffled null networks. The same stimuli are run on both; results are tabulated as present, partial or absent per
  animal, with no correlation of neuron or cell-type activity between them. Some differences are traced to wiring
  (for example a haltere pathway several times stronger in the male data). The author states that one animal per sex
  cannot separate sex, individual and reconstruction, and uses agreement between the two as a robustness check. No
  prediction of one connectome's activity from the other. This is the nearest published two-connectome LIF study.
- Yad and Nabila 2026, arXiv preprint 2610.29205, https://arxiv.org/abs/2610.29205 **[read: abstract and HTML]**. The
  head-direction circuit from four flies (male CNS, hemibrain, FlyWire, BANC) and five same-fly variants (thresholds,
  proofreading, synapse detector). Rate networks trained to hold a heading on one wiring are moved to the others
  through wiring-derived neuron maps. Without retraining, median error is 82-92 degrees (chance about 90); a global
  rescaling barely helps; refitting about 30 cell-type gains on the task brings filtering-level variants to about 8
  degrees but different flies only to about 57. No wiring-only correction is tried, activity is not translated, and
  only a trained task, not sensory-evoked activity, is simulated. Relation: the same question at circuit scale with
  the opposite emphasis (transfer of fitted parameters fails); it also supplies the reconstruction objection (C).
- Peng and Li, repository github.com/ParaRose/drosophila-feeding-model-data, https://github.com/ParaRose/drosophila-feeding-model-data
  **[read: README only; manuscript not found, so the paper itself is unverified]**. Supporting data for a manuscript
  titled "Cross-connectome transfer of a Drosophila spiking feeding model: proofreading stability, reconstruction
  shifts, and homolog calibration". The Shiu feeding model is run on FlyWire v630 and v783, BANC v888 and male CNS
  v1.0, with motor-neuron readouts, rewired controls, a homolog mapping for BANC and three-hop threshold-linear
  baselines computed from wiring. Relation: this is the item most likely to overlap with flyalign (several
  connectomes, a wiring-only predictor, a v630-v783 comparison). From the README it concerns one circuit's motor
  readouts, not translation of brain-wide activity on held-out stimuli, but that reading is not confirmed.
- Guan et al. 2026, arXiv preprint 2609.38665, https://arxiv.org/abs/2609.38665 **[read: abstract]**. Leg motor systems
  of two independent fly connectomes (not named in the abstract) simulated against six families of rewired networks:
  rhythm is generic, antagonist coordination is specific to the real wiring in both. Each connectome is compared with
  its own nulls; no cross-connectome prediction.
- Pugliese et al. 2025, bioRxiv 10.1101/2025.09.12.675944, https://www.biorxiv.org/content/10.1101/2025.09.12.675944
  **[summary]**. Rate-model simulations built from the male and female nerve-cord connectomes (a later version reportedly
  uses all four datasets that include the cord) identify a small circuit proposed as the walking pattern generator;
  one prediction confirmed with optogenetics. Use of several connectomes is for robustness, as far as the summaries show.
- Public repositories, all unreviewed, all **[read: README or page]**:
  - flymsg, https://github.com/gianlucamazza/flymsg : Shiu-type LIF on the male CNS and on FlyWire, checked against the
    Brian2 code; divides the synaptic weight by 1.43 (lower quartile of a male/female synapse-density ratio whose
    median is given as 1.81); states that sex and reconstruction differences cannot be separated.
  - boat.horse/fly, https://boat.horse/fly/ : reports that the FlyWire weight of 0.275 mV gives about 68 % of maximal
    MN9 firing on the male CNS where the criterion asks for about 80 %, that the criterion is met near 0.31 mV, and that
    carrying the weight over by synapse counts would give about 0.15 mV. The last number agrees with this project's
    wiring-only rule (0.154 mV); the first shows that activity-based and wiring-based calibration disagree by a factor
    of two, which belongs in the calibration-sensitivity analysis.
  - ask-the-fly pull request 52, https://github.com/Felix471/ask-the-fly/pull/52 : a male and a female model run on a
    menu of taste stimuli, male weight 0.65 times Shiu's; 71.2 % of outcome pairs agree; the author says the two
    protocols differ and sex effects are not isolated.
  - Fly Hearing Lab, https://github.com/Taariqmornings/fly_brain_research-Hearing-lab : sound through male and female
    hearing subnetworks; a reported negative result (no song preference in either, effects larger on shuffled wiring).
  - flyconn, https://github.com/moiz-lakkadkutta/flyconn : toolkit over male CNS, FlyWire v630/v783, hemibrain, MANC
    and BANC with an LIF simulator and "cross-dataset comparison" workflows; no results stated.
  - drosophila-brain-mlx and the list at https://github.com/cobanov/awesome-fly **[read: list]** show further ports
    that load both FlyWire and the male CNS.
- Larva: no simulation of two larval connectomes was found; only one whole larval brain exists (Winding et al., C).
- Not found: any study running FlyWire and the hemibrain, or MANC and FANC, through one spiking model with a
  quantitative comparison of activity per cell type.

### (ii) Predicting or translating activity between connectomes or hemispheres

- Nothing found. No item above predicts one connectome's activity from another's, and no left-to-right translation
  within a connectome was found. Shiu et al. 2024 report unilateral stimulation on each side as separate experiments.

### (iii) Connectome differences used to predict functional differences between individuals

- Tobin, Wilson and Lee 2017, eLife 6:e24838, https://elifesciences.org/articles/24838 **[summary]**. All receptor-neuron
  and projection-neuron wiring of one glomerulus on the left and right of one brain, with compartmental models
  constrained by physiology to estimate what the wiring variations do. Reports that anatomical parameters can
  compensate for one another. Relation: the earliest fly example of "wiring difference, through a model, to
  functional difference", within one animal, at microcircuit scale.
- Churgin et al. 2025, eLife 12:RP90511, https://elifesciences.org/articles/90511 **[read]**. Individual odour preference
  is predicted by idiosyncratic projection-neuron calcium responses; a 3,062-neuron LIF model of the antennal lobe on
  hemibrain wiring, with resampled synapse densities or receptor-neuron populations, reproduces the pattern of
  between-fly response variation. Simulated variation is smaller than measured, and all perturbations start from one
  fly's connectome. Relation: synthetic individuals from one connectome, compared with recordings; flyalign uses real
  second connectomes but no recordings.
- Linneweber et al. 2020, Science 367:1112, https://www.pubmed.gov/32139539/ **[summary]**. Non-heritable left-right
  wiring asymmetry of dorsal cluster neurons predicts an individual fly's object-orientation behaviour, with causal
  tests. Wiring measured by light microscopy in the same animals that were tested; no model.
- Berg et al. 2026 and Bates, Phelps et al. 2026 (C) relate wiring differences to function by static graph analysis
  (flow, "influence"), not by simulating two brains.
- Mammals, as precedent for the idea: Saygin et al. 2012 (Nat. Neurosci.) and Osher et al. 2016 (Cereb. Cortex),
  https://pmc.ncbi.nlm.nih.gov/articles/PMC4785945 **[summary]**: a model trained across subjects predicts a new person's
  category-selective fMRI responses from that person's diffusion-MRI connectivity, compared with a group-average
  benchmark. Tavor et al. 2016 (Science) **[summary]** does the same from resting-state functional connectivity.
  Melozzi et al. 2019, PNAS 116:26961, https://pmc.ncbi.nlm.nih.gov/articles/PMC6936369 **[summary]**: virtual-brain
  models built from each mouse's own structural connectome predict that mouse's functional connectivity better than
  an averaged connectome. Zimmermann et al. 2018, Network Neuroscience **[summary]**, caution that in standard human
  datasets individual structural variation may be too weak to show in functional variation; a 2024 Network
  Neuroscience evaluation, https://pmc.ncbi.nlm.nih.gov/articles/PMC11674402 **[summary]**, questions whether
  deep-learning structure-to-function predictors preserve individual information at all.

### (iv) Learned cross-individual alignment tested against a wiring-based alternative

- No study in any species was found that sets a learned alignment of activity (hyperalignment, shared response model,
  CCA, stitching) against a correction derived from the two individuals' wiring. The nearest are:
  - connectivity hyperalignment (Guntupalli et al. 2018, D), where "connectivity" is functional, not anatomical;
  - the structural-fingerprint work above, which predicts function from structure but is not compared with
    hyperalignment;
  - Mi et al. 2022 and Beiran and Litwin-Kumar 2025 (C, B), which compare connectome-constrained with unconstrained
    models for predicting unrecorded neurons within one animal or one teacher network.
- A machine-learning parallel, for framing only: Ainsworth et al. 2022, "Git Re-Basin", arXiv 2209.04836,
  https://arxiv.org/abs/2209.04836 **[read: abstract]** aligns the hidden units of two networks by permutation. From
  memory, not checked in this session, one of its variants matches units from weights alone and another from
  activations; verify before citing it for that contrast.

## B. Connectome-constrained models of the fly

- Shiu et al. 2024, Nature 634:210-219, doi 10.1038/s41586-024-07763-9, https://pmc.ncbi.nlm.nih.gov/articles/PMC11446845/
  **[read]**. LIF model of the 127,400 proofread FlyWire v630 neurons, signs from predicted transmitters, one free
  parameter (weight per synapse, set so that 100 Hz sugar input gives about 80 % of maximal MN9 firing). Validated on
  feeding and antennal grooming; 91 % of 164 testable predictions agreed with experiment. Stated limits: no basal
  firing, no neuromodulation or gap junctions, glutamate assumed inhibitory, absolute rates not trusted. It does not
  use a second connectome; left and right stimulation are run separately.
- GitHub issue 11, https://github.com/philshiu/Drosophila_brain_model/issues/11 **[read]**. Right-side sugar stimulation
  recruits about 8,300 neurons against 446 on the left; traced to one GABAergic neuron (il3LN6) carrying an excitatory
  sign in the v783 connectivity file; flipping it brings the response to 377. The opener counts 1,208 GABA or glutamate
  neurons marked excitatory and 1,399 cholinergic neurons marked inhibitory, and reports an odour driving 66 % of
  Kenyon cells. Two outside commenters confirm; one reports that the runaway state also arises from other inputs with
  that neuron fixed and that literature-based sign flips only partly remove it. No maintainer reply and **no published
  fix was found**; the corrections exist only in this thread and in community forks it mentions.
- Eckstein et al. 2024, Cell, https://pubmed.ncbi.nlm.nih.gov/38729112/ **[summary]**. The transmitter classifier behind
  the signs: about 87 % correct per synapse and 94 % per neuron. Relation: a per-neuron error of a few per cent over
  139,000 neurons is the expected source of the sign errors in issue 11.
- Asis 2026, arXiv preprint 2611.09930, https://arxiv.org/abs/2611.09930 **[read: abstract; body not readable]**. Makes
  Kenyon-cell-to-output synapses plastic in a whole-brain FlyWire LIF model and reports odour-specific aversive
  learning. A search summary says it drops connections under 5 synapses and reproduces 8 of 13 Shiu benchmarks fully.
  FlyWire only. How it handles transmitter signs or the runaway state could not be established.
- Minnick et al. 2026, arXiv preprint 2610.33881, https://arxiv.org/abs/2610.33881 **[read: abstract]**. A 172,433-neuron
  spiking network from one brain-and-cord connectome with a published model's untuned parameters, alone and in a body;
  rewired controls. One connectome.
- Eon Systems, https://github.com/eonsystemspbc/fly-brain **[read: README]**. The Shiu model on FlyWire v783 across
  Brian2, Brian2CUDA, PyTorch, NEST GPU and GeNN, with Brian2 on CPU as reference. No second connectome, no mention of
  signs or runaway activity. Press coverage of an embodied demonstration was seen only as **[summary]**.
- Ye 2026, arXiv preprint 2610.38118, https://arxiv.org/abs/2610.38118 **[read: abstract]**. The male CNS (166.7k
  neurons) as an LIF network on one FPGA; an engineering paper, one connectome.
- Li, Ping, Zhang and Wang 2026, bioRxiv 2026.08.21.745055, https://sciety.org/articles/activity/10.64898/2026.08.21.745055
  **[summary; author list from a secondary source]**. A FlyWire-constrained whole-brain model fitted to calcium
  recordings of spontaneous activity, then perturbed in silico. Relation: a model fitted to recorded activity, the
  step flyalign lacks; one connectome.
- Lappalainen et al. 2024, Nature 634:1132-1140, doi 10.1038/s41586-024-07939-3, https://pmc.ncbi.nlm.nih.gov/articles/PMC11525180/
  **[read]**. 64 optic-lobe cell types with measured connectivity; 734 unknown parameters fitted by training on optic
  flow; predictions agree with recordings from 26 studies. One consensus connectome tiled across the eye; the 50-model
  ensemble varies parameters, not wiring.
- Liu 2026, arXiv preprint 2611.14508, https://arxiv.org/abs/2611.14508 **[read: abstract]**. Shows that "real wiring
  beats rewired wiring" claims in three fly circuit models depend on whether parameters are tuned on the real wiring
  and transferred, or tuned separately per wiring. Relation: flyalign transfers nothing fitted between brains except
  one scalar, which is the protocol this paper argues is the fair one to state explicitly.
- Pospisil et al. 2024, Nature 634:201-209, doi 10.1038/s41586-024-07982-0, https://pmc.ncbi.nlm.nih.gov/articles/PMC11446844/
  **[read]**. Proposes estimating causal effects between neurons from optogenetic perturbation with the connectome as
  a prior; the eigenmodes of the FlyWire weight matrix involve small groups of neurons. One connectome; variation
  between flies appears only as a reason to test a corrupted prior. Relation: the linear, wiring-based view that
  W-diff is a first-order instance of.
- Beiran and Litwin-Kumar 2025, Nature Neuroscience 28:2561-2574, doi 10.1038/s41593-025-02080-4,
  https://sciety.org/articles/activity/10.1101/2024.02.22.581667 **[journal record read; content from summary]**. Teacher
  and student networks share a connectome but not single-neuron parameters; the connectome alone leaves the dynamics
  under-determined, and recordings from a few neurons remove much of the degeneracy. Relation: the strongest
  published statement of referee objection 2 (circularity). In flyalign both brains have the same known parameters, so
  the result does not show that wiring would suffice for real brains.

## C. Variability between connectomes

- Dorkenwald et al. 2024, Nature 634:124-138, https://pubmed.ncbi.nlm.nih.gov/39358518/ **[summary]**. The FlyWire wiring
  diagram: 139,255 neurons, about 50 million synapses, one adult female.
- Schlegel et al. 2024, Nature 634:139-152, doi 10.1038/s41586-024-07686-5, https://pmc.ncbi.nlm.nih.gov/articles/PMC11446831/
  **[read]**. Annotation of FlyWire and comparison with the hemibrain. Numbers that bear on this project: edge weights
  correlate at about 0.97 between the two sides of one brain and about 0.8 between brains; 53 % of hemibrain edges are
  found in FlyWire; edges above ten synapses recur more than 90 % of the time; a technical-noise model explains about
  65 % of the edge-weight variability between hemispheres; weight differences up to about 30 % may be technical noise.
  Cell types are defined so as to be robust across brains. Relation: part of what W-diff uses as "difference between
  brains" is, by this estimate, reconstruction noise; the simulation responds to it either way, but it cannot be
  called individuality.
- Berg et al. 2026, Cell, doi 10.1016/j.cell.2026.08.015 **[journal version: summary]**; preprint bioRxiv
  10.1101/2025.10.09.680999, https://pmc.ncbi.nlm.nih.gov/articles/PMC12636603/ **[read: first part]**. The male CNS.
  The preprint reports 166,691 neurons and 11,691 types, of which 7,205 are isomorphic, 114 dimorphic, 262
  male-specific and 69 female-specific; dimorphism is concentrated in higher centres and the sensory and motor
  periphery is largely isomorphic. Counts in the Cell version differ slightly (search summary). The comparison is
  static graph analysis; no dynamical simulation in the part read. Relation: touch and taste channels lie in the
  largely isomorphic periphery, so the female-male differences this project sees are unlikely to be mainly sex.
- Bates, Phelps et al. 2026, Nature, doi 10.1038/s41586-026-10735-w **[journal version: summary]**; preprint
  https://pmc.ncbi.nlm.nih.gov/articles/PMC12324551/ **[read: first part]**. BANC, one female, brain and cord. About 26 %
  of non-optic-lobe neurons were not matched to earlier datasets, attributed partly to inter-individual variability.
  Its "influence" score is the steady state of a linear model with input-normalised synapse counts. Relation:
  "influence" is a wiring-only linear predictor of the same family as W-diff and should be named as kin.
- Stürner et al. 2025, Nature 643:158-172, https://pubmed.ncbi.nlm.nih.gov/40307549/ **[summary]**. Descending and
  ascending neurons matched across FlyWire, the female cord and the male cord, with stereotypy and dimorphism.
- Yad and Nabila 2026 (A) **[read]**. On their wiring distance, a change of synapse detector within one fly is 78-83 %
  of the smallest between-fly distance (56-115 % on other measures); left and right halves of one fly differ no more
  than random halves. Relation: referee objection 3 verbatim, and a reason to run the v630-v783 pair.
- Okuno, Woodward, Okano and Hata, eLife reviewed preprint 107990, https://elifesciences.org/reviewed-preprints/107990
  **[read via Sciety: abstract, assessment, reviews]**. Now titled "Applying functional MRI analysis techniques to
  whole-brain calcium-imaging data to investigate structural and functional relationships in Drosophila
  melanogaster". Reanalysis of the Brezovec whole-brain imaging against hemibrain and FlyWire; the correlation between
  functional and structural connectivity falls as regions get finer. The authors attribute hemibrain-FlyWire synapse
  differences to detection accuracy and say they have no direct evidence; a reviewer asked that the title not claim
  individual variability, and it was changed. eLife assessment: useful, evidence incomplete. No simulation.
- Winding et al. 2023, Science 379:eadd9330, https://pmc.ncbi.nlm.nih.gov/articles/PMC7614541 **[read]**. Larval brain,
  3,016 neurons. About 93 % of neurons have a partner on the other side; over 80 % of edges with at least 5 synapses
  and over 95 % with at least 10 are symmetric; weak edges mostly are not. Signal cascades propagate by synapse count
  without signs.
- Pedigo et al. 2023, eLife 12:e83739, https://elifesciences.org/articles/83739 **[summary]**. Treats left-right symmetry
  of the larval connectome as a statistical test and finds significant differences in connection probabilities.
- Witvliet et al. 2021, Nature 596:257, doi 10.1038/s41586-021-03778-8 **[summary]**. Eight isogenic C. elegans from
  birth to adult; connections are classed as stable, developmentally dynamic or variable. A secondary source gives
  about 43 % of connections as variable; that figure was not checked in the paper.
- Randi et al. 2023, Nature 623:406-414, https://arxiv.org/abs/2208.04790 **[read: abstract]**. Stimulating single
  neurons while imaging the whole C. elegans head: measured propagation departs from anatomy-based predictions,
  partly through extrasynaptic peptide signalling, and the measured atlas predicts spontaneous activity better than
  anatomy. Relation: the main empirical warning against reading a wiring-based prediction as a prediction for animals.
- Mi et al. 2022, ICLR, https://iclr.cc/virtual/2022/poster/6591 **[read: abstract page]**. A connectome-constrained latent
  variable model of C. elegans calcium imaging predicts withheld neurons better than an unconstrained one, and better
  with conductance-based than current-based synapses. Held-out neurons, not held-out animals or stimuli.
- Reimers et al. 2026, arXiv preprint 2609.30508, https://arxiv.org/abs/2609.30508 **[read: abstract]**. C. elegans
  connectomes of different ages and measurement methods run as reservoirs; results depend strongly on how the
  connectome was derived, and random nulls often do as well.

## D. Learned cross-individual alignment of neural activity

- Haxby et al. 2011, Neuron 72:404-416, https://pmc.ncbi.nlm.nih.gov/articles/PMC3201764/ **[read]**. Hyperalignment of
  fMRI patterns into a common space. Fitted on a movie it generalises to two category experiments (between-subject
  classification about equal to within-subject). Fitted on one category experiment it does well there and poorly on
  movie segments (17.6 % and 28.3 % against 65.8 % and 74.9 % for the movie-based model). Relation: the closest
  precedent for finding (1). The learned-map result in flyalign is this effect; what is new is the wiring alternative.
- Haxby et al. 2020, eLife 9:e56601, https://elifesciences.org/articles/56601 **[summary]**. Review: response
  hyperalignment needs rich shared stimuli; connectivity hyperalignment needs no shared stimulus.
- Guntupalli et al. 2018, PLoS Comput. Biol., https://pmc.ncbi.nlm.nih.gov/articles/PMC5922579 **[summary]**. Connectivity
  hyperalignment: aligns subjects on functional connectivity profiles.
- Chen et al. 2015, NeurIPS 28:460-468, https://papers.nips.cc/paper/5855-a-reduced-dimension-fmri-shared-response-model
  **[summary]**. The shared response model.
- Feilong et al. 2023, Imaging Neuroscience, https://pmc.ncbi.nlm.nih.gov/articles/PMC11501089 **[summary]**. Predicts an
  individual's responses to new stimuli from other people's responses after fitting individual tuning on other data.
  Relation: learned alignment can reach new stimuli when the training stimuli span the space, the condition flyalign's
  25 channels do not meet. This is why "learned translation does not generalise" must not be written.
- Kriegeskorte et al. 2008, Front. Syst. Neurosci. 2:4, doi 10.3389/neuro.06.004.2008 **[summary]**. Representational
  similarity analysis: compares representations through dissimilarity matrices without mapping units.
- Pandarinath et al. 2018, Nature Methods, https://www.nature.com/articles/s41592-018-0109-9 **[summary]**. LFADS;
  "stitching" fits one dynamical model with per-session input and output maps.
- Gallego et al. 2020, Nat. Neurosci. 23:260-270, https://pmc.ncbi.nlm.nih.gov/articles/PMC7007364 **[summary]**. CCA
  alignment of latent dynamics is stable for up to two years within an animal on a fixed task.
- Safaie et al. 2023, Nature 623:765-771, https://pmc.ncbi.nlm.nih.gov/articles/PMC10665198/ **[read]**. CCA-aligned
  latent dynamics are preserved across monkeys and across mice doing the same behaviour, and decoders transfer.
  Alignment is fitted on behaviourally matched conditions; no test of an alignment applied to conditions it was not
  fitted on is reported. Relation: the standard cross-animal result is in-distribution.
- Degenhart et al. 2020, Nat. Biomed. Eng. 4:672-685, and Karpowicz et al. 2025, Nat. Commun. 16:4662,
  https://pubmed.ncbi.nlm.nih.gov/40389429/ **[summary]**. Manifold and dynamics alignment to stabilise decoders
  across days, same animal and task.
- Dabagia, Kording and Dyer 2023, Nat. Biomed. Eng. 7:337-343, https://arxiv.org/abs/2205.08413 **[summary]**.
  Perspective on aligning latent representations across time, neurons and individuals.
- Azabou et al. 2023, NeurIPS (POYO), https://arxiv.org/abs/2310.16046 **[summary]**. A decoder pretrained across many
  sessions and animals transfers to new animals with fine-tuning.
- Zhang et al. 2024, arXiv 2407.14668, https://arxiv.org/abs/2407.14668 **[read: abstract]**. Masked modelling of
  spiking data from 48 mice; training on more animals improves generalisation to unseen animals.
- Wang et al. 2025, Nature 640:470-477, https://pmc.ncbi.nlm.nih.gov/articles/PMC11981942/ **[read]**. A core network
  trained on eight mice, frozen, with per-mouse readouts fitted from under 30 minutes of natural video, predicts
  responses to stimulus classes absent from all training. Not paired translation, and it needs activity from the new
  animal. Relation: the strongest counter-example to any broad claim that learned models fail on unseen stimuli.
- A zebrafish whole-brain model (arXiv 2510.27366, NeurIPS 2025) **[summary]** reports prediction on a held-out fish;
  nothing about unseen stimuli was found.
- Overall, from what was read: learned alignment is fitted and tested on shared conditions as a rule; out-of-set
  generalisation is reported when the training stimuli are rich (movies, natural video) and fails when they are
  narrow (Haxby 2011). No general theory of this was located.

## E. Virtual stimulation and control in connectome models

- Shiu et al. 2024 (B) **[read]** and the many ports of it activate or silence chosen neurons and read out the rest;
  that is forward prediction, not design of a stimulation pattern to reach a target state.
- Yan et al. 2017, Nature 550:519-523, https://www.nature.com/articles/nature24056 **[summary]**. Structural
  controllability of the C. elegans connectome predicts which neuron classes are needed for locomotion; confirmed by
  ablation. Uses neither weights nor signs.
- Tu et al. 2018, NeuroImage 176:83-91, https://arxiv.org/abs/1705.08261 **[summary]**. Argues that controllability
  measures from single nodes are numerically ill-posed on brain networks.
- Kim et al. 2018, Nature Physics 14:91 **[summary: citation only]**. Graph architecture and control energy in neural
  systems; which connectomes it covers was not confirmed.
- Marshel et al. 2019, Science 365:eaaw5202, and Carrillo-Reid et al. 2019, Cell 178, **[summary]**. Holographic
  stimulation of chosen cortical ensembles evokes the behaviour associated with a stimulus; a few neurons can recruit
  an ensemble through recurrent connections.
- Bashivan et al. 2019, Science 364, doi 10.1126/science.aav9436, and Walker et al. 2019, Nat. Neurosci. 22:2060-2065
  **[summary]**. Stimuli synthesised from a response model fitted to the same animal's recordings drive chosen
  neurons or populations as intended. Relation: target-pattern control works with a model learned from that animal's
  activity, the ingredient the wiring-only stimulation rung does not have.
- De, Kiani and Mazzucato 2025, arXiv 2505.24790, and OMiSO (arXiv 2507.07858) **[summary]**. Model-based and adaptive
  design of multi-site stimulation, tested in recurrent network models and with closed-loop updating.
- Randi et al. 2023 (C) **[read: abstract]**. Measured effects of single-neuron stimulation are poorly predicted by
  anatomy.
- Placing the negative result: choosing whom to stimulate from wiring alone and expecting unstimulated cells to follow
  is structure-based open-loop control with few inputs into a nonlinear network. The literature above supports
  structure-based statements about which nodes matter and model-based control when the model is fitted to the target,
  and contains explicit cautions about structure-only control. No prior test of wiring-chosen stimulation against a
  matched control in a connectome model was found, so the negative result is neither anticipated nor contradicted by
  a specific paper. This paragraph is an interpretation, not an established finding.

## Searches run

arXiv identifiers 2611.31644, 2610.29205, 2611.09930, 2610.33881; Shiu model follow-ups and male CNS; "cross-connectome"
simulation of FlyWire, male CNS, BANC, hemibrain; left-right asymmetry in connectome models; Yad head-direction
papers; the Peng and Li feeding-model title; spontaneous-activity whole-brain model; Berg et al. male CNS; Bates and
Phelps BANC; Okuno eLife 107990; Mi et al. latent variable model; Randi et al. atlas; hyperalignment and unseen
stimuli; structural connectivity fingerprints (Saygin, Osher, Tavor); Witvliet variability; Tobin 2017; Linneweber
2020; Churgin and de Bivort antennal-lobe simulation; Winding 2023; Safaie, Gallego, Dabagia, Pandarinath; POYO,
"universal translator", zebrafish model; Wang et al. 2025; model stitching and inter-animal transforms; network
control theory on connectomes (Yan, Tu, Kim); holographic ensemble stimulation; model-based stimulus design
(Bashivan, Walker); Pugliese walking circuit; GitHub side-by-side male/female LIF repositories; Beiran and
Litwin-Kumar; Eon Systems repository; Shiu-model benchmarks and ports; simulated wiring variability; The Virtual
Brain and individual connectomes; structural versus functional alignment; C. elegans multi-connectome simulation;
predicting one connectome's responses from another; sexual dimorphism and function; hemibrain-FlyWire mushroom body
models; Dorkenwald 2024; Stürner 2025; Eckstein transmitter prediction; Pedigo bilateral symmetry; cell-type
correlation of firing between connectomes; Melozzi 2019; in silico optogenetic design; shared response model;
Kriegeskorte 2008; Degenhart and Karpowicz.

## Not covered

- No citation tracking: the papers citing Shiu et al. 2024, Schlegel et al. 2024, Berg et al. and Bates et al. were not
  listed and screened; this is the most likely place for a missed overlap.
- bioRxiv full texts (the server rate-limited the fetch tool), Google Scholar, Semantic Scholar, and conference
  abstracts (Cosyne, CCN, NeurIPS and ICLR workshops, Janelia and FlyWire meetings) were not searched directly.
- The Peng and Li manuscript, the body of the Asis preprint, the Methods of Berg et al. and of Bates et al., and most
  full texts behind the Nature, Cell and eLife sites were not read; entries marked [summary] rest on search summaries.
- Many small 2026 repositories and preprints exist in this area and appear weekly; the sample above is what a search
  engine surfaced, with no guarantee of completeness, and none of them was run or had its results files inspected.
- Not searched: connectome-constrained models of zebrafish and mouse (MICrONS) beyond one paper; comparative
  connectomics across species (for example Platynereis, Ciona, other Drosophila species); theory of generalisation of
  linear maps under covariate shift; domain adaptation in machine learning; perturbation-response theory in
  recurrent networks, which is the natural formal home of W-diff.
- No quality appraisal of individual studies and no second reader.
