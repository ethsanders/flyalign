# Referee-style audit of `docs/paper_draft.md` (2026-12-06)

Scope: the full draft (1,590 lines; about 5,900 words of Results, 2,600 of Discussion, 2,200 of Methods, 5,600 of
Supplementary notes, 2,600 of internal "Checks outstanding"), the results documents it cites, `analysis_plan_sidefix.md`,
`related_work.md`, `figures/captions.md` and Figure 2. About 115 numbers were checked against `docs/*_results.md`
and, where the documents were stale, against `results/*/results.json`. No file other than this one was edited.

Verdict in one line: the analyses are unusually careful and the numbers are almost all correct, but the document
is a project log, not a paper. As it stands an experimental lab would not get past the first page, and a referee
would find a framing problem (the title claims more than the stimulus-only control allows) and one undisclosed
defect (the non-sensory study was never re-simulated after the side-label fix).

---

## 1. Structure and standards

What a journal (eLife, PLOS CB, Current Biology) expects, and where the draft stands:

| Item | Status |
|---|---|
| Title | Acceptable but misleading in emphasis (see 3.2). |
| Abstract | 268 words, dense with numbers, has no opening sentence of motivation and no closing sentence of significance; contains "(original side labels)" and a parenthetical about forced firing. eLife allows 150-250 words, Current Biology 150. |
| Introduction | Has the literature context and a stated gap (lines 80-98). Too long (1,200 words), and its last paragraph (lines 100-118) is a 400-word summary of the Results with ranges. The gap is stated as "a search of one session found none", which is not how a paper states novelty. |
| Results organised by finding | Six sections, partly. Sections 2, 3 and 5 each hold several findings; section 3 mixes three controls, the shuffle and the coarse corrections. No section ends with a one-line conclusion. |
| Figures | Six panels exist plus an unreferenced `fig7_change`. The "Figures" section (lines 1369-1394) is a plan with "caption stubs", says Figure 1 "has not been drawn" although `fig1_schema.pdf` exists, and never cites Figure 7. Figure 2 shows medians only: no spread, no paired differences, no n beyond the subtitle, no test. |
| Figure legends with n, statistic, test | Missing in the draft; partly present in `captions.md`. The Figure 4 caption says "Four further classes" where the text says three classes, one with two schemes. |
| Methods sufficient to reproduce | Mostly yes for the model and predictors. Missing: software versions (Brian2, PyTorch, NumPy), hardware, seeds for libraries and Poisson input, the exact grid of theta, how cell types were matched between connectomes (only "taken from the male CNS annotations"), the definition of "unit" for sides, the data versions and download dates. |
| Statistics conventions | No confidence intervals anywhere in the main text; effects given as ranges of medians over four non-independent directions; sidedness of Wilcoxon tests not stated; no correction for multiple comparisons, and no statement that none was applied. About 45 named predictions (P, K, C, H, G, L, B, MC, M, R, N, Z, D, S, T) are tested at p < 0.01 per direction. |
| Data and code availability | Absent. |
| Author contributions, competing interests, funding, acknowledgements | Absent ("Authors: [to be set by Ethan]"). |
| Preregistration statement | Asserted (line 122) without commit hashes or a public registry; "Checks outstanding" item 7 admits this. |
| Limitations | Present and thorough (lines 523-665), but spread over Limits, Discussion and every Supplementary note. |
| References | Not a reference list: a table of ~20 works with "how far each was read". One `[CHECK]` (Buhmann et al. 2021), two `[CHECK]` tags in Supplementary note 1. Several cited works were read as abstract or "summary" only. |
| Internal material | Changelog (lines 5-26), "Not for circulation", `[CHECK]` tags, HTML source comments under every paragraph, and a 2,600-word "Checks outstanding" section. All must go before a lab sees it. |

## 2. Writing

General problems: internal names used as if standard (W-diff 70 times, "channel set" 64, "the plan" 38, K0/K1/K4/C1/G1/H1/N1/Z0/MC1/D1 about 100 times in total); process narration (what the audit found, what we noticed after the run, what was read); the same paragraph repeated in Results and Supplementary notes (learned maps L1-L4, lines 218-227 and 1128-1136; shuffle H1/H2, lines 291-300 and 1165-1174; Peng and Li, four times); sentences that carry three qualifications and two parentheses. The worst 20, with rewrites:

