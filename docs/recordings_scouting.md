# Scouting: the strongest feasible pre-registrable test of the model against recorded activity (stream S3, 2026-12-08)

Question (from Ethan's queue): after the tests against recordings so far failed or could not be decided (Pacheco
et al. 2021 auditory, P1 partial Spearman +0.366, one-sided p = 0.015 against a planned 0.01, V1/V2 the wrong way,
`docs/pacheco_results.md`; Churgin et al. 2025 antennal lobe, 0.352, p = 0.083, underpowered,
`docs/recorded_al_results.md`; sex-difference case checks, one computable, `docs/sexdiff_cases_results.md`), which
public recording could carry the strongest pre-registered test, and could it pass with adequate power?

**This is a feasibility report. No dataset was downloaded to this PC, no recorded response value was read, and no
analysis was run.** Nothing here is a result.

How this was done. Web searches; NCBI E-utilities (PubMed esearch/esummary/efetch) for every journal citation below;
Crossref for the Gauthey et al. preprint and article; DataCite for the three Princeton deposits; the DANDI API search
for "drosophila" (21 dandisets listed); `gh` reads of two public GitHub repositories (file listings and one markdown
file). Sites that refused automated access were skipped and not retried: Princeton Data Commons landing pages (bot
check), nature.com (login redirect). PMC, Europe PMC and bioRxiv full texts were not used. The power table was
computed by simulation (script kept in the session scratchpad, not in the repository; bivariate normal, Spearman,
critical values from 4,000 null draws, 4,000 draws per cell).

## What the model can deliver (constraints)

- Channels that work: Johnston's-organ types (JO-A, JO-B and 11 more), head-bristle mechanosensory types, taste-peg
  and labellar GRNs (sugar and bitter drive reproduce Shiu et al. in `docs/phase0_report.md`), pharyngeal
  mechanosensory types. Smell ignites (1 of 51 channels below the guard); vision failed its planned predictions and
  photoreceptor drive is not light; leg chemosensory and other nerve-cord inputs cannot be driven
  (`docs/sexdiff_literature.md`, `docs/manuscript.md` Limits).
- Output: Poisson drive at a fixed rate, firing rate per neuron. Under 80 Hz JO-A + JO-B drive only 491 of 138,639
  FlyWire neurons fire at 1 Hz or more (`docs/pacheco_results.md`). A recorded cell type that the model leaves silent
  is a tie at zero, and many silent types sink a rank test (this is how C2, pC2l, became untestable).
- No recorded fly has a connectome, so every test is of the model as a predictor of where and how strongly activity
  appears, not of the paper's between-connectome claim. Only one route touches the claim: recordings from one sex
  scored against the same-sex and the other-sex connectome (see candidate 1, S2).

## Power of a one-sided Spearman test (simulated)

| units n | rho 0.3 | 0.4 | 0.5 | 0.6 | 0.7 |
|---|---|---|---|---|---|
| 12 | 0.23 / 0.07 | 0.34 / 0.12 | 0.48 / 0.21 | 0.63 / 0.34 | 0.80 / 0.52 |
| 17 | 0.29 / 0.11 | 0.43 / 0.21 | 0.62 / 0.38 | 0.79 / 0.57 | 0.92 / 0.77 |
| 20 | 0.33 / 0.14 | 0.49 / 0.25 | 0.70 / 0.45 | 0.84 / 0.64 | 0.96 / 0.85 |
| 24 | 0.38 / 0.15 | 0.60 / 0.30 | 0.79 / 0.50 | 0.91 / 0.74 | 0.98 / 0.91 |
| 28 | 0.42 / 0.18 | 0.65 / 0.37 | 0.84 / 0.59 | 0.94 / 0.81 | 0.99 / 0.95 |
| 36 | 0.53 / 0.25 | 0.77 / 0.52 | 0.91 / 0.73 | 0.98 / 0.92 | 1.00 / 0.99 |

Cells: power at alpha 0.05 / alpha 0.01. Monte Carlo error about 0.01. Partial correlations lose about one unit per
covariate. Reading for the past tests: Pacheco P1 had 36 neuropils, so at the observed +0.37 its power at the planned
0.01 was only about 0.3 to 0.5; it was not a well-powered test of an effect that size.

## Candidates

Verification key: **[PubMed]** bibliographic fields checked against PubMed (PMID given); **[DataCite]** deposit
metadata checked against DataCite; **[unverified]** not checked at a primary source.

### 1. Baker et al. 2022: identified auditory cell types under song (rank 1)

