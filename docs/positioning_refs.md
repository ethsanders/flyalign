# Positioning references (stream E, 2026-12-09)

Purpose: full, checked references for the literature the cold review of 2026-12-09 asks the paper to discuss
(section "Positioning and missing literature"), plus recent (2024-2026) work on comparing simulations across fly
connectomes or reducing the Shiu et al. model. For each: what it shows, and how it bears on the paper.

How checked. Bibliographic details (authors, year, title, journal, volume, issue, pages or article number, DOI) were
taken from the Crossref record of each DOI (api.crossref.org) and cross-checked against the PubMed record (NCBI
E-utilities esummary). The one-sentence summaries rest on the PubMed abstract (efetch) unless stated; full texts were
not read for this file. arXiv preprints were checked on their arXiv abstract pages. PMC, Europe PMC and bioRxiv were
not used. Nothing was downloaded to this PC.

Status key: **verified** = Crossref and PubMed agree on every field given; **abstract** = summary from the abstract
only; notes say where a claim rests on more than the abstract.

## A. Literature the reviewer lists

### Rate and mean-field reductions of spiking networks

1. Wilson, H. R. & Cowan, J. D. Excitatory and inhibitory interactions in localized populations of model neurons.
   *Biophys. J.* **12**(1), 1–24 (1972). https://doi.org/10.1016/S0006-3495(72)86068-5 — verified.
   *Shows:* coupled rate equations for excitatory and inhibitory populations, with their steady states, hysteresis and
   oscillations. *Bears on the paper:* the reduction is a Wilson-Cowan-type rate model with one population per cell
   type (and no separate E/I pooling); citing it places "cell-type rate model of a spiking network" in its lineage.
   (Content from standard knowledge of the paper; PubMed has no abstract for it.)

2. Brunel, N. Dynamics of sparsely connected networks of excitatory and inhibitory spiking neurons.
   *J. Comput. Neurosci.* **8**(3), 183–208 (2000). https://doi.org/10.1023/A:1008925309027 — verified.
   *Shows:* a Fokker-Planck mean-field theory of sparse random E/I networks of leaky integrate-and-fire neurons, with
   a phase diagram of asynchronous and synchronous, regular and irregular states. *Bears on the paper:* the Shiu et
   al. model is a sparse LIF network with zero baseline rate driven by Poisson input; Brunel's theory is the standard
   account of when a population-averaged rate description of such a network is valid, and of the states (including
   runaway excitation, the paper's "ignition") where it fails.

3. Trousdale, J., Hu, Y., Shea-Brown, E. & Josić, K. Impact of network structure and cellular response on spike time
   correlations. *PLoS Comput. Biol.* **8**(3), e1002408 (2012). https://doi.org/10.1371/journal.pcbi.1002408 —
   verified, abstract.
   *Shows:* linear-response theory for recurrent networks of integrate-and-fire cells of arbitrary architecture gives
   cross-correlations as a series in powers of the connectivity matrix (sums over paths), and these depend strongly on
   each neuron's operating point (input mean and variance) even at fixed connectivity. *Bears on the paper:* the
   reduction's prediction of a target's response from its wiring is the first-order (mean-rate) analogue of this
   path expansion; the operating-point dependence is the reason the reduction needs a fitted transfer function and
   why weight calibration matters (sections on calibration and M4c of the review).

4. Grytskyy, D., Tetzlaff, T., Diesmann, M. & Helias, M. A unified view on weakly correlated recurrent networks.
   *Front. Comput. Neurosci.* **7**, 131 (2013). https://doi.org/10.3389/fncom.2013.00131 — verified (Crossref lists
   no article number; PubMed gives 131, consistent with the DOI), abstract.
   *Shows:* binary, LIF and Hawkes-process networks in the irregular regime map, under linearisation, onto two classes
   of linear rate models (Ornstein-Uhlenbeck as a special case), so results transfer between neuron models.
   *Bears on the paper:* supports the paper's finding that the reduction transfers across neuron-model classes
   (model-class study): in the weakly correlated regime different spiking models share one linear rate description,
   so transfer across model class is expected and is not by itself evidence about fly brains.

### Threshold-linear and rectified rate networks