1. Lines 5-26, changelog and side-label note before the abstract. **Delete**; put the side-label fix in Methods.
2. Line 36, abstract: "and 0.99 (original side labels) between repeated trials". Rewrite: "and 0.99 between repeated simulations of the same connectome."
3. Lines 32-33, abstract: "A stimulus is Poisson drive of the neurons of one or more sensory cell types (channels; 25 touch and taste channels)." Rewrite: "Each stimulus drove one to three of 25 gustatory and mechanosensory cell types with Poisson input."
4. Lines 37-38: "Scored on the difference alone, with the first connectome's activity regressed out, it scores 0.756 to 0.830." Rewrite: "Scored only on how the second connectome's response departs from the first's, it reaches 0.76 to 0.83."
5. Lines 88-91: "In a limited search we found none ... The search was one session and one full read of the three closest works; it was not a systematic review". Rewrite: "To our knowledge, no study has predicted one connectome model's stimulus-specific activity from another's, or compared such a prediction with maps learned from paired activity."
6. Lines 100-118, the outline paragraph (400 words, 20 numbers). Replace with three sentences: what was found, what it depends on, where it fails.
7. Lines 130-140, notation block: "**r0**: the other connectome's activity ... **W-diff**: the wiring correction, r0 plus the difference ...". Rename for readers: "no correction", "wiring model", "stimulus-only model"; define once, in Methods and in Figure 1; never use r0 or W-diff in text.
8. Lines 142-147: "Some studies were planned before the test over channel sets was adopted ... Each of these places says so". Move to Methods, Statistics, in one sentence.
9. Lines 191-193: "This test was part of the original plan, as a check on the planned test over single stimuli, with no threshold of its own. Over channel sets, the test the later plans made primary, ...". Rewrite: "Over channel sets the gain is +0.155 to +0.195 (p < 1e-12 in each direction)."
10. Lines 250-253: "The consequence was fixed in the plan before the number existed: the text may not say ... This is the framing of the paper, and it is why the title speaks of ...". Rewrite: "The first connectome's activity is therefore not what carries the prediction; the second connectome's wiring and the stimulus are."
11. Lines 259-261: "The first version of this study had two controls that could not fail, as the independent audit found". Delete; describe the controls that were run.
12. Line 395: "the audit asked whether the score rests on units one synapse from the stimulated neurons". Rewrite: "Because only about 50 of 2,000 units respond to a stimulus, we asked whether the score rests on direct targets of the stimulated neurons."
13. Lines 367-377 (section 4, stimulus-only rows): eleven lines, nine numbers, three p-values, two "not significant" statements in one paragraph. Split into a table and two sentences.
14. Lines 430-432: "under a median absolute log error, which we found after the run to be ill-defined as we wrote it". Rewrite: "a median absolute log error, as planned, favoured the learned maps; this metric scores silent units and is uninformative here (Supplementary note 4)."
15. Lines 536-537: "An audit then found an error in our analysis that handicapped the wiring correction in pairs with BANC". Rewrite: "Correcting the grouping of sensory neurons in BANC (post hoc) raised the scores ... but did not change the outcome."
16. Lines 707-708: "We had begun with the translation framing and changed it when a control planned for that purpose came out this way." Delete.
17. Line 792-793: "(Randi et al. 2023, of which we have read the abstract only)". Read the paper or drop the citation; never print reading status.
18. Lines 990-999, "After the main results existed, a separate reader was given the analysis code ...". Compress to one sentence in Methods: "An independent code review before the control analyses checked for leakage between folds and identified the controls added in sections 3 and 5."
19. Lines 1001-1004: "That record was on file and was not recalled when the plan was written". Delete; this is a lab-notebook confession, not a method.
20. Line 1329: "the plan calls them central". Delete.
21. Lines 1396-1423, "References, with how far each was read". Replace with a formatted reference list.
22. Section titles: "5. The result survives changes to the analysed cells, the neuron model, the stimuli and the calibration" overstates (the lead over learned maps is lost at 1.4x and without calibration). Rewrite: "5. Robustness to unit selection, neuron model, stimulus library and weight scale".

## 3. Claims against evidence

### 3.1 Number check

About 115 values checked: Table 1 (all 44 cells), sections 2 to 6, Limits, Discussion and Supplementary notes 2 to 6, against `controls_results.md`, `learners_results.md`, `change_results.md`, `shuffle_results.md`, `coarse_results.md`, `central_results.md`, `central_change_results.md`, `calib_results.md`, `replib_results.md`, `syndet_results.md`, `recon_results.md`, `metrics_results.md`, `modelclass_results.md`, `threeanimal2*_results.md`, `pacheco_results.md`, `recorded_al_results.md`, `xstim_results.md`, `baselines_results.md`, and `results/crossanimal_official_sidefix/results.json` (single-channel tests), `results/learners/pair_*.json` and `results/baselines/pair_*.json`.

**No number in the text disagrees with its results document.** Seven provenance or consistency mismatches:

