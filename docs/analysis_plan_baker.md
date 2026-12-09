# Plan: the model against recorded auditory responses of identified cell types (Baker et al. 2022)

**FROZEN 2026-12-08**, before any model-versus-recording statistic is computed and before the dry run. Scripts
`scripts/bk_run.py` (S1 simulation), `scripts/bk_analyze.py` (analysis and dry run), `scripts/bk_report.py`;
output `results/baker/` and `docs/baker_results.md`. Candidate 1 of `docs/recordings_scouting.md`.

## What this is and is not

A check of the model against recordings of identified cell types, in the stimulus regime of the Pacheco check
(`docs/pacheco_results.md`). It is **not** a test of the paper's claim: no recorded fly has a connectome. S2 below is
the only part that touches the claim (female recordings scored against the female and the male connectome) and it is
secondary and underpowered.

## Data

- Recordings: Baker, C. A., McKellar, C., Pang, R., Nern, A., Dorkenwald, S., Pacheco, D. A., Eckstein, N., Funke, J.,
  Dickson, B. J. & Murthy, M. *Curr. Biol.* **32**, 3317–3333.e7 (2022), doi 10.1016/j.cub.2022.06.019; data
  doi 10.34770/7zem-x425 (Princeton Data Commons, CC BY-NC-ND 4.0). Downloaded 2026-12-08 on <cluster-login-host> only, into
  `~/incoming_baker/` (no login, nothing accepted; direct links from the public catalogue record
  `datacommons.princeton.edu/discovery/catalog/doi-10-34770-7zem-x425.json`). SHA-256:
  `Baker_et_al_CB_psn_responses.mat` 88a5af17...ae05, `Baker_et_al_CB_ipiFreq_responses.mat` 07a41a4c...775a,
  readme da7cba2c...67ae. The data are not copied into git; only per-class derived statistics are committed.
