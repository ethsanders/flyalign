# Analysis plan: translation between two different animals (frozen before any cross-animal simulation)

Written 2026-12-01, before the pilot and before any mixture simulation on the male brain. A three-channel smoke test
of the runner (output in /tmp, 15 s) was run to check that the code executes; its numbers inform nothing below.
Deviations from this plan are listed at the end of `docs/crossanimal_results.md`, never edited in here.

## Why

Everything so far compared the left and right half of one brain (FlyWire). A referee can say: that is one animal,
one imaging run, one segmentation; the "individual differences" are developmental noise plus reconstruction error
within a single dataset. The male CNS connectome (Berg et al. 2026, v1.0) is a second animal, of the other sex,
imaged with a different microscope technology and segmented and proofread by a different pipeline. If translation
computed from wiring works from one animal to the other, the claim no longer rests on one brain.

Known limits, stated now: (a) differences between the two datasets mix true individual differences, sex
differences and reconstruction differences, and this study cannot separate them (see arXiv 2610.29205 for the
argument that reconstruction differences can rival individual ones); (b) cell types were matched by the male CNS
authors, we take their matching as given; (c) the model is the Shiu et al. LIF model with its parameters,
applied unchanged to a brain it was not tuned on.

## Brains

- **FlyWire**: v783 files of Shiu et al., annotations of Schlegel et al., as in all earlier analyses.
- **Male**: male CNS v1.0. The official bucket is not reachable from the build machine, so the network files
  published by the brainfly project (built from the official flat files, checksums recorded) are used, and the
  integer synapse counts are recovered from them (`Brain.malecns_prebuilt`). To be re-derived from the official
  files as soon as they can be downloaded; any difference will be reported.
  - Nerve-cord neurons (superclass starting `vnc`, and `ENS`) are removed, so the model covers what FlyWire covers.
  - Signs as in that build: GABA, glutamate, histamine inhibitory (consensus transmitter), everything else excitatory.
  - **Calibration (wiring only)**: the two datasets detect different numbers of synapses for the same contact.
    One scalar multiplies the male synapse weight: the median, over cell types shared by both brains, of
    (FlyWire mean input synapses per neuron) / (male mean input synapses per neuron). Computed before any
    simulation: 0.558 (interquartile range of the per-type ratio 0.42 to 0.70, 6,949 types). No activity is used.
  - All LIF parameters identical to FlyWire.
- **Instances**: FlyWire-left, FlyWire-right, male-left, male-right (side = side of stimulation).

## Stimuli

- Candidate channels: sensory cell types of FlyWire class gustatory or mechanosensory with at least 5 neurons on
  each side in both animals, names containing "unclear" excluded. 26 candidates.
- Pilot: every candidate alone at 100 Hz, 0.5 s, 2 trials, in all four instances. A channel is dropped if it
  trips the ignition guard (more than 2000 + 2 x driven-neuron-count spikes in any 10 ms window) in any instance.
- Library (`xa_common.build_library`, seed 20261202): channels shuffled into 5 folds. Per fold: each channel alone
  twice, plus 26 mixtures of 2 or 3 channels of that fold; rates uniform 20 to 100 Hz per channel; the last 6
  multi-channel mixtures of each fold are *reserved*. 0.5 s, 2 trials (independent Poisson input).
- A mixture that trips the guard in any of the instances being compared is excluded from that comparison and counted.

## Units and metric (unchanged from earlier plans)

- Unit = (cell type, stimulated side | other side) mean firing rate. Types: at least one non-sensory neuron on
  each side in both brains. Analysed units: groups with no sensory neuron in either brain, active (> 0) in the
  source or the target for at least one analysed mixture.
- Primary metric: Pearson correlation across units between prediction and each target trial, averaged over the
  target's trials. Noise ceiling: correlation between the target's two trials. Medians over mixtures, bootstrap CI.

## Comparisons

Directed pairs. Within animal: FlyWire L->R, R->L; male L->R, R->L. Across animals, **primary**: same-side pairs
FlyWire-L->male-L, FlyWire-R->male-R, male-L->FlyWire-L, male-R->FlyWire-R. Cross-side pairs (e.g. FlyWire-L->male-R)
are secondary and reported in the same table.

**New-channel test (primary).** For fold f, test on every mixture of fold f; anything fitted is fitted on the
non-reserved mixtures of the other four folds. So no channel in a test mixture was ever seen in fitting.
**Known-channel test.** Fit on all non-reserved mixtures, test on the reserved ones.

Predictors:
- r0 anatomical: source activity, matched by cell type, unchanged.
- r1 global gain, r2 gain per unit, r3 ridge anchored at identity: as in `docs/analysis_plan.md`, hyper-parameters by
  5-fold cross-validation inside the fitting mixtures.
- **W-diff (wiring)**: `max(x + f(d_target) - f(d_source), 0)`, where d is the summed signed synaptic drive per
  neuron computed from the group-level wiring of each animal and the source activity, f is a threshold-linear
  function fitted on the *source animal only* (fitting mixtures), and 2 extra propagation passes are used (the
  setting selected in the earlier study, fixed here, no selection). Uses no activity from the target animal.
  The group wiring covers all cell types of either animal; types missing in one animal contribute nothing there.
- Controls for W-diff (planned): target wiring replaced by source wiring ("same"); target wiring with cell-type
  labels permuted ("permuted", seed 11).
- Secondary: W-diff with 0 extra passes; W-diff with the male calibration scalar set to 1.

## Predictions, and what would count against them

- P1 (distance). r0 across animals is lower than r0 within either animal (median over mixtures, new-channel set).
- P2 (learned maps do not carry over). Across animals, on new channels, the best learned rung (r1 to r3) improves
  on r0 by less than half of what it gains on known channels.
- P3 (wiring carries over). Across animals, on new channels, W-diff beats r0 in each of the four primary
  directions: Wilcoxon signed-rank over mixtures p < 0.01, and the fold-level median difference positive in at
  least 4 of 5 folds. And W-diff beats the best learned rung in each direction (same test).
- P4 (controls). "same" returns r0 within 0.01; "permuted" is below r0.
- P5 (replication within the male). Male L<->R reproduces the earlier FlyWire result: W-diff > r0 on new channels,
  both directions, p < 0.01.
- Channel-level check for P3 and P5: per channel, the mean difference (W-diff minus r0) over that channel's two
  single-channel presentations; Wilcoxon over channels.

P3 failing in any primary direction is a failure of the cross-animal claim and will be reported as such, with
the diagnostics (below) used to say why, not to rescue it.

## Diagnostics (reported whatever the outcome)

- Per instance: fraction of mixtures tripping the guard, total spikes, number of active units.
- Share of analysed units whose cell type has a different neuron count in the two animals.
- Spearman correlation between log(y/x) and log(d_target/d_source), as before.
- Results split by units that are single neurons per side versus larger groups (exploratory, labelled).
