# Plan: why the vision comparisons failed (EXPLORATORY DIAGNOSIS)

**FROZEN 2026-12-09, before any of the computations below was run.** Exploratory diagnosis, not a test. Script
`scripts/diag_vision.py` (to be written after this commit); output `results/diag_vision/results.json`; report
`docs/diag_vision_results.md`.

## What this is and is not

`docs/vision_results.md` (plan `docs/analysis_plan_vision.md`) reports V1 holding in 4 of 4 directions and V2 to V8
not holding (V2 to V7 in 3 of 4 directions, V8 in 2 of 4). This plan asks why. **No failed test is re-scored.** The
verdicts stand whatever is found here. No new channel-level verdict and no p-value is computed for any comparison
V1 to V8; every modified quantity below is descriptive. A variant under which a comparison would have held is reported
as a description of where the failure sits, never as a pass or a corrected result.

The committed analysis requires `FLYALIGN_VIS_DRA=1` (docstring of `scripts/vision_analyze.py`); every computation
here uses the environment of the committed run: `FLYALIGN_XA_RES=results/vision/rule1`, `FLYALIGN_SENSORY_SIGN=1`,
`FLYALIGN_VIS_DRA=1`, `FLYALIGN_XA_CLASSES=visual`, the official male source and the `wiring_matched` side rule, as
recorded in `results/repro/cluster_a/vis_dra.env.json` (checked in step 0).

## What had been seen when this was written

`docs/analysis_plan_vision.md`, `docs/vision_results.md` (all numbers, including the per-channel means of every
comparison in every direction), `scripts/vision_analyze.py`, `scripts/vision_library.py`, the sign and dorsal-rim code
in `scripts/xa_common.py` and `src/flyalign/brains.py`, the `sensory_sign` entry of
`results/vision/rule1/meta_flywire_left.json`, and the summary line of `docs/repro_results.md` on the rerun without
`FLYALIGN_VIS_DRA` (`results/repro/cluster_a/vis_nodra.json`: max median difference 0.1722; V7 directions holding
3 -> 4). **Not seen:** per-stimulus scores, per-channel values of the no-split rerun, downstream transmitter signs,
active-unit counts per stimulus, anything computed below.

From the results document the per-direction pattern is already visible (E1 only tabulates it): male right -> FlyWire
right holds every comparison; FlyWire left -> male left fails V2 and V8, both through R1-6; male left -> FlyWire left
fails V3 to V7, through R7 or R8; FlyWire right -> male right fails V8 through R7 and R8 (small means).

## Data

On disk: `results/vision/rule1/` (counts, meta, `library.json`), `results/vision/pilot_rule0/`, `pilot_rule1/`,
`pilot_rule1_dra/`, `results/vision/results.json`, `results/vision/feasibility.json`,
`results/repro/cluster_a/vis_{dra,nodra}.json` and their `.env.json`. On the cluster: FlyWire v783 and the male
CNS v1.0 official files, loaded by `xa_common.load('both')` as in `vision_analyze.py`. Nothing is downloaded. Step 0
records the SHA-256 of every input; a check whose input is absent on disk and on both clusters is reported as
**needs data**.

Definitions used below. A **cell** is one direction x one channel (4 x 3 = 12). F_cell = the number of V2 to V8
per-channel means below zero in that cell (0 to 7; values from `results/vision/results.json`). A **side cell** is one
side x one channel (6); F_side = the sum of F_cell over its two directions.

## Check 0: reproduction (code check, first)

Run the committed analysis, instrumented only to keep per-stimulus scores, per-stimulus active-unit counts and the
units. **Pass:** `holds`, medians, per-channel means and counts equal `results/vision/results.json` to 4 decimals. On
failure the diagnosis stops and the discrepancy is reported.

## E1. Per-direction failure pattern (tabulation, no reading)

Computation: the 12 cells x V2 to V8 table of per-channel means; for each cell the number of held-out stimuli, the
undefined per-stimulus scores per predictor, the per-stimulus distribution (quartiles) of each V comparison, and
F_cell. This is the map the checks below try to explain; it has no criterion.

## E2. The photoreceptor sign rule

What the model assumes (stated in the report from the code, with file and line): the male CNS signs a neuron by its
consensus transmitter, histamine inhibitory (`Brain.malecns_official`), so every male photoreceptor output is
inhibitory; FlyWire signs from predicted transmitters, which have no histamine class, so photoreceptor outputs are
mixed and mostly excitatory; rule 1 (`xa_common._sensory_sign`, `FLYALIGN_SENSORY_SIGN=1`) sets every outgoing
connection of the candidate photoreceptor types (R1-6, R7, R8, R7_DRA, R8_DRA) to excitatory in both connectomes,
after calibration. Real photoreceptors are histaminergic and hyperpolarise their targets, so under rule 1 the drive has
the biologically wrong sign, the same in both connectomes.

**E2a. Was the rule applied as intended?** Computation: after loading with the committed environment, in each
connectome count the photoreceptor neurons and their outgoing connections by sign; compare with the `sensory_sign`
entries (neurons, flipped connections) of the four meta files. Reading: **supports "a sign-rule application error"**
if any outgoing photoreceptor connection is not positive or any count differs from the meta files; **refutes** if all
are positive and every count matches.

**E2b. Downstream sign disagreement.** Rule 1 equalises the photoreceptor sign; the cell types downstream keep each
connectome's own signs. Computation: for every eligible unit type and every first-order photoreceptor target type,
the majority output sign in each connectome (sign of summed signed output synapses); for each side cell the exposure
D1 = share of the channel's output synapses (mean of the two connectomes) landing on types whose sign differs between
the connectomes; descriptively D2, the same over two-step paths (row-normalised synapse matrix squared). Reading
(hypothesis: "sign disagreement downstream of the photoreceptors makes the failures"): **supports** if
Spearman(D1, F_side) over the 6 side cells is >= +0.6 and D1 > 0 in every side cell with F_side >= 2; **refutes** if
that coefficient is <= 0 or D1 = 0 in every side cell with F_side >= 2; otherwise **does not decide**. Six cells give
little power; the report says so.

