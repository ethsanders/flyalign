# Plan: why the Pacheco et al. 2021 checks failed (EXPLORATORY DIAGNOSIS)

**FROZEN 2026-12-09, before any of the computations below was run.** Exploratory diagnosis, not a test. Script
`scripts/diag_pacheco.py` (to be written after this commit); output `results/diag_pacheco/results.json`; report
`docs/diag_pacheco_results.md`.

## What this is and is not

`docs/pacheco_results.md` reports four planned checks of `docs/analysis_plan_pacheco.md` that did not hold: P1
(+0.366, one-sided p = 0.015 against 0.01), P2 (+0.212, p = 0.11), V1 (-0.580, n = 12) and V2 (-0.641, n = 12).
This plan asks why. **No failed test is re-scored.** The verdicts of P1, P2, V1 and V2 stand whatever is found here.
No p-value is computed for any modified version of P1, P2, V1 or V2; every modified statistic below is a descriptive
correlation coefficient. A variant that would have passed (for example a readout under which the P1 coefficient
exceeds the critical value) is reported as a description of where the shortfall sits, never as a pass, a corrected
result or a reason to change the claim. With the number of variants below, some will move the coefficient by chance;
the report says so next to them.

For reference: with n = 36 and one covariate (df = 33), the P1 coefficient needed for one-sided p < 0.01 is
r = 0.3916 (t = 2.4448; pure-Python t quantile, computed before freezing). The observed +0.366 is short of it by 0.026.

## What had been seen when this was written

`docs/analysis_plan_pacheco.md`, `docs/pacheco_results.md` (all numbers in it, including the per-neuropil table),
`scripts/pa_run.py`, `scripts/pa_analyze.py`, `results/pacheco/structure.json` (dataset names, shapes, label counts;
the file holds per-ROI median dF/F and z-scored traces of 183 timepoints, a stimulus index per timepoint (0 none,
1 pulse, 2 sine, 3 white noise) and a sex index per ROI), `docs/baker_results.md` (all numbers), the column names of
`results/baker/results.json` and `results/baker/mapping_neurons.csv`, and the meta file of the Baker single-zone runs
(`results/baker/sim/meta_flywire_zones.json`: FlyWire, JO-A 99 or JO-B 259 driven neurons, 80 Hz, 4 trials, no guard
trip). **Not seen:** any recorded dF/F value, any per-type model rate, any transmitter sign of JO or downstream types,
any per-neuropil residual, any of the quantities below.

## Data

All on disk or on the <cluster-login-host> cluster; nothing is downloaded.

- Model runs: `results/pacheco/sim/counts_{flywire,male}.npz` (rows: rates 20, 40, 80 Hz x 4 trials),
  `driven_{flywire,male}.npy`, `meta_*.json`; `results/baker/sim/counts_flywire_zones.npz` (rows: JO-A x 4 trials,
  JO-B x 4 trials, 80 Hz).