5. Hahnloser, R. H. R., Sarpeshkar, R., Mahowald, M. A., Douglas, R. J. & Seung, H. S. Digital selection and analogue
   amplification coexist in a cortex-inspired silicon circuit. *Nature* **405**(6789), 947–951 (2000).
   https://doi.org/10.1038/35016072 — verified.
   *Shows:* a recurrent network of threshold-linear units can both select a winning subset of active units
   (multistability, "digital") and amplify inputs linearly within that subset ("analogue"); which units are above
   threshold decides the effective linear system. *Bears on the paper:* the finding that rectification matters (R2:
   linear versions of the reduction do worse) is expected in this regime: in a sparse, mostly silent network the
   active set, fixed by the threshold, carries much of the stimulus-specific information. Frame R2 this way, as the
   reviewer asks.

6. Ahmadian, Y., Rubin, D. B. & Miller, K. D. Analysis of the stabilized supralinear network. *Neural Comput.*
   **25**(8), 1994–2037 (2013). https://doi.org/10.1162/NECO_a_00472 — verified, abstract.
   *Shows:* E/I rate networks with power-law input-output functions (power greater than 1) sum weak inputs
   supralinearly and, once feedback inhibition stabilises them dynamically, strong inputs sublinearly.
   *Bears on the paper:* note for the authors: this is a **supralinear (power-law)** network, not a threshold-linear
   one, so it should be cited as the reference for how the shape of the single-unit nonlinearity changes network-level
   summation (relevant to the mixtures of two or three channels and to the fitted transfer function), not as a
   threshold-linear reference. The reviewer groups it with Hahnloser et al.; the paper should not repeat that
   grouping.

### Connectome-constrained modelling and its limits

7. Litwin-Kumar, A. & Turaga, S. C. Constraining computational models using electron microscopy wiring diagrams.
   *Curr. Opin. Neurobiol.* **58**, 94–100 (2019). https://doi.org/10.1016/j.conb.2019.07.007 — verified, abstract.
   (The DOI suffix is .07.007; a search for .07.011 returns nothing.)
   *Shows:* a review of approaches for building models whose wiring is fixed by a connectome, what they have shown,
   and what remains unconstrained (single-neuron and synaptic parameters). *Bears on the paper:* the general framing
   for the paper's limitation that both connectomes share one neuron model and one parameter set; together with
   Beiran and Litwin-Kumar 2025 (already cited) it says what a connectome can and cannot fix.

8. Kakaria, K. S. & de Bivort, B. L. Ring attractor dynamics emerge from a spiking model of the entire protocerebral
   bridge. *Front. Behav. Neurosci.* **11**, 8 (2017). https://doi.org/10.3389/fnbeh.2017.00008 — verified, abstract.
   *Shows:* a leaky integrate-and-fire model of the protocerebral bridge-ellipsoid body circuit, with connectivity
   inferred from **light-microscopy** cell-type catalogues, reproduces ring-attractor behaviour seen in calcium
   imaging, over a wide range of parameters and even with non-spiking units. *Bears on the paper:* an early fly
   example in which wiring alone, at cell-type resolution, fixes qualitative dynamics robustly to parameters; the
   paper's cell-type reduction is in the same spirit. It is not an EM-connectome model; cite it as cell-type wiring.

### Comparisons across connectomes of one species

9. Eichler, K., Li, F., Litwin-Kumar, A., Park, Y., Andrade, I., Schneider-Mizell, C. M., Saumweber, T., Huser, A.,
   Eschbach, C., Gerber, B., Fetter, R. D., Truman, J. W., Priebe, C. E., Abbott, L. F., Thum, A. S., Zlatic, M. &
   Cardona, A. The complete connectome of a learning and memory centre in an insect brain. *Nature* **548**(7666),
   175–182 (2017). https://doi.org/10.1038/nature23455 — verified, abstract.
   *Shows:* the complete synaptic wiring of the larval mushroom body (both sides), with most Kenyon cells receiving
   random combinations of projection-neuron inputs and a subset receiving stereotyped single-PN input, and stereotyped
   output-neuron connections. *Bears on the paper:* the left-right comparison within one animal, which the paper uses
   as its "other side" control (section 1 of the review), has a precedent here: identified connections are
   reproducible across sides while a random component is not. That left and right were both reconstructed and
   compared comes from the paper's main text, which was not read for this file; the abstract says only "each
   mushroom body compartment".