**E2c. The biological sign.** Whether the failures come from the wrong (excitatory) sign as such cannot be decided
in this model: it has no resting activity, so inhibitory drive is invisible (rule 0: the male model, whose
photoreceptors are all inhibitory, shows no response at all). Testing it needs a model change (tonic background drive
so that inhibition can show) and GPU simulation of the whole library under that change; that is **not planned here**
and would need its own frozen plan. Reported as: not decidable without a model change. Descriptive: the fraction of
connections rule 1 flipped per instance (meta files) next to F_cell.

## E3. Dorsal-rim handling

The committed run gives the dorsal-rim R7 and R8 their own channels, which were unusable in FlyWire left and so left
undriven; all other R7/R8 (including the male's R7_unclear and R8_unclear) stay in R7/R8.

**E3a. Existing no-split analysis.** `results/repro/cluster_a/vis_nodra.json` is the same simulations analysed
without the split (dorsal-rim neurons undriven in both, but counted in the R7/R8 groups). Computation: for every cell
and V2 to V8, committed per-channel mean against the no-split one; the cells whose sign changes. Reading (hypothesis:
"the dorsal-rim grouping causes the R7/R8 failures"): **supports** if at least two thirds of the committed negative
R7/R8 per-channel means turn positive without the split and no new negative R7/R8 mean appears; **refutes** if at most
one third turn positive; otherwise **does not decide**. This is not a clean counterfactual (no simulation drove the
dorsal-rim neurons as part of R7/R8).
*Needs GPU simulation if E3a supports or does not decide (E3-GPU):* the library re-simulated with `FLYALIGN_VIS_DRA`
unset (dorsal-rim neurons driven within R7/R8), all four instances, same seeds and guard, one Slurm array job on
<cluster-login-host> L40S (`cluster/vision_sim.sh`, `cluster/README.md`, `HANDOFF.md`), then `vision_analyze.py` unchanged
with the variable unset; the same reading applied to its per-channel means. Descriptive only; run only after the
phase-2 report and on instruction.

**E3b. Unlabelled dorsal-rim neurons.** Computation: per side, the number of male R7_unclear and R8_unclear neurons
and their share of output synapses onto types whose name contains "DRA", against the same share for R7d/R8d and for
R7p/R7y/R8p/R8y; the same share for FlyWire R7/R8 without the DRA subclass. Reading (hypothesis: "dorsal-rim-like
neurons left inside one connectome's R7/R8 channel make the channels unequal"): **supports** if R7_unclear or
R8_unclear has at least 20 neurons on a side and a DRA-type share at least half that of R7d/R8d; **refutes** if both
have fewer than 20 neurons per side or a share below a tenth of R7d/R8d's; otherwise **does not decide**.

## E4. Channel counts and floor effects

Computation, per cell: driven neurons in source and target (R1-6 left differs 3.6-fold: FlyWire 4,044, male 1,112),
a = |log(source driven / target driven)|; median over held-out stimuli of the eligible units active in the source and
in the target; the fraction of units silent on every held-out stimulus of the channel; undefined per-stimulus scores
per predictor (E1).

- **Floor** (hypothesis: "too few active units make the scores unstable where they fail"): **supports** if
  Spearman(median active target units, F_cell) over the 12 cells is <= -0.5 and every cell with F_cell >= 2 lies
  below the median of the 12 cells in active target units; **refutes** if that coefficient is >= 0; otherwise
  **does not decide**.
- **Count asymmetry** (hypothesis: "unequal photoreceptor counts between the connectomes make the failures"):
  **supports** if Spearman(a, F_cell) >= +0.5; **refutes** if <= 0; otherwise **does not decide**.
- **Undefined scores** (hypothesis: "dropping constant, mostly all-zero predictions biases the channel means"):
  per-channel means recomputed with undefined scores set to 0 instead of dropped (descriptive). **Supports** if the
  sign of at least 2 negative per-channel means of V2 to V8 changes; **refutes** if none changes; otherwise **does not
  decide**.

*Needs GPU simulation if count asymmetry is supported (E4-GPU):* FlyWire left with R1-6 driven in a random subset
(seed 20261209) of the male left's size (1,112 neurons), the R1-6 fold and the cross-channel stimuli containing R1-6,
same seeds, rates and guard, one Slurm GPU job on <cluster-login-host> L40S; then the two left directions analysed with
that FlyWire left instance (descriptive only) and the same reading. Run only after the phase-2 report and on
instruction.

## Execution

Phase 2, only on instruction. Everything except E3-GPU and E4-GPU needs no simulation; E2a, E2b, E3b and check 0 need
the connectomes, so they run as one CPU Slurm job on the node holding `$DATA` (nvidia-l40s; `CPU_NODE` in
`cluster/site.env`), every remote command under a hard timeout. E3a and E1's per-channel table need only files on
disk. Outputs are copied back, and the report is written by a script from `results/diag_vision/results.json`; every
number in it comes from that file.

## What the outcomes mean

Each hypothesis is reported as supported, refuted or not decided by the rules above, with its numbers. Several may
be supported at once. Nothing here changes a verdict of `docs/vision_results.md` or the claim's wording. A supported
cause is a candidate explanation from an exploratory, post hoc analysis and is called that. Nothing here is about what
flies see.
