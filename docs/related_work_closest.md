# The three closest prior works, read in full (2026-12-02)

Purpose: check the claim in `docs/claim.md` against the three works that `docs/related_work.md` names as closest, so
that the novelty statement and the framing can be written correctly. This file reports what the sources say, with a
section, figure or table reference for each statement. It does not edit `related_work.md`; errors found there are
listed in the last section.

## How this was done, and what was not read

- Yad and Nabila, arXiv 2610.29205v2: abstract page and the arXiv HTML full text were downloaded and read directly
  (not through a summarising tool). Read in full: abstract, sections 1 to 4, reference list, supplement S2, tables
  S4 to S8 and S14, section S7. Not read cell by cell: supplementary tables S1 to S3, S9 to S13 and S15. Not opened:
  the preregistration (Zenodo 10.5281/zenodo.23382486) and the code repository (github.com/donti507/chessfly).
- Muñoz Arias, arXiv 2611.31644v1: abstract page and HTML full text downloaded and read in full, including Materials
  and methods and the reference list. Figures were read through their captions only (images not viewed). S1 Table
  (the assumption register) and S1 Video are not on arXiv and were not read; the Zenodo archive is stated to become
  public on journal publication.
- Peng and Li, github.com/ParaRose/drosophila-feeding-model-data, at commit 1c24b6c1 (release v7.1, 27 Nov 2026).
  Read in full: README, `.zenodo.json`, `docs/MN9_PORTABILITY_PROTOCOL_zh.md` (Chinese), `data/S1_Text.pdf`,
  `data/S2_Table.pdf`, `data/S4_Table.pdf`, `data/S6_Table.pdf`. Read in part: the module docstring and function list
  of each of the nine simulation scripts, and the code that defines the homolog normalisation, the density scaling,
  the three-hop baseline and the agreement statistics (`code/mn9_pre_submission_ab.py` lines 70-76, 342-435,
  1007-1038, 1343-1364; `code/mn9_v7_final_controls.py` lines 119-136; `code/mn9_portability_hardening.py` line
  2018-2019). The scripts total about 15,000 lines and were not read line by line. Of the nine result files, the
  structure and summary keys of `results/mn9_transfer_results.json` and `results/shiu_mn9_results.json` were
  inspected; the other seven were not opened. The four TSV tables were opened for their headers only. `S1_Fig.tif`
  was not viewed.
- **The Peng and Li manuscript itself was not obtained.** It is not in the repository, not in any of the four release
  archives (the v7.1 archive was listed: it holds the same files as the repository), and was not found by an arXiv
  API search on title and author, a Zenodo API search on the title, or two web searches. Everything below about that
  work comes from the supplements, the protocol, the code and the result files. What the main text argues, how it
  frames its claim, and its main figures are unknown.

## Do the identifiers resolve?

- arXiv 2610.29205 exists and is the work described: "Reconstruction differences rival individual differences in the
  fly compass connectome and break trained circuit models", Md Ali Ashraf Yad and Nazifa Tabassum Nabila, cs.NE,
  v1 21 Oct 2026, v2 26 Oct 2026 (abstract page).
- arXiv 2611.31644 exists and is the work described: "The cyborg fly: reflexes survive engineered actuators,
  coordination needs stand-ins", sole author Mauricio Muñoz Arias, physics.bio-ph, v1 23 Nov 2026, stated as
  submitted to PLOS Computational Biology (abstract page). It is a preprint, not a published paper.
- The repository exists at the URL given in `related_work.md`. Authors are Zihao Peng and Zhuoye Li (README line 3;
  `.zenodo.json`). Created 27 Nov 2026, seven commits on that day, no stars or forks, MIT licence. It is unreviewed.
  The "reviewer controls" it mentions answer a review file named `XIAOKE_OPUS55_REVIEW_20261124.md` in the protocol;
  nothing indicates journal peer review.

None of the three is misidentified.

---

## 1. Yad and Nabila, arXiv 2610.29205v2

