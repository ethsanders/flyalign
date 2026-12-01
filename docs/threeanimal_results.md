# Three animals (FlyWire female, male CNS, BANC female): results

Plan: `docs/analysis_plan_threeanimal.md` (frozen before any simulation on BANC). Written by `scripts/x3_pilot_report.py` from the pilot files in `results/threeanimal/`.

**Outcome: not testable. 4 of the 14 candidate channels survive the pilot (JO-C, TPMN2, aPhM1, claw_tpGRN); the plan requires at least 10. The mixtures were not simulated and no translation was analysed, so the study says nothing for or against the claim. The channels are lost in BANC: under the wiring-only calibration its brain enters the runaway state ("ignition") for most single-channel stimuli.**

| instance | calibration scalar | neurons | connections | synapses | channels tripping the guard, of 14 | which |
|---|---|---|---|---|---|---|
| FlyWire left | 1.0000 | 138,639 | 15,091,983 | 54,492,922 | 0 | none |
| FlyWire right | 1.0000 | 138,639 | 15,091,983 | 54,492,922 | 0 | none |
| male CNS left | 0.5583 | 146,221 | 21,884,935 | 101,220,515 | 1 | LB1e |
| male CNS right | 0.5583 | 146,221 | 21,884,935 | 101,220,515 | 0 | none |
| BANC left | 2.0857 | 124,943 | 7,972,989 | 22,639,184 | 5 | BM_Taste, JO-A, JO-B, JO-E, JO-F |
| BANC right | 2.0857 | 124,943 | 7,972,989 | 22,639,184 | 9 | BM_InOm, BM_MaPa, BM_Taste, BM_Vib, BM_vOcci_vPoOr, JO-A, JO-B, JO-E, JO-F |

Spikes in the pilot (two trials of 0.5 s, each channel alone at 100 Hz; a run that trips the guard is stopped early for that trial):

| channel | FlyWire left | FlyWire right | male CNS left | male CNS right | BANC left | BANC right |
|---|---|---|---|---|---|---|
| BM_InOm | 65,208 | 65,130 | 56,506 | 61,055 | 45,234 | 33,217 (tripped) |
| BM_MaPa | 2,910 | 1,167 | 702 | 995 | 1,525 | 19,033 (tripped) |
| BM_Taste | 12,707 | 4,758 | 5,302 | 4,140 | 18,844 (tripped) | 22,490 (tripped) |
| BM_Vib | 5,109 | 4,153 | 4,453 | 2,378 | 1,600 | 23,797 (tripped) |
| BM_vOcci_vPoOr | 3,757 | 3,451 | 541 | 3,096 | 15,509 | 10,758 (tripped) |
| JO-A | 4,739 | 5,550 | 3,945 | 3,261 | 19,551 (tripped) | 11,384 (tripped) |
| JO-B | 16,575 | 11,419 | 9,383 | 2,829 | 29,401 (tripped) | 22,253 (tripped) |
| JO-C | 5,653 | 4,428 | 6,837 | 2,317 | 3,367 | 2,405 |
| JO-E | 21,611 | 21,826 | 69,336 | 31,121 | 25,272 (tripped) | 42,647 (tripped) |
| JO-F | 10,865 | 9,559 | 5,799 | 5,552 | 14,742 (tripped) | 30,656 (tripped) |
| LB1e | 1,699 | 1,653 | 12,248 (tripped) | 7,104 | 2,004 | 1,735 |
| TPMN2 | 1,565 | 834 | 1,261 | 1,672 | 5,246 | 2,322 |
| aPhM1 | 1,951 | 1,410 | 1,533 | 1,355 | 1,119 | 2,077 |
| claw_tpGRN | 4,428 | 3,635 | 3,740 | 4,483 | 1,860 | 3,007 |

## What can be said

- FlyWire and the male brain behave as in the two-animal study with the coarser Johnston's-organ channels: no FlyWire channel trips the guard, and in the male brain only LB1e on the left does, as before.
- BANC, with every published connection counted and each synapse weighted by the calibration scalar 2.0857 (median over 5979 shared cell types of FlyWire's mean input synapses over BANC's; interquartile range of the per-type ratio 1.44 to 2.98), is unstable for these stimuli. The scalar makes a typical BANC neuron receive as much total synaptic weight as its FlyWire counterpart; it does not make the network behave alike. Whether the cause is the synapse detection (far fewer synapses per connection, so each one carries more weight), missing transmitter predictions (counted as excitatory), or incomplete inhibitory neurons is not known from this run.
- This is the pilot rule doing what it is for. It is not evidence about translation in either direction.

## What a second attempt would need (not done; needs its own frozen plan)

- A rule, fixed before looking at any translation result, for how BANC is turned into a network in a comparable operating regime: for example the threshold of at least 5 synapses per connection that the BANC authors use, applied to all three animals, with the calibration recomputed. Choosing among such rules by how many pilot stimuli ignite is legitimate only if the rule for choosing is written down first and the translation analysis is not run until it is fixed.
- The female-to-female pair therefore remains open, and with it the "several fly brains" half of the target claim.

## Deviations from the plan

- The analysis job chained after the simulations was cancelled, since there was nothing to analyse.
- No other deviations.
