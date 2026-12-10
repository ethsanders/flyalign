# Plan: why the model inverts the Baker et al. 2022 ranking (exploratory diagnosis)

**EXPLORATORY DIAGNOSIS. FROZEN 2026-12-09, before any of the computations below has been run.** Scripts
`scripts/bd_anatomy.py` (candidates 1 to 7 and 9; local, CPU, no simulation), `scripts/bd_record.py` (candidate 8;
<cluster-login-host>, CPU job), `scripts/bd_report.py`; output `results/baker_diag/` and `docs/baker_diag_results.md`.

## What this is and is not

- It tries to explain the failure reported in `docs/baker_results.md` (plan `docs/analysis_plan_baker.md`): across
  25 recorded auditory classes, root-based net synaptic input against recorded response gave Spearman **-0.677**
  (P1), and P1, P2, S1 and S2 all did not hold.
- **No failed test is re-scored.** P1, P2, S1 and S2 keep their verdicts whatever is found here. Nothing below is a
  new test of the model; every correlation below is descriptive. A variant of the model that "fits" after a change
  chosen with the recordings in view is a hypothesis for a future frozen test, not a result.
- With about 40 descriptive statistics on 25 classes, some will look striking by chance. Only the rules fixed below
  decide what each candidate's outcome is called. All candidates and all their numbers are reported, whatever they say.
- The paper's claim wording does not change (it is about simulations).

## What had been seen when this was written

- Everything in `docs/baker_results.md`, including its per-class table (recorded R, R_pulse, R_sine, root net input,
  mean rate, anatomy share). So some descriptive counts in candidate 2 are partly known in advance: the four classes
  with the highest R (AVLP_pr02, WED-VLP, AVLP_pr01, WED_pr01) have negative net input and mean rate at or near
  0 Hz, and the one class with negative R (WED_pr02) has positive net input. This is said here so it is not later
  presented as a finding of this plan.
- The code of `scripts/bk_*.py`, `scripts/x3_common.py`, `src/flyalign/sim_torch.py`; the column names of the FlyWire
  v783 annotation table (`top_nt`, `top_nt_conf`, `known_nt`, `synonyms`, ...), of `Connectivity_783.parquet`
  (`Excitatory` per row) and of the male CNS transmitter table. **No per-neuron transmitter value, confidence,
  presynaptic partner or JO-subtype input of any recorded class has been looked at.** The recorded per-fly data have
  not been opened since the Baker run.

## Inputs (all already on disk or on the cluster; nothing is downloaded)

- Model rates: `results/pacheco/sim` (FlyWire, JO-A + JO-B both sides, 20, 40 and 80 Hz, 4 trials of 0.5 s) and
  `results/baker/sim` (JO-A alone, JO-B alone, 80 Hz). Rate vector r = spike count / 0.5 s, mean over the 4 trials,
  exactly as in `scripts/bk_analyze.py`.