**Connectomes and data.** The head-direction (compass) circuit only: EPG, PEG, PEN, Delta7 and ER1-6 neurons, 409 to
434 neurons and 15,440 to 28,942 connections per version, at least three synapses per pair (Sec. 2.1, Table 1,
Sec. 4.1). Nine versions: four flies (male CNS v1.0, hemibrain v1.2.1, FlyWire FAFB v783, BANC v888) and five
same-fly variants: male CNS from neuPrint instead of Codex, male CNS v0.9, FlyWire without the Codex filter,
FlyWire with the Buhmann synapse detector instead of the Princeton synapses, BANC v626 (Sec. 2.1, Table 1). Also
recorded activity: E-PG calcium imaging from 15 flies, DANDI 000289 (Sec. 2.6, 4.7). FlyWire v630 is not used.

**Model.** A discrete-time rate network, ReLU units, weights equal to sign times a trainable gain times a scale
kappa times the synapse count, with kappa set so that the signed count matrix has spectral radius 0.9; gains are
one per neuron or one per cell type and are trained by backpropagation (Sec. 4.4, Eq. 2). Signs are assigned by
cell type: Delta7 and ER inhibitory, the rest excitatory (Sec. 4.1). No spiking model, no whole brain.

**What is predicted or transferred, and how it is evaluated.** Nothing is predicted about one connectome's activity
from another's. Networks are trained on one wiring to hold a cued heading for 40 steps; the trained parameters
(gains, cue weights, biases, readout) are then carried to another wiring through one-to-one neuron maps inferred
from wiring, and the network is tested there without retraining, using the target's own counts, signs and kappa
(Sec. 2.4, 4.2, 4.5). The measure is heading error in degrees on test headings, chance 90 (Sec. 4.4). There is one
task; there are no held-out stimuli in the sense of unseen stimulus channels. "Held-out" here means a wiring the
network was not trained on. All model activity is simulated. The recorded data are used only to describe drift of
the real compass and are not compared with the models (Sec. 2.6; deviation 8 in Sec. 4.9).

**Baselines and controls.** Own-wiring error; chance; mapping a network onto its own wiring through the same
matching procedure; a best uniform rescaling of all target weights in the range 0.8 to 1.2, chosen on validation
headings; refitting one gain offset per target cell type (about 30 numbers) on the task; training with noise at
four levels (Sec. 2.4, 2.5, 4.5). For the wiring distances: the same fly through two filtering pipelines, random
removal of 10 % of connections, left against right halves against random halves (Sec. 2.2, 4.3).

**Headline numbers.**
- Wiring-map distance: two synapse detectors on FlyWire 0.084 and 0.090; between flies 0.108 to 0.212; so the
  detector distances are 78 to 83 % of the smallest between-fly distance, and 56 to 115 % on three other measures
  (Sec. 2.2, Tables S4, S8). Proofreading: male CNS v0.9 against v1.0 is 0.000; BANC v626 against v888 is 0.104
  (Sec. 2.2). Filtering: 0.022 to 0.038 (Sec. 2.2).
- Left against right halves of one fly: 0.060 against 0.068 for random halves in the male CNS, 0.100 against 0.111
  in BANC; the authors detect no bilateral asymmetry at this resolution (Sec. 2.2, Table S4).
- Trained networks: own-wiring error 0.3 to 1.6 degrees; scaling all weights by 1 % raises error to 10.3 to 27.9
  degrees (Sec. 2.3, Fig. 3D). Networks tested on the neuPrint version of their own fly reach 13 to 74 degrees
  (Sec. 2.3).
- Transplants between flies: median error 82 to 92 degrees per ordered pair; 101 of 108 above 80 degrees
  (Sec. 2.4, Fig. 4A). Best uniform rescaling: median 87 to 83 degrees (Sec. 2.4).
- Refitting about 30 cell-type gains (networks trained with noise level 0.5; not preregistered): filtering variants
  of the same fly 45 to 8 degrees, different synapse detector 83 to 61, different fly 88 to 57; error after
  refitting rises with wiring distance, Spearman 0.67, p = 0.001 over 20 ordered pairs (Sec. 2.5, Fig. 5).
- Preregistered hypotheses: H1 (fragile transfer) and H2 supported, H3 (failure grows with distance) not supported
  because every transplant was at chance, H4 supported, H5 not carried out (Sec. 2.4, Table S14).