- Citation [PubMed 35793679]: Baker, C. A., McKellar, C., Pang, R., Nern, A., Dorkenwald, S., Pacheco, D. A.,
  Eckstein, N., Funke, J., Dickson, B. J. & Murthy, M. Neural network organization for courtship-song feature
  detection in *Drosophila*. *Curr. Biol.* **32**(15), 3317–3333.e7 (2022). https://doi.org/10.1016/j.cub.2022.06.019
- Data [DataCite]: "Calcium responses to acoustic stimuli in *Drosophila melanogaster*", Princeton DataSpace,
  https://doi.org/10.34770/7zem-x425, CC BY-NC-ND 4.0, no login (readme served from the public Globus endpoint).
  From the readme: `Baker_et_al_CB_psn_responses.mat`, across-trial mean dF/F to pulse song, sine song and noise
  (10 s each), **143 female flies**, each fly labelled with a split-GAL4 line (cell type); a second file, 131 female
  flies, pulse trains at five inter-pulse intervals (16 to 96 ms) and sine tones at five frequencies (100 to 800 Hz).
  GCaMP6s. Total size about 2.3 MB [unverified; from a third-party repository, below].
- Cell types and mapping: the abstract reports 24 new intermediate-layer types, all synaptic connections between them
  mapped in FlyWire, and that "response properties of individual cell types ... are predictable from their inputs".
  Table S3 of the paper gives FlyWire root IDs (older materialisations) for each reconstruction [unverified: the
  publisher's supplement was not fetched]. A third-party audit (github.com/gianlucamazza/flymsg,
  `docs/baker-crossmatch.md`, 2026-10-17; **not verified, not relied on**) reports 28 responding classes (A2, B1, B2,
  WED-VLP and 24 `*_pr` types), 404 reconstructions all updated to FlyWire v783 roots, and a named male CNS route
  through `flywireType` for 332 of 404; it flags AVLP_pr36 as dimorphic and B1, B2, AVLP_pr23 as splitting into
  several modern types. If that holds, **n is about 24 to 28 cell types** in FlyWire and somewhat fewer in the male
  CNS.
- Stimulus to channel: all three stimuli act through Johnston's organ; the model's JO-A + JO-B drive at 80 Hz is
  already simulated in both connectomes (the Pacheco runs, rate fixed by that plan's rule). **P1 needs no new
  simulation.** Mapping pulse versus sine onto JO subtypes (A for higher, B for lower frequencies, Kamikouchi et al.
  2009 [unverified]) would be an assumption and belongs in a secondary test only.
- Sex: females only. The FlyWire model is the same-sex prediction; the male CNS model is the other-sex prediction.
- Pre-registered prediction (draft, to freeze before the .mat files are opened):
  - **P1.** Across the matched cell types, the FlyWire model's mean firing rate under 80 Hz JO-A + JO-B drive
    correlates positively with the recorded response (median over flies of the peak across-trial-mean dF/F in the
    stimulus window, maximum over pulse, sine and noise). One-sided Spearman, permutation p.
  - **P2 (adds to anatomy).** P1 with the share of input weight within two synaptic steps of JO-A/JO-B partialled
    out, as in the Pacheco plan. Anatomy alone reported beside it.
  - **S1 (secondary).** Pulse-versus-sine preference index of each type against the model's JO-A-only minus
    JO-B-only rate index (two new single-channel runs; direction fixed in advance from the literature, labelled an
    assumption).
  - **S2 (the only claim-adjacent test; secondary).** Paired comparison: is the FlyWire (female) model closer to
    these female recordings than the male CNS model, over types matched in both? Expected to be underpowered.
  - Rule for silent types: a type below 1 Hz in the model enters as a tie at zero; if more than a third of matched
    types are silent, P1 is reported as not decidable rather than failed (state this in the plan, before running).
- Power: n = 24 to 28. At alpha 0.01 power is 0.50 to 0.59 for rho 0.5 and 0.74 to 0.81 for rho 0.6; at alpha 0.05
  it is 0.79 to 0.84 for rho 0.5. P2 loses one unit.
- Risks: dF/F amplitude depends on each driver line's expression level, not only on activity (noise that lowers the
  true rho); all 28 classes were chosen as responsive, which restricts the range; deeper `AVLP_pr` types may be
  silent in the model (ties); identity mapping is only as good as the Table S3 roots; licence is NC-ND (analysis and
  publication of derived statistics are normal scholarly use; redistributing the data is not). The authors already
  showed connectivity predicts tuning, so a pass would be expected from anatomy unless P2 holds.
- Why rank 1: the only public dataset found with **identified cell types**, under a stimulus through the model's
  best-behaved channels, with **many flies** (143), already mapped to FlyWire by the authors, and not yet looked at in
  this project.

### 2. Gauthey et al. 2026: independent whole-brain auditory recordings (rank 2, conditional)