- Paper supplement (publisher's site, on the cluster only): Document S1 (Table S2: split-GAL4 line to cell class) and
  Table S3 (`mmc2.xlsx`: every reconstruction's name, FlyWire coordinate and two root IDs, v11 and v274).
- FlyWire v783 annotations (Schlegel et al. 2024, supplemental file 1) as already on the cluster.
- Only the file with pulse, sine and noise (`psn`, 143 female flies, 39 lines) is used. The IPI / carrier-frequency
  file is not used.

## What had been seen when this was written

- The readme; variable names, shapes and dtypes of both files; the line key; the number of flies per line; the
  stimulus on/off vector (300 frames at 8.5 Hz, stimulus frames 84 to 169) (`results/baker/structure.json`).
  **No response value, no summary of any response array.**
- Table S2 and Table S3 in full, and the FlyWire annotations (they are the predictor side).
- The mapping below and its outcome (`results/baker/mapping.json`): 25 recorded classes map to FlyWire.
- A testability pilot on the model side only (`scripts/bk_pilot.py`, `results/baker/pilot.json`; counts only, no
  per-class value): of the 25 classes, **20 have a mean rate below 1 Hz** in the existing 80 Hz runs (17 exactly
  zero); the signed net synaptic input (defined below) is zero for 2, positive for 10 and negative for 13. Under the
  scouting report's silent-type rule (more than a third silent makes a rate test not decidable) a rate-based P1 is
  not decidable, so the primary model quantity was changed to net synaptic input **before** freezing, because of this
  pilot. This is a choice made with the model side partly in view and is said so.
- From the paper: its abstract (types' responses are predictable from their inputs) and the supplement's figure
  legends (some types are net inhibited by song; a song-mode preference index exists). No figure values were read.

## Cell-type mapping (rule; `scripts/bk_map.py`)

1. Line to class: Table S2; the class is the first name given (e.g. `B1 [S7,S12] / aPN1` is B1, `AVLP_pr23 / AV2`
   is AVLP_pr23, `IPS_pr01/ WED-PN1` is IPS_pr01).
2. Class to reconstructions: Table S3 rows named `<class>_<side><k>` or `<class>-<subtype>_...` (B1-1 to B1-u,
   WED-VLP-1 and -2).
3. Reconstruction to a v783 neuron: the Table S3 v274 root if it is a v783 root; else the v11 root if it is; else the
   annotated v783 soma within 2 um of the Table S3 coordinate, if the second-nearest soma is at least 4 um away and
   the neuron is not already taken. The Table S3 coordinate is a soma position: on the 61 reconstructions whose root
   survived and that qualify, the soma rule returns that root 61 times out of 61. Otherwise unmapped.
4. Independent check against FlyWire: the v783 `cell_type` and `super_class` of every mapped neuron are recorded in
   `results/baker/mapping.json`. No third-party audit is used.

Outcome: 409 of 568 reconstructions map (346 by root, 63 by soma). Of the 39 recorded lines, 25 have mapped neurons
(293 neurons) and at least 3 flies each; 13 lines have no reconstruction and SAD_pr01's two reconstructions do not
map. **n = 25 classes.** The FlyWire cell types of a class are not pure (a class's reconstructions cover part of its
FlyWire types; purity 0.29 to 1.0), so the type-based route (used for S2) is coarser than the root-based route.

## Model

- Runs: the existing Pacheco runs (`results/pacheco/sim`): FlyWire and male CNS (official files, calibrated, each
  dataset's own transmitter signs), every JO-A and JO-B neuron on both sides at **80 Hz** (the rate fixed by the
  Pacheco plan's rule), 4 trials of 0.5 s; no guard trips. No new run for P1, P2 or S2.
- New runs for S1 only (`scripts/bk_run.py`): FlyWire, JO-A alone and JO-B alone (both sides), 80 Hz, 4 trials,
  0.5 s, same guard. If any trial trips the guard, S1 is not testable.
- Rate of a neuron: spikes over trials and time. **Net synaptic input** of a neuron: sum over presynaptic neurons of
  signed synapse count times presynaptic rate (synapses x Hz; the model's predicted drive, which can be negative).
- Model value of a class (primary, root-based): mean net input over its mapped neurons (FlyWire).
- Type-based value (S2): mean net input over all neurons whose cell type is one of the class's FlyWire types, in
  FlyWire and in the male CNS (male cell type = `flywireType` where given, as everywhere in the project).
- Anatomy alone: per neuron, the share of its input synapses (absolute counts) that come from neurons at hop distance
  0 or 1 from the stimulated neurons (hops through connections of at least five synapses, as in the Pacheco plan),
  i.e. input arriving within two synaptic steps of Johnston's organ; class mean.

## Recorded quantity

Per fly and stimulus s (pulse, sine, noise): mean dF/F over the stimulus frames minus mean dF/F over the frames
before the first stimulus frame (NaN frames ignored). Per fly: mean over the three stimuli (the model has one
stimulus for all three). **Class response R = median over the class's flies.** Classes need at least 2 flies.
For S1: R_pulse and R_sine are the medians over flies of the pulse and sine values; preference index
PI = (R_pulse - R_sine) / (|R_pulse| + |R_sine|).

## Predictions and tests

- **P1 (the model ranks the cell types' responses).** Spearman correlation across the 25 classes between the model
  value (root-based net input) and R is positive, one-sided permutation p < **0.01** (100,000 permutations, seed 0;
  p = (1 + count of permuted >= observed) / (1 + 100,000)). Whether p < 0.05 is also reported, labelled as the lower
  bar (power below); the verdict is at 0.01.
- **P2 (beyond anatomy).** Partial Spearman of model value and R controlling for anatomy alone: positive, one-sided
  p < 0.05 (t distribution, n - 3 df, as in `scripts/pa_analyze.py`). Anatomy alone against R reported beside it
  (Spearman, permutation p). No expectation.
- **S1 (secondary; pulse versus sine).** Spearman between the model index M = (I_A - I_B) / (|I_A| + |I_B|)
  (I_A, I_B: class net input under JO-A alone, JO-B alone) and PI: positive, one-sided permutation p < 0.05. Classes
  with I_A = I_B = 0 are left out. The direction (zone A carries pulse more than zone B; zone B the low-frequency sine)
  is an **assumption** from the literature (Kamikouchi et al. 2009; Yorozu et al. 2009), not a measured mapping.
- **S2 (secondary; female model fits better than male).** Over classes with at least one male neuron of the class's
  FlyWire types (22 by the pilot): rho_F = Spearman(FlyWire type-based value, R), rho_M = Spearman(male type-based
  value, R). Holds if rho_F - rho_M > 0 with paired bootstrap one-sided p < 0.05 (10,000 resamples of classes, seed
  0; p = share of resampled differences <= 0). Expected to be underpowered.
- Reported without a verdict: P1 with mean rate instead of net input (20 of 25 classes below 1 Hz, so not decidable
  by the silent-type rule); P1 with the FlyWire type-based value.

## Silent types, ignition, decidability

- A class whose model value is exactly zero enters as a tie at zero. If more than a third of the classes (9 or more)
  have zero net input, P1 and P2 are **not decidable** (the pilot found 2).
- If the 80 Hz runs had tripped the guard P1, P2 and S2 would be not decidable (they did not).
- S1 is not testable if a single-zone run trips the guard.

## Dry run (before the real analysis)

`bk_analyze.py --dryrun 1000`: the 143 flies' line labels are shuffled (seed 1) 1,000 times and P1 is run on each
shuffle (2,000 permutations each). The share of shuffles with p < 0.01 should be near 0.01 and with p < 0.05 near
0.05. It checks the code end to end and the calibration of the test; it computes no real statistic. If it exposes a
code error, the code is fixed and the fix listed under deviations; the plan does not change. If the share below 0.05
exceeds 0.08, the test is reported as miscalibrated beside the verdict.

## Power (simulated, bivariate normal, 20,000 draws; Monte Carlo error about 0.005)

| n | rho 0.3 | 0.4 | 0.5 | 0.6 | 0.7 |
|---|---|---|---|---|---|
| 25 (P1) | 0.42 / 0.17 | 0.63 / 0.33 | 0.82 / 0.56 | 0.94 / 0.78 | 0.99 / 0.94 |
| 22 (S2 per model) | 0.37 / 0.15 | 0.56 / 0.28 | 0.76 / 0.49 | 0.90 / 0.72 | 0.98 / 0.90 |

Cells: power at alpha 0.05 / 0.01. At the planned 0.01, P1 has about even odds if the true rank correlation is 0.5
and about 0.8 at 0.6. P2 loses about one unit. S2 compares two correlations on the same 22 classes; its power for a
difference of 0.2 or less is low, and a null there is uninformative.

## What each outcome means

- P1 holds: across identified auditory cell types, the model's predicted drive under Johnston's-organ input ranks the
  recorded calcium responses. A check of the model, not of the claim.
- P1 fails: at cell-type level these recordings do not support the model's ranking of auditory responses; reported as
  prominently as a pass would be. With n = 25 a miss at 0.01 does not exclude a moderate true correlation.
- P2: whether the simulation adds to counting synaptic steps from Johnston's organ. Either way reported.
- S1, S2: secondary; a pass is suggestive, a miss uninformative unless the estimate is clearly negative.
- Whatever happens, the paper's claim wording does not change: it is about simulations.

## Limits known in advance

dF/F depends on each line's expression level and on calcium dynamics, not only on drive; all recorded classes were
selected as auditory, which narrows the range; Table S3 covers a subset of each class's neurons; 0.5 s of model
activity stands for 10 s of song and for three different stimuli; the model has no receptor stage, so pulse and sine
differ only through the zone assumption in S1; the line labels stand for cell classes as Table S2 names them.
