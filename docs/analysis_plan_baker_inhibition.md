# Plan: does inhibition from three hub GABAergic types produce the inverted Baker ranking in the model? (confirmatory test of an in-model mechanism)

**FROZEN 2026-12-09, before any of the simulations or computations below.** Scripts `scripts/bi_run.py` (GPU
simulation), `scripts/bi_analyze.py` (analysis), `scripts/bi_report.py`; output `results/baker_inhib/` and
`docs/baker_inhibition_results.md`.

## Where the hypothesis comes from, and what this can and cannot say

- **The hypothesis was chosen after seeing the data.** It comes from the exploratory diagnosis
  (`docs/analysis_plan_diag_baker.md`, results `docs/baker_diag_results.md`, commit 98edbdb). There, in the net
  input the model gave the 25 recorded Baker classes, three GABAergic FlyWire types carried the most inhibitory
  input: CB3911, AN_multi_33 and CB3882 (check 5b). Removing their synapses at first order, with the rates of the
  scored run held fixed, moved rho from -0.677 to -0.087 (check 5c). That number was seen before this plan was
  written. The recordings were used to choose the three types, so this test cannot be a fresh test of the model
  against the recordings.
- **Hypothesis (H):** in the simulated FlyWire v783 model, the inverted ranking of the Baker classes (P1, Spearman
  -0.677) is produced by inhibition from CB3911, AN_multi_33 and CB3882.
- **What this tests:** whether the full spiking model, not the first-order estimate, behaves as H says once the
  network is allowed to respond. That is a statement about the model's mechanism only.
- **What it cannot say:** whether these neurons are inhibitory in real flies, or whether removing them would change
  real responses. **No failed test is re-scored.** P1, P2, S1 and S2 of `docs/baker_results.md` keep their verdicts
  (all did not hold), whatever happens here. The Pacheco results (`docs/pacheco_results.md`) are not re-scored
  either; see "Pacheco, descriptive" below.

## Model and conditions

Every setting is that of the scored run `results/pacheco/sim` (made by `scripts/pa_run.py`):
- FlyWire v783 (Shiu files and the annotations as everywhere), `rule='none'`, each dataset's own transmitter signs.
- JO-A and JO-B driven on both sides, at 20, 40 and 80 Hz, 4 trials of 0.5 s, the same guard (2000 spikes per 100
  steps plus twice the driven count).
- The same input seeds: `MultiStimulus` keys `crc32('pacheco|<rate>|<brain>|<trial>')`, seed 0. Every condition
  therefore receives exactly the same JO input spike trains as the scored run, so any difference comes from the
  change in the connectome.
- `bi_run.py` is `pa_run.py` with one addition: before the simulator is built, the outgoing synapses (rows of the
  signed count matrix) of every neuron whose `cell_type` is in a given list are either set to zero (**remove**) or
  multiplied by -1 (**flip**). The neurons themselves stay in the network and still receive input and spike.

Conditions (FlyWire; each writes `counts_flywire.npz` and `meta_flywire.json` in the format of `results/pacheco/sim`):

| name | change |
|---|---|
| `baseline` | none (reproduction gate) |
| `hubs_remove` | remove CB3911, AN_multi_33, CB3882 (**primary**) |
| `hubs_flip` | flip the same three types to excitatory (variant ii) |
| `control_remove` | remove the three matched control types (control i) |

For the Pacheco V1 description only, the male CNS (official files, calibrated, as in `pa_run.py`) is also run under
`hubs_remove`, `hubs_flip` and `control_remove`. Its neurons are selected by the same FlyWire type names
(male `cell_type` = `flywireType`, as everywhere in the project). Types absent from the male CNS are reported and
simply not changed there.

### Control types (i): how they are chosen

`bi_run.py --pick-controls` chooses them before any modified simulation. It uses only the FlyWire connectome, the
annotations and the scored 80 Hz run; it uses no recording. A FlyWire `cell_type` is eligible if:
1. most of its neurons have `top_nt` = gaba (the majority is taken over its neurons);
2. none of its neurons has a synapse onto any of the 293 mapped neurons of the 25 Baker classes (so it is not a
   hub for these classes, nor any direct input to them);
3. it is active in the scored 80 Hz run (mean rate over its neurons > 0 Hz). Removing a silent type would change
   nothing and would make the control trivial;
4. it is not one of the three hubs.

The control for each hub, in the order CB3911, AN_multi_33, CB3882, is the eligible type whose total outgoing synapse
count is closest to that hub's, without replacement. Total outgoing synapse count is the sum of absolute counts over
all neurons of the type. Ties go to the alphabetically first name. The chosen types, their synapse counts, neuron
counts, rates and hop distance from the driven JO neurons are written to `results/baker_inhib/controls.json` and
committed before the modified runs start.

