# Exploratory: olfactory channels at lower stimulation rates (written 2026-12-03, before the run)

This is **exploratory**. It tests no prediction and is not part of any frozen plan. It is written down before the
simulations so that what was looked at, and why, is on record.

## Why

The olfactory study of `docs/analysis_plan_modalities.md` is not testable under its own rule: in the pilot (each of
the 51 candidate channels alone at 100 Hz, both connectomes, both sides) 50 channels tripped the ignition guard in at
least one of the four instances, leaving one channel where the plan needs ten
(`results/modalities_olfactory/library.json`).

## What had been seen when this was written

- The pilot outcome above.
- `results/modalities_olfactory/pilot_look.json` (exploratory, `scripts/mod_pilot_look.py`): in the instances that
  tripped the guard, the stop came at a median of 400 (FlyWire) and 500 (male) steps, 40 and 50 ms after onset; by
  then a median of about 8,200 to 8,900 spikes had come from about 2,600 to 3,400 neurons other than the stimulated
  ones (two trials summed), most of them Kenyon cells, antennal-lobe local and projection neurons and lateral-horn
  local neurons. In the instances that did not trip, between 1 and 92 other neurons fired at all. So at 100 Hz a
  channel either evokes almost nothing downstream or activity that spreads through the olfactory pathway within 50 ms.
- No comparison between the two connectomes has been computed on any olfactory simulation.

## What is run

`MOD_NAME=olfactory MOD_CLASSES=olfactory bash cluster/submit.sh modalities dose`, one GPU, into
`results/modalities_olfactory_dose/`:

1. The same single-channel pilot (0.5 s, two trials, guard 2000 plus twice the number of stimulated neurons, per 10 ms) at 50,
   25, 12.5 and 6.25 Hz, in both connectomes and both sides.
2. The 100 Hz pilot with the guard at 20,000, left side of each connectome, to see whether the activity levels off
   or keeps growing.
3. `scripts/mod_pilot_look.py` on each folder: how many channels trip, and how many neurons other than the
   stimulated ones fire, by annotated class.

## What it may be used for

To decide whether a stimulation range exists in which odour channels evoke a response downstream without tripping the
guard. If one does, a new plan is written and frozen before any library is simulated, stating that the range was
chosen after this scan; the predictions of that plan concern the comparison between connectomes, which this scan does
not compute. If none does, smell is reported as not testable in this model, with these numbers.

Whatever the scan shows, the outcome of the frozen olfactory study stays as it is: not testable at the rate fixed in
advance.

## Added after the run (2026-12-03)

- Missing from "What had been seen" above: the project's first study had already recorded that 50 of 53 olfactory
  stimuli at 100 Hz put the FlyWire model into one state of about 8,000 active neurons, all or none, with thresholds
  as low as 5 to 10 Hz for some glomeruli (`docs/study_design.md`). That was on file and was not recalled when this
  note and the plan `docs/analysis_plan_modalities.md` were written.
- Outcome: the exploratory sections of `docs/modalities_olfactory_results.md`. No rate gives a graded downstream
  response in both connectomes, and with the guard ten times higher the activity stays bounded in one state of about
  8,000 neurons. No further olfactory study is proposed.
