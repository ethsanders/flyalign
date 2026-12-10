# Analysis plan: second-state sensitivity of the primary brain pair (frozen 2026-12-09, before any computation)

Exploratory sensitivity analysis. It changes no planned verdict.

## Why
`docs/banc_diagnosis.md` found that the simulated male CNS, like BANC, switches at random into a second activity state
(more than 1000 active neurons; 85 of 312 male-left and 29 of 312 male-right trials in the three-animal library).
FlyWire never does. The release session reported the same in the primary pair (`results/crossanimal_official`):
5 of 100 single-stimulus male-left trials and 2 of 100 male-right trials are above 1000 active neurons. The manuscript
says this about BANC but not about the male CNS in the primary pair. If switched trials drive part of the
between-connectome difference, readers must be told.

## Definitions (fixed now)
- A trial is "on" if more than 1000 neurons are active (the definition of `docs/banc_diagnosis.md`).
- A stimulus is "affected" if any of its trials is on, in any instance of a direction's source or target.
- Data: `results/crossanimal_official`, the files and code that produced the published primary numbers; the official
  pipeline is reused, not rewritten.

## What is computed
1. Per instance: on trials, on stimuli (both trials, one trial), and the histogram of active neurons per trial with
   the bins of `docs/banc_diagnosis.md`.
2. For each of the four primary directions: the median pattern correlation of no correction (the between-connectome
   difference, the 0.63 to 0.70 of the abstract), W-diff and the reduction (S-forward), on (a) all stimuli as
   published and (b) unaffected stimuli only. Report the n in each case and the difference (b) minus (a).
3. Before anything else, check that (a) reproduces the published medians exactly. If it does not, stop and report:
   that would be a section 8 case.

## How the result is used (fixed now)
- In every case the manuscript states that the simulated male CNS enters the second state, with the counts from step 1.
- If any median in step 2 moves by 0.02 or more, the abstract's range and the Limits section say so, giving both
  values. If every median moves by less than 0.02, one sentence in Results section 1 and one in Limits give the size
  of the change.
- Labelled exploratory throughout; results go to `docs/state_sensitivity_results.md`.