10. Gerhard, S., Andrade, I., Fetter, R. D., Cardona, A. & Schneider-Mizell, C. M. Conserved neural circuit structure
    across *Drosophila* larval development revealed by comparative connectomics. *eLife* **6**, e29089 (2017).
    https://doi.org/10.7554/eLife.29089 — verified, abstract.
    *Shows:* nociceptive circuits reconstructed in a first- and a third-instar larva keep the same identified
    connections; a five-fold growth in size and synapse number preserves the **fraction** of each neuron's synaptic
    input from each presynaptic partner. *Bears on the paper:* the closest precedent for the paper's calibration
    choice (one scalar per connectome from mean input synapses per neuron): if input fractions are conserved while
    totals change, a per-connectome rescaling should remove most of a count difference. It also shows that
    comparisons across animals can be made at the level of identified, matched cell types.

### Alignment of neural population activity across sessions and animals

11. Gallego, J. A., Perich, M. G., Chowdhury, R. H., Solla, S. A. & Miller, L. E. Long-term stability of cortical
    population dynamics underlying consistent behavior. *Nat. Neurosci.* **23**(2), 260–270 (2020).
    https://doi.org/10.1038/s41593-019-0555-4 — verified (content from the paper's known abstract; PubMed record
    confirmed).
    *Shows:* latent dynamics of motor-cortex populations, aligned across days with canonical correlation analysis,
    stay stable for up to two years although the recorded neurons change. *Bears on the paper:* the learned maps of the
    paper are alignment methods of this family (with Safaie et al. 2023 and Haxby et al. 2011, both cited); Gallego et
    al. align with paired behaviour as the anchor, whereas the paper's finding is that wiring, not paired activity on
    other stimuli, predicts responses to new input channels.

## B. Recent work (2024-2026) on comparing simulations across fly connectomes or reducing the Shiu et al. model

Searches (web and PubMed, 2026-12-09) found **no peer-reviewed study that coarse-grains or reduces the Shiu et al.
model**, and no peer-reviewed study that runs one simulation model on two whole-brain fly connectomes and compares
activity. What exists is listed below; items already in `docs/references.md` are marked (in refs).

