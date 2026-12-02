# Analysis plan: connectome variation against recorded variation between flies, antennal lobe

Frozen 2026-12-01, on Ethan's decision ("Yes, freeze and run"), before any recorded response value was analysed.
It replaces `docs/draft_plan_recorded_al.md`. Deviations go at the end of `docs/recorded_al_results.md`.

**This is a secondary analysis with low power, and that is stated before it is run.** It cannot carry the paper's
claim in either direction (see "Consequences").

## What has been seen before freezing

- Of the recordings (Churgin et al. 2025, archive described in `docs/recorded_activity_datasets.md`): file and folder
  names, array shapes, the value range of a few arrays printed while inspecting file structure, the glomerulus label
  strings and how many flies carry each label, and the authors' analysis script `PN_analysis/evaluate_allData.m`.
  No response has been summarised by glomerulus, fly or odour.
- Of the connectomes: the full wiring inventory `results/antennal_lobe/inspect.json` (commit `07acf16`). The wiring
  rules below were written knowing it. That is permitted here because the wiring is the predictor and the recorded
  responses are the outcome; it is still a choice made with the predictor in view, and is said so.
- Simulated power (`results/antennal_lobe/power.json`): with at most 20 glomeruli and three animals a true rank
  relation of 0.7 is detected in 29 to 54 % of cases, one of 0.5 in 19 to 33 %.

## Recordings

`OLOI_experiments/PN_analysis/allData/`: 239 recordings of 69 flies (projection neurons, GH146 in the authors'
naming), one folder per recording named date, fly number, lobe, repeat. The folders `train` and `test` hold the same
recordings again and are not used; the yoked-control folders and all other experiments are not used.

- **Response** of a segmented cluster to an odour, exactly as in the authors' script: the maximum over time points 6
  to 9 of dF/F after subtracting the median of time points 1 to 5.
- **Glomerulus** = the manual label of the cluster. Clusters with a numeric label are unnamed and ignored. If a
  recording has two clusters with the same label (3 recordings), their responses are averaged.
- **Odours.** The authors' script blanks odours 2, 6, 9, 10 and 12 in early flies and odour 11 on one day because
  valves failed. Those six and air (odour 1) are left out; the amplitude uses the remaining six: 1-hexanol, ethyl
  lactate, citronella, 1-pentanol, ethanol, 1-butanol (odours 3, 4, 5, 7, 8, 13).
- **Amplitude** A of a glomerulus in a recording = mean response over those six odours.
- **Recorded spread** of a glomerulus = coefficient of variation between flies of A, with the variation inside a fly
  (lobes and repeats) removed: one-way random-effects analysis of variance with fly as the group and the fly's
  recordings as replicates, sigma2_fly = (MSB - MSW) / n0 with n0 = (N - sum n_i^2 / N) / (k - 1); spread =
  sqrt(max(sigma2_fly, 0)) / mean of the fly means. A glomerulus whose mean amplitude is not positive is excluded
  and reported.

## Wiring

From `results/antennal_lobe/inspect.json`: FlyWire, male CNS (official files), BANC; receptor neurons are the type
`ORN_<glomerulus>`, projection neurons the types `<glomerulus>_<...>PN`.

- Per animal, lobe and glomerulus: x = synapses from all receptor neurons of the glomerulus (either antenna) onto its
  projection neurons in that lobe, divided by the number of those projection neurons. A lobe is valid for a
  glomerulus if it has at least one projection neuron and x > 0.
- An animal is valid for a glomerulus if at least 5 of its receptor neurons are annotated from each antenna and at
  least one lobe is valid.
- z = log x minus the median of log x over the glomeruli valid in that lobe (removes the synapse-detection scale and
  the overall completeness of the lobe). Animal value = mean of z over its valid lobes.
- **Wiring spread** of a glomerulus = standard deviation of the three animal values. A glomerulus needs all three.

## Inclusion

A glomerulus is analysed if it is labelled in at least 10 flies and valid in all three animals. Fewer than 7 such
glomeruli: not testable, nothing is computed.

## Prediction and test

**P1.** Over the analysed glomeruli, recorded spread increases with wiring spread: Spearman rank correlation greater
than zero, one-sided p < 0.05 by permutation (200,000 permutations, fixed seed).

Secondary, reported whatever P1 gives, none of them a rescue for P1:

- **S1, left against right.** Recorded: the between-lobe component within a fly, from flies with both lobes, with
  repeat noise removed (repeat variance from the pairs of repeats in one lobe), over mean amplitude. Wiring: mean
  over animals with two valid lobes of |z left - z right|. Same test.
- **S2.** Wiring spread from the two better reconstructed animals only: |FlyWire - male|.
- **S3.** Amplitude divided by the recording's median amplitude over its named glomeruli (at least 3 named), to
  remove a gain common to the whole recording.
- **S4.** x as the total onto the lobe's projection neurons, not per neuron.
- Described, not tested: rank correlation of recorded spread with mean amplitude and with the number of flies; P1's
  correlation with mean amplitude partialled out; the range of P1's correlation when each glomerulus is left out.

## Consequences, fixed now

- P1 holds: `docs/claim.md` gets one sentence in a separate paragraph, worded as "consistent with": in one public
  dataset the glomeruli whose wiring differs more between three connectomes vary more between flies. It is not
  added to the claim, and the paragraph names Churgin et al. 2025 as the earlier link between wiring variation and
  recorded variation.
- P1 does not hold: the document says that no relation was detected and that, given the power above, this is
  uninformative. The claim is unchanged. It is reported, not dropped.
- Either way the claim about real individuals stays off the table.

## Checks before the real run

`scripts/al_recorded.py --dry` runs the whole pipeline with every amplitude replaced by a random number, so that
counts, inclusion and the report can be checked without seeing a recorded value. Dry output is deleted afterwards.

## What this cannot show

Calcium in a glomerulus is not the spike rate of a cell type. Flies differ in expression, preparation, imaging depth
and segmentation as well as in wiring, and those differences can depend on the glomerulus (size, depth). The three
connectomes differ in sex, imaging method and reconstruction as well as in the animal, and receptor-neuron
reconstruction is visibly uneven in the male and BANC data. Three animals give a very noisy spread. A rank relation
between two spreads is compatible with the wiring explanation and does not establish it.