| # | Lines | Problem |
|---|---|---|
| 1 | 23-25, abstract, 446-456, 1323-1365 | Line 25 says "all analyses were rerun with the labels exchanged ... the numbers here are the rerun's". `analysis_plan_sidefix.md` (lines 51-54) and `sidefix_results.md` state that the non-sensory study drove AN_AVLP_51, a flagged type, on the wrong male side and "needs new simulations". `results/central/counts_*.npz` are dated 2026-12-04, so it was re-analysed, not re-simulated. The draft does not disclose this. |
| 2 | 476-484 (section 6, proofreading pair) | Male-against-v783 values (0.704, 0.626, +0.283, +0.370, 1,399 and 943 units) come from `recon_results.md` (2026-12-02, before the fix) and are not marked "(original side labels)". |
| 3 | 566-575 (Limits, stimulation) | All values come from `xstim_results.md` (2026-12-01; 2,273/1,631 units, the old labels) and are unmarked. The Pacheco variability test (line 553-554) also uses the old male labels. |
| 4 | Figure 4 caption | "Four further classes of neuron model" against "three other classes" in the text (line 418). |
| 5 | Line 1142 source comment | Cites 0.019 as the largest learned gain; the text says 0.015, which matches the current `results/baselines` (relabelled). The comment is stale. |
| 6 | Line 1142 source comment | Cites "30 of 40" widened learners holding; the text says 28 of 40, which matches `results/learners/pair_*.json`. The comment is stale. |
| 7 | Lines 1371-1375, 1473-1474 | Says Figure 1 is not drawn and figures do not show the change score; `fig1_schema.pdf` and `fig7_change.png` exist. |

Reproducibility flag: `results/crossanimal_official/results.json` now holds the relabelled analysis (2,260 units), so `official_rerun_results.md` (2,273 units), which the draft cites for every "(original side labels)" number, can no longer be regenerated from the repository.

### 3.2 Claims that exceed the evidence

- **Title and Discussion, lines 1 and 669-670** ("Wiring differences predict simulated activity differences"; "can in large part be predicted from how their wiring differs"). The best predictor of the change is the stimulus-only model minus the source activity (0.778 to 0.797, `change_results.md`). It uses only the *target's* wiring. The model built from the wiring *difference* (stimulus-only, target minus source) scores 0.672 to 0.751 and is beaten by W-diff in only 2 of 4 directions. What the evidence supports is "a threshold-linear model on the second connectome's cell-type wiring predicts its simulated response, including how it departs from the first". A referee will say the title describes a mechanism (difference to difference) that the controls show is not needed.
- **Line 25**: "all analyses were rerun"; see 3.1, items 1 to 3.
- **Line 507**: "Without the calibration none of this holds." Under no calibration W-diff still beats no correction in 4 of 4 directions and predicts the detector change in 2 of 4 (`syndet_results.md`). Say which parts fail.
- **Lines 65-67**: "a result found in one can be translated to the other without being rediscovered". No behavioural or mechanistic result was translated; only cell-type rate patterns.
- **Lines 795-798** ("a modeller who moves a result ... can predict much of how the simulated response will change"): the obvious reply is that simulating the second connectome costs minutes. State what the prediction gives that the simulation does not (which wiring differences cause which activity differences), or drop the use.
- **Lines 808-811** (female against male predictions per channel): with sex, animal and pipeline confounded, this invites an experimental lab to test sex differences the paper cannot support. Remove or move to a clearly hedged outlook.
- **Line 469-470**: "the male weight scale must lie within roughly half to 1.2 times". 0.5 was the lowest value tested, so it is not a bound; and at 1.4x the gain over no correction still holds in 4 of 4 directions in both readings. Say: "tested from 0.5 to 2.0; the lead over learned maps is lost at 1.4 and the model leaves the analysable regime at 2.0."
- **Line 122**: "Every analysis followed a plan written and committed before ..." without hashes; several analyses (BANC correction, corrected MLP, X1 metric, size/pattern split, olfactory dose) are post hoc. Keep the claim only with a table of plans, hashes and dates in the Supplement.
- **Line 527**: "BANC enters the runaway state for most single-channel stimuli": 5 of 14 on the left, 9 of 14 on the right.

## 4. Scientific weaknesses a referee would raise (ranked)