| Work | Status | What it shows | Bearing on the paper |
|---|---|---|---|
| Shiu, P. K. et al. A *Drosophila* computational brain model reveals sensorimotor processing. *Nature* **634**, 210–219 (2024). https://doi.org/10.1038/s41586-024-07763-9 (in refs) | read in full earlier (`docs/citation_check.md`) | The LIF model the paper reduces. | Base model. |
| Pospisil, D. A. et al. The fly connectome reveals a path to the effectome. *Nature* **634**, 201–209 (2024). https://doi.org/10.1038/s41586-024-07982-0 (in refs) | Crossref-verified earlier | Linear dynamical "effectome" from the FlyWire connectome. | Closest linear reduction of the whole fly connectome; the paper's reduction adds rectification and a fitted transfer function and is tested across connectomes. |
| Lappalainen, J. K., Tschopp, F. D., Prakhya, S., McGill, M., Nern, A., Shinomiya, K., Takemura, S.-y., Gruntman, E., Macke, J. H. & Turaga, S. C. Connectome-constrained networks predict neural activity across the fly visual system. *Nature* **634**(8036), 1132–1140 (2024). https://doi.org/10.1038/s41586-024-07939-3 (in refs) | Crossref-verified | Cell-type-level rate networks with connectome-fixed wiring, trained on a task, predict recorded visual responses. | Precedent for cell-type (not single-neuron) rate models constrained by a connectome; the paper's reduction is the same granularity. Stream B (vision) makes it directly relevant. |
| Schlegel, P., Yin, Y., Bates, A. S. et al. Whole-brain annotation and multi-connectome cell typing of *Drosophila*. *Nature* **634**(8032), 139–152 (2024). https://doi.org/10.1038/s41586-024-07686-5 (in refs) | Crossref-verified | Cross-matches cell types between FlyWire and hemibrain; quantifies how much connectivity varies between animals. | Source of the cell-type matching the paper relies on, and of a between-animal variability baseline for wiring (not activity). |
| Berg, S., Beckett, I. R., Costa, M. et al. Sexual dimorphism in the complete *Drosophila* male central nervous system connectome. *Cell* **189**(18), 5504–5526.e15 (2026). https://doi.org/10.1016/j.cell.2026.08.015 (in refs) | PubMed abstract | First synapse-level male-female brain comparison: 8,069 isomorphic, 138 dimorphic, 289 male-specific and 71 female-specific types; dimorphic types concentrate in higher centres, the sensory and motor periphery is largely isomorphic. | The anatomical counterpart of the paper's activity comparison. Should be used to say which matched types are annotated dimorphic and whether the paper's predicted differences fall on them. |
| Beiran, M. & Litwin-Kumar, A. Prediction of neural activity in connectome-constrained recurrent networks. *Nat. Neurosci.* **28**(12), 2561–2574 (2025). https://doi.org/10.1038/s41593-025-02080-4 (in refs) | Crossref-verified | A connectome often does not substantially constrain dynamics when single-neuron parameters are unknown; recordings of a few neurons remove the degeneracy. | The paper fixes the neuron model across connectomes, so it sidesteps this degeneracy by construction; say so. |
| Muñoz Arias, M. The cyborg fly ... Preprint, arXiv 2611.31644 (2026) (in refs) | marked read in refs | Runs the Shiu et al. model on more than one connectome at the level of behavioural outcomes. | The only prior cross-connectome use of this model; outcome level, not cell-type activity. |
| Yad, M. A. A. & Nabila, N. T. Reconstruction differences rival individual differences in the fly compass connectome and break trained circuit models. Preprint, arXiv 2610.29205 (2026) (in refs) | arXiv abstract | Head-direction circuit in nine connectome versions (male CNS, hemibrain, FlyWire, BANC, five variants of one fly); trained models did not transfer between connectomes, even between versions of one fly; synapse-detection differences within one fly were more than halfway to the smallest between-fly difference. | Independent support for the paper's finding that the synapse detector alone produces differences as large as the brain (sexpred negative control); a contrast case where trained models do not transfer. |
| Guan, I., Zhao, Y., Zhang, D., Lyu, S. & Chen, I-M. How much of fly walking is written in the wiring? Preprint, arXiv 2609.38665 (2026) | arXiv abstract | Two independent leg motor-system connectomes, synapse counts as weights, compared against six families of rewired networks; only the real wiring coordinates antagonistic motor pools, and both connectomes share a reciprocal E-I motif. | A second example of running one simple model on two fly connectomes; nerve cord, relevant to stream C. |
| Kopel, E. Pre-registered spectral and certified mixing analysis of the male *Drosophila* central nervous system connectome. Preprint, arXiv 2609.33054 (2026) | arXiv abstract | Random-walk spectral analysis of the male CNS with an exploratory comparison to the FlyWire lamina; slow modes dominated by nearly closed neuron sets. | Graph-level, not simulation of activity; peripheral to the paper. Optional. |
| Asis, D. F. Specific, cumulative and reversible odour learning in a whole-brain connectome model of *Drosophila*. Preprint, arXiv 2611.09930 (2026) | arXiv abstract | Adds dopamine-gated KC-to-MBON plasticity to a whole-brain FlyWire LIF model. | FlyWire only, no reduction; not needed. |

Not citable: several GitHub projects port the Shiu et al. model or run it on the male CNS (for example a port that
runs FlyWire v630 and male CNS v1.0 and warns that spike counts are not comparable across the two). They are
unreviewed, and none reports a cross-connectome activity comparison; they show only that the comparison is now easy to
attempt, which raises the value of the paper's controls.

## C. Suggested use in the Discussion (for the coordinator)

- One paragraph placing the reduction: Wilson and Cowan (rate populations), Brunel (validity of mean-field for sparse
  LIF networks; ignition as the regime where it fails), Trousdale et al. and Grytskyy et al. (linear response; why
  transfer across neuron models is expected), Ostojic and Brunel and Pospisil et al. (already cited).
- R2 framed as expected: Hahnloser et al. (threshold sets the active subset). Cite Ahmadian et al. only for the
  dependence of summation on the shape of the nonlinearity, as a supralinear network.
- Limits of connectome constraints: Litwin-Kumar and Turaga; Beiran and Litwin-Kumar; Kakaria and de Bivort as the
  fly case where cell-type wiring fixes dynamics robustly.
- Side versus connectome: Eichler et al. (left-right within an animal), Gerhard et al. (conserved input fractions
  across animals, supporting a single calibration scalar), Yad and Nabila (detector rivals individual).
- Alignment: Gallego et al. next to Safaie et al. and Haxby et al.

## What could not be verified

- Eichler et al.: the left-right comparison detail is from the main text, not read here (Nature, not open access).
- Wilson and Cowan, Gallego et al.: PubMed abstract not retrieved in this session; summaries rest on the well-known
  content of these papers, bibliographic fields are Crossref-verified.
- The absence of a published reduction of the Shiu et al. model is a negative search result (web and PubMed,
  2026-12-09); bioRxiv was not searched directly.