- Citation [PubMed 42050341]: Gauthey, W., Lin, A., Ahmed, O. M., Leifer, A. M., Murthy, M. & Thiberge, S. Y.
  High-speed whole-brain imaging in *Drosophila*. *Nat. Commun.* **17**, 5810 (2026).
  https://doi.org/10.1038/s41467-026-72437-1 (article number from Crossref; preprint
  https://doi.org/10.1101/2025.06.18.660371).
- Data [DataCite]: https://doi.org/10.34770/s5hx-1x75 and Zenodo https://doi.org/10.5281/zenodo.17618684 (processed,
  one `Data.zip` of 48.8 GB, CC BY 4.0, open) plus a raw example trial (10.5281/zenodo.17613016). Code:
  github.com/murthylab/lightbead-analysis.
- What is known: light-beads microscopy, brain-wide at 28 volumes/s, auditory responses to courtship-song pulse
  trains (abstract; the repository's `Data/Stimulus` holds pulse-train files only). Supervoxel ROIs; the processing
  includes a `tiff_to_local_atlas` step. **Not known: number of flies, sex, whether supervoxels carry neuropil labels
  or atlas coordinates.** The article page refused automated access and the archive was not opened.
- Stimulus to channel: as Pacheco (JO-A + JO-B; the existing 80 Hz runs).
- Pre-registered prediction: a fresh-data replication of Pacheco P1 and P2 by neuropil (partial Spearman of model
  activity share against recorded auditory supervoxel share, neuropil size controlled), same rules, new flies.
- Power: about 30 to 36 neuropils. At the Pacheco estimate (rho about 0.37) power is roughly 0.25 to 0.5 at alpha
  0.01 and 0.5 to 0.7 at alpha 0.05. A pass at 0.01 is unlikely unless the true effect is about 0.5 or more.
- Feasibility steps before a plan: read the article's methods (by hand, or Ethan supplies the PDF) for fly count, sex
  and registration; if needed, download on the cluster only and record structure without reading responses.

### 3. Pacheco et al. 2021 at a finer unit (rank 3)

- Citation [PubMed 33230320]; data [DataCite] https://doi.org/10.34770/gv6w-5351, CC BY 4.0. 33 flies (17 female,
  16 male), 19,036 auditory ROIs, 18 response types (`docs/recorded_activity_datasets.md`).
- A test by ROI position (if the per-trial file carries atlas coordinates; not checked) or by response type would have
  more units than 36 neuropils, but spatial autocorrelation shrinks the effective n, and the data have now been used
  for a failed planned test. Any new test here is a second look at the same recordings and has to be labelled so. Not
  recommended as the next primary test.

### 4. Taste: identified SEZ projection neurons under sugar and bitter (rank 4, no public data)

- Li, J., Dhaliwal, R., Stanley, M., Junca, P. & Gordon, M. D. Functional imaging and connectome analyses reveal
  organizing principles of taste circuits in *Drosophila*. *Curr. Biol.* **35**(10), 2391–2405.e4 (2025)
  [PubMed 40334663]. https://doi.org/10.1016/j.cub.2025.04.035. Abstract: most taste-responsive SEZ cells are
  predicted single-modality; borne out by imaging of cholinergic and GABAergic SEZ cells and **five** SEZ-PNs.
- Kim, H., Kirkhart, C. & Scott, K. Long-range projection neurons in the taste circuit of *Drosophila*. *eLife* **6**,
  e23386 (2017) [PubMed 28164781]. https://doi.org/10.7554/eLife.23386. TPN1 and TPN2 sugar-only, TPN3 bitter-only
  (per search summary of the paper; abstract not re-read here).
- Harris, D. T., Kallman, B. R., Mullaney, B. C. & Scott, K. Representations of taste modality in the *Drosophila*
  brain. *Neuron* **86**(6), 1449–1460 (2015) [PubMed 26051423]. https://doi.org/10.1016/j.neuron.2015.05.026.
  Population imaging; cells not identified across flies.
- Snell, N. J. et al. Complex representation of taste quality by second-order gustatory neurons. *Curr. Biol.*
  **32**(17), 3758–3772.e4 (2022) [PubMed 35973432]. Sweet and bitter activate overlapping second-order populations
  (search summary).
- Data: no public deposit found for any of them. Channels: sugar and bitter GRNs are the model's own validated
  channels. Possible test: directional case checks (which identified TPN/SEZ-PN types fire under sugar-only versus
  bitter-only drive), about 8 types, so a sign test at best (8 of 8 correct is p = 0.004 one-sided, 7 of 8 is
  p = 0.035), and the published studies disagree in part on single-modality tuning. Li et al. already compared the
  imaging with a connectome brain model (abstract), so for FlyWire this would largely repeat their check; the male
  CNS side would be new. Cheap (no recordings to download), weak.