- Recorded file: `median_auditory_responses_wildtype.h5` (local copy `<local>\`; cluster copy
  `$DATA/pacheco_raw/`). Read in place as untrusted data, with `h5py`; nothing in it is executed.
- FlyWire neuropil tables `per_neuron_neuropil_count_{pre,post}_783.feather` (`$DATA/flywire_neuropil`).
- Connectomes: `x3_common.load3(('flywire', 'male'), rule='none')` with the environment of `cluster/job_pacheco.sh`
  (FlyWire v783; male CNS v1.0 official; each dataset's own transmitter signs), exactly as `pa_analyze.py`.
- Baker: `results/baker/mapping_neurons.csv` (class to FlyWire root) and the `table` of `results/baker/results.json`
  (class, `I_root`, `R`). Only values already reported in `docs/baker_results.md` are used; no Baker statistic is
  recomputed (Baker is diagnosed separately).

Step 0 of phase 2 records the SHA-256 of every input. If a file is absent on disk and on both clusters, every check
that needs it is reported as **needs data** and not attempted.

## Shared definitions

Exactly those of `scripts/pa_analyze.py`: the neuropil weight matrix W (FlyWire neurons x 36 neuropils), neuropil
size, recorded "where" (ROI count), model "where" (W' x [rate >= 1 Hz], 80 Hz, stimulated neurons included),
anatomy, hop distance, mean hop per neuropil, recorded variability, model difference d_mod, the partial Spearman
`pspear`. "r" below always means the `pspear` coefficient with the stated covariates, without its p-value.

- **Rank residual** e_j of a neuropil: the residual of rank(recorded "where") regressed on [1, rank(log size),
  rank(model "where")] across the 36 neuropils. Positive: more recorded auditory ROIs than size and model predict.
- **Net input** of a neuron: I = C' x rate (signed synapse counts, presynaptic rows, times presynaptic rate in Hz;
  the definition in `scripts/bk_analyze.py`), from the 80 Hz FlyWire run.
- **Recorded response of an ROI to stimulus s** (s = pulse, sine, noise): timepoints in timestamp order; a stimulus
  window is a maximal run of consecutive timepoints with index s; its baseline is the up to 10 index-0 timepoints
  immediately before it (all index-0 timepoints if none precede it; counted and reported). Response = mean of the
  z-scored trace over the window(s) of s minus the baseline mean. An ROI **responds to s** if |response| >= 1. Its
  **sign** is the sign of its response of largest magnitude among the three; ROIs responding to none are counted as
  unclassified.

## Check 0: reproduction (code check, first)

Recompute P1, P2, V1, V2 (r and n), the four "reported next to them" statistics and the per-neuropil table from the
inputs. **Pass:** every r equals `results/pacheco/results.json` to 4 decimals and every n is equal. On failure the
diagnosis stops and the discrepancy is reported; nothing else is computed.

## A. Where the P1 shortfall sits (descriptive; never a re-test)

**A1. Leave-one-type-out influence.** Computation: the active set at 80 Hz (FlyWire, rate >= 1 Hz, stimulated
neurons included) is grouped by FlyWire cell type (untyped active neurons each form their own group). For each group
g, model "where" is recomputed with g removed from the active set, and r_-g = pspear(recorded, where_-g, log size).
Influence d_g = r_-g minus the full r. Reported: every group, sorted by d_g, with its neuron count, mean rate, and
its three neuropils of largest weight. Data: Pacheco 80 Hz FlyWire run, W, recorded counts.
Reading, fixed now (hypothesis: "a few cell types carry the shortfall"):
- supports: the largest single d_g >= +0.026, or the three largest positive d_g sum to >= +0.05;
- refutes (the shortfall is diffuse): every |d_g| < 0.01;
- otherwise: does not decide.

**A2. Leave-one-neuropil-out and residuals.** Computation: d_j = r with neuropil j removed (n = 35) minus the full r,
for each of the 36 neuropils; plus e_j. A neuropil is **unreached** if its model share (`model_share` in the results
table) is below 0.001 and its mean hop distance is at least 3.0. Data: as A1.
Reading (hypothesis: "the shortfall comes from recorded activity in neuropils the model does not reach in 0.5 s"):
- supports: at least 4 of the 5 neuropils with the largest d_j are unreached;
- refutes: at most 1 of those 5 is unreached;
- otherwise: does not decide.

**A3. Readout threshold and zero ties.** Computation: the number of neuropils whose model "where" is exactly 0; r
for these alternative model readouts: (i) any spike (rate > 0), (ii) rate-weighted (W' x rate), (iii) rate >= 2 Hz,
(iv) rate >= 5 Hz; and the number of zero ties under each. Data: as A1.
Reading (hypothesis: "the binary 1 Hz readout and its zero ties cost P1"):
- supports: (i) or (ii) raises r by >= 0.05 and reduces the zero ties by >= 5 neuropils;
- refutes: every alternative is within +/-0.02 of the full r;
- otherwise: does not decide.

**A4. Inhibition invisible to the readout.** The model has no resting activity, so an inhibited neuron cannot fire
less than zero; recorded calcium can fall. Computation, recorded side: the share of auditory ROIs with negative sign,
overall and per neuropil (and the unclassified count). Model side: theta = the median net input I of the non-driven
FlyWire neurons firing between 1 and 2 Hz (the excitation that just makes a neuron fire; if fewer than 5 such
neurons, the 10th percentile of I over the active non-driven neurons); model "where" with inhibited neurons added:
W' x [rate >= 1 Hz or I <= -theta]; r of that readout; per neuropil the inhibited input share
h_j = W' max(-I, 0) / W' |I|, and its Spearman coefficient with the recorded negative share (descriptive).
Data: h5 (z-scored traces, stimulus index, timestamps), connectome, 80 Hz FlyWire run.
Reading (hypothesis: "the recorded 'where' includes inhibited regions the model cannot show"):
- refutes on the recorded side: fewer than 10 % of classified ROIs are negative;
- supports: at least 10 % negative and the readout with inhibited neurons raises r by >= 0.05;
- refutes on the model side: at least 10 % negative but the change in r is <= +0.01;
- otherwise: does not decide.

## B. Why V1 and V2 point the wrong way

The coefficients -0.580 and -0.641 come from 12 neuropils. Each check below reports, besides its reading, the V1-type
Spearman coefficient of its modified model difference with recorded variability (no p).

**B0. Leave-one-neuropil-out.** Computation: the V1 coefficient with each of the 12 neuropils removed (n = 11).
Reading ("one neuropil carries the inversion"): supports if any single removal gives a coefficient >= 0; refutes if
every removal leaves it <= -0.3; otherwise does not decide.

**B1. Sign errors in inputs.** Computation: (i) for the driven JO neurons of each connectome, per zone (A, B) and
side, the fraction of output synapses with negative sign; (ii) for each shared type with weight in the 12 neuropils,
its majority output sign in each connectome (sign of its summed signed output synapses); per neuropil the type-weight
share s_j of types whose sign differs between the connectomes; (iii) Spearman(s_j, d_mod) and Spearman(s_j,
recorded variability). Data: both connectomes, W, the shared-type list of `pa_analyze.py`.
Reading (hypothesis: "transmitter-sign disagreement between the connectomes makes the model difference, and the
inversion"):
- supports (difference): the JO negative fractions differ between the connectomes by >= 0.2 in any zone and side, or
  Spearman(s_j, d_mod) >= +0.5 with s_j > 0 in at least 6 of the 12 neuropils;
- supports (inversion as well): the above and Spearman(s_j, recorded variability) <= -0.3;
- refutes: the JO fractions agree within 0.05 in every zone and side and |Spearman(s_j, d_mod)| < 0.3;
- otherwise: does not decide.
Descriptive: d_mod recomputed without the sign-disagreeing types.

**B2. Readout floor of near-silent types.** Computation: (i) per neuropil, the type-weight share q_j of included
types whose larger rate across the two animals is below 1 Hz; (ii) a within-animal noise floor: d_mod's formula
applied to the same animal's trials {0, 1} against trials {2, 3} at 80 Hz, same weights and inclusion rule, for
FlyWire and for the male, averaged: d_noise_j; (iii) d_mod restricted to types at >= 1 Hz in either animal (neuropils
keeping fewer than 20 types are reported as not computable). Data: Pacheco 80 Hz runs of both animals, W.
Reading (hypothesis: "the model difference is mostly spike-count noise of near-silent types"):
- supports: the median over the 12 neuropils of d_noise_j / d_mod_j is >= 0.5 and Spearman(d_noise, d_mod) >= +0.5;
- supports (inversion as well): the above and Spearman(d_noise or q, recorded variability) <= -0.3;
- refutes: the median ratio is < 0.2 and Spearman(d_noise, d_mod) < +0.3;
- otherwise: does not decide.

**B3. Name mapping.** The male cell type is `flywireType` where given, else the male `type` (`Brain.malecns_official`).
Computation: for each shared type, male / FlyWire neuron count; a type is **suspect** if the ratio is outside
[0.5, 2]. Per neuropil, the type-weight share of suspect types (m_j) and the FlyWire weight share on non-sensory typed
neurons whose type is absent from the male (u_j); Spearman of each with d_mod. Data: both connectomes, W.
Reading (hypothesis: "type-matching errors make the model difference"): supports if Spearman(m_j, d_mod) >= +0.5 or
Spearman(u_j, d_mod) >= +0.5; refutes if both |coefficients| < 0.3; otherwise does not decide. Descriptive: the five
highest-weight suspect types per neuropil.

**B4. Input-size asymmetry.** FlyWire drives 358 JO neurons, the male 138. Computation: d_mod with FlyWire at the
rate in {20, 40, 80} Hz whose driven input (neurons x rate) is closest to the male's at 80 Hz, and its V1-type
coefficient; descriptively the full 3 x 3 grid of rate pairs. Data: Pacheco runs of both animals at all three rates.
Reading (hypothesis: "the unequal JO drive shapes the model difference and the inversion"): supports if the
matched-input coefficient is >= -0.180 (at least 0.4 above -0.580); refutes if it lies within 0.2 of -0.580;
otherwise does not decide.
*Needs GPU simulation if B4 supports (B4-GPU):* FlyWire with a random subset (seed 20261209) of JO-A and JO-B
neurons per side of the male's size (JO-A 18 / 32, JO-B 59 / 29), 80 Hz, 4 trials, 0.5 s, same guard and seeding
rule as `pa_run.py`; one Slurm GPU job on <cluster-login-host> (`cluster/README.md`, `HANDOFF.md`; L40S node); then B4's
computation and reading on that run. Run only after the phase-2 report and on instruction.

**B5. Recorded side: sexes pooled.** The recordings include female and male flies (sex index per ROI); recorded
variability pools them, while d_mod is a female-versus-male difference. Computation: check that each fly carries one
sex index (otherwise B5 is not computable); recorded variability within female flies only and within male flies only
(same rule, neuropils with >= 10 qualifying flies of that sex); between-sex distance b_j = 1 minus the cosine between
the female-pooled and the male-pooled response-type distributions of the neuropil; Spearman(d_mod, b_j). Data: h5
labels (fly, neuropil, response type, sex).
Reading (hypothesis: "pooled between-fly variability is the wrong counterpart of a between-connectome difference"):
supports if Spearman(d_mod, b_j) >= +0.3; refutes if <= -0.3; otherwise does not decide.

## C. Stimulus mismatch (Poisson JO drive against pulse, sine and noise)

**C1. Drive level.** Computation: P1's r and V1's coefficient at 20 and 40 Hz (existing runs, no guard trips), next
to 80 Hz. Reading ("drive level matters"): supports if the P1 r range across the three rates is >= 0.1; refutes if
<= 0.03; otherwise does not decide.

**C2. Zone.** Computation: P1's r with model "where" from the JO-A-only and from the JO-B-only FlyWire runs
(`results/baker/sim`, 80 Hz, both sides). Descriptive; feeds C3.

**C3. Recorded stimulus.** Computation: recorded "where" per stimulus (ROIs responding to s, per neuropil) and r of
each against the 80 Hz model "where"; descriptively the 3 x 3 table of recorded stimulus (pulse, sine, noise) by
model drive (both zones, JO-A only, JO-B only).
Reading (hypothesis: "pooling three recorded stimuli against one model drive costs P1"): supports if the r of the
three stimuli spans >= 0.1 or any reaches >= 0.416 (0.05 above the full r); refutes if all three lie within 0.03 of
each other and of the full r; otherwise does not decide.

Temporal structure (pulse trains against a continuous tone) cannot be told apart by a model with no receptor stage
and Poisson drive. A patterned-drive simulation would need a new model input and GPU runs; it is **not planned here**
and would need its own frozen plan.

## D. Same types in Baker et al. 2022

Baker uses the same 80 Hz simulation (`results/pacheco/sim`) and found the opposite of its prediction: classes the
model drives least (net inhibition) respond most. This asks whether that failure and the P1 shortfall sit in the
same place.

**D1.** Computation: for each of the 25 Baker classes, its FlyWire neurons (`mapping_neurons.csv`), how many fire
>= 1 Hz at 80 Hz, and its dominant neuropil (largest summed W among the 36); that neuropil's e_j (above) and d_j
(A2). Groups: G- (Baker `I_root` <= 0) and G+ (`I_root` > 0), values as reported in `docs/baker_results.md`.
Reading (hypothesis: "one model-side failure, neurons that are inhibited or silent in the model but respond in
recordings, underlies both"):
- supports: >= 70 % of G- classes have a dominant neuropil with e_j > 0, that share exceeds G+'s by >= 0.25, and A4
  is not refuted on the recorded side;
- refutes: G-'s share is <= 50 % or not above G+'s;
- does not decide: otherwise, or if either group has fewer than 5 classes.
Descriptive: the per-class table, and the A1 influence of every FlyWire type that contains Baker neurons.

## Execution

Phase 2, only on instruction. All checks except B4-GPU need no simulation. They need the connectomes and neuropil
tables, which live on the cluster: one CPU Slurm job on the node holding `$DATA` (nvidia-l40s; `CPU_NODE` in
`cluster/site.env`), every remote command under a hard timeout. Outputs are copied back and the report is written by
a script from `results/diag_pacheco/results.json`. Every number in the report comes from that file.

## What the outcomes mean

Each hypothesis is reported as supported, refuted or not decided by the rules above, with its numbers. Several may
be supported at once; the report does not rank them beyond what the rules say. Nothing here changes a verdict of
`docs/pacheco_results.md` or the claim's wording. A supported cause is a candidate explanation from an exploratory,
post hoc analysis and is called that.
