# Referee report (cold read), 2026-12-08

Manuscript: "Wiring differences predict simulated activity differences between two fly connectomes" (docs/manuscript.md).
Reviewed as for PLOS Computational Biology / eLife. Files outside the manuscript were opened only to check specific
claims: docs/figures/captions.md (the manuscript has no legends of its own), docs/figures/fig2_main.png and
docs/controls_results.md (to check Table 1 and the stimulus-only comparison).

## 1. Summary of the claims

The author runs FlyWire and the male CNS connectome through the same Shiu et al. (2024) leaky integrate-and-fire model
and asks whether the difference in their simulated responses to touch and taste stimuli can be predicted from the
difference in their cell-type-level wiring, on stimulus channels held out from all fitting. A two-parameter
threshold-linear forward model given the target's cell-type wiring raises the pattern correlation from 0.63-0.70 (assume
matched types respond alike) to 0.85-0.91, also predicts the change itself (partial correlation 0.756-0.830), beats maps
learned from paired activity, and depends on the correct cell-type assignment of wiring. The author further reports
that the source's activity is not needed (a stimulus-plus-target-wiring model does as well), that much of the gain is
shallow and partly coarse, that a synapse-detector change alone produces a sizeable fraction of the between-connectome
difference, and that tests with a third connectome (BANC) and with recorded activity did not pass.

## 2. Verdict

**Major revision** (PLOS Computational Biology). For eLife in its current form I would lean reject, for the same reason
plus readability.

The deciding reason: once the author's own stimulus-only control is taken at face value, the central result is that a
cell-type threshold-linear rate reduction approximates the Shiu LIF model well in a sparse, shallow regime; the paper
never reports how well that reduction reproduces a connectome's *own* held-out responses, so the reader cannot tell
what, if anything, is specifically cross-connectome about the result, and the paper is not positioned against the
existing literature on linear/effectome reductions of this same model.

## 3. Major issues

### M1. The missing reference point: within-connectome accuracy of the forward model (analysis only)

