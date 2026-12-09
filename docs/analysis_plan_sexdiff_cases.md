# Analysis plan: case checks of the model's female-versus-male differences against recordings in both sexes (stream F)

**FROZEN 2026-12-09**, after the matching step (step 1, a feasibility check allowed by campaign rule 1) and before
any number of step 2 (wiring) or step 3 (pC2l rates) was computed or looked at. Scripts: `scripts/sexdiff_cases.py`
(all steps), `scripts/sexdiff_cases_report.py` (report). Driver: `cluster/job_sexdiff_cases.sh` (CPU only). Output
`results/sexdiff_cases/matching.json` (step 1), `results/sexdiff_cases/results.json`, `docs/sexdiff_cases_results.md`.

## What this is, and what it is not

**At most five directional case checks, not a significance test.** Each check asks whether the model's difference
between FlyWire (female) and the male CNS has the direction (or the absence of a difference) reported by a published
recording made in both sexes. No pooled statistic is computed. Five agreements by a fair coin would have one-sided
p = 0.03, the checks are not independent, and here at most two are testable (below), so no outcome can be
statistically significant. An agreement shows that the two connectomes, and the model run on them, can carry a known
sex difference in that one circuit; it says nothing about the paper's 23 positive sex-difference predictions
(`docs/sexpred_predictions.md`), none of which has a published recording in both sexes (`docs/sexdiff_literature.md`).
Sex remains confounded with individual, reconstruction pipeline and synapse detector in the single pair.

**Effect sizes.** Stream E could read only abstracts (full texts of Kohl et al. 2013 and Deutsch et al. 2019 were
refused to automated fetches; this stream did not retry them). So every prediction below is a **direction** or an
**absence**, never a magnitude; no number from the recordings is used or claimed. The thresholds (twofold,
1.25-fold, 2 Hz) are the sexpred plan's (`docs/analysis_plan_sexpred.md`), not values from the recordings.

## The five checks and their sources

| # | check | recording (both sexes, one study) | status at freezing |
|---|---|---|---|
| C1 | cVA switch in the wiring: DA1 projection neurons -> aSP-f / aSP-g | Kohl et al. 2013, *Cell* 155:1610 | testable (no simulation) |
| C2 | pC2l under Johnston's-organ drive | Deutsch et al. 2019, *Curr. Biol.* 29:3200 | testable (existing runs) |
| C3 | DA1 projection neurons under olfactory (cVA-pathway) drive: no difference | Kohl et al. 2013 (and Datta et al. 2008) | conditional, step 4 |
| C4 | aSP-f / aSP-g under olfactory drive | Kohl et al. 2013 | conditional, step 4 |
| C5 | aDN under visual drive | Nojima et al. 2021, *Curr. Biol.* 31:1175 | conditional, step 4 |

**Assumption on which cluster responds in which sex (C1, C4).** The abstract of Kohl et al. says only that of two
third-order clusters present in both sexes, one responds to cVA in females and the other in males. The assignment
used here, **aSP-f responds in males and aSP-g in females**, is the coordinator's reading in the brief; it is
consistent with the male CNS annotations, which give aSP-f the synonym "Ruta 2010: DC1", the third-order neuron of
the male cVA pathway in Ruta et al. 2010. It was not checked against the full text. If it is reversed, every
predicted sign of C1 reverses; the report then states the verdict under the reversed assignment as well (derived
mechanically, not a second test).

## Data and builds

FlyWire v783 (Shiu et al. files, Schlegel et al. annotations) and the male CNS v1.0 official files, brain only, male
calibrated to FlyWire by the wiring-only rule (one scalar, `w_scale`), male side labels by the `wiring_matched`
rule: the main study's builds (`scripts/xa_common.load`). The step-1 run found that the side rule touches none of the
cell types below. No new simulation.

## Step 1: matching (done before freezing; `results/sexdiff_cases/matching.json`)

