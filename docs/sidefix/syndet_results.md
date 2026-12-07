# A synapse-detection pair on FlyWire v783 (Buhmann against Princeton synapses): results

Plan: `docs/analysis_plan_syndet.md` (frozen before any simulation with the second detector). Written by `scripts/sd_report.py` from `results/syndet/results.json` and `results/syndet/inspect.json`. The Buhmann side and its male brain are the simulations of the official rerun.

## The two connectomes

Same 138,639 neurons, cell types, sides, signs and stimulated neurons. Buhmann (the model's own file): 15,091,983 pairs, 54,492,922 synapses. Princeton, built by the same rule: 19,770,562 pairs, 76,923,585 synapses. Pairs in both 13,447,535; sum of absolute differences in count 29,235,835. Signs: 138,001 presynaptic neurons take the sign of the model's file, 615 the Princeton transmitter label (for the first group the label agrees with the model's sign in 98.4 % of neurons).

Weight scales: Princeton build calibrated to the Buhmann one 0.7284; male calibrated to Buhmann FlyWire 0.5583; male calibrated to the Princeton build at scale 1 0.7720.

| simulation | weight scale | stimuli tripping the guard (of 180) | spikes |
|---|---|---|---|
| fwB_left | 1.0000 | 0 | 1,411,913 |
| fwB_right | 1.0000 | 0 | 1,236,349 |
| fwP1_left | 1.0000 | 5 | 4,188,366 |
| fwP1_right | 1.0000 | 5 | 3,987,270 |
| maleP_left | 0.7720 | 43 | 4,983,984 |
| maleP_right | 0.7720 | 17 | 3,585,464 |
| fwP_left | 0.7284 | 0 | 1,658,898 |
| fwP_right | 0.7284 | 0 | 1,530,360 |
| maleB_left | 0.5583 | 2 | 1,273,104 |
| maleB_right | 0.5583 | 1 | 1,147,878 |

## Check before anything else: DID NOT HOLD

The analysis of the Buhmann FlyWire and its male brain reproduces the controls study: False. The calibrations computed here equal those the simulations were run with: True.

**The check failed, so nothing else was computed.**

## Limits

- Two detectors on one animal; what each detector filters internally is not documented.
- No minimum synapse count on either side (the convention of the model's own file), so weak pairs are included.
- The male brain has its own, third detector.
- Touch and taste stimuli, the same library as the official rerun.

## Deviations from the plan

- None.
