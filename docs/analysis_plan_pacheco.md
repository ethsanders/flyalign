# Plan: the model against recorded auditory activity by neuropil (Pacheco et al. 2021)

Written 2026-12-02, before the simulation and the analysis are run. Scripts `scripts/pa_run.py`, `scripts/pa_analyze.py`,
`scripts/pa_report.py`; output `results/pacheco/` and `docs/pacheco_results.md`.

## What this is and is not

A check of the model in the stimulus regime the study relies on, and one comparison that involves the study's own
quantity. It is **not** a test of the claim: no recorded fly has wiring (`docs/recorded_activity_datasets.md`, last
section). Nothing here can make the claim about real brains.

## What had been seen when this was written

- The structure of the recorded file (`results/pacheco/structure.json`): the number of auditory regions of interest
  per neuropil, per fly and per response-type label, and in how many flies each neuropil has regions. No response
  value and no statistic of the response arrays. No count split by sex within a neuropil.
- The paper's text, including that responses are most alike across flies in AMMC, SAD, WED and GNG and more variable
  further along, and the canonical pathway (Johnston's organ to AMMC, then WED and the ventrolateral protocerebrum).
- The names in the FlyWire neuropil tables (`results/pacheco/flywire_neuropil_structure.json`): 36 of the file's 41
  names match; the other five are tracts and are left out.
- The model has never been run with the stimulus below, and no neuropil projection of any model activity exists.
- So the recorded side of P1 is not blind (I have seen the counts and I know the textbook pathway). The model side is.

## Simulation

FlyWire and the male CNS (official files, calibrated as in the official rerun; each dataset's own transmitter signs).
Stimulus: every Johnston's-organ neuron of zones A and B, **on both sides**, driven at one rate; zones A and B are the
sound receivers. Rates 20, 40 and 80 Hz, four trials each, 0.5 s, the usual ignition guard. **The rate used is the
highest of the three at which no trial trips the guard in either animal.** If all three trip it, the study is not
testable and nothing is analysed. The recorded stimuli (pulse, sine, noise) cannot be told apart in the model, which
has no receptor stage; the recorded quantities below pool the three.

## Quantities

A neuron's rate is its mean over trials. A neuron's weight in a neuropil is its number of input plus output synapses
there (FlyWire tables, Zenodo 10676866; left and right neuropils summed, because the recordings are mirrored onto one
hemisphere). Neuropil size is the sum of weights. Hop distance is counted from the stimulated neurons through
connections of at least five synapses, capped at 6.

- Recorded, **where**: the number of auditory regions of interest in the neuropil, all flies pooled.
- Model, **where**: the neuropil's weight on neurons firing at 1 Hz or more (FlyWire; stimulated neurons included,
  because the recordings are pan-neuronal and include sensory terminals).
- Anatomy alone: the neuropil's weight on neurons at hop distance 2 or less.
- Recorded, **variability between flies**: the authors' index rebuilt from the file. For each fly with at least five
  regions in the neuropil, the distribution of its regions over the 18 response types; similarity is the mean cosine
  between flies; variability is one minus it. Neuropils with at least ten such flies.
- Model, **difference between the two connectomes**: over cell types present in both animals (non-sensory), one minus
  the weighted correlation between the two animals' mean rates per type; weights are the type's weight in the
  neuropil (from FlyWire); types silent in both animals are left out; at least 20 types, otherwise the neuropil is
  left out.
- Covariates for the variability comparison: the neuropil's weighted mean hop distance, and the log of the median
  number of regions per fly (few regions make a noisy distribution).

Partial correlations are Spearman: all variables are ranked, the two of interest are regressed on the covariates, and
the residuals correlated (one-sided p from the t distribution with n minus 2 minus the number of covariates degrees
of freedom).

## Predictions and tests

- **P1 (the model puts the activity in the right places).** Across the 36 neuropils, the partial correlation between
  recorded and model "where", controlling for log neuropil size, is positive with one-sided p < 0.01.
- **P2 (the dynamics add to the anatomy).** The same, controlling also for "anatomy alone": positive with one-sided
  p < 0.05. No expectation; reported either way, next to the partial correlation of "anatomy alone" with recorded
  "where" controlling for size.
- **V1.** Across the neuropils that qualify, Spearman correlation between the model difference and the recorded
  variability is positive, one-sided p < 0.05. Both are expected to grow with distance from the periphery, so V1 alone
  shows little.
- **V2 (the comparison that would mean something).** The same as a partial correlation controlling for both
  covariates: positive, one-sided p < 0.05. With about twenty neuropils the power is low; a null is uninformative.

## What each outcome means

- P1 holds: in this stimulus regime the model's activity lands where auditory activity was recorded, beyond what
  neuropil size explains. Stated as a check of the model, with the limits below.
- P1 fails: at neuropil level the model's placement of sound-driven activity is not supported. That is a limit on how
  far the simulated result can be read as being about brains, and is reported as prominently as a pass would be.
- P2: says whether the simulation adds to counting synaptic steps. Either way reported.
- V2 holds: suggestive, and called that. V2 fails: uninformative.
- Whatever happens, the claim's wording does not change: it is about simulations.

## Limits known in advance

Regions in the file are only those the authors classed as auditory; how many regions were examined per neuropil is
not in the file, so the recorded "where" depends on neuropil size and on which flies covered it. Each fly was imaged
over a quarter of the brain. Calcium in neuropil is not spike rate. The model's neuropil placement of male neurons
uses FlyWire's by cell type. One model stimulus stands for three recorded ones.
