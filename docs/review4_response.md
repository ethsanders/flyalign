# Response to the fourth review (cold read, 2026-12-10)

Review: `docs/review_cold_2026-12-10.md` (kept in the main working directory, not committed). Numbers below come from
the generated reports named; new facts from this round are in `docs/review4_results.md` (`scripts/r4_report.py`) and
`docs/revision3_results.md` (`scripts/r3_report.py`, now also writing `results/revision3/master.json`). No verdict was
changed. Already fixed before this round: nine recording tests (minor 1), Baker 111 flies (minor 2), the equivalence
test in the text (major 3), Supplementary Table 1 with 42 plans (major 6, first part).

## Major issues

**1. Reframe around what is not guaranteed.** Done.
- New title: "How much do simulated responses differ between fly connectomes, and why: one spiking model in three
  connectome pairs". "Predict" is no longer the headline verb; "simulated" is kept.
- The abstract, introduction and discussion now lead with the size of the between-connectome difference (0.63 to 0.70
  against 0.99; nerve cords 0.613 to 0.630) and its decomposition: proofreading nil (0.000 to 0.001 relative to the
  ceiling), synapse detector 0.292 to 0.408 of the shortfall when calibrated and connectome-sized when not, and the
  dependence on the one calibration scalar.
- The reduction is presented as a surrogate of the model whose transfer is expected (section 2 retitled "... transfers
  between them, as expected"; mean-field cites moved into the Introduction).
- Section 3 (retitled "Controls: the specific cell-type assignment of the wiring matters ...") and the Figure 4 caption
  now say explicitly that the shuffle and permutation controls test whether the specific assignment of wiring to cell
  types matters, and that a relabelled wiring is expected by construction to do far worse.
- (b) Attribution: declined to run an edge-ablation case in this round (it needs new simulations and a frozen plan);
  the claim is removed instead. The Introduction says no analysis attributes a difference to particular connections;
  the Discussion says what would be needed. The top-20 overlap and change score are described as "the closest this
  study comes to locating a response difference".

**2. Depth limit in the abstract.** Done. The abstract states that hop-1 units carry 0.868 to 0.924 of the variance,
that scores fall from about 0.9 to 0.618 to 0.846 at two synapses, and that beyond two synapses no test was possible.
Section 4 is retitled "Where the reduction is accurate: within two synapses of the input" and now reports the hop-3
constant predictions (42 to 96 stimuli per direction, scored 0) and ends "Beyond two synapses the prediction is not
established." The Discussion lists depth as one of three main findings.

**3. Equivalence test.** Already in the text; now also in Methods (new "Equivalence of the transfer loss" paragraph:
brain 4/4, nerve cords 4/4, hemibrain 0/4, FlyWire-BANC 1/4, male-BANC 2/4, and the two hemibrain directions where the
source-fitted reduction is better by about 0.09, stated as not equivalence and a sign of a poor reference), in section 7
and in the BANC paragraph. Figure 7 caption gives the same counts.

**4. Deviations.** Done. New Methods subsection "Deviations from the plans" lists, with date, commit and reason: the lead
predictor switch, the primary test switch (with the 143/52 recomputed-case flips), the permutation null (frozen two
minutes after the nerve-cord results), the equivalence test, the vision sign rule (pilot four minutes before the
freeze), the depth tie-break flaw (all four conditions tied at 0; the shortest window chosen, 5 to 9 qualifying
stimuli against 11 to 28), the hemibrain change scores reported against that plan's own rule (cause found post hoc;
later null 4/4), and the BANC diagnosis. The abstract now says the lead predictor, primary test and two safeguards were
set after some results were known. Table 1's note gives the originally planned primary outcome (W-diff against no
correction, test over channel sets: held 4/4). Section 8 says the change results would have been withheld by the
plan's own rule.

**5. Null-adjusted effects; identity deviation.** Done. Section 2 gives the reduction's lead as +0.112 to +0.154 above
the null median and 1.80 to 2.08 times its 99th percentile, with the channel-disjoint null centred at +0.000 to +0.007;
W-diff against no correction +0.097 to +0.155 above the median, 1.69 to 2.23 times the 99th percentile; section 7 gives
the nerve-cord ratios (2.82 to 4.25 and 3.13 to 4.45). `docs/revision3_results.md` now has a "real / null 99th pct"
column for every prediction and `docs/review4_results.md` tabulates null-subtracted effects for the headline
comparisons. The 0.071 identity deviation is localised: 2 of 8201 comparisons, both the perceptron of the first
learned-map study at a quarter of the paired data, male left to FlyWire left; the tested differences match there
(1.5e-13). Its cause was not traced, and the Methods say so.