### 5. Olfactory glomeruli: Churgin et al. 2025 and Honegger et al. (rank 5, blocked)

- Churgin, M. A. et al. *eLife* **12** (2025; article number not checked) [PubMed 40067954], https://doi.org/10.7554/eLife.90511;
  Zenodo 7696688; 69 flies with projection-neuron glomerulus labels (`docs/recorded_activity_datasets.md`).
- The best data in this list for variability between flies at the cell-type unit, but the model ignites under odour
  drive and the wiring-only test there was underpowered (17 glomeruli, 29 to 54 % power). Not feasible until an
  olfactory regime below the guard exists.

### 6. Vision: Currier and Clandinin 2025 (rank 6, channel not usable)

- Currier, T. A. & Clandinin, T. R. Infrequent strong connections constrain connectomic predictions of neuronal
  function. *Cell* **188**(16), 4366–4381.e14 (2025) [PubMed 40460825]. https://doi.org/10.1016/j.cell.2025.05.007.
  Visual responses of 43 cell types compared quantitatively with connectome predictions. Dryad deposits
  (10.5061/dryad.pg4f4qs1j, .bnzs7h4ns, .kh18932k1; found by search, not opened).
- n = 43 identified types would give good power, but this model's vision channels failed their planned predictions
  and Poisson photoreceptor drive is not light. Not a fair test of this model; listed because it is the strongest
  dataset of its kind.

### Looked at and set aside

| dataset | why not |
|---|---|
| Brezovec et al. 2024, *Curr. Biol.* **34**(4), 710–726.e4 [PubMed 38242122]; DANDI 000727 (609 GB) | whole-brain, behaviour (walking), not a stimulus the model can deliver |
| Aimon et al. 2019, *PLoS Biol.* **17**(2), e2006732 [PubMed 30768592]; CRCNS fly-1 | odour (ignites) and light (vision); coarse regions; few flies per condition |
| Patella and Wilson 2018, *Curr. Biol.* **28**(8), 1189–1203.e5 [PubMed 29657118] | JON, AMMC and wedge tonotopy; no public deposit found; useful only to justify a JO-A/JO-B frequency mapping |
| Deutsch et al. 2019 (pC2, both sexes; see `docs/sexdiff_literature.md`) | pC2l and pC2m silent in the model under JO drive (C2 untestable) |
| DANDI search (21 dandisets) | egg-laying, central complex, visual, olfactory navigation, locomotion; none with touch, taste or sound |
| Head-bristle touch (Eichler et al. 2024 eLife RP87602; Calle-Schuler et al. eLife RP108044) [unverified] | anatomy and optogenetics; no recordings of brain responses found |
| Both-sex sugar or bitter recordings | none found (`docs/sexdiff_literature.md` B') |

## Ranking and verdict

1. **Baker et al. 2022** (cell types, JO, 143 female flies, about 24 to 28 types, runs already exist). Plausible to
   pass at alpha 0.05 if the true rank correlation is about 0.5 (power about 0.8); at the project's usual 0.01,
   power is about 0.5 to 0.6 at rho 0.5 and 0.75 to 0.8 at rho 0.6. P2 (beyond anatomy) is the informative part and
   the least likely to hold: the authors report tuning predictable from inputs, and at neuropil level the model added
   nothing to anatomy (Pacheco P2, +0.212). Main failure mode to plan for: many types silent in the model.
2. **Gauthey et al. 2026** (fresh whole-brain song data) only if the article confirms enough flies and neuropil
   labels; as a replication of a +0.37 effect over about 36 neuropils it would likely miss 0.01 again.

Neither is adequately powered at alpha 0.01 for a rank correlation below about 0.6. The honest options are to plan
Baker P1 at alpha 0.05 with the power stated before data are opened (and say that this is a lower bar than Pacheco
used), or to keep 0.01 and accept about even odds of an uninformative result. No public dataset found can test the
paper's between-connectome claim itself; Baker S2 comes closest and is underpowered.

## Next steps (none taken)

1. Read Baker et al. Table S3 and methods (Ethan supplies the PDF and the supplement, or a reader with access) to fix
   the class list, the line-to-type key and the root IDs; check the third-party v783 mapping independently on the
   cluster against the FlyWire v783 annotations and the male CNS `flywireType` field.
2. Freeze `docs/analysis_plan_baker.md` (P1, P2, S1, S2, silent-type rule, alpha, recorded summary statistic)
   before any `.mat` file is opened; then download the deposit on the cluster only.
3. For Gauthey et al.: obtain the methods (fly count, sex, atlas) before any decision.