1. **Near-tautology of the core result (severe; partly addressed).** The data are generated by an LIF network on the same wiring that the predictor reads; a threshold-linear rate approximation of a weakly driven LIF network on cell-type-pooled wiring is expected to work. The stimulus-only control shows the result is "a rate model of connectome B predicts the LIF model of connectome B". The Discussion states this (lines 691-693) but the title, abstract and Introduction frame it as a finding about differences between connectomes. Needed: lead with the stimulus-only finding, and state what is learned about the model or about the connectomes beyond it.
2. **Annotation errors inflate the gain over the comparator (severe; not addressed).** The side-label fix alone moved the gain of W-diff over no correction from 0.164-0.235 to 0.151-0.211, because no correction was penalised for mismatched labels that W-diff absorbs (`sidefix_results.md`). 22 types still match better exchanged, and type matching was never checked beyond side. Part of the "wiring difference" being predicted may be matching error. Needed: a sensitivity analysis restricted to high-confidence matched types (e.g. types with equal neuron counts and high input-pattern correlation), and a statement of how many units each match error can affect.
3. **One pair, n = 1 (severe; acknowledged).** Four directions from four simulations of two connectomes; the third connectome failed. Everything else is one model on one pair. Acknowledged, but the abstract still reads as a general result.
4. **Weak comparators (moderate; partly addressed).** No correction and learned maps trained on 20 channels of the same two senses are easy to beat; the widened-grid study helps, but "learning fails to generalise from 20 channels" is expected. A stronger comparator: a learned map with wiring-derived priors trained on the non-sensory library and tested on sensory channels, or the reverse.
5. **Degrees of freedom understated (moderate; not addressed).** "Two fitted parameters" omits the theta grid, the number of propagation passes (chosen on FlyWire data in an earlier study), the calibration rule (chosen after BANC failed under other rules), the S-forward gain, and the ignition guard and pilot exclusions. List them.
6. **Metric dependence (moderate; addressed in part).** Pearson across ~2,000 units of which ~50 are active; the result fails under Spearman in one primary direction and under the planned error metric. The draft reports both, but a referee will ask for a metric that weights units equally (e.g. correlation over active units only, or explained variance per unit) as a primary, not a robustness check.
7. **Statistical reporting (moderate).** No CIs; pseudo-replication over channel sets (acknowledged); single-channel tests exist only for some comparisons and one primary direction fails them (p = 0.012); ~45 predictions without family-wise control. Most p-values are tiny, so conclusions hold, but the borderline ones (0.009, 0.012, 0.014, 0.019, 0.021) are exactly where the framing turns.
8. **Selection by the ignition guard (moderate; acknowledged).** Olfaction, hygro- and thermosensation are excluded because the model ignites; the pilot for non-sensory drive keeps types that do not ignite. The result is conditional on a quiet regime that the model itself chooses. State this as a scope condition in the abstract.
9. **Calibration circularity (minor; addressed).** The scalar uses wiring only, so no activity leakage; the sensitivity analysis covers it. Fine.
10. **Independence of directions and within-connectome comparisons (minor; acknowledged).**
11. **No biological validation (acknowledged).** The two recording comparisons failed. For an experimental lab this is the central limitation and should be in the first paragraph of the Discussion, not the fifth.

## 5. Field context

Cited: Shiu 2024; Dorkenwald 2024; Schlegel 2024; Berg 2026 (male CNS); Bates, Phelps 2026 (BANC); Eckstein 2024; Tobin 2017; Churgin 2025; Beiran and Litwin-Kumar 2025; Randi 2023; Haxby 2011; Feilong 2023; Wang 2025; Pacheco 2021; three preprints/repositories (Yad and Nabila; Muñoz Arias; Peng and Li).

Gaps (several are marked "must cite" in `related_work.md` line 20 and still missing):
- **Lappalainen et al. 2024** (Nature 634:1132), connectome-constrained models predicting activity: the closest methodological precedent for "wiring predicts activity". Missing.
- **Pospisil et al. 2024** (Nature 634:201), connectome-based analysis of FlyWire information flow. Missing.
- **Hemibrain**: Scheffer et al. 2020 (eLife). Missing, though the FlyWire-hemibrain comparison is the best existing estimate of individual variability.
- **Nerve cord connectomes**: MANC (Takemura et al. 2024; Marin et al. 2024), FANC (Azevedo et al. 2024). Relevant because the male CNS includes the cord. Missing.
- **FlyWire companion papers**: Lin et al. 2024 (network statistics), Matsliah et al. 2024 (optic lobe). Missing; Matsliah is relevant to "no visual stimulus".
- **Individual variability in connectomes**: Witvliet et al. 2021 (C. elegans), Winding et al. 2023 (larva), Linneweber et al. 2020 (wiring asymmetry predicts behaviour; noted in `related_work.md`). Missing.
- **Synapse detection**: Buhmann et al. 2021 (Nature Methods 18:771; full reference still `[CHECK]`), Heinrich et al. 2018. The Princeton synapses (Yu et al. 2025) are cited but "not read".
- **Simulator**: Stimberg et al. 2019 (Brian 2, eLife). Missing.
- **Rate approximations of LIF networks** (e.g. Ostojic and Brunel 2011; Gerstner et al., *Neuronal Dynamics*): needed for weakness 1. Missing.
- **Cross-individual alignment in neuroscience**: Safaie et al. 2023 (Nature; listed as must-cite). Missing.
- Several cited works are read only as abstract or summary (Dorkenwald, Tobin, Feilong, Eckstein, Randi, Beiran journal version). Read them before the claims that rest on them.
- Uncertain (cannot verify without the web): the journal details of Berg et al. 2026 and Bates, Phelps et al. 2026; the arXiv numbers of Yad and Nabila and Muñoz Arias; Beiran and Litwin-Kumar page numbers; the "about 94 % per neuron" figure for Eckstein et al.; and the statement (line 1072) that Shiu et al. set the weight so 100 Hz sugar input gives about 80 % of MN9's maximum.

