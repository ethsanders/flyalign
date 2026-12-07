# Analysis plan: left/right labels of ascending neurons, and what they do to the main result

**FROZEN 2026-12-06**, before the main analysis is rerun with the relabelled male brain. Analysis only; no new
simulation (the simulated spike counts are per neuron and do not depend on labels; no stimulus channel in the main
library is an ascending neuron).

## What was found (exploratory, recorded before this plan)

While checking the cell types that `docs/sexpred_predictions.md` found silent in one connectome, their wiring showed
that they are not silent: in the male CNS the neuron labelled "stimulated side" receives the stimulated channel's
input from the other side, and its partner labelled "other side" receives it from the stimulated side.
`scripts/xa_sideflip.py` (exploratory) compares, for every cell type with neurons on both sides in both
connectomes, the male input pattern (split into ipsilateral and contralateral inputs by presynaptic type) with the
FlyWire one, as labelled and with left and right exchanged. Of 6935 types judged, **132 match better exchanged**
(margin 0.1 in correlation): 127 of the 300 ascending-neuron types judged, MBON01, one descending type and three
others; 337 FlyWire and 341 male neurons. The male CNS labels side by soma (in the nerve cord for ascending
neurons); FlyWire is a brain volume. The male root-side labels agree with its soma-side labels for these neurons, so
the annotations alone cannot repair it.

**Relabelling rule (`FLYALIGN_MALE_SIDE_RULE=wiring_matched`):** the male side labels of the 132 types listed in
`results/sideflip/results.json` are exchanged. The list is derived from wiring only, never from activity. After
relabelling, the same check finds 22 types that match better exchanged (19 ascending; 74 FlyWire and 70 male
neurons), mostly types whose inputs were relabelled; no second round is applied, so that the rule stays fixed and
simple. This is recorded as a limit.

## What is rerun

`scripts/xa_analyze.py` on the main study (`results/crossanimal_official` inputs copied to
`results/crossanimal_official_sidefix`), unchanged except for the relabelling, with `FLYALIGN_MALE_SOURCE=official`.

## Predictions

- **S1.** The wiring correction (W-diff) beats no correction and the best learned map of `xa_analyze.py` in all
  four directions, as in the reported study.
- **S2 (descriptive, with a rule).** The medians of no correction and of W-diff, and their difference, per
  direction, are reported beside the published ones.

## Rule fixed now

- If S1 holds and no headline median (no correction, W-diff, gain, lead over the best learned map) moves by 0.005 or
  more in any direction, the published numbers stand and the relabelling is reported as a robustness check.
- If S1 holds and some headline median moves by 0.005 or more, the relabelled analysis is the more correct one for
  the ascending neurons: Ethan is told, and the main numbers of the paper are replaced by the relabelled ones, with a
  note; the other studies built on the same labels (controls, change, shuffle, coarse, central, model classes,
  libraries) are listed as needing a rerun under the same rule before their numbers are quoted again.
- If S1 fails in any direction, Ethan is told at once (HANDOFF section 8), and nothing in the paper is quoted as it
  stands until that is resolved.

## Limits known in advance

The flip list comes from a correlation threshold chosen here (0.1). 22 types remain ambiguous after relabelling. The
central study drove three ascending types as channels (AN_AVLP_51, AN_AVLP_53, AN_IPS_GNG_6); AN_AVLP_51 is on the
flip list, so in that study its male stimulation was applied on the side opposite to FlyWire's. That study needs new
simulations to repair and is not rerun here.

## Addendum, FROZEN 2026-12-06 before any rerun with it: BANC

The same check against BANC (`results/sideflip_banc/results.json`, exploratory, `scripts/xa_sideflip.py banc`)
flags 75 of 5958 types judged (71 of the 210 ascending-neuron types; 194 FlyWire and 230 BANC neurons). BANC, like
the male CNS, contains the nerve cord. The same rule is applied: the BANC side labels of the flagged types are
exchanged (`x3_common.load3`, when the side rule is `wiring_matched`). The two three-connectome analyses
(`job_threeanimal2.sbatch analyze`, `job_threeanimal2_sensory.sh`) are rerun with it, the earlier outputs archived;
the relabelled versions replace them, as for the male CNS. No prediction is added: the plans of those analyses
decide what holds.

## Addendum, FROZEN 2026-12-07 before any rerun with it: proofreading pair, stimulation, auditory recordings

Three studies quoted in the paper still use the original male side labels: the male-against-v783 values of the
reconstruction study (`results/recon`, `docs/recon_results.md`), the stimulation study (`results/xstim`,
`docs/xstim_results.md`) and the auditory-recording study (`results/pacheco`, `docs/pacheco_results.md`). By the
rule above they are rerun under `FLYALIGN_MALE_SIDE_RULE=wiring_matched` before their numbers are quoted again,
each with its own scripts and frozen plan unchanged: recon `analyze` (the simulations are FlyWire only); xstim
`prep`, `sim` for all four pairs and `analyze`; pacheco `sim` and `analyze`. The earlier outputs are archived in
`results/published_soma_labels/` and `docs/published_soma_labels/`.

- **S3.** Each study's planned outcomes (the verdicts its report lists) are unchanged.
- Rule: if S3 holds, the paper quotes the rerun numbers and drops "(original side labels)" for them. If a verdict
  changes, the paper reports the rerun verdict, the change is stated in the text, and Ethan is told.
- The FlyWire v630-against-v783 values do not involve the male brain and are not affected.
