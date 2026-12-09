# The model against recorded auditory responses of identified cell types (Baker et al. 2022): results

Plan: `docs/analysis_plan_baker.md` (frozen before any model-versus-recording statistic). Written by `scripts/bk_report.py` from `results/baker/results.json` and `results/baker/dryrun.json`. A check of the model, not a test of the claim: no recorded fly has a connectome.

Data: Baker, C. A. et al. Neural network organization for courtship-song feature detection in *Drosophila*. *Curr. Biol.* **32**, 3317–3333.e7 (2022), doi 10.1016/j.cub.2022.06.019; recordings doi 10.34770/7zem-x425 (CC BY-NC-ND 4.0; only derived per-class statistics are reproduced here).

Classes compared: **25** (recorded lines with FlyWire v783 neurons mapped from Table S3: 409 of 568 reconstructions map; soma rule agreed with surviving roots in 61 of 61). Flies used: 111. Classes with zero model net input: 2 (not decidable above 8). Guard trips in the 80 Hz runs (FlyWire / male): 0 / 0. S1 single-zone runs: driven neurons {'JO-A': 99, 'JO-B': 259}, guard trips 0.

## Dry run (shuffled line labels, before the real analysis)

1000 shuffles of the flies' line labels, P1 test on each (2000 permutations): share with p < 0.01 = 0.012, with p < 0.05 = 0.043 (plan: report miscalibration if the latter exceeds 0.08: not exceeded).

## Verdicts

|  | question | statistic | outcome |
|---|---|---|---|
| P1 | model net input ranks the recorded responses across cell types (Spearman; needs one-sided p < 0.01) | -0.677 (p = 1, n = 25) | **did not hold** |
| P1 at the lower bar | the same at p < 0.05 (reported, not the verdict) | as above | **did not hold** |
| P2 | beyond anatomy (partial Spearman controlling for input share within two steps of JO; needs p < 0.05) | -0.691 (p = 1, n = 25) | **did not hold** |
| S1 | pulse-versus-sine preference follows the JO-A minus JO-B index (assumed direction; needs p < 0.05) | +0.178 (p = 0.21, n = 23) | **did not hold** |
| S2 | female (FlyWire) model fits these female recordings better than the male CNS model (type-based; paired bootstrap; needs p < 0.05) | rho F -0.597, rho M -0.368, difference -0.229 (95 % CI -0.728 to +0.242; p = 0.83, n = 22) | **did not hold** |

Reported beside them, as planned (no verdict): anatomy alone against the recorded response +0.149 (one-sided p = 0.24); mean rate instead of net input -0.223 (p = 0.86; 20 of 25 classes below 1 Hz, not decidable by the silent-type rule); FlyWire type-based net input -0.596 (p = 1, n = 25).

## By the plan

- **P1 did not hold: at cell-type level these recordings do not support the model's ranking of auditory responses at the planned threshold.** It does not pass the lower bar of 0.05 either.
- The P1 estimate is negative (-0.677), opposite to the prediction, and so is the type-based one (-0.596): classes the model drives least (most net inhibition) tend to respond most in the recordings. The plan has no test in this direction, so no p value is given for it; why it happens is not analysed here (any follow-up would be post hoc).
- P2 did not hold: the simulation is not shown to add to counting synaptic steps from Johnston's organ.
- S1 did not hold; uninformative.
- S2 did not hold and the female model is not closer than the male one.
- The claim's wording does not change: it is about simulations.

## Per class

