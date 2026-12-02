# DRAFT, NOT FROZEN. Plan: the two-connectome result on other senses

Drafted 2026-12-02 with the cluster out of reach. It becomes `analysis_plan_modalities.md` and is frozen after an
annotations-only look at which sensory cell types exist in both brains (`scripts/mod_inspect.py`, written, not yet
run) and before any pilot or simulation. Items marked **to fix** are settled by that look and by nothing else.

## Question

Every result so far uses touch and taste channels. Does the main result (the wiring difference between FlyWire and
the male CNS predicts how their simulated responses to unseen stimuli differ) hold when the stimulated neurons
belong to other senses, smell above all?

## Stimuli

Channels: sensory cell types of the chosen FlyWire sensory classes with at least five neurons on each side in both
brains, exactly the rule of the main study (`xa_common.candidate_channels`), with the class list changed.

- **To fix: the classes.** One study per class that has at least ten such channels (expected: olfactory). Classes
  with fewer are pooled into one further study if together they reach ten; otherwise they are left out and that is
  reported.
- Pilot, library and simulations as in the main study and by the same code: every candidate channel alone at 100 Hz
  in both brains and sides; channels tripping the guard anywhere are dropped; the library is a function of the
  surviving channels and the fixed seed (five folds, each channel alone twice, 26 mixtures of two or three channels
  per fold, the last six reserved); two trials; same model, guard and seeding rule.
- If fewer than ten channels survive the pilot in a study, that study is not testable and is reported as such.

## Analysis

The main analysis (`xa_analyze.py`) and the controls analysis (`xa_controls.py`) unchanged, on the new library.
Statistic: channel sets, as in the controls study; "holds" means median above zero and p < 0.01, in all four
primary directions.

- **M0 (as K0).** W-diff beats no correction and beats the best learned map on unseen channels.
- **M1 (as K1).** The gain needs the target's wiring: W-diff with the true target beats W-diff given the source's
  other side, and beats the restricted permutation.
- **M4 (as K4).** If at least 200 units have no direct input from the stimulated neurons: W-diff beats no correction
  on those units.
- **Reported without prediction:** the stimulus-only predictor against W-diff (K3), the forward model with the
  source's wiring (K2), the count-mismatch analysis (K5), ceilings, guard trips, number of active units.

## What each outcome means

- M0 and M1 hold: the result is not specific to touch and taste, and the limit "touch and taste stimuli only" is
  replaced by the list of senses tested.
- M0 fails for a sense: the result does not extend to it. That is stated next to the claim with the numbers. If r0
  is already near the ceiling for that sense (the two connectomes respond alike), that is reported as the reason
  there is nothing to predict, not as a failure of the wiring model.
- M0 holds and M1 fails: the gain there does not come from the target's wiring; reported as a limit of the claim.

## Cost

About as much as the official rerun per study (minutes on one GPU, then an analysis of under an hour on CPU).

## Limits known in advance

Sensory neurons are stimulated directly at fixed rates; no receptor or odour model. The model has no gap junctions,
neuromodulation or graded transmission, which matter for vision in particular. One pair of connectomes.