A neuron belongs to a cluster if its own annotation synonyms carry the literature label (FlyWire: Schlegel et al.
table, column `synonyms`; male CNS: body annotations, column `synonyms`), or if its model cell type is a cell type
that carries the label in the other connectome (this covers labels given in one dataset only, for example SLP157,
labelled aSP-f in FlyWire only). Labels: "Cachero 2010: aSP-f", "Cachero 2010: aSP-g", "pC2l", "pC2m",
"Nojima 2021: aDN" (not "Hampel 2015: aDN1/aDN2", which are descending neurons). DA1 projection neurons are the
types DA1_lPN and DA1_vPN, matched by name. Sensory neurons are excluded. Matching is at the level of the literature
cluster because the clusters are mostly made of sex-specific types with different names in the two datasets: for
example FlyWire's aSP-g types (aSP-g1, g2, g3A, g3B) are all annotated female-specific and the male's (AVLP700m,
AVLP704m, AVLP727m, AVLP750m, aSP-g3Am) male-specific; no aSP-g type is shared by name. Neuron counts per side are
in `matching.json` and in the results document. What they decide:

- aSP-f, aSP-g, pC2l, DA1 PNs and aDN have neurons on both sides in both connectomes: matchable at cluster level.
  pC2l also has one type shared by name, AVLP567 (annotated sexually dimorphic in both).
- **pC2m is not matchable as a cluster**: FlyWire carries no pC2m label; its pC2m "cluster" is only LAL144b (2 + 2
  neurons) by name match to the male's LAL144b, against 78 labelled pC2m neurons in the male. pC2m is therefore
  reported only, with no verdict counted.

## Step 2 (C1): the cVA switch in the wiring

For cluster X (aSP-f, aSP-g) on hemisphere h (left, right): **s = synapses from all DA1 projection neurons (both
sides) onto the neurons of X on h, divided by the number of neurons of X on h**; unsigned counts as the model uses
them; the male value multiplied by the calibration scalar `w_scale`. d = ln((male s + 1) / (FlyWire s + 1)). The two
hemispheres are the two instances.

- **Prediction** (Kohl et al.: fru-dependent dendrite position connects the male-responsive cluster to pheromone
  input in males and the female-responsive cluster in females): aSP-f d >= ln 2 in both hemispheres (more DA1 input
  in the male) **and** aSP-g d <= -ln 2 in both hemispheres (more in FlyWire).
- Each part: **agrees** if d has the predicted sign with |d| >= ln 2 in both hemispheres; **disagrees** if d has the
  opposite sign with |d| >= ln 2 in both; otherwise **indeterminate**. C1 agrees only if both parts agree; disagrees
  if either part disagrees; otherwise indeterminate. Untestable if a cluster has no neuron on a side in one connectome.
- Reported, not part of the verdict: the same with s taken as the share of the cluster's total input that comes from
  DA1 PNs (calibration-free); the number of cluster neurons with five or more DA1 synapses; the split by cell type;
  the mean output synapses per DA1 PN in each connectome (calibrated), as a check that the PNs are comparable.
- **Reading.** Agrees: the two connectomes carry the published switch, a precondition for the model to reproduce it
  under olfactory drive (which it cannot yet, step 4). Disagrees: the connectomes, as the model uses them, do not
  carry it; either the cluster matching or the reconstructions are at odds with the recordings in this circuit, and
  any model statement about cVA processing across the sexes would be wrong from the wiring up. Indeterminate: the
  switch is not clearly present in synapse counts at twofold; reported as such.

## Step 3 (C2): pC2l under Johnston's-organ drive

Reuses the Pacheco study's runs (`results/pacheco/sim/`, plan `docs/analysis_plan_pacheco.md`): every JO-A and JO-B
neuron on both sides driven at the rate that study's rule chose (80 Hz, no guard trip in either connectome), four
trials of 0.5 s; all neurons were recorded, so pC2l is a readout. The script checks that the loaded builds match the
runs (neuron, connection and synapse counts) and that the driven neurons are JO-A/JO-B. Trials that tripped the guard
would be left out (there are none at 80 Hz). The drive is bilateral, so the **two instances are the left and right
pC2l populations** (not left and right stimulation as in the sexpred plan).

Rate of a cluster on a hemisphere: mean over its neurons of spikes per second, mean over trials. d = ln((male rate +
1 Hz) / (FlyWire rate + 1 Hz)).

- **Prediction** (Deutsch et al.: pC2l responds to song, with similar tuning in both sexes): no large sex difference.
  The sexpred null rule: **agrees** if |d| < ln 1.25 in both hemispheres; **disagrees** if |d| >= ln 2 in both with
  the same sign; otherwise **indeterminate**.
- **Untestable** (not driven) if in either hemisphere the cluster is below 2 Hz in both connectomes: the model then
  says nothing about pC2l under this drive, and the absence of a difference would be trivial.