- Connectome: FlyWire v783 Shiu files (`Connectivity_783.parquet`, `Completeness_783.csv`) and annotations
  (Schlegel et al. 2024, supplemental file 1), local copies in `<data>\flywire783\` (SHA-256 checked
  against the run metadata in step 0). Loaded through `flyalign` as in `bk_analyze.py`, FlyWire only.
- Classes and roots: `results/baker/mapping.json`, `results/baker/mapping_neurons.csv`.
- Recorded class values: `results/baker/results.json` (R, R_pulse, R_sine per class).
- Candidate 8 only: the recorded file `Baker_et_al_CB_psn_responses.mat` in `~/incoming_baker/` on <cluster-login-host>
  (read in place with scipy.io, as before; only per-class statistics leave the cluster).
- Local runs use `python -I` with `FLYALIGN_FW_DATA` and `FLYALIGN_FW_ANNOT`
  pointing at the local copies.

## Common definitions

- C: signed FlyWire synapse-count matrix as simulated (rows presynaptic; sign from the Shiu file's `Excitatory`).
- Contribution of presynaptic neuron i to neuron j: c_ij = C_ij x r_i (synapses x Hz). Net input I_j = sum_i c_ij;
  excitatory input E_j = sum of positive c_ij; inhibitory input H_j = sum of |negative c_ij|. Class values are means
  over the class's mapped roots (as P1).
- rho0 = Spearman(I, R) over the 25 classes, recomputed in step 0.
- For every Spearman reported: 95 % bootstrap interval over classes (10,000 resamples, seed 0) and a two-sided
  permutation p (10,000 permutations, seed 0), both labelled descriptive.
- "Negative classes": the classes with I < 0 (13 by the pilot); "positive classes": I > 0 (10).
- First-order recomputation: when a sign or a connection is changed, I is recomputed with **the rates r held fixed**.
  This answers "how much of the inversion is carried by these synapses in the run that was scored", not "what would
  the model do". Whether a first-order effect survives the network's response needs a new simulation (G1 below).

## Step 0: reproduction gate

Recompute, from local files, I, rate and the anatomy share for the 25 classes, and rho0. They must equal
`results/baker/results.json` (I to 0.1 synapse x Hz, rho0 to 1e-4). Also report the share of active presynaptic
partners of the 25 classes (r_i > 0, C_ij != 0) whose Shiu sign disagrees with the sign implied by their annotation
`top_nt` (gaba or glutamate negative, all else positive). If the reproduction fails, stop and report; nothing below
is computed.

## Candidates

Each candidate ends in **SUPPORTED**, **REFUTED** or **NOT DECIDED**, by the rule given with it. Candidates are not
exclusive; several may be supported.

### 1. Transmitter-sign errors on the inputs of the inverted classes

Data: annotation `top_nt`, `top_nt_conf`, `known_nt` for every active presynaptic partner of the 25 classes.

Computation:
- 1a. Share of the inhibitory input H of the 13 negative classes (summed) that comes from presynaptic neurons with
  `top_nt_conf` < 0.5; the same at < 0.7. Per class as well.
- 1b. Flip every inhibitory presynaptic neuron with `top_nt_conf` < 0.5 to excitatory; recompute I (first order) and
  rho. Secondary: threshold 0.7.
- 1c. Flip every presynaptic neuron (either sign) with `top_nt_conf` < 0.5; recompute rho. Secondary: 0.7.
- 1d. Where `known_nt` is given (literature), use it for the sign instead of the prediction; recompute rho.

Rule (primary variant 1b at 0.5; 1c and 1d are each judged by the same thresholds and reported separately):
- SUPPORTED if rho' >= 0.
- REFUTED if rho' - rho0 < +0.15 **and** the low-confidence share in 1a (at 0.5) is below 0.20.
- NOT DECIDED otherwise (including "rho rises by 0.3 or more but stays negative", which is reported as a partial
  effect).

### 2. The readout: GCaMP signal versus model spikes

Data: r, I, E, H, R; the LIF code.

Computation:
- 2a. Floor: how many of the 12 highest-R and of the 13 lowest-R classes have mean rate < 1 Hz, and exactly 0 Hz.
- 2b. Where the anti-correlation lives: Spearman(I, R) within the 20 classes with rate < 1 Hz; within the 5 with
  rate >= 1 Hz (reported only, n = 5).
- 2c. Between sign or within sign: Mann-Whitney U of R between negative and positive classes, with the rank-biserial
  effect r_rb (positive means the negative classes respond more); Spearman(I, R) within the negative and within the
  positive classes.
- 2d. Rectified readout: Spearman(max(I, 0), R) (every negative class tied at 0, i.e. at floor).
- 2e. Subthreshold readout, analytically: in `sim_torch.py` a neuron that does not spike integrates
  dv/dt = (v_0 - v + g)/t_mbr with dg/dt = -g/tau and g incremented by w_syn x C_ij at each presynaptic spike, with no
  reversal potential, no nonlinearity below v_th, no spontaneous activity and no rebound conductance. Hence its
  time-averaged depolarisation is w_syn x tau x I (up to the edge of the 0.5 s window), a fixed multiple of I. This is
  confirmed by a single-neuron CPU computation with the project's simulator and synthetic Poisson input (no brain
  simulation): mean v - v_0 against w_syn x tau x I at three input levels, agreement within 5 %. If confirmed, a
  voltage readout ranks the non-spiking classes exactly as I does, so **no voltage simulation is run**. Also reported:
  the I at which mean depolarisation reaches threshold, (v_th - v_0) / (w_syn x tau), from the parameters.
- 2f. Disinhibition and rebound in the model: from the code (2e) the model has zero spontaneous activity and no
  rebound mechanism, so it cannot produce either; stated, not computed. Whether the recordings show them is
  candidate 8. Descriptive: for each negative class, whether its largest inhibitory presynaptic type is itself one of
  the 25 recorded classes, and that class's R.

Rule. The question is whether the inversion is a readout effect (the model puts the responsive classes below
threshold and at net inhibition, where neither rate nor a linear readout can rank them correctly):
- SUPPORTED ("inversion is a between-sign effect at the floor") if r_rb >= 0.5 in 2c **and** |Spearman| < 0.3 within
  both the negative and the positive classes.
- REFUTED if r_rb < 0.2, or if the within-negative-classes Spearman is <= -0.4 (a graded inversion among inhibited
  classes, which no floor or threshold readout produces).
- NOT DECIDED otherwise. 2a, 2b, 2d, 2e and 2f are reported without a verdict.

### 3. Mapping between Baker's classes and FlyWire

Data: `mapping.json`, `mapping_neurons.csv` (Table S3 name, root, how mapped, FlyWire `cell_type`,
`hemibrain_type`), annotation `synonyms`.

Computation:
- 3a. Root-only: drop soma-mapped neurons; recompute class I and rho over the classes that keep at least one neuron.
- 3b. Pure classes: rho over the classes whose mapped neurons all carry one FlyWire `cell_type`.
- 3c. Name check: for each class, list the FlyWire `cell_type`, `hemibrain_type` and any `synonyms` entry of its
  mapped neurons; a class is "inconsistent" if a published name of the class (the Table S2 names, e.g. B1 / aPN1,
  WED-VLP, AV2, WED-PN1) occurs in FlyWire's annotations for **other** neurons and not for the mapped ones. Rho with
  inconsistent classes removed (if none are inconsistent, 3c equals rho0).
- 3d. Influence: leave-one-class-out rho (all 25); the smallest number of classes whose removal (greedy, largest
  increase first) makes rho >= 0.
- Needs data (not done): which FlyWire neurons each split-GAL4 line actually labels (light-level to EM matches, e.g.
  NeuronBridge) and which hemisphere and neurites were imaged; neither is on disk or on the cluster.

Rule:
- SUPPORTED if rho >= 0 in any of 3a, 3b, 3c with at least 15 classes kept.
- REFUTED if rho <= -0.4 in each of 3a, 3b, 3c and 3d needs 5 or more removals.
- NOT DECIDED otherwise. 3d is also reported as a general fragility measure.

### 4. Stimulus mismatch: which Johnston's-organ neurons are driven

Data: FlyWire annotations (JO neurons: `cell_type` starting `JO-`, plus any `cell_class` or `cell_sub_class` value
naming Johnston's organ; the list of values used is written out); the driven set
`results/pacheco/sim/driven_flywire.npy`; the single-zone and multi-rate runs.

Computation:
- 4a. Counts of JO neurons by subtype (`cell_type`) and whether driven (JO-A*, JO-B* with a side are driven; JO-C*,
  JO-E*, JO-F*, unlabelled or side-less JO are not).
- 4b. For each class, unsigned input share within two steps from driven JO (s_D) and from undriven JO (s_U):
  d_Z(j) = sum over JO neurons i in Z of |C_ij| / in_j; s_Z(j) = d_Z(j) + sum over non-sensory k of
  (|C_kj| / in_j) x d_Z(k); class mean. Undriven fraction u = s_U / (s_U + s_D) (classes with both 0 left out).
- 4c. Spearman(s_U, R), Spearman(s_D, R), Spearman(u, R); median u among the 8 highest-R and the 8 lowest-R classes.
- 4d. Zone balance, from the existing single-zone runs: Spearman(I_A, R) and Spearman(I_B, R); also
  Spearman(I_A, R_pulse) and Spearman(I_B, R_sine).
- 4e. Drive level, from the existing Pacheco runs: rho with I from the 20 Hz and the 40 Hz runs (80 Hz is rho0).

Rule (on 4b, 4c):
- SUPPORTED if Spearman(s_U, R) >= +0.4 **and** Spearman(s_D, R) <= 0 **and** the median u of the 8 highest-R
  classes is >= 0.5.
- REFUTED if Spearman(s_U, R) <= +0.1 **or** the median u of the 8 highest-R classes is < 0.2.
- NOT DECIDED otherwise.
- Sub-results named separately: "zone balance" SUPPORTED if Spearman(I_A, R) >= 0 or Spearman(I_B, R) >= 0, REFUTED
  if both <= -0.4. "Drive level" SUPPORTED if rho >= 0 at 20 or 40 Hz, REFUTED if both <= -0.4. Otherwise NOT DECIDED.
- Interpretation fixed now: JO-C and JO-E respond mainly to static deflection (wind, gravity) in the literature, so a
  SUPPORTED outcome would not by itself say that song drives them; it would say the model's ranking of responsive
  classes depends on which JO population is driven.

### 5. Inhibition dominance by a few strong inputs

Data: c_ij for the 13 negative classes; presynaptic `cell_type`, `top_nt`, `top_nt_conf`, rate, hop distance from
the driven JO neurons (as in `bk_analyze.py`); signed counts alone for 5d.

Computation:
- 5a. Per negative class: share of H from its top 3 presynaptic neurons and from its top 3 presynaptic types; the
  number of presynaptic neurons that make up 80 % of H; transmitter (GABA, glutamate, other), confidence and rate of
  the top types.
- 5b. Hubs: inhibitory presynaptic types ranked by their summed |negative contribution| over the 25 classes; for the
  top 5, how many negative classes each reaches.
- 5c. Removal (first order): remove the outgoing synapses of the top 1 and of the top 3 inhibitory types of 5b;
  recompute rho.
- 5d. Pure anatomy, no rates: per class, the signed synapse balance (excitatory minus inhibitory input synapses over
  all input synapses), and its Spearman with R, to say whether the inhibition is in the wiring as a whole or arises
  from which presynaptic neurons the stimulus activates.

Rule:
- SUPPORTED if the median (over negative classes) top-3-neuron share of H is >= 0.5 **and** removing the top 3 types
  (5c) gives rho >= 0.
- REFUTED if the median top-3-neuron share is < 0.25 **and** removing the top 3 types raises rho by less than 0.15.
- NOT DECIDED otherwise. 5d is reported without a verdict.

### 6. Magnitude versus sign (added): does the model reach the right classes but with the wrong sign?

Data: E, H, I, R.

Computation: Spearman(|I|, R), Spearman(E, R), Spearman(H, R), Spearman(E + H, R), Spearman(E / (E + H), R) (classes
with E + H = 0 left out of the last).

Rule:
- SUPPORTED ("the stimulus reaches the responsive classes in the model; the sign or E/I balance of that drive is
  what is wrong") if Spearman(E + H, R) >= +0.4 or Spearman(H, R) >= +0.4.
- REFUTED if Spearman(E + H, R) <= +0.1 and Spearman(E, R) <= +0.1 (the responsive classes are not strongly reached
  at all; points to stimulus, mapping or the recordings).
- NOT DECIDED otherwise.

### 7. Glutamate convention (added)

The model treats glutamate as inhibitory (glutamate-gated chloride channels); glutamate is excitatory at some central
synapses. Data and computation: the share of H of the negative classes that is glutamatergic versus GABAergic (by
`top_nt`); treat every glutamatergic presynaptic neuron as excitatory and recompute rho (first order).
Rule: as candidate 1 (SUPPORTED if rho' >= 0; REFUTED if rho' - rho0 < +0.15 and the glutamatergic share of H is below
0.20; else NOT DECIDED).

### 8. Recording-side readout (added): dF/F scale, inhibition and offset responses in the recordings

Data: per-fly traces in the recorded file (<cluster-login-host>, a CPU Slurm job, 1 CPU, 15 min limit). Frames as before:
300 at 8.5 Hz, stimulus frames 84 to 169; baseline = frames before 84; offset window = frames 170 to 211 (about 5 s).

Computation, per fly and stimulus, then class = median over the class's flies (the flies used in `results.json`):
- 8a. Noise-normalised response z = (stimulus mean - baseline mean) / SD of the baseline frames; per fly the mean
  over the three stimuli.
- 8b. Offset response O = offset-window mean - baseline mean, mean over the three stimuli.
- 8c. Inhibition seen: share of fly x stimulus pairs whose stimulus mean is below the baseline mean by more than
  2 x baseline SD / sqrt(number of stimulus frames).
- 8d. Spearman(I, z), Spearman(I, O); median O / R in the negative and in the positive classes.

Rule:
- "dF/F scale" SUPPORTED if Spearman(I, z) >= 0; REFUTED if Spearman(I, z) <= -0.4; else NOT DECIDED.
- "Offset or rebound in the recordings" SUPPORTED if the median O / R of the negative classes is > 1 and that of the
  positive classes < 1; REFUTED if the median O / R of the negative classes is <= 0.5; else NOT DECIDED.
- 8c is reported without a verdict (how often the recordings show the inhibition the model predicts for 13 classes).

### 9. Size and connectivity confound (added)

Data: total input synapses per neuron (absolute counts), mapped neurons per class, mean hop count from driven JO.

Computation: Spearman(total input, R); Spearman(mean hop, R); partial Spearman(I, R | total input), with the
t-distribution p of `pa_analyze.py` (descriptive).

Rule:
- SUPPORTED ("the inversion is carried by neuron size") if |partial| < 0.2 while Spearman(total input, R) <= -0.4.
- REFUTED if partial <= -0.5.
- NOT DECIDED otherwise.

## Conditional GPU simulations (phase 2b; only if the trigger holds; <cluster-login-host>, Slurm, see `cluster/README.md`)

- **G1 (sign re-simulation).** Trigger: any first-order variant of 1b, 1c, 1d, 5c or 7 gives rho >= 0. Run FlyWire at
  80 Hz, JO-A + JO-B both sides, 4 trials of 0.5 s, the usual guard, with that variant's connectome (one run per
  triggering variant); recompute I and rho from the new rates. Reported as whether the first-order effect survives;
  guard trips reported.
- **G2 (all JO driven).** Trigger: candidate 4 SUPPORTED or NOT DECIDED. The same run with every JO neuron of 4a
  driven at 80 Hz; recompute I and rho.
- No other simulation. A voltage-recording run is not needed (2e).

## Reporting

`docs/baker_diag_results.md`, written by `bd_report.py` from the result files: step 0; for every candidate its numbers
and its outcome by the rule above; the class-level tables behind them (no per-fly recorded values); deviations. A
closing section lists which candidates were SUPPORTED, REFUTED and NOT DECIDED, adds no new rule, and repeats that
the Baker verdicts stand. Any model change suggested by a SUPPORTED candidate is listed as a hypothesis that needs its
own frozen plan and data not used to choose it.

## Limits known in advance

n = 25; first-order recomputations hold rates fixed; transmitter confidence is a classifier score, not a probability
of error; the recorded R mixes three stimuli and depends on expression level; Table S3 covers a subset of each class;
several candidates share data, so their outcomes are not independent.