**What the authors claim.** That in this circuit a change of synapse detector within one fly moves the wiring more
than half as far as the smallest change of fly; that trained models are finely tuned ring attractors that break
under either kind of difference; and that models should name the reconstruction they were built on and be tested
across reconstructions (abstract, Sec. 3.1, 3.5, 3.8). They state explicitly that the transplant failure does not
show that the circuits of different flies are incompatible; it follows from the fragility of the trained solution
(Sec. 3.2), and zero-shot failure was expected (Sec. 2.4). They also state that the between-fly distances mix
biology and pipeline, so they are not purely reconstruction either (Sec. 3.1, 3.6).

**Overlap with our claim.** Several connectomes of the same circuit in one model class, neurons matched across
connectomes from wiring, and the question of what carries over. Their uniform rescaling that barely helps is the
counterpart of a stimulus-independent correction. Their refit of cell-type gains on target-side task data is a
learned correction that needs data from the target; it repairs small wiring differences and not large ones.

**In our claim and not in theirs.** Translation of activity between two connectome models; evaluation on stimulus
channels not used for fitting; maps learned from paired activity; a correction computed from the difference of two
wiring diagrams and compared with learned maps; a whole-brain spiking model with sensory input; a test across
model classes.

**Pre-empts or contradicts.** Neither. It supplies referee objection 3, with limits the authors state themselves:
one circuit of about 430 neurons, the detector effect measured in one fly with the older detector as the
alternative, the proofreading effect in one fly (Sec. 2.2, 3.6). Two points bear on our plans and wording:
1. The reconstruction step they find large is the synapse detector, tested as Princeton against Buhmann synapses
   on FlyWire v783. A change of proofreading release was zero in one fly and near the smallest between-fly distance
   in another (Sec. 2.2). A FlyWire v630 against v783 pair is a change of proofreading release, so it would not
   test the step this paper identifies as the large one. This is an inference from the paper, which does not
   discuss v630; which synapse table the public v630 and v783 connectivity files use should be confirmed before
   this is written anywhere.
2. Left and right halves differed no more than random halves in this circuit (Sec. 2.2). Our left-against-right
   result should therefore be described as translation between two halves, not as evidence about bilateral
   asymmetry.

**Cite it for.** Reconstruction choices, the synapse detector above all, change a circuit's wiring by an amount
comparable to the smallest difference between flies, in the compass circuit; the recommendation to name dataset,
version, synapse table and threshold; the finding that trained parameters do not carry between connectomes because
the trained solutions are finely tuned. Do not cite it as showing that connectomes are functionally incompatible,
and do not cite it for anything about FlyWire v630.

---

## 2. Muñoz Arias, arXiv 2611.31644v1

**Connectomes and data.** BANC v888 (female, brain and nerve cord; 155,858 neurons, 41.8 million synapses; synapse
release v3, Harvard Dataverse version 3.0) and the male CNS v1.0 (166,700 neurons, 124 million synapses) (Results
"A closed loop around two whole nervous systems"; Methods "Connectomes"). FlyWire appears once, to check the solver
against the published MN9 response to sugar: 66.5 against 67.0 Hz at 100 Hz input (same Results section). No
recorded neural activity; comparisons with flies are with published behavioural or physiological values.