## 6. Prioritised fix list

### Must fix before a lab sees it

| # | Fix | Effort |
|---|---|---|
| M1 | Disclose that the non-sensory study stimulated AN_AVLP_51 on the wrong male side; re-simulate with that channel corrected or dropped (plan first), or mark every non-sensory number as provisional. | 0.5 h text; 1 day to re-run |
| M2 | Mark or rerun the pre-fix analyses: proofreading pair (section 6), stimulation (Limits), Pacheco variability. Correct line 25 to say what was and was not rerun. | 1 h text; half a day to rerun the analyses |
| M3 | Strip the internal material: changelog, "Not for circulation", HTML source comments, `[CHECK]` tags, "Checks outstanding", reading-status table. Keep them in a separate provenance file. | 2 h |
| M4 | Reframe title, abstract and Introduction around what the controls allow: a rate model on the target's cell-type wiring predicts the target's simulated response and its departure from the source; the source's activity is not needed. Remove "translated without being rediscovered" and the sex-difference use. | 1 day |
| M5 | Replace internal jargon (W-diff, r0, S-forward, channel sets, K/C/G/H/L/N/Z/D labels, "the plan", "the audit") with plain names; put prediction labels only in a Supplementary table of plans. | 1 day |
| M6 | Cut length by about half: Results to ~3,500 words, Discussion to ~1,200, one statement of each result (delete the verbatim repeats in Supplementary notes 2, 3, 5). | 2 days |
| M7 | Real reference list (~50 entries, journal format) including the gaps in section 5; read the papers cited from summary only. | 1 day |
| M8 | Figures: draw Figure 1 (schematic of question and predictors), reference Figure 7, show distributions or paired differences with CIs in Figure 2, fix the "four classes" caption. | 1 day |

### Should fix

| # | Fix | Effort |
|---|---|---|
| S1 | Add the matching-error analysis (weakness 2): restrict to high-confidence matched types and report the gain. Needs a plan. | 1-2 days |
| S2 | Statistics: bootstrap CIs over channels for every headline difference; state test sidedness; state that no multiplicity correction was applied and why; report single-channel tests for the learned-map and wiring-control comparisons (open in item 8). | 1 day |
| S3 | List all fitted and selected quantities (theta grid, passes, calibration rule, guard, pilot) in Methods. | 2 h |
| S4 | Add Data and code availability (repository, commit, data versions and dates), author contributions, competing interests, funding. | 1 h |
| S5 | Preregistration table: each plan, commit hash, freeze date, analyses labelled post hoc. | 3 h |
| S6 | Move the recorded-activity failures and the one-pair limitation to the first paragraph of the Discussion. | 1 h |
| S7 | Fix lines 469-470 (calibration "bounds") and line 507 ("none of this holds"). | 0.5 h |
| S8 | Restore regenerability: archive the pre-fix `results/crossanimal_official/results.json` so `official_rerun_results.md` can be rebuilt; update stale source comments. | 1 h |

### Nice to have

| # | Fix | Effort |
|---|---|---|
| N1 | A comparator trained on a broader stimulus set (non-sensory library) and tested on sensory channels. | 2 days |
| N2 | An equal-weight metric (correlation over active units) as a co-primary. | 0.5 day |
| N3 | One worked example: which cell types the model predicts will differ for one channel, with wiring shown; this is what an experimental lab can use. | 1 day |
| N4 | Merge Supplementary notes 2-6 into a Methods-style Supplement with tables, not prose. | 1 day |
| N5 | Shorten the olfactory note to one paragraph and a table. | 2 h |
