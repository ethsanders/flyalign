# Response to the cold review of 2026-12-09 (`docs/review_cold_2026-12-09b.md`)

Point by point. "Main" means the fixes already committed before this revision (8999b1f, bdb9138); "this revision"
means the restructuring commit that adds this file. Main text (Abstract to the end of the Discussion) went from 7,058
to 4,721 words; the supplement went from 2,316 to 3,905 words and now has seven notes after Supplementary Table 1, in
`docs/manuscript.md` (one build, one number check).

## Major issues

1. **Independence and generality.** Fixed on main (title says simulated responses; "independent" removed; BANC
   partial; hemibrain dry check; transfer stated as expected). This revision adds the within-BANC-right score of the
   reduction (0.538 and 0.5439) to Limits and keeps the abstract's second half on what goes beyond the expected
   transfer (wrong, shuffled and coarse wiring).
2. **Recordings.** Fixed on main (V1, V2, anatomy baseline). This revision states "four planned tests (P1, V1, V2;
   antennal-lobe P1), none held, two pointed the wrong way" and gives the effect size behind the power (true rank
   correlation 0.7, 20 glomeruli).
3. **Primary test not carried through; master table.** Analysis under a frozen plan, in progress. (In the meantime the
   Terms paragraph says earlier studies keep their own tests, and the single-channel p = 0.012 is named as a secondary
   aggregation of the channel-level test.)
4. **Liberal primary test; null only for headlines.** Analysis under a frozen plan, in progress. (This revision states
   the dependence among the four directions in the Terms paragraph and lists the six headline comparisons that received
   the null in Methods.)
5. **Preregistration.** Table regenerated on main (39 plans). This revision adds that freeze times are git commit times
   and that the reduction was a planned comparator that became the lead predictor at the revision. The DOI deposit is
   for release; the Code section keeps its placeholder until then.
6. **Number errors.** Fixed on main. This revision also makes the Spearman value consistent (0.403 in the text, the
   revision study; 0.397 labelled in Supplementary note 3 as the metrics study, run before the side relabelling) and
   says in section 1 that the between-sides comparison is over different unit sets, not paired.
7. **Positioning, novelty, length.** Done. The Introduction now ends with three stated contributions (the size of the
   simulated difference between connectomes; the synapse-detector and calibration finding; the validation protocol),
   framed as interpretive given that transfer is expected and rerunning is cheap; the Discussion leads with the same
   three. Pedigo et al. 2023 (eLife) added. Moved to the supplement: robustness detail (section 6 is now one paragraph),
   mismatch and model-class detail, wiring-control detail, olfactory pilot, stimulation, the recorded sex-difference
   wiring observation, the weight-scale sweep, learned-map tuning history, non-sensory detail. Kept in the main text as
   instructed: sections 7 (nerve cords) and 8 (hemibrain, with the transfer failure and the failed dry check), BANC,
   recordings and vision in Limits. One name per predictor: "reduction" in the text; "S-forward" appears only as the
   figure label it is mapped to in the Terms paragraph and captions. The master table is part of issue 3.

## Minor issues

1. Abstract now says "three fitted scalars given a wiring-based weight calibration". Fixed.
2. The p = 0.012 test is named as the channel-level test restricted to single-channel stimuli, a secondary aggregation.
   Fixed.
3. Male right to FlyWire right, -0.031, p = 0.011, now reported as "nearly so". Fixed.
4. "keeps most of its accuracy" replaced by "falls to 0.618 to 0.846" (the source's printing). Fixed.
5. Three-hop range now explained: high only from male left to FlyWire left (34 stimuli), at most 0.162 elsewhere.
   Fixed.
6. Declined for now: Pearson over units active in either needs a new computation that no generated result contains;
   it will be added with the frozen-plan analyses of issues 3 and 4. Spearman over non-zero units is reported
   (Supplementary note 3).
7. Global gain flagged in section 2 (male right to FlyWire right) and in Supplementary notes 1 and 3 (all 16
   model-class rows). Fixed.
8. Not checked against the full text of Kohl et al.; the observation is moved to Supplementary note 6, states that the
   reverse mapping would read "disagrees", and is explicitly not counted as agreement; Limits says so in one clause.
   Fixed by reframing.
9. Labelled exploratory, with `results/channel_sign_check.json` cited and "no generated report" stated. Fixed.
10. GPU check now cites `docs/official_rerun_results.md` (from `results/gpu_check_prebuilt/`; 1010 compared, 0 differ).
    Fixed.
11. Section 8 says the 34 central types put the pair in the non-sensory study's stimulus regime, not the touch and
    taste one; the sex-versus-truncation sentence is shortened. Fixed.
12. Figure 5 is now first cited in section 3 (Figure 5a), before Figure 6, so the floats appear in order 1 to 7
    (checked in the built `paper/manuscript.tex`). Fixed.
13. "28 of 40" now cites `results/learners/pair_*.json` (gain-over-no-correction verdicts, five learners, two sizes,
    four directions). Fixed.
14. 137 in `central_results.md` is the number of distinct channel sets per direction, not stimuli; the note now says
    204 stimuli per instance, 203 or 204 analysed per direction (`docs/central_change_results.md`). Fixed.
15. The novelty sentence now says the closest work is unreviewed (a repository and a preprint). Fixed.
16. Table 1 note says the ceiling reflects Poisson input to a noiseless model, not a biological ceiling; the abstract
    says "between trials with independent Poisson input". Fixed.
17. The abstract no longer carries the null sentence; section 7 says the null was planned after the nerve-cord dry run
    and applied post hoc, and Methods lists the six comparisons per pair. Fixed.

## Not done here

- `docs/references.md` (the checked bibliography) has no entry for Pedigo et al. 2023; it is outside this revision's
  files and should be added when that file is next updated.
- Figure captions (`docs/figures/captions.md`) were not changed; their test labels belong to issue 3.