## Gate

The `baseline` condition must reproduce `results/pacheco/sim/counts_flywire.npz` exactly (every count, every trial,
every rate). If it does not, the GPU run is not comparable, nothing else is interpreted, and the difference is
reported.

## Quantities (`bi_analyze.py`; FlyWire, 80 Hz, mean over the 4 trials, as in `scripts/bk_analyze.py`)

- **rho_X:** the P1 statistic for condition X. It is the Spearman correlation, across the 25 classes, between the
  class's root-based net synaptic input and the recorded response R. Net input is the mean over the class's mapped
  neurons of sum_i C'_ij x r'_i, where C' is the **modified** connectome of condition X and r' its new rates. Those
  are the model's own net input in that condition. R is taken unchanged from `results/baker/results.json`.
  Reported with the 95 % bootstrap interval (10,000, seed 0) and the one-sided permutation p of P1 (100,000, seed
  0). Both are descriptive, and no verdict of P1 is issued.
- Secondary, descriptive:
  - rho with the new rates but the unmodified connectome (separates "the network responds differently" from "the
    removed synapses are gone");
  - Spearman between class mean rate and R, and the number of classes below 1 Hz;
  - the per-class net input and rate in each condition;
  - total spikes and active neurons per trial;
  - the same at 20 and 40 Hz.
- rho0 = -0.677 (scored run). The first-order value for `hubs_remove` (-0.087, from the diagnosis) is reported
  beside the full-model value.

## Outcomes, fixed now

Let d_H = rho_hubs_remove - rho0 and d_C = rho_control_remove - rho0.

- **NOT DECIDABLE:** any 80 Hz trial of `hubs_remove` or `control_remove` trips the guard (removing inhibition can
  ignite the network). The 40 Hz values are then reported descriptively, without an outcome.
- **CONFIRMED (in-model mechanism):** rho_hubs_remove >= 0, and rho_control_remove < 0, and d_C < d_H / 2.
- **PARTIAL (the intermediate outcome):** rho_hubs_remove < 0 but d_H >= +0.3, and d_C < d_H / 2. The hubs carry a
  large part of the inversion in the full model, but not all of it.
- **NON-SPECIFIC:** d_H >= +0.3 (or rho_hubs_remove >= 0), but d_C >= d_H / 2. Removing any comparable active
  GABAergic input moves the ranking about as much, so the effect cannot be attributed to these three types.
- **NOT CONFIRMED:** d_H < +0.3. Once the network responds, the hubs do not carry the inversion, whatever the first-order
  estimate said.

Variant (ii), `hubs_flip`, gets the same labels, computed with rho_hubs_flip in place of rho_hubs_remove and the same
control. It is secondary: it asks whether making the hubs excitatory, rather than silent, reverses the ranking. It
does not change the primary outcome.

## Pacheco, descriptive only

The Pacheco recordings played no role in choosing the three types. `scripts/pa_analyze.py` is run unchanged on each
condition's FlyWire and male runs (`--sim <condition folder>`, with the same `--h5` and `--neuropil` inputs as the
committed Pacheco analysis, on <cluster-login-host>). Its P1 and V1 values are reported next to the committed ones (P1
+0.366, V1 -0.580). They are reported **without a test and without a verdict**. If the analysis's rule picks a lower
usable rate because of guard trips, that is reported.

## Compute

- One Slurm job on <cluster-login-host>: `--nodelist=nvidia-l40s`, `--gres=gpu:l40s:1`, 1 GPU, time limit 1 h, with the
  command inside `timeout`. It sources `cluster/site.env` so CUDA_VISIBLE_DEVICES is pinned to the allocated GPU.
  The job runs the 7 simulations one after another; each FlyWire run took 135 s on a GPU before.
- `pa_analyze.py` and `bi_analyze.py` run as CPU jobs on the same node, never on the login node.
- Every ssh, scp and srun command runs under a hard `timeout`. Code reaches the cluster only through
  `git push cluster main:incoming` and a merge there; results come back by scp and are committed locally.
  Nothing is pushed anywhere else.

## Limits known in advance

Removing all outgoing synapses of a type is a lesion of the model, not a model of any real manipulation. The three
types were chosen with the recordings in view. n = 25 classes. The flip variant assumes the same synapse counts with
the opposite sign. The control is matched on synapse count, activity and transmitter but not on where in the
auditory pathway the type sits, which is reported (hop distance) but not matched.
