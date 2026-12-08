# Case checks of the model's female-versus-male differences against recordings in both sexes: results (stream F)

Plan: `docs/analysis_plan_sexdiff_cases.md` (frozen before any step-2 or step-3 number). Written by `scripts/sexdiff_cases_report.py` from `results/sexdiff_cases/results.json` (run script `scripts/sexdiff_cases.py`). **These are at most five directional case checks, not a significance test**; one of them could be computed. No effect size from the recordings is used: the source studies were read as abstracts only (`docs/sexdiff_literature.md`).

## Verdicts

| # | check | source | outcome |
|---|---|---|---|
| C1 | DA1 PN -> aSP-f higher in the male, DA1 PN -> aSP-g higher in FlyWire (wiring, calibrated synapses per neuron) | Kohl et al. 2013 | **agrees** |
| C2 | pC2l under JO-A/JO-B drive: no large difference between the connectomes | Deutsch et al. 2019 | **untestable (not driven: below 2 Hz in both connectomes in an instance)** |
| C3 | DA1 PNs under olfactory drive: no difference | Kohl et al. 2013 | **not testable** (no non-igniting ORN_DA1 drive) |
| C4 | aSP-f / aSP-g under olfactory drive | Kohl et al. 2013 | **not testable** (no non-igniting ORN_DA1 drive) |
| C5 | aDN under visual drive | Nojima et al. 2021 | **not testable** (stream B's channels are photoreceptors R1-6, R7, R8; LC10 is not a channel) |

## Step 1: matching (literature cluster labels in the two annotation tables)

Neurons per side, FlyWire and male CNS, and the cell types making up each cluster ("label": the neuron's own synonyms carry the label; "name match": its cell type carries the label in the other connectome). Dimorphism and Fru/Dsx as annotated in each table.

| cluster | connectome | neurons left / right | cell types (left/right, how, dimorphism) |
|---|---|---|---|
| aSP-f | FlyWire | 22 / 22 | SLP157 (2/2, isomorphic); SLP160 (2/4, isomorphic); SLP162a (2/0, isomorphic); aSP-f1A,aSP-f1B,aSP-f2 (7/6, female-specific); aSP-f3 (4/4, female-specific); aSP-f4 (5/6, female-specific) |
| aSP-f | male CNS | 35 / 35 | AVLP753m (5/7, male-specific); LH001m (2/2, male-specific); LH002m (4/5, male-specific); LH003m (3/3, male-specific); LH006m (4/3, male-specific); LH008m (6/5, male-specific); PVLP205m (4/4, male-specific); SLP157 (2/2, name match); SLP160 (5/4) |
| aSP-g | FlyWire | 12 / 11 | aSP-g1 (4/3, female-specific); aSP-g2 (5/5, female-specific); aSP-g3A (1/1, female-specific); aSP-g3B (2/2, female-specific) |
| aSP-g | male CNS | 10 / 8 | AVLP700m (2/3, male-specific); AVLP704m (2/1, male-specific); AVLP727m (3/2, male-specific); AVLP750m (2/1, male-specific); aSP-g3Am (1/1, male-specific) |
| pC2l | FlyWire | 19 / 19 | AVLP567 (2/2, sexually dimorphic); AVLP568 (1/1, female-specific); AVLP569 (2/2, female-specific); AVLP570 (2/2, female-specific); CL313 (6/5, potentially female-specific); SIP200f (1/2, potentially female-specific); SIP201f (5/5, potentially female-specific) |
| pC2l | male CNS | 18 / 19 | AVLP567 (2/2, sexually dimorphic); AVLP713m (1/1, male-specific); AVLP715m (1/1, male-specific); AVLP716m (1/1, male-specific); AVLP718m (1/3, male-specific); AVLP735m (1/1, male-specific); AVLP736m (1/1, male-specific); AVLP737m (1/1, male-specific); AVLP738m (1/1, male-specific); PVLP204m (2/2, male-specific); PVLP209m (1/1, male-specific); PVLP210m (2/1, male-specific); SIP108m (0/1, male-specific); SIP109m (1/0, male-specific); SIP137m_a (1/1, male-specific); SIP137m_b (1/1, male-specific) |
| pC2m | FlyWire | 2 / 2 | LAL144b (2/2, name match, isomorphic) |
| pC2m | male CNS | 38 / 40 | AVLP702m (2/2, male-specific); AVLP705m (4/5, male-specific); AVLP752m (3/3, male-specific); LAL144b (3/3); LAL300m (2/2, male-specific); LAL301m (2/2, male-specific); LAL302m (4/4, male-specific); LAL303m (2/3, male-specific); PVLP200m_a (1/1, male-specific); PVLP200m_b (1/1, male-specific); PVLP202m (3/3, male-specific); SIP135m (5/5, male-specific); VES203m (3/3, male-specific); VES204m (3/3, male-specific) |
| aDN | FlyWire | 2 / 2 | SMP029 (2/2, female-specific) |
| aDN | male CNS | 2 / 2 | AOTU103m (2/2, male-specific) |
| DA1_PN | FlyWire | 9 / 8 | DA1_lPN (8/7, isomorphic); DA1_vPN (1/1, isomorphic) |
| DA1_PN | male CNS | 8 / 7 | DA1_lPN (7/6); DA1_vPN (1/1) |

Cell types shared by name: aSP-f: SLP157, SLP160; aSP-g: none; pC2l: AVLP567; pC2m: LAL144b; aDN: none; DA1_PN: DA1_lPN, DA1_vPN. Male side relabelling by the `wiring_matched` rule touches 0 of these types.

## Step 2 (C1): DA1 projection-neuron input to aSP-f and aSP-g

Male synapse counts multiplied by the calibration scalar 0.558. d = ln((male + 1) / (FlyWire + 1)); the prediction needs aSP-f d >= ln 2 (+0.69) and aSP-g d <= -ln 2 in both hemispheres.

| cluster | hemisphere | neurons (FlyWire / male) | DA1 synapses, total (FlyWire / male, raw) | per neuron (FlyWire / male calibrated) | d | share of input from DA1 PNs (FlyWire / male) | neurons with >= 5 DA1 synapses |
|---|---|---|---|---|---|---|---|
| aSP-f | left | 22 / 35 | 0 / 1540 | 0.00 / 24.57 | +3.24 | 0.000 / 0.048 | 0 / 10 |
| aSP-f | right | 22 / 35 | 0 / 1696 | 0.00 / 27.06 | +3.33 | 0.000 / 0.045 | 0 / 11 |
| aSP-g | left | 12 / 10 | 34 / 9 | 2.83 / 0.50 | -0.94 | 0.015 / 0.001 | 2 / 1 |
| aSP-g | right | 11 / 8 | 33 / 0 | 3.00 / 0.00 | -1.39 | 0.013 / 0.000 | 1 / 0 |

Verdict by part: aSP-f (predicted male higher): **agrees**; aSP-g (predicted FlyWire higher): **agrees**. C1 overall: **agrees**. Reported only, with the share of input instead of calibrated synapses: aSP-f d = +6.18, +6.12 (agrees); aSP-g d = -3.05, -4.90 (agrees).

DA1 projection neurons: FlyWire 17 with 1720 output synapses each on average; male 15 with 3970 (2216 calibrated).

DA1 synapses by cell type (raw counts; neurons in brackets):

| cluster | connectome | hemisphere | cell type: DA1 synapses (neurons) |
|---|---|---|---|
| aSP-f | FlyWire | left | SLP157 0 (2); SLP160 0 (2); SLP162a 0 (2); aSP-f1A,aSP-f1B,aSP-f2 0 (7); aSP-f3 0 (4); aSP-f4 0 (5) |
| aSP-f | FlyWire | right | SLP157 0 (2); SLP160 0 (4); aSP-f1A,aSP-f1B,aSP-f2 0 (6); aSP-f3 0 (4); aSP-f4 0 (6) |
| aSP-f | male CNS | left | AVLP753m 0 (5); LH001m 29 (2); LH002m 57 (4); LH003m 27 (3); LH006m 0 (4); LH008m 1425 (6); PVLP205m 2 (4); SLP157 0 (2); SLP160 0 (5) |
| aSP-f | male CNS | right | AVLP753m 0 (7); LH001m 44 (2); LH002m 179 (5); LH003m 38 (3); LH006m 0 (3); LH008m 1426 (5); PVLP205m 8 (4); SLP157 0 (2); SLP160 1 (4) |
| aSP-g | FlyWire | left | aSP-g1 0 (4); aSP-g2 34 (5); aSP-g3A 0 (1); aSP-g3B 0 (2) |
| aSP-g | FlyWire | right | aSP-g1 0 (3); aSP-g2 33 (5); aSP-g3A 0 (1); aSP-g3B 0 (2) |
| aSP-g | male CNS | left | AVLP700m 0 (2); AVLP704m 0 (2); AVLP727m 0 (3); AVLP750m 0 (2); aSP-g3Am 9 (1) |
| aSP-g | male CNS | right | AVLP700m 0 (3); AVLP704m 0 (1); AVLP727m 0 (2); AVLP750m 0 (1); aSP-g3Am 0 (1) |

Under the reversed assignment (aSP-g responding in males, aSP-f in females), which the plan allows for because the full text of Kohl et al. was not read, C1 would read **disagrees** (derived mechanically, not a second test).

## Step 3 (C2): pC2l under Johnston's-organ drive (Pacheco runs, reused)

Rate 80 Hz on every JO-A and JO-B neuron, both sides; trials used (tripping the guard): FlyWire 4 (0), male 4 (0); driven neurons FlyWire 358, male 138; loaded builds match the runs: True; driven neurons all JO-A/JO-B: True. Instances: the left and right populations. Agreement needs |d| < ln 1.25 (0.22) in both; disagreement |d| >= ln 2 (0.69) in both with one sign.

| group | hemisphere | neurons (FlyWire / male) | mean rate, Hz (FlyWire / male) | neurons at >= 2 Hz | max rate, Hz | d (ratio of rate + 1 Hz) |
|---|---|---|---|---|---|---|
| pC2l | left | 19 / 18 | 0.00 / 0.00 | 0 / 0 | 0.00 / 0.00 | +0.00 (1.00x) |
| pC2l | right | 19 / 19 | 0.00 / 0.00 | 0 / 0 | 0.00 / 0.00 | +0.00 (1.00x) |
| AVLP567 (pC2l, matched by name) | left | 2 / 2 | 0.00 / 0.00 | 0 / 0 | 0.00 / 0.00 | +0.00 (1.00x) |
| AVLP567 (pC2l, matched by name) | right | 2 / 2 | 0.00 / 0.00 | 0 / 0 | 0.00 / 0.00 | +0.00 (1.00x) |
| pC2m | left | 2 / 38 | 0.00 / 0.00 | 0 / 0 | 0.00 / 0.00 | +0.00 (1.00x) |
| pC2m | right | 2 / 40 | 0.00 / 0.00 | 0 / 0 | 0.00 / 0.00 | +0.00 (1.00x) |

**C2 (pC2l cluster): untestable (not driven: below 2 Hz in both connectomes in an instance)**; silent in one connectome: False. Reported only (no verdict counted): AVLP567 (pC2l, matched by name): untestable (not driven: below 2 Hz in both connectomes in an instance); pC2m: untestable (not driven: below 2 Hz in both connectomes in an instance).

## Step 4: conditional items

ORN_DA1 in the olfactory pilots (guard tripped; other neurons firing), per instance:

| rate | FlyWire left | FlyWire right | male left | male right |
|---|---|---|---|---|
| 100 Hz | tripped; 3898 | tripped; 3995 | tripped; 1898 | tripped; 2487 |
| 50 Hz | tripped; 2445 | tripped; 4359 | tripped; 2380 | tripped; 2101 |
| 25 Hz | tripped; 2678 | tripped; 3530 | tripped; 2646 | tripped; 2871 |
| 12.5 Hz | tripped; 2583 | not tripped; 2 | tripped; 2384 | tripped; 2661 |
| 6.25 Hz | not tripped; 0 | not tripped; 0 | not tripped; 4 | tripped; 3055 |

Rates meeting the plan's condition (no trip in any instance and at least 10 other neurons firing in each): none. C3 and C4 are therefore **not testable**; no olfactory simulation was run.

C5: stream B's frozen vision plan (branch `worktree-agent-a19071972d34ca292`) drives photoreceptors only; LC10 is not a channel, so aDN under visual drive is **not testable**. The aDN clusters are matched (step 1: FlyWire SMP029, male AOTU103m, both annotated sex-specific) for a later study.

## Reading

- These are case checks of single circuits. With one computable check nothing here is statistically significant, and nothing bears on the paper's 23 positive sex-difference predictions, none of which has a published recording in both sexes.

- C1 (agrees): the two connectomes, as the model uses them, carry the published cVA switch in DA1 projection-neuron input to the two third-order clusters; this is a precondition for the model to reproduce the switch, which it cannot yet be driven to show (olfaction ignites).

- How C1 is carried, from the by-type table: in the male the aSP-f input is concentrated in one type (LH008m 1425 of 1540 synapses on the left, LH008m 1426 of 1696 synapses on the right); the FlyWire side of the aSP-g part rests on small counts (34 DA1 synapses on the left, 33 DA1 synapses on the right). The verdict is directional at the planned twofold threshold and says nothing about functional strength.

- C2 (untestable): no neuron of the pC2l cluster (nor AVLP567, nor pC2m) spikes in either connectome under JO-A/JO-B drive at the planned rate, so the model says nothing about pC2l here and cannot be compared with the recordings.

- Sex is confounded with individual, reconstruction and synapse detector in this single pair; an agreement shows that the connectomes and model can carry a known sex difference, not that the model's other predictions are right.

## Deviations from the plan

- None.