*Problem.* Section 2 ("The first connectome's activity is not needed") shows the stimulus-only model scores 0.890-0.906,
and the controls report shows the plain forward model through the target wiring (W-forward, 0.861-0.899) equals the
wiring model (W-diff) to within ~0.01 in every direction (controls_results.md, "W-forward minus S-forward" and the
medians table). So the source's activity, and the `x + f(d_target) - f(d_source)` difference construction, contribute
nothing measurable. What remains is: a cell-type, threshold-linear, three-pass reduction of the LIF model, driven by the
nominal stimulus, reproduces the LIF model's response at r ~0.9. The paper never reports the obvious reference: the
same reduction, fitted on and tested against the *same* connectome on held-out channels (S-forward through the source's
wiring scored against the source's response; and through the target's wiring with a transfer function fitted on the
target). If the within-connectome score is also ~0.9, the "cross-connectome prediction" is the statement that a good
model reduction stays good when you swap its wiring, which is close to guaranteed because both connectomes share the
neuron model, the sign rule and a calibration that equalises input per neuron (Methods, "Connectomes and
calibration"). The phrase in the abstract "fitted on one connectome and given the other's cell-type wiring" reads as a
transfer test, but the two parameters `a` and `theta` describe a neuron model the two simulations share by construction.
The only test where the transfer could fail, the mismatch variants (section 5; Supplementary note 2), shows it can:
0.639-0.733 under the weights x1.25 / tau 16 ms variant, with two of three planned predictions failing.

*Why it matters.* This determines what kind of paper this is. The Discussion already half-concedes it ("this model's
response to these stimuli is close to a thresholded linear function of cell-type input weights"), but the title,
abstract and Results headings ("A wiring model fitted on one connectome predicts the other", "Wiring differences
predict simulated activity differences") still frame it as a cross-connectome result.

*Fix.* Report, for every direction, (i) S-forward and W-forward fitted and tested on the source; (ii) the same with `a`,
`theta` fitted on the target; (iii) the gap between (i) and the cross-connectome score. Then reframe the title and
abstract around whichever reading the numbers support. Analysis only, on existing simulations; perhaps a day of work.

### M2. Novelty and positioning: the reduction result is not placed against the literature that already makes it (rewriting, plus one small analysis)

*Problem.* If M1 confirms the reduction reading, the closest prior work is not Peng and Li or Muñoz Arias but the work
on linear / effectome approximations of fly connectome dynamics and on LIF-to-LN reductions. Pospisil et al. 2024
("The fly connectome reveals a path to the effectome"), Lappalainen et al. 2024 (connectome-constrained networks
predicting activity) and Ostojic & Brunel 2011 (spiking to linear-nonlinear models) are in the reference list but are
never cited in the text; neither are 13 other listed references (Azevedo, Gerstner, Heinrich, Lin, Linneweber, Marin,
Matsliah, Safaie, Scheffer, Stimberg, Takemura, Winding, Witvliet; amthedev is referred to only as "issue 11"). The
Introduction's novelty statement rests on "In a limited search, not a systematic review, we found no work...", which a
referee will not accept as a basis for novelty. The comparison with the "closest prior work" (section 3; Discussion,
"Ours does not") contrasts the author's Pearson-on-rates result with a Spearman agreement from an unreviewed repository
whose "manuscript [was] not located", on a different model setup; the two are not commensurable.

*Why it matters.* Without positioning, a reader cannot tell whether the result is new, and the strongest part of the
paper may be something else (see M5).

*Fix.* A real related-work paragraph engaging Pospisil (effectome; linear propagation of the same connectome),
Shiu et al.'s own observations on largely feedforward propagation, Lappalainen, Beiran & Litwin-Kumar (already cited)
and Ostojic & Brunel; prune or cite the uncited references; drop or soften the Peng and Li contrast unless the metric is
matched. Mostly rewriting. Optionally, add a linear effectome-style predictor (no threshold, k-step propagation) as a
baseline so the reader can see what the threshold and passes buy (analysis only; the "summed input" and "one
propagation step" predictors of section 4 are most of the way there).

### M3. Inference: the headline p-values are pseudoreplicated and the honest unit is small (analysis only, plus rewriting)

*Problem.* The primary test is a Wilcoxon over 93-98 "channel sets", but these are built from 25 channels in five folds
whose transfer function is fitted once per fold, and four "directions" reuse four simulations of one pair. Statements
such as "all eight have p of 2e-12 or smaller" (Table 1 note) and "p of 5e-13 or smaller" (section 2) convey precision
the design cannot have. The Methods concede it ("Channel sets share channels... Single channels are not fully
independent either"). The more defensible single-channel test (21-25 channels) is reported "first" only in places, and
on it the main comparison fails in one primary direction: "from male left to FlyWire left it therefore does not hold
over single channels by the rule used here" (p = 0.012), and the input-totals comparison fails there too (p = 0.111).
The abstract does not tell the reader the main comparison fails the single-channel rule in one direction. Many
comparisons are tested over channel sets only (most of section 3 and the learned-map comparisons: "These comparisons
were tested over channel sets only"). Several studies use tests over single stimuli whose p-values are "descriptive",
so the evidential status of results varies section by section in a way a reader cannot track. No multiplicity control
is applied across 30 frozen plans.

*Why it matters.* The effect sizes (+0.15 to +0.20) are large and probably real, so this is not fatal; but the
inferential claims as written overstate certainty, and the rule "a prediction holds when it holds in all four
directions at p < 0.01" is only as good as the unit of replication beneath it.

*Fix.* Make the channel (or fold) the unit throughout: a permutation or hierarchical (mixed-effects / cluster
bootstrap) test with channels nested in folds, reported for every claim; state effect sizes with channel-level
intervals and drop the 1e-15-style p-values from the main text; add a one-line statement in the abstract that one
direction misses the single-channel criterion; add a summary table (the promised Supplementary Table 1) listing every
planned prediction across the 30 plans with held / failed, so readers can see the overall hit rate. Analysis only.

### M4. The metric is dominated by a few active units near the input; what is scored is mostly "where does activity land" (analysis only)

*Problem.* "About 50 of some 2,000 analysed units are active per stimulus" (section 5). A Pearson correlation over
~2,000 units with ~50 non-zero is driven by the handful of high-rate units, mostly first- and second-order targets of
the stimulated groups, and by agreement on which units are silent. The rank metric, which weights units more evenly,
reverses the result in one primary direction: "Under rank correlation the wiring model is worse than no correction in
one primary direction (-0.075, p = 2e-04)", and within FlyWire as well (-0.090, Supplementary note 2). The
direct-input exclusion (section 5) keeps units "two synapses from the stimulated neurons", and the Discussion admits
the depth reading is "not a tested prediction". The analysed-unit set is also chosen using target activity on the test
stimuli ("active in the source or the target for at least one analysed stimulus"); this is common to all predictors so
it is not leakage, but it does shape what the correlation measures.

*Why it matters.* The paper's usefulness claim ("can predict much of how the simulated response will change... and can
see which cell types the prediction says will change", Discussion) is a claim about individual cell types, but the
evidence is a population pattern correlation that a few strong units can carry. The Spearman failure is reported in
Limits and a supplement rather than confronted.

*Fix.* Score as a function of synaptic distance from the stimulated groups (1, 2, 3, >=4 hops), with the number of
active units in each bin; report per-unit accuracy (e.g. sign and magnitude of predicted change for units that change
by more than some threshold, or precision/recall of "which types change most"); explain the Spearman reversal (is it
silent-unit ties? low-rate units?). All on existing simulations. Analysis only.

### M5. The most transferable finding (synapse detection / calibration) is buried, under-analysed, and conditions the main result (new analysis, moderate)

*Problem.* Section 6 shows that, uncalibrated, a change of synapse detector on identical neurons produces a difference
"not distinguishable from the male CNS" (0.737/0.640 vs 0.697/0.642), and the Discussion says "That is the result we
would stress to anyone comparing connectome models". Yet it is the sixth Results section, absent from the title, and
the decomposition is incomplete: "the builds differ in which connections exist as well as in their synapse counts; we
did not separate the two". The same section shows the calibration rule is "a condition of the result": without it the
wiring model beats the best learned map in only one of four directions. The calibration itself is a coarse,
input-per-neuron normalisation, the same kind of quantity as the "input totals" correction that already carries
0.239-0.383 of the gain (section 3). So a substantial share of what the wiring model "explains" may be the same
normalisation entering twice, once in the simulation and once in the predictor, and the paper does not disentangle
this.

*Why it matters.* For connectome-modelling labs, "a detector change left uncalibrated looks like a different brain"
is directly actionable and arguably more useful than the main claim; and the dependence of the main claim on the
calibration needs to be quantified, not only stated.

*Fix.* Separate edge presence from edge weight in the detector pair (e.g. Princeton weights restricted to Buhmann's
edge set and vice versa); report the main result's gain as a function of calibration rule (none, per-connectome
scalar, per-type input totals), framing the calibration explicitly as part of the predictor's information. Consider
elevating section 6 to a co-equal finding. Needs new simulations for the edge-set split; the rest is analysis.

### M6. The learned-map comparison is a weak foil and is given too much weight (rewriting; optional new analysis)

*Problem.* On held-out channels, a map from source activity to target activity has never seen the target units that a
new channel drives; it has no information about where a new input goes, whereas the wiring model is given exactly that
(the target's sensory-group rows of S). The result "Maps learned from paired activity gain at most 0.017" (abstract) is
therefore close to guaranteed by the design, as the Discussion partly concedes ("the narrow-training-set effect known
from hyperalignment"). It occupies a prominent place in the abstract, Table 1 (two columns) and section 2. There are
also two different "best learned maps" in play (Table 1 uses the widened-grid study, +0.136 to +0.173; the Figure 2
legend's planned test uses the main study's, +0.145 to +0.195), which is confusing.

*Why it matters.* It inflates the apparent contribution without testing anything a reader doubts.

*Fix.* Demote it to a sanity check in one paragraph; or, if a learned comparison is wanted, use one with access to the
same information (a wiring-feature or graph-network regressor trained on paired activity, of which the "hybrid" is a
first step but is reported without numbers). One "best learned map" definition throughout. Rewriting; the stronger
learner is new analysis.

### M7. Generality rests on one pair, and the replication attempt failed (rewriting, unless new data)

*Problem.* One pair of connectomes, two senses, 25 channels, one model, one calibration rule. The five extra stimulus
libraries "share channels, connectomes, model and calibration with the original; they are not independent
confirmations" (section 5, correctly). The BANC test failed (2 of 4 against the best learned map in each BANC pair),
and was complicated by an analysis error corrected post hoc and by a sign rule that "makes the three connectomes more
alike in signed wiring than their published tables are". The recorded-activity tests did not pass. The author reports
all of this honestly, which is to his credit; but the title states a general relation ("Wiring differences predict
simulated activity differences between two fly connectomes") and the Discussion's "Two uses follow" recommends the
method to modellers moving results between connectomes.

*Why it matters.* A reader should leave with "shown for one pair, failed for the next one tested".

*Fix.* Put "in the Shiu et al. model" and "cell-type" in the title; in the "Two uses" paragraph, state that the one
attempted generalisation failed and that use on other pairs is untested. Rewriting. A second passing or clearly failing
pair (e.g. resolving BANC's ignition so the original plan becomes testable) is the expensive fix.

## 4. Minor issues

**Structure and readability**
1. The manuscript is very hard to read. Nearly every sentence carries two to six numbers and a status tag ("planned,
   held", "no prediction made", "descriptive"). The abstract alone has about twenty numbers. A reader loses the thread
   by the end of section 2. Move ranges and p-values into tables and figures; keep one or two numbers per claim in the
   text; collect the "planned/held/failed" bookkeeping in one table.
2. No figure legends in the manuscript (they live in docs/figures/captions.md); Figure 1 has no caption anywhere;
   Figure 7b is never cited in the text; "Supplementary Table 1" is referenced but absent. The code availability
   statement reads "[repository address and commit to be added on release]".
3. Terminology differs between text and figures: "wiring model" vs "W-diff"; "forward wiring model" vs "W-forward";
   "stimulus-only model" vs "stimulus-only predictor" / "Stimulus and target wiring only"; Figure 3a's "restricted
   permutation of the wiring difference" vs the text's "eligible non-sensory cell types permuted among themselves".
   Pick one set.
4. Undefined or opaque terms: "ignites the model" (abstract, before "runaway state" is defined); "instance" (defined
   only in Methods); "frame half" and "mirrored into the frame" (section 3, Methods); "fold" (used in section 4 before
   Methods); "the planned test... failed in one of four directions" (abstract, unclear what was tested); "share of the
   between-connectome shortfall" (section 6, no formula given).
5. The Terms paragraph in Results packs eight definitions and the full test rule into one block before any result. A
   schematic (Figure 1) with an actual legend would do this better.
6. Section 3 heading "The prediction needs the right wiring, assigned by cell type" overstates: input totals keep
   0.239-0.383 of the gain, and the specific-wiring claim fails single-channel tests in one direction.

**Specific statements**
7. Section 3: with the source's other side as the "target" wiring, the model scores "above it [no correction] in the
   other three directions, a difference we did not test". A wrong-wiring control that beats no correction says the
   predictor gains from something generic (side-symmetry, normalisation); this deserves a sentence of interpretation,
   not "did not test".
8. Section 3: "Keeping class and size rescues nothing" and the shuffle fractions of -1.2 to -2.0 show that a relabelled
   wiring is actively harmful, which the author correctly notes says nothing about coarse information. Consider
   cutting the shuffle analysis to a sentence, since the coarse corrections answer the real question.
9. Section 5: the gain "is not reliably related to how unequal the counts are", but in FlyWire left -> male left the
   Spearman is -0.474 (p = 0.02, controls_results.md K5). "Not reliably" undersells a moderate negative relation in
   one direction; report it.
10. Section 4: the change score is undefined for 2-15 stimuli for wiring-based predictors and 11-23 for learned maps.
    Differential exclusion can bias comparisons; state on which stimuli each comparison is run, or compare on the
    common set.
11. Section 5 calibration: at 1.4x the guard excludes 45 and 23 stimuli; scores on the surviving stimuli are a selected
    sample. Say so where the scores at 1.4x are quoted (Discussion, "0.629 to 0.773 at 1.4 times").
12. Table 1 note: "all eight have p of 2e-12 or smaller" vs section 2 "p of 5e-13 or smaller" for the same
    comparison set; harmonise (see M3).
13. Section 2: the "hybrid that learns its weights from paired activity but takes its inputs from the target's wiring"
    is given no score.
14. Discussion: "In our hands each of these checks changed what we could claim" is a good line; but the preceding
    "Two uses follow" paragraph claims a modeller "can see which cell types the prediction says will change", which no
    per-type accuracy analysis supports (M4).
15. Methods: "The metric is the Pearson correlation... averaged over the target's trials" while the ceiling is the
    correlation between trials; a prediction compared with a single noisy trial is capped below the trial-trial
    ceiling in a different way. Consider a noise-corrected ceiling (Spearman-Brown) or correlate with the trial mean.
16. Methods: the stimulus-only model uses "the number of stimulated neurons of that type and side in the target", i.e.
    target-specific input information. Fine, but say in section 2 that it is given the target's input counts.
17. Intro: "Reconstruction choices alone change wiring by an amount comparable to the smallest difference between
    flies in one circuit (Yad and Nabila 2026)" and the Discussion's agreement with it rest on an arXiv preprint; flag
    it as such.
18. Limits, olfaction: the account is careful. But the main-text claim "olfactory drive ignites the model" in the
    abstract should say "in this model at the tested rates" to avoid reading as a property of the circuit.
19. Abstract: "It survives restriction to the 2,524 most reliably matched cell types" sits on its own unusually long
    line (formatting) and gives no number.
20. References: Peng and Li is a GitHub release with "manuscript not located"; Muñoz Arias is a preprint. Acceptable,
    but they carry a lot of the framing in the Introduction.

**Under-claiming**
21. The honesty about failures (BANC, recordings, stimulation, olfaction, metrics) is unusually good and should stay.
    The negative stimulation result (Limits, "Stimulation") is interesting in itself (the predictive model does not
    yield an inverse) and could get one sentence in the Discussion.

## 5. What would most raise the paper's value, ranked by value per effort

1. **Within-connectome reference for the forward model (M1).** Analysis only, about a day; decides the framing of the
   whole paper.
2. **Rewrite for one message and readability** (minor 1-6, M6, M7): numbers to tables, legends inline, one terminology,
   learned maps demoted, title and abstract scoped. Rewriting only; large gain in reviewer goodwill.
3. **Channel-level inference and a planned-predictions table (M3).** Analysis only; removes the easiest line of attack.
4. **Positioning against effectome / LN-reduction work (M2),** with a linear k-step baseline. Mostly rewriting plus a
   small analysis.
5. **Accuracy by synaptic distance and per-unit accuracy; explain the Spearman reversal (M4).** Analysis only; turns
   "result weakens with depth" from a reading into a measurement.
6. **Calibration rule as an explicit factor (M5, analysis part).** Analysis only for the existing runs.
7. **Edge presence vs weight in the detector pair (M5, simulation part).** New simulations, moderate; strengthens the
   most transferable finding.
8. **A wiring-aware learned baseline (M6).** New analysis, moderate; optional if the learned maps are demoted.
9. **A second connectome pair that is testable** (BANC under a rule that avoids ignition, or the FlyWire left/right as a
   within-animal pair given equal prominence). High effort; the only route to a general claim.

## 6. Who would find it useful, and what they would want

- **Groups running whole-brain models on several connectomes** (users of the Shiu et al. model; groups porting it to
  the male CNS or BANC). They want: a ready-to-use reduced predictor with code, guidance on calibration across
  connectomes, and a per-cell-type list of where FlyWire and male CNS results are predicted to diverge, with confidence.
- **Connectome reconstruction teams** (FlyWire/Princeton, Janelia FlyEM, Cambridge annotation groups). They want the
  synapse-detector result (M5), properly decomposed, as evidence for how detector choice propagates into function, and
  the proofreading-stage null.
- **Theory labs on connectome-constrained dynamics** (effectome, LN reductions, connectome-constrained RNNs). They want
  the reduction accuracy as a function of depth and regime, and the conditions (ignition, olfaction) under which the
  reduction breaks; the stimulus-only result is the headline for them.
- **Labs studying individual variability and sexual dimorphism in flies.** They will want to know whether any
  predicted difference is attributable to sex or individual rather than reconstruction; the paper correctly says it
  cannot, so its value to them is mainly the cautionary detector result and the method checklist in the Discussion.
- **Methodologists and reviewers of connectome-modelling papers.** The checklist (held-out channels, score the change,
  wrong and coarse wiring controls, pre-registration) is reusable; they would want it as a short boxed section.