- Flag reported with the verdict: **silent in one connectome** (below 0.5 Hz in both hemispheres in one connectome
  while at 2 Hz or more in both in the other). This would disagree with the recordings (pC2l responds in both sexes),
  and the first thing to check would be the matching.
- Reported with the same rule but no verdict counted: AVLP567 alone (the type matched by name), and pC2m (step 1).
  Also reported: neurons at 2 Hz or more and the maximum rate per cluster and hemisphere.
- **Known asymmetry, fixed now, no correction applied:** the male CNS annotates far fewer JO-A/JO-B neurons than
  FlyWire (138 against 358 driven in the Pacheco runs, `results/pacheco/sim/meta_*.json`), so the male receives less
  total drive. A difference with FlyWire higher is therefore partly expected from input counts alone, and the report
  says so if it occurs; it is not removed by rescaling, because no rescaling rule was planned for those runs.
- **Reading.** Agrees: under the only song-like drive the model has, pC2l's response does not differ between the
  sexes by more than 25 %, in line with the recordings' similar responses; weak, because the recordings compare
  tuning to song features and the model compares a response magnitude to an unpatterned drive. Disagrees: the model
  makes a twofold sex difference in a cell type recorded as responding in both sexes; reported as a failure of the
  model's sex difference in this case (with the input-count caveat if FlyWire is higher). Indeterminate: neither.

## Step 4 (C3, C4, C5): conditional items

- **C3 and C4 (olfactory)** are testable only if the project's results contain an ORN_DA1 drive that trips the
  ignition guard (the main study's: more than 2,000 plus twice the number of stimulated neurons spikes in a 10 ms
  window) in **no** instance of the four (FlyWire and male, left and right) and leaves at least 10 other neurons
  firing in every instance. The script reads ORN_DA1 from the olfactory pilots at 100 Hz
  (`results/modalities_olfactory/`) and the exploratory dose pilots at 50, 25, 12.5 and 6.25 Hz
  (`results/modalities_olfactory_dose/r*/`), guard 2,000 only (the run with the guard raised to 20,000 is the
  runaway state itself, not a drive below it). Seen before freezing (testability only): no rate meets the condition.
  If none does, C3 and C4 are **not testable**, and no new olfactory simulation is run (the brief allows these only
  if such a drive exists). Had one existed: C3 predicts no difference at DA1 PNs (null rule as in step 3), C4 aSP-f
  higher in the male and aSP-g higher in FlyWire (rule as in step 2, on rates).
- **C5 (aDN, visual)** is testable only if stream B's visual channels exist and include LC10 types (the reported male
  aDN input is visual, through LC10; Nojima et al., direction from secondary sources, not verified). Stream B's
  frozen plan (branch `worktree-agent-a19071972d34ca292`, `docs/analysis_plan_vision.md`, frozen 2026-12-09) drives
  only photoreceptor channels R1-6, R7 and R8, under a sign-reversed rule; LC10 is not a channel. C5 is therefore
  **not testable**; the aDN matching of step 1 is reported for a later study.

## Checklist (campaign rule 1)

(a) Every prediction is stated with its outcome in all directions (agrees, disagrees, indeterminate, untestable).
(b) The revision's channel-level test (R3) is not used: there are no stimulus channels or held-out stimuli here, only
single named clusters under one drive; the unit is the case, and no pooled test is made. (c) The only pilot-like
steps are step 1 (matching: names and counts) and reading ORN_DA1's guard trips in the olfactory pilots
(testability); both were done before freezing and are stated above; no step-2 or step-3 number was computed before
freezing. (d) Ignition: C1 involves no simulation; C2 uses only trials below the guard (all at 80 Hz); C3 and C4 are
decided by the guard (above).

## What would make a check untestable

A cluster with no neuron on a side in one connectome; pC2l below 2 Hz in both connectomes in a hemisphere (C2); the
loaded builds not matching the Pacheco runs (C2 not computed, reported as an error); C3 to C5 as in step 4.

## Limits known in advance

Cluster membership rests on literature labels in two annotation tables, which may be incomplete (pC2m shows that one
table can lack a label entirely); clusters mix sex-specific types whose correspondence is by developmental origin,
not by name. Synapse counts are not functional connectivity. The model has no receptor stage, no song temporal
structure and no calcium; it compares spike rates. One female and one male brain.