**6. Freeze record.** Done in the text; partly declined in the infrastructure. Methods now say freeze times are commit
times, give the plan-to-simulation commit gaps (9 to 87 minutes) and recorded wall times (4 to 1742 s) for six
studies, say pilots and censuses preceded several freezes, and state what cannot be verified: result files record
package versions, hardware, wall time and input-file SHA-256 but no clock time or code commit, and job logs record no
times. Declined for now: writing the plan hash into every result file (would require rerunning or rewriting committed
results) and an OSF deposit (an author decision at release).

**7. Figures.** Partly done. Captions of Figures 3 to 6 now carry the channel-level test and the permutation-null
verdicts from `results/revision3/master.json`; the Figure 4 caption gives the reduction comparison by the channel-level
test. New Figure 7 (replication: brain, nerve cord, hemibrain, BANC) and Figure 9 (Baker, rank against rank, -0.677)
are coded in `scripts/make_figures.py` with captions; the old limits figure is now Figure 8 and its Pacheco caption,
like the text, leads with the planned partial correlation (+0.366, p = 0.015) and labels +0.514 as not planned.
Not done: Figures 7 and 9 are not rendered (matplotlib is not installed locally under `python -I`; installing it needs
the author's permission), so the PDF shows placeholder boxes; Figures 3 to 6 are not redrawn with the reduction as the
plotted predictor. Run `python -I scripts/make_figures.py` where matplotlib exists.

## Minor issues

1. Nine tests, five the wrong way: fixed earlier.
2. 111 flies: fixed earlier.
3. BANC assembly: now "largely of the central brain (1187 of the 1318 ...); among those with a cell class,
   central-complex ... 190, 169 and 130, form the largest group, with 557 unlabelled" (from `docs/review4_results.md`).
4. Now "0.538 and 0.544".
5. The best linear version (two computations, 0.799 to 0.856) is now given in section 2 next to the three-computation one.
6. The power calculation was not run at 17 glomeruli; the text now gives 0.22 to 0.39 at 13 and 0.29 to 0.54 at 20
   and says 17 was not run. Running it at 17 would be a new computation; not done.
7. Proofreading now given relative to the ceiling (0.000 and 0.001); the detector share is given both ways (0.292 to
   0.408 of the between-connectome shortfall, 0.252 to 0.361 from the ceiling) and the abstract says which is meant.
8. Detector gains quantified: +0.018 (Princeton to Buhmann, both sides), +0.034 and +0.078 the other way.
9. Methods now say theta is poorly identified, in Predictors and in Reproducibility.
10. Hardware: L40S, H200 and A100, each run's meta file records its GPU.
11. Added Baker (doi 10.34770/7zem-x425), hemibrain v1.2 and the nerve-cord files. The repository address remains "to be
    added on release": the repository is not yet public, an author decision.
12. The IQR now cites `results/crossanimal_official/meta_male_left.json`, reproduced in `docs/review4_results.md`.
13. Now: male CNS photoreceptor output all inhibitory; FlyWire mixed, mostly excitatory for R1-6 and R8 but 0.636 to
    0.704 inhibitory for R7.
14. Figure 2 caption relabelled: transfer loss "different from zero ... in 1 of 4 directions, equivalent to zero within
    ±0.03 ... in 4 of 4", marked "small is good". Moving caption numbers into tables: declined for now; the captions
    are generated from result files and the numbers are checked there.
15. The text uses "the reduction" and "the wiring correction" throughout and names S-forward and W-diff once as the
    figure labels; figure labels themselves are unchanged until the figures are redrawn.
16. Author Summary added.
17. Section 2 now says the learned-map comparison is weak by construction and is not counted as a validation; the
    Discussion says the same.
18. Tags kept: they carry the planned/descriptive status the project's rules require next to each number. A verdict
    table per section is in `docs/revision3_results.md` (master table) rather than the paper.
19. Brunel (2000) and Ostojic and Brunel (2011) are now cited in the Introduction, which says transfer is expected.
    The novelty statement is broadened to the size and decomposition of the difference; the closest works remain
    labelled as unreviewed.

## Not changed

No verdict, no negative result and no planned outcome was altered. Section numbering was kept (sections 1 to 8), so
cross-references in the supplementary notes stand.