**Model.** The leaky integrate-and-fire model of Shiu et al. with its parameters; weight equals synapse count times
one weight per dataset, 0.275 mV for BANC and 0.18 mV for the male CNS, each chosen as the largest value at which
the response to sugar stayed selective (Methods "Neuron model"). The sign rule is the paper's own: inhibitory if more than half of a
neuron's presynaptic sites are predicted GABA or glutamate, otherwise excitatory, including neurons with no
prediction (Methods "Sign rule"). Labelled edits: one sign fix (APL) and removal of the chemical outputs of
excitatory antennal-lobe local neurons, 36,261 connections in BANC; without them odour input started self-sustained
activity in about 7,900 BANC neurons; a second sign fix (PSI) for escape and flight in BANC (Methods "Labelled
network edits"). A rate model after Pugliese et al. is used for the leg rhythm, the flyvis network for the optic
lobe, and MuJoCo bodies for walking and flight (Methods "Leg rhythm", "Sensors", "Walking stand-in", "Flight").

**What is predicted, and how it is evaluated.** No activity is predicted or translated between the two connectomes.
Each connectome is run on the same set of stimuli and tasks (labellar sugar, imposed joint movement, leg rhythm,
visual drum, looming, antennal touch, odour, flight commands), and each result is compared with that connectome's
own null networks at five levels of shuffling, five networks per level in most tests (Results "What the wiring
produces", Fig. 1D, Fig. 2; Methods "Null networks and controls"). The two animals are then compared in a table of
outcomes marked present, partial or absent: six rows the same, ten different (Fig. 6A). There is no correlation of
neuron or cell-type activity between the two, no matching of neurons between them, and no held-out stimuli or
held-out animals. All activity is simulated.

**Baselines.** Null networks R0, R1, R2, R2seg and W; a sham actuator swap; the stand-in controller without the
network; open-loop replay; a rebuild of a published closed loop (Minnick et al.) with its odour rule switched off
or its valence fixed (Results "A published closed loop, rebuilt", Fig. 7; Methods "Null networks and controls").

**Headline numbers.** Sugar on the labellum drove MN9 in both: 20.1 Hz in BANC and 51.0 Hz in the male CNS at 200
Hz input, silent under R0 and R1, kept under R2 (Results "What the wiring produces, and what depends on it",
paragraph on feeding; Fig. 2B). The resistance reflex survived 20 of
20 actuator settings in the male CNS and 19 of 20 in BANC (Results "Engineered actuators", Fig. 3B). Coordinated
walking and flight stability did not emerge (Results, Discussion). Between the animals: haltere afferents drove the
power motor neurons at about 30 Hz in the male CNS and at 0.5 to 3.3 Hz in BANC, and the excitatory two-step paths
were 4 to 20 times stronger per afferent in the male CNS, 5.2 times pooled (Results "Two animals, specific
differences", Fig. 6B). Some differences are attributed to data gaps, for example BANC's largely untyped left eye
and optic lobe (Results "Senses in the loop, and the whole fly", paragraph on vision).

**What the author claims.** An embodied whole-CNS connectome gives reflexes, rhythms and command signals but not
coordination; stand-in controllers can make wiring look necessary (abstract, Discussion). On the two animals: the
author says the comparison is not a test of sex differences, because one animal of each sex cannot separate sex
from individual variation or from reconstruction differences, and uses it as a robustness check; Yad and Nabila is
cited for the size of reconstruction differences (Discussion "Two animals", ref. 22).

**Overlap with our claim.** Two connectome datasets in the same spiking model with one weight per dataset, the same
stimuli on both, and differences in response traced to differences in wiring. That last point is a qualitative,
case-by-case version of the idea behind our wiring correction.

**In our claim and not in theirs.** Any quantitative comparison of activity between the two connectomes; any map
between them, learned or derived from wiring; held-out stimuli; a wiring-only calibration rule (theirs is an
activity criterion).

**Pre-empts or contradicts.** Neither. Three facts are relevant to our text:
1. Its male CNS weight, 0.18 mV by an activity criterion, differs from our wiring-only 0.154 mV; `claim.md` already
   records this.
2. It is an independent report that BANC enters self-sustained activity (about 7,900 neurons, under odour input,
   at 0.275 mV) unless transmitter signs and one pathway are edited (Methods "Labelled network edits"). This is the
   same kind of problem as in `docs/threeanimal_results.md`, met with a different fix.
3. It uses a different sign rule and different edits from ours, so "the same LIF model" holds for the neuron
   equations and not for the network that is simulated.

**Cite it for.** Two whole-CNS connectomes in the Shiu neuron model with per-dataset weights; the explicit statement
that one animal per sex cannot separate sex, individual and reconstruction; an independent report of runaway
activity in BANC; examples of response differences between datasets traced to path strength. Cite it as a preprint.

---

## 3. Peng and Li, repository (manuscript not obtained)

Everything here is from the supplements, protocol, code and result files; see the list at the top for what was read.

**Connectomes and data.** FlyWire v630 and v783, BANC v888, male CNS v1.0 (README "Simulation results"; module
docstrings of the four benchmark scripts). Whole brain or whole CNS graphs, not a subcircuit. Behavioural labels
from flies: proboscis extension on optogenetic activation of 106 cell types of the subesophageal zone, 14 positive
and 92 negative, taken from the supplementary tables of Shiu et al. 2024; all labels are from female flies
(`S1_Text.pdf` Part A items 1 and 3; `code/shiu_mn9_benchmark.py` docstring). A second task uses 11 cell types and
water-evoked responses under silencing (same docstring). No recorded neural activity.

**Model.** The Shiu et al. leaky integrate-and-fire model, reimplemented and checked against Brian2
(`code/shiu_mn9_benchmark.py` docstring). The weight per synapse differs by dataset and by "calibration regime";
many regimes are compared (`S2_Table.pdf` S2A):
- FlyWire v783: 0.275 mV.
- BANC: 0.275 mV unchanged; 0.6904 mV, set from the ratio of input synapses onto MN9 in the two datasets (the
  primary setting); 0.42 mV from a sugar-response anchor.
- Male CNS: 0.2683 mV from the intact left MN9 (primary); 0.4929 mV from both MN9 (failed their quality check
  because the right MN9 is truncated: 556 against 6,012 synapses, `code/mn9_malecns_benchmark.py` docstring);
  0.1594 mV from the median ratio of input synapses per neuron over matched central-brain cell types (1.7253;
  `S2_Table.pdf` S2E; `code/mn9_pre_submission_ab.py` line 74); about 0.19 to 0.20 mV from a sugar anchor.
- "Homolog normalisation": every neuron of the target connectome that has a match in FlyWire v783 (a reviewed
  one-to-one match or a shared cell type) has all its incoming weights multiplied by the ratio of the matched
  FlyWire neuron's input synapse count to its own, clipped to the range 0.1 to 10; unmatched neurons get the density
  scale (`code/mn9_pre_submission_ab.py` lines 1031-1038 and 1346-1361). Coverage 34.7 to 79.7 % of BANC neurons
  and 83.6 % of male CNS neurons (`S2_Table.pdf` S2A).
- Two transmitter-sign schemes for the male CNS, `consensus_nt` and `predicted_nt` (`S1_Text.pdf` Part A, Test A).

**What is predicted, and how it is evaluated.** For each connectome, each of the 106 cell types is driven in turn
at 20 to 200 Hz and the firing rate of the motor neuron MN9 is read out; the 106 rates are scored against the
behavioural labels by area under the precision-recall curve (`S1_Text.pdf` Part A item 1). The two co-primary
endpoints are that score at 50 Hz on all 106 types and on the 95 types not published before Shiu et al. 2024
(same place). "Transfer" means running the model, built and calibrated on one connectome without fitting to
behaviour, on another connectome; it does not mean translating activity. Secondary: the Spearman correlation and
Cohen's kappa between a target connectome's 106 MN9 rates and FlyWire v783's at the same drive
(`code/mn9_pre_submission_ab.py` lines 381-393; last column of S2A). That agreement measure is on one readout
neuron, not on population activity. The stimuli are the same 106 in every connectome; there are no stimuli held
out from a fitted map, because no map is fitted. Activity is simulated; the labels are recorded behaviour.

**Baselines.** Degree-preserving rewired graphs, with and without the inputs to MN9 kept, at fixed and at
gain-adjusted weights (`S2_Table.pdf` S2G; `S4_Table.pdf` S4A). Static scores computed from wiring alone: shortest
paths, one-hop, signed and unsigned two-hop, and a three-hop rectified cascade (`code/mn9_v7_final_controls.py`
lines 132-136; `S2_Table.pdf` S2C). For the homolog normalisation: shuffled matches, leaving out the benchmark
neurons, a two-scale control, and normalising the male CNS to BANC instead of FlyWire (`S2_Table.pdf` S2B).

**Headline numbers** (50 Hz, all 106 types, unless stated).
- Score against behaviour: FlyWire v783 0.7215; BANC primary 0.5394; male CNS primary 0.4606; chance 0.1321. On
  the 95 previously unpublished types: 0.5211, 0.1149, 0.0816; chance 0.0421 (`S1_Text.pdf` Part A; S2A).
- FlyWire v630 against v783: the 106 MN9 rates correlate at Pearson 0.9999, mean absolute difference 0.03 Hz,
  largest difference 0.93 Hz, no type changes between silent and active (`results/mn9_transfer_results.json`, key
  `v630_vs_v783_task1_comparison`); the score against behaviour is 0.7215 in both (that file and
  `results/shiu_mn9_results.json`).
- Agreement of MN9 rates with FlyWire v783 (Spearman): BANC unchanged weight 0.41, primary 0.59, homolog
  normalisation 0.64 to 0.69; male CNS primary 0.60, density scale 0.74, homolog normalisation 0.83, homolog
  normalisation with `predicted_nt` 0.89 (S2A).
- Male CNS with homolog normalisation and `predicted_nt`: score against behaviour 0.7215, equal to FlyWire's; the
  equivalence test at a margin of 0.05 gives p = 0.0082 on the mean of both MN9 and p = 0.0508 on the intact left
  MN9 (S2A). With shuffled matches the score is 0.40 to 0.72 over five seeds, mean 0.56, and the agreement with
  FlyWire 0.77 (S2B). Changing only the sign scheme, at fixed weight, moves the score from 0.46 to 0.65 (S2A).
- Wiring-only scores against the simulation: the three-hop cascade reaches 0.68 in all three connectomes at one
  shared setting; the simulation is not significantly better in FlyWire (difference +0.04, p = 0.65) or the male
  CNS (+0.04, p = 0.59), and is worse in BANC (difference -0.09, p = 0.0002) (S2C). Against the two-hop score the
  simulation is better in FlyWire (p = 0.011, q = 0.029) and not in BANC or the male CNS (`S4_Table.pdf` S4A).
- Input synapses per matched neuron, target over FlyWire v783, central brain: BANC median 0.45; male CNS median
  1.7253, geometric mean 1.7927 (S2E).
- Sensory neuron counts differ: water-receptor neurons of type LB3a are 8 right and 9 left in the male CNS against
  44 in FlyWire v783 (S2D).

**What the authors claim.** Not known beyond the title and the protocol, since the manuscript was not obtained. The
protocol states the question as which predictions of a model built on one connectome persist on independently
reconstructed animals and which checks are needed before transfer, and it tells the authors to avoid attributing
differences to sex or imaging method because each is represented by one animal (`S1_Text.pdf` Part A items 1 and
3). The Chinese original adds the wording to use instead: three independent connectome reconstructions, two female
by serial-section TEM and one male by FIB-SEM (`docs/MN9_PORTABILITY_PROTOCOL_zh.md` section 1 item 3; my
translation). The
supplement states that the protocol was timestamped after the baseline simulations on all three connectomes had
been inspected and that all calibration and control analyses, including the homolog normalisation, are exploratory
(`S1_Text.pdf` Part A, provenance record).

**Overlap with our claim.** This is the largest overlap of the three, in four places.
1. A correction computed from two wiring diagrams. The homolog normalisation uses matched neurons and their synapse
   counts in two connectomes, and no activity, to change the target model; it raises the agreement between the two
   models' responses (0.60 to 0.89 for the male CNS at one readout neuron).
2. A wiring-only scalar for the male CNS. Their density scale is 0.275 / 1.7253 = 0.1594 mV; our rule gives 0.275 x
   0.558 = 0.154 mV, and 1 / 0.558 = 1.79 against their median 1.7253 and geometric mean 1.7927 (S2E). The two
   were derived independently and differ by about 4 % in the resulting weight. Their ratio is over matched
   central-brain cell types, per neuron; the definition behind our 0.558 should be set beside theirs before the
   agreement is cited.
3. Wiring-only predictors set against the simulation, on the same touch-and-taste region of the brain as our 25
   channels.
4. The reconstruction-only pair FlyWire v630 against v783, which is item 7 of our list of missing work.

**In our claim and not in theirs** (as far as the files read show). Translation of activity from one connectome
model to the other without changing either model; population patterns over about 2,000 units instead of one motor
neuron; stimulus channels held out from fitting; any map learned from paired activity, and so any comparison of
learned against wiring-derived translation; translation between the two halves of one brain; a model-class test.
Their correction equalises each neuron's total input between datasets, a difference of size; our claim is about
stimulus-specific differences of pattern. In theirs and not in ours: evaluation against recorded behaviour.

**Pre-empts or contradicts.** It does not pre-empt the comparison that is our claim. It does pre-empt three smaller
things, and raises two cautions:
1. A wiring-derived correction between connectome models is not new as an idea. Their homolog normalisation and
   density scale are earlier public instances (27 Nov 2026).
2. For FlyWire v630 against v783 they already report near-identical responses at MN9. Our planned pair is likely
   to show the same, and by the argument under work 1 it would bound proofreading-release differences only.
3. Running the Shiu model on FlyWire, BANC and the male CNS with cross-dataset neuron matching has been done.
4. Caution: in their hands the male CNS results depend strongly on the transmitter-sign scheme and on a truncated
   right MN9. A reader of their work will ask which male transmitter column and which neuron status filter we used.
5. Caution: shuffled matches recover much of their gain in agreement (0.77 against 0.89; S2B), so part of the
   effect of their correction is normalisation as such and not the specific matching. A referee may ask us for the
   same control on our wiring correction (cell-type matches shuffled between the two datasets). Whether to run it
   is a decision for the project owner; if it is run it needs a frozen plan first.

**Cite it for.** An unreviewed repository, to be cited as such and re-checked for a manuscript before submission:
homolog-matched input normalisation as a related wiring-derived correction; an independent wiring-only male CNS
scale that agrees with ours; the v630 against v783 comparison; few-hop wiring scores that match the simulation in
predicting behaviour; the wording "independent connectome reconstructions" with the confounds listed.

---

## What should change in how the claim is worded

1. **Novelty sentence.** After full reading, the statement in `claim.md` still stands in its narrow form: none of
   the three translates activity between connectome models, tests on stimuli held out from fitting, or sets learned
   maps against a wiring-derived correction. It should be written in that narrow form. Do not write that a
   correction derived from two wiring diagrams is new: Peng and Li's homolog normalisation is one. A sentence that
   fits what was read: "Earlier work rescales one connectome model using synapse counts of matched neurons in
   another (Peng and Li, repository) and compares connectome models at the level of outcomes (Muñoz Arias) or of
   transferred parameters (Yad and Nabila); we found none that predicts one model's stimulus-specific activity from
   the other's, or that compares such a prediction with maps learned from paired activity."
2. **Objection 3 and item 7.** `claim.md` says the FlyWire v630 against v783 pair "would bound" the reconstruction
   objection. From works 1 and 3 it would bound proofreading-release differences only, and Peng and Li already find
   v630 and v783 nearly identical at one readout. The reconstruction step Yad and Nabila find large is the synapse
   detector. If a reconstruction-only pair is run, a pair of synapse tables on one FlyWire release is the one that
   answers their objection. This changes a planned experiment, so it is a decision for the project owner.
3. **"Individuals" and "brains".** Both Muñoz Arias (Discussion "Two animals") and the Peng and Li protocol (item 3)
   state in their own words that one animal per dataset cannot separate individual, sex and reconstruction. This
   supports the rewording already proposed in `related_work.md` ("connectome datasets" or "reconstructed brains").
4. **Left against right.** Say "the two halves of each", as the claim does now, and do not call the difference an
   asymmetry; Yad and Nabila find halves no more different than random halves in their circuit.
5. **"The same whole-brain model".** All three works show that the simulated network depends on choices beyond the
   neuron equations: weight per dataset (0.154, 0.1594, 0.18, 0.19 to 0.20 and 0.2683 mV have all been used for
   the male CNS), sign scheme, and edits against runaway activity. The claim sentence should name the calibration
   rule and the sign rule as conditions, next to the metric.
6. **Citing Yad and Nabila.** Cite the size of reconstruction differences with its scope (one circuit, detector
   effect in one fly). Do not describe their transfer failure as the opposite of our result: they attribute it to
   finely tuned trained solutions that also fail on a re-filtered copy of the same fly (Sec. 2.3, 3.2).
7. **Citing Muñoz Arias.** "Preprint", not "published".

## Errors and omissions in `related_work.md` for these three works

Yad and Nabila
- No factual error found in the entry in section A(i) or in section C; the numbers there match Sec. 2.2, 2.4 and 2.5.
- Omission: the refit figures (about 8 degrees for filtering variants, about 57 for different flies) come from
  networks trained with noise level 0.5 in an analysis that was not preregistered (Sec. 2.5).
- Omission: the paper does contain recorded activity (E-PG imaging, Sec. 2.6), though it is not compared with the
  models.
- "No wiring-only correction is tried" needs one qualification: each target wiring is rescaled to spectral radius
  0.9 from its own counts, which is a wiring-derived global normalisation built into the model (Sec. 4.4, 4.5). No
  correction computed from the difference between two wirings is tried.
- "The same question at circuit scale with the opposite emphasis" overstates the contrast; see point 6 above.
- Section C says the paper is "a reason to run the v630-v783 pair". The paper gives a reason to run a
  synapse-detector pair; see point 2 above.

Muñoz Arias
- "This is the nearest published two-connectome LIF study": it is an arXiv preprint submitted to a journal, not
  published. It also cites another study that ran both whole-CNS connectomes with graded null networks (Amandeep,
  Zenodo 10.5281/zenodo.23881805; Introduction and Discussion, ref. 11), which `related_work.md` does not list and
  which was not read here. So "nearest" is not established either.
- "It uses BANC and the male CNS, not FlyWire": correct for the experiments; FlyWire is used once to validate the
  solver.
- Omissions that matter for us: the sign rule and network edits differ from Shiu's, and BANC shows self-sustained
  activity without the edits (Methods "Sign rule", "Labelled network edits").
- The other statements in the entry (outcome table, haltere pathway, the author's statement on sex, individual and
  reconstruction, the two weights and how they were chosen) match the source.

Peng and Li
- "a homolog mapping for BANC": the homolog step is not only a mapping and not only for BANC. It is a per-neuron
  rescaling of input weights from matched-neuron synapse counts, applied to BANC and to the male CNS.
- "three-hop threshold-linear baselines": there are one-hop, two-hop and three-hop static scores and shortest-path
  scores.
- "motor-neuron readouts": the scored readout is one motor neuron type, MN9; 17 other motor neuron types are read
  out for a single stimulated cell type only (`S2_Table.pdf` S2F).
- The entry's reading that the work "concerns one circuit's motor readouts, not translation of brain-wide activity
  on held-out stimuli" is now confirmed from the supplements and code, with the caveat that the manuscript text is
  still unread.
- Not stated in the entry, and the main finding of this check: the repository contains a wiring-derived
  cross-connectome correction, an agreement measure between connectome models, a v630 against v783 comparison, and
  a wiring-only male CNS scale that matches ours. Item 1 of "What this means for the claim" in `related_work.md`
  remains true as worded, but item 4 undersells the overlap.

## Leads met while reading, not followed up

- Amandeep, "Hierarchy of wiring specificity, parallel descending-neuron screens and dimorphic circuit organization
  in whole-CNS Drosophila connectome simulations", Zenodo 10.5281/zenodo.23881805: both whole-CNS connectomes in a
  walking body, per Muñoz Arias (ref. 11). Not read. The title mentions dimorphic organisation, so it should be
  checked for a quantitative comparison between the two.
- Biswas, Stanoev, Romani and Fitzgerald, bioRxiv 2024.11.01.621596: per Yad and Nabila (Sec. 1, 3.3), each of the
  four compass connectomes mapped to a ring attractor by rescaling a few cell types. Not read.
- Pugliese et al. is cited by Muñoz Arias as Nature 2026, doi 10.1038/s41586-026-11195-y, and described as finding
  the walking pattern generator in four datasets (Introduction, ref. 3); `related_work.md` lists only the bioRxiv
  version from a summary. Not checked.