| line | class | flies | FlyWire neurons | model net input (syn x Hz) | mean rate (Hz) | anatomy share | recorded R (dF/F) | R pulse | R sine | PI | model index M | FlyWire type net input | male type net input | male neurons |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SS27885 | AVLP_pr02 | 4 | 5 | -114.0 | 0.00 | 0.078 | 0.131 | -0.010 | 0.183 | -1.00 | -0.87 | -105.0 | n/a | 0 |
| SS27919 | WED-VLP | 5 | 25 | -2087.0 | 0.00 | 0.296 | 0.074 | 0.080 | 0.024 | +0.54 | -0.88 | -2156.9 | -3907.9 | 9 |
| SS16374 | AVLP_pr01 | 4 | 14 | -1033.5 | 0.04 | 0.242 | 0.069 | 0.011 | 0.092 | -0.78 | +0.20 | -874.6 | -192.8 | 30 |
| SS27936 | WED_pr01 | 6 | 6 | -1038.6 | 0.00 | 0.157 | 0.029 | -0.005 | 0.037 | -1.00 | +0.92 | -1166.6 | -998.5 | 10 |
| SS47261 | AVLP_pr36 | 4 | 14 | -6.5 | 0.00 | 0.006 | 0.022 | 0.060 | 0.001 | +0.96 | +1.00 | -3.4 | 45.4 | 20 |
| SS35473 | A2 | 6 | 2 | -1786.0 | 0.50 | 0.482 | 0.022 | 0.036 | 0.008 | +0.64 | -0.23 | -1786.0 | 11135.5 | 2 |
| SS38918 | AVLP_pr23 | 4 | 1 | -560.0 | 0.00 | 0.257 | 0.020 | 0.020 | 0.019 | +0.03 | +1.00 | -361.0 | -4331.0 | 2 |
| SS23281 | AVLP_pr05 | 4 | 19 | -18.9 | 0.00 | 0.051 | 0.020 | 0.012 | 0.017 | -0.18 | +0.64 | -19.1 | -96.9 | 41 |
| SS21914 | AVLP_pr04 | 4 | 2 | -12.8 | 0.00 | 0.005 | 0.018 | 0.034 | 0.012 | +0.48 | +1.00 | -12.8 | -212.8 | 2 |
| SS36012 | IPS_pr02 | 4 | 2 | 6522.8 | 18.25 | 0.222 | 0.014 | 0.011 | 0.015 | -0.17 | -0.99 | 6522.8 | 5215.8 | 2 |
| SS40303 | IPS/WED_pr01 | 4 | 12 | -8.6 | 0.00 | 0.031 | 0.013 | 0.008 | 0.018 | -0.36 | +0.74 | -2.1 | -56.0 | 21 |
| SS40316 | PVLP_pr03 | 4 | 11 | 30.7 | 0.00 | 0.011 | 0.011 | 0.013 | 0.008 | +0.25 | +0.92 | 23.9 | 240.3 | 12 |
| SS29146 | AVLP_pr12 | 3 | 10 | 0.0 | 0.00 | 0.000 | 0.009 | 0.023 | 0.003 | +0.79 | n/a | 0.0 | 10.3 | 10 |
| SS36978 | B1 | 5 | 96 | 1247.3 | 2.74 | 0.342 | 0.008 | 0.013 | 0.001 | +0.85 | -1.00 | 1232.8 | 444.0 | 118 |
| SS37007 | AVLP_pr22 | 5 | 15 | 5.3 | 0.00 | 0.005 | 0.008 | 0.001 | 0.021 | -0.89 | +1.00 | 2.3 | -60.6 | 32 |
| SS41728 | AVLP_pr31 | 4 | 10 | -36.0 | 0.00 | 0.013 | 0.007 | 0.002 | 0.009 | -0.66 | -0.79 | -22.9 | n/a | 0 |
| SS41730 | AVLP_pr32 | 5 | 1 | 0.0 | 0.00 | 0.000 | 0.006 | 0.003 | 0.008 | -0.50 | n/a | 0.0 | n/a | 0 |
| SS38981 | B2 | 5 | 6 | 2800.7 | 5.17 | 0.349 | 0.005 | 0.004 | 0.009 | -0.44 | -1.00 | 2800.7 | 7349.6 | 6 |
| SS36007 | GNG_pr01 | 4 | 7 | -11.2 | 0.00 | 0.016 | 0.005 | 0.002 | 0.006 | -0.59 | -1.00 | -12.3 | -54.5 | 14 |
| SS43299 | SAD_pr02 | 4 | 6 | 325.2 | 0.25 | 0.266 | 0.004 | 0.002 | 0.007 | -0.49 | +0.96 | 389.1 | 3327.8 | 17 |
| SS35996 | AVLP/PVLP_pr01 | 4 | 3 | 13.2 | 0.00 | 0.010 | 0.003 | 0.005 | 0.003 | +0.32 | +0.51 | 26.6 | 204.2 | 6 |
| SS29136 | AVLP_pr11 | 4 | 5 | -10.8 | 0.00 | 0.000 | 0.003 | 0.007 | 0.001 | +0.65 | +1.00 | -3.8 | -22.5 | 16 |
| SS27932 | IPS_pr01 | 6 | 7 | 801.8 | 3.14 | 0.105 | 0.002 | -0.005 | 0.002 | -1.00 | -1.00 | 1121.8 | 1422.7 | 16 |
| SS45858 | AVLP_pr35 | 4 | 1 | 21.0 | 0.00 | 0.027 | 0.001 | 0.003 | 0.005 | -0.18 | -1.00 | -45.5 | 422.5 | 2 |
| SS35916 | WED_pr02 | 5 | 13 | 1439.0 | 3.65 | 0.509 | -0.034 | -0.035 | -0.035 | -0.01 | -1.00 | 755.4 | -924.4 | 32 |

## Limits

- dF/F depends on each line's expression level and calcium dynamics, not only on drive; all recorded classes were selected as auditory, which narrows the range.
- Table S3 covers a subset of each class's neurons; the type-based route (S2) mixes in neurons of the same FlyWire types outside the class.
- 0.5 s of model activity stands for 10 s of song and for three stimuli; pulse and sine differ in the model only through the zone assumption of S1.
- The primary model quantity (net synaptic input rather than rate) was chosen after a model-side pilot found 20 of 25 classes below 1 Hz; this is stated in the plan.

## Deviations from the plan

- None.
