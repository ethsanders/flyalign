# Paper skeleton (draft of 2026-12-02)

Built around the claim at the top of `docs/claim.md`. Numbers updated 2026-12-06 to the rerun with the male side labels of
127 ascending-neuron types exchanged (`docs/sidefix_results.md`). Every number below is copied from the results document named
next to it; when a results document changes, this file is corrected from it. Nothing here is for circulation yet.

## Working title

Wiring differences predict simulated activity differences between two fly connectomes

(Reworded 2026-12-06 as the coarse-correction plan requires after G1 failed; earlier title: "Cell-type wiring
differences predict simulated activity differences between fly connectomes".)

## One-paragraph summary (draft)

Whole-brain connectomes now exist for more than one fly. Run through the same spiking model, two of them (FlyWire,
female; the male CNS) respond differently to the same stimuli: assuming that matched cell types respond alike
predicts one from the other at a median pattern correlation of 0.63 to 0.70. We ask whether that difference can be
predicted from the wiring. A two-parameter forward model at the level of cell types, fitted on one connectome and
given the other's wiring, predicts the other's response to stimulus channels it was never fitted on at 0.85 to 0.91.
The gain needs the right wiring (another real brain's wiring gives 0.69 to 0.73), holds for cells with no direct
input from the stimulated neurons, holds in four classes of neuron model, and holds on five further stimulus
libraries. Maps learned from the two connectomes' paired activity, with tuning grids widened until they stop
helping, gain at most 0.017 on unseen channels (median over channel sets), at most 0.10 of what the wiring model
gains; the best of them scores 0.66 to 0.74. The result is about simulations: with a third connectome it is
mixed, a comparison with recorded auditory activity did not pass, and nothing yet separates differences between
animals from differences between reconstructions.

## What is and is not new (from `docs/related_work_closest.md`)

- Not new: rescaling one connectome's inputs by a matched connectome's synapse counts (Peng and Li, unreviewed
  repository; read out at one motor neuron against behavioural labels). Not new: that reconstruction choices change
  model behaviour (Yad and Nabila). Not new: running two connectomes through the Shiu et al. model (Muñoz Arias).
- Ours: whole-population activity patterns, stimulus channels held out from fitting, a comparison against maps
  learned from activity, controls on which wiring is needed, and the negative results listed below.

## Results, in the order of the argument

The last column gives where each row now sits in `docs/paper_draft.md`, whose Results were regrouped on
2026-12-06 into six sections (SN: Supplementary note). The row numbers here are this file's own and are not
section numbers of the draft.

| # | Statement | Evidence | Status | Draft section |
|---|---|---|---|---|
| 1 | Two connectomes in one model respond differently to the same stimuli | `controls_results.md`: r0 0.633 to 0.696 across the four primary directions | done | 1 |
| 2 | A cell-type-level forward model fitted on one predicts the other on unseen channels | `controls_results.md` K0: W-diff 0.846 to 0.910; over channel sets +0.155 to +0.195 above r0, 4 of 4 directions | done | 2 |
| 3 | Maps learned from paired activity gain little on unseen channels | `learners_results.md` (row 14; widened grids, clipped): largest learned gain +0.017 over channel sets, 0.10 of W-diff's gain; W-diff +0.136 to +0.173 above the best learned map at the current size, +0.137 to +0.178 at four times the data. Earlier, with the frozen grids: `baselines_results.md` (at most 0.015); `controls_results.md` K0 (+0.145 to +0.195) | done | 2; SN 2 |
| 4 | The gain needs the right connectome's wiring | `controls_results.md` K1, K2: source's other side 0.687 to 0.728; restricted permutation 0.298 to 0.357; forward model with the source's wiring 0.617 to 0.714 | done | 3 |
| 5 | The first connectome's activity is not needed | `controls_results.md` K3: stimulus-only predictor 0.890 to 0.906 | done; shapes the framing | 2 |
| 6 | It holds beyond the cells next to the stimulated neurons | `controls_results.md` K4: 0.611 to 0.843 against 0.156 to 0.317 | done | 5 |
| 7 | It holds across neuron-model classes and data sources | `modelclass_results.md` (four classes, 4 of 4 directions each); `official_rerun_results.md`; `metrics_results.md` | done | 5; SN 4 |
| 8 | It is not carried by unequal numbers of stimulated neurons | `controls_results.md` K5 | done | 5 |
| 9 | Proofreading stage does not produce the difference | `recon_results.md`: FlyWire v630 against v783 agree at 0.993 and 0.992 (the trial-to-trial ceiling); the male brain against v783 gives 0.704 and 0.626 (original side labels; `recon_results.md` was not rerun) on the same units and stimuli | done (R1 held) | 6 |
| 10 | Synapse detection is part of the difference, not all of it, and the result survives a change of detector, given the weight calibration | `syndet_results.md`: Princeton against Buhmann synapses on the same neurons 0.925 and 0.848, male against Buhmann 0.693 and 0.634 (D1 held; detector shortfall 0.29 and 0.41 of the between-connectome one); main result with the Princeton build W-diff 0.759 to 0.923 against r0 0.628 to 0.751 (D4 held). Without calibration: 0.737 and 0.640, none of D1, D3, D4 holds | done; the calibration rule becomes a headline condition | 6 |
| 11 | The result does not need the exact calibrated weight scale, but it has a range | `calib_results.md`: male weight scale times 0.5 to 1.4, W-diff beats no correction in 4 of 4 directions whether or not the wiring model is told the scale (C1, C2 held; gains +0.096 to +0.327 told, +0.087 to +0.225 not told); beats the best learned map in 4 of 4 from 0.5 to 1.2; at 1.4 in 2 of 4 (told) and 0 of 4 (not told), with 45 and 23 of 180 male stimuli tripping the guard; at 2.0, 168 and 143 trip it and 12 to 37 stimuli per direction remain, below the plan's testability rule (at least 90 of 180 in every direction), so 2.0 is not counted (analysed anyway: ahead of no correction in 2 of 4 told, 0 of 4 not told) | done (C1, C2 held); the advantage over learned maps is the fragile part | 5; SN 5 |
| 12 | Smell cannot be tested in this model (a limit, reported as a result) | `modalities_olfactory_results.md`: 50 of 51 odour channels trip the ignition guard in the pilot (46 to 49 of 51 per instance), in both connectomes; one channel survives where the plan needs ten. Exploratory: no rate from 6.25 to 100 Hz gives a graded downstream response; with the guard ten times higher the activity stays bounded in one state of about 8,000 neurons (medians 8,375 and 7,875) | done: not testable; "touch and taste only" stays as a limit | Limits; SN 1 |
| 13 | The main result does not depend on the stimulus library | `replib_results.md`: five new libraries (new folds, mixtures, rates; same 25 channels). W-diff beats no correction and the best learned map in 4 of 4 directions in 5 of 5 libraries (N1 held); the gain needs the target's wiring in 5 of 5 (N2 held). Over six libraries, the original included: r0 0.629 to 0.724, W-diff 0.844 to 0.914, gain over channel sets +0.146 to +0.214, lead over the best learned map +0.130 to +0.195 | done (N1, N2 held); the libraries share channels, connectomes, model and calibration, so they are not independent confirmations | 5; SN 5 |
| 14 | Learned maps are not held back by their tuning grids or by unclipped predictions (audit finding 7) | `learners_results.md`: six learners, grids widened until the edge stops gaining, predictions clipped to 0 to 454.5 Hz, current and four times the paired data; earlier numbers reproduced first. L1 to L4 held: W-diff beats the best learned map of any variant 4 of 4 at both sizes (+0.136 to +0.173; +0.137 to +0.178); largest learned gain +0.017 (0.10 of W-diff's); W-diff beats the wiring-masked hybrid | done (L1 to L4 held); six learners on 25 channels, not "no learned map can" | 2; SN 2 |
| 15 | The gain depends on which cell type is which, beyond class and size | `shuffle_results.md`: target wiring with cell types relabelled, 20 seeds per level. True target better in 4 of 4 directions in 20 of 20 seeds at all three levels (H1 held); a shuffle within cell class and size bin scores 0.306 to 0.339, below no correction, and keeps none of the gain (H2 held); 10, 25, 50 % of types shuffled: 0.812 to 0.871, 0.740 to 0.787, 0.632 to 0.647 | done (H1, H2 held); H1 alone is weak (dry run); the graded loss and level C carry the weight | 3; SN 3 |
| 16 | The wiring model predicts the difference between the connectomes, not only the target's response | `change_results.md`: partial correlation given the source, between predicted change and target activity; every comparison over channel sets and over single channels. W-diff 0.756 to 0.830 (ceiling 0.971 to 0.977), above zero 4 of 4 (C1); with the source's other side wiring 0.151 to 0.389 (C2 held); against the target's responses to other stimuli 0.202 to 0.213 (C3 held). Descriptive: learned maps 0.090 to 0.259; difference in summed input, no fitted parameter, 0.520 to 0.577; no extra passes 0.632 to 0.712; stimulus-only change 0.672 to 0.751 | done (C1 to C3 held); the source's activity is not needed, and much of the predicted change is a one-step difference in summed input | 4 |
| 17 | The result holds, with a smaller gain, when central cell types are driven | `central_results.md`, `central_change_results.md`: 37 central excitatory types (40 drawn of 241 eligible, fixed seed). r0 0.784 to 0.806, W-diff 0.838 to 0.885, gain +0.047 to +0.071, over the best learned map +0.045 to +0.069 (Z0 held); needs the target's wiring (Z1 held); change score 0.628 to 0.755 against 0.119 to 0.207 with other wiring, specific to the stimulus (Z2 held) | done (Z0 to Z2 held); gain about a third of that under sensory drive; forced central firing is not physiological; stimulus-only predictor as good on the whole response | 5; SN 6 |
| 18 | Coarse properties carry part of the gain, not most of it | `coarse_results.md`: W-diff given the source's wiring rescaled by the target's input totals per cell type keeps 0.239 to 0.383 of the gain; rescaled by class-and-size blocks -0.085 to 0.116 (G2 held). Full correction beats blocks 4 of 4, input totals 3 of 4 (G1 did not hold: one direction +0.031, p = 0.111 over single channels); ahead of both on the change score 4 of 4 | done (G1 did not hold, G2 held); reported as a partial failure of a planned prediction | 3 |

## Limits and negative results (a section of the paper, not a footnote)

- **A third connectome (BANC).** `threeanimal2_results.md` and `threeanimal2_sensory_results.md`: with signs
  harmonised by cell type the pairs with BANC can be tested; the wiring correction beats no correction in all
  directions after a correction of my analysis, but beats the best learned map in only 2 of 4 directions per pair.
  BANC's two sides agree with each other far less than the other brains' do. Reported as it is.
- **Stimulation across connectomes.** `xstim_results.md`: negative.
- **Recorded activity.** `pacheco_results.md`: the model's placement of sound-driven activity is not supported beyond
  neuropil size at the threshold fixed in advance (partial Spearman +0.366, one-sided p = 0.015, 36 neuropils); the
  model's response stays within a few hundred neurons near the periphery while recorded auditory activity is
  widespread. `recorded_al_results.md`: no relation detected, uninformative at its power.
- **Scope.** Touch and taste channels; one pair of connectomes for the main result; simulated activity only.

## Figures (planned)

1. The question: two connectomes, one model, same stimulus, different responses; the three predictors (matched cell
   types, learned map, wiring forward model).
2. Main result: per-direction scores on unseen channels for r0, learned maps, W-diff, stimulus-only predictor, with
   the trial-to-trial ceiling.
3. Controls: right wiring against other real wiring and permuted wiring; units with and without direct input.
4. Robustness: model classes, metrics, calibration.
5. Reconstruction: v630 against v783 next to the between-connectome difference (and the synapse-detection pair when
   it exists).
6. Limits: BANC pairs; model against recorded auditory activity by neuropil.

## Methods that must be stated exactly

Stimulus library and folds; units and eligibility; the transfer function and how it is fitted; channel-set
statistics as the primary test (stimulus-level p-values are descriptive only); calibration rule and sign rule as
conditions of the result; every plan frozen before its run, with post hoc analyses labelled; the independent audit
(`audit_2026-12-02.md`) and what it changed.

## Before a first full draft

1. ~~Run the v630 against v783 analysis.~~ Done.
2. ~~Read the synapse-detection pair.~~ Done (row 10).
3. ~~Weight-scale study and other senses.~~ Done (rows 11, 12).
4. ~~Extend the learned-map grids (audit finding 7).~~ Done (row 14). Lead with channel-set statistics throughout.
5. ~~Figures 2 to 6 from `scripts/make_figures.py`, with a six-library panel.~~ Done 2026-12-04 (`docs/figures/`,
   captions in `docs/figures/captions.md`). Figure 1 (schematic) is not drawn.
6. A full referee-style read of `docs/paper_draft.md`. Abstract, introduction and discussion to be rewritten around
   rows 15 and 16; channel-level tests to lead in the earlier sections.
7. A fly neuroscientist reads it (Ethan's call on when).
