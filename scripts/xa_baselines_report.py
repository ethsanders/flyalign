"""Results document of the learned-baselines study (docs/analysis_plan_baselines.md).  Reads results/baselines/pair_*.json
only and applies B1 to B4 as written in the plan.  Writes docs/baselines_results.md and results/baselines/summary.json.
  python scripts/xa_baselines_report.py"""
import json, glob
from pathlib import Path

OUT = Path('results/baselines'); R = [json.load(open(f)) for f in sorted(glob.glob(str(OUT / 'pair_*__*.json')))]
prim = [r for r in R if r['learning_curve']]; within = [r for r in R if not r['learning_curve']]
ACT = ('r3_ridge_identity', 'ridge_cf', 'reduced_rank', 'kernel_ridge', 'mlp'); HYB = 'wired_ridge'
NAME = dict(r0_anatomical='r0 (no correction)', r3_ridge_identity='r3 ridge (as in the main study)', ridge_cf='ridge, channel-fold tuning', reduced_rank='reduced-rank ridge',
            kernel_ridge='kernel ridge', mlp='MLP', wired_ridge='wired ridge (hybrid)', W_diff='**W-diff**')
nm = lambda s: s.replace('flywire', 'FlyWire').replace('_', ' ')
lab = lambda r: f"{nm(r['source'])} -> {nm(r['target'])}"
f3 = lambda x: 'n/a' if x is None else f'{x:.3f}'
fp = lambda p: f'{p:.1g}' if p >= 1e-3 else f'{p:.0e}'
yn = lambda b: 'held' if b else 'FAILED'
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
assert len(prim) == 4, f'{len(prim)} primary pairs found'
sizes = list(prim[0]['new_channels']); N = lambda r, s, k: r['new_channels'][s][k]
beats_r0 = lambda e: e['wilcoxon_p'] < 0.01 and e['median_gain'] > 0
w_beats = lambda e: e['W_diff_minus_this']['wilcoxon_p'] < 0.01 and e['W_diff_minus_this']['median'] > 0

# B1
b1_fail = [(lab(r), s, k) for r in prim for s in sizes for k in ACT if not w_beats(N(r, s, k))]; B1 = not b1_fail
closest = min(((N(r, s, k)['W_diff_minus_this']['median'], N(r, s, k)['W_diff_minus_this']['wilcoxon_p'], lab(r), s, k) for r in prim for s in sizes for k in ACT))
# B2
gen = {(k, s): sum(beats_r0(N(r, s, k)) for r in prim) for k in ACT for s in sizes}; b2_fail = [(k, s, n) for (k, s), n in gen.items() if n >= 3]; B2 = not b2_fail
# B3
def best(r, s): return max(ACT, key=lambda k: N(r, s, k)['median'])
b3 = []
for r in prim:
    k1, k4 = best(r, 'x1'), best(r, sizes[-1]); g1, g4 = N(r, 'x1', k1)['W_diff_minus_this']['median'], N(r, sizes[-1], k4)['W_diff_minus_this']['median']
    b3.append(dict(pair=lab(r), best_at_x1=k1, gap_at_x1=g1, best_at_largest=k4, gap_at_largest=g4, holds=g4 > 0.5 * g1))
B3 = sum(x['holds'] for x in b3) >= 3
# B4
h_r0 = sum(beats_r0(N(r, 'x1', HYB)) for r in prim); h_w = sum(w_beats(N(r, 'x1', HYB)) for r in prim); B4 = h_r0 >= 3 and h_w == 4
# known channels: can each learner learn?
learned = {k: sum(beats_r0(r['known_channels'][k]) for r in prim) for k in ACT + (HYB,)}
repro = all(abs(v['here'] - v['main']) < 5e-5 for r in R for v in r['reproduces_main_analysis'].values())
summary = dict(plan='docs/analysis_plan_baselines.md', B1=B1, B1_failures=b1_fail, B1_closest=dict(W_diff_minus_learner=closest[0], p=closest[1], pair=closest[2], size=closest[3], learner=closest[4]),
               B2=B2, directions_in_which_a_learner_beats_r0={f'{k} {s}': n for (k, s), n in gen.items()}, B3=B3, B3_detail=b3,
               B4=B4, wired_ridge_beats_r0_in=h_r0, W_diff_beats_wired_ridge_in=h_w, learners_beating_r0_on_known_channels_in=learned,
               condition_b_of_the_claim_decision_met=B1, reproduces_main_analysis=repro, n_fit={lab(r): r['n_fit'] for r in prim})
json.dump(summary, open(OUT / 'summary.json', 'w'), indent=1)

L = []; w = L.append
w('# Stronger learned baselines and a learning curve: results\n')
w('Plan: `docs/analysis_plan_baselines.md` (frozen before any learner was fitted to brain data). Written by `scripts/xa_baselines_report.py` from `results/baselines/`; the verdicts are also in `results/baselines/summary.json`. '
  'Two-animal study on the male brain from the official files; new channels; hyper-parameters of the new learners tuned by leaving whole channel folds out.\n')
w(f"**Outcome. B1 {yn(B1).lower()}" + (': at every training-set size and in every primary direction the wiring correction beats every activity-only learner. Condition (b) of the claim decision is met.' if B1 else
   f": the wiring correction does not beat every activity-only learner ({len(b1_fail)} of {4 * len(sizes) * len(ACT)} comparisons fail). Condition (b) of the claim decision is NOT met as the plan defines it; by that decision the claim falls back to the safe version.")
  + f" The closest any activity-only learner comes: W-diff ahead by {closest[0]:.3f} (median over test stimuli, p = {fp(closest[1])}; {NAME[closest[4]]}, {closest[3]}, {closest[2]}). "
  f"B2 {yn(B2).lower()}, B3 {yn(B3).lower()}, B4 {yn(B4).lower()}.**\n")
w(table(['prediction', 'rule', 'outcome'], [
    ['B1', 'W-diff beats every activity-only learner, every size, all four primary directions (p < 0.01, positive median difference)', yn(B1) + ('' if B1 else ': ' + '; '.join(f'{NAME[k]} {s} {p}' for p, s, k in b1_fail[:12]))],
    ['B2', 'no activity-only learner beats r0 in three or more directions at any size', yn(B2) + ('' if B2 else ': ' + '; '.join(f'{NAME[k]} {s} in {n} of 4' for k, s, n in b2_fail))],
    ['B3', f'at {sizes[-1]} the best activity-only learner is still more than half as far from W-diff as the best one at x1, in at least three directions', yn(B3) + f" ({sum(x['holds'] for x in b3)} of 4)"],
    ['B4', 'wired ridge beats r0 at x1 in at least three directions, and W-diff beats wired ridge at x1 in all four', yn(B4) + f' (beats r0 in {h_r0} of 4; W-diff beats it in {h_w} of 4)']]) + '\n')
w(f"Reproduction check: at the current training size the medians of r0, r3 and W-diff computed here {'equal' if repro else '**do NOT equal**'} those of `results/crossanimal_official/results.json` for all {len(R)} pairs.\n")
w('Fitting stimuli per test fold, by size: ' + '; '.join(f"{s}: {min(min(r['n_fit'][s]) for r in prim)} to {max(max(r['n_fit'][s]) for r in prim)}" for s in sizes) + '.\n')

w('## Learning curves, new channels (median pattern correlation with the target animal)\n')
for r in prim:
    w(f"**{lab(r)}** ({r['n_units']} units)\n")
    w(table(['predictor'] + [f'{s}' for s in sizes] + [f'beats r0 at {sizes[-1]}', f'W-diff minus it at {sizes[-1]} (p)'],
            [[NAME[k]] + [f3(N(r, s, k)['median']) for s in sizes] + (['', ''] if k in ('r0_anatomical', 'W_diff') and k == 'r0_anatomical' else
              [('yes' if beats_r0(N(r, sizes[-1], k)) else 'no') + f" ({N(r, sizes[-1], k)['median_gain']:+.3f}, p = {fp(N(r, sizes[-1], k)['wilcoxon_p'])})",
               '' if k == 'W_diff' else f"{N(r, sizes[-1], k)['W_diff_minus_this']['median']:+.3f} ({fp(N(r, sizes[-1], k)['W_diff_minus_this']['wilcoxon_p'])})"])
             for k in ('r0_anatomical',) + ACT + (HYB, 'W_diff')]) + '\n')
w('## B3 in detail\n')
w(table(['direction', 'best activity-only learner at x1', 'W-diff minus it', f'best at {sizes[-1]}', 'W-diff minus it', 'gap still more than half'],
        [[x['pair'], NAME[x['best_at_x1']], f"{x['gap_at_x1']:+.3f}", NAME[x['best_at_largest']], f"{x['gap_at_largest']:+.3f}", 'yes' if x['holds'] else 'no'] for x in b3]) + '\n')
w('## Known channels, current size (can the learners learn at all?)\n')
w(table(['predictor'] + [lab(r) for r in prim] + ['beats r0 in'], [[NAME[k]] + [f3(r['known_channels'][k]['median']) for r in prim] + ['' if k in ('r0_anatomical', 'W_diff') else f'{learned.get(k, sum(beats_r0(r["known_channels"][k]) for r in prim))} of 4']
                                                                    for k in ('r0_anatomical',) + ACT + (HYB, 'W_diff')]) + '\n')
if within:
    w('## Within one animal, left vs right, current size (reported, not part of the predictions)\n')
    w(table(['predictor'] + [lab(r) for r in within], [[NAME[k]] + [f3(N(r, 'x1', k)['median']) for r in within] for k in ('r0_anatomical',) + ACT + (HYB, 'W_diff')]) + '\n')
# ---- post hoc: the MLP of the frozen plan is numerically broken on new channels ----------------------------------------
POST = 'mlp_robust'
if all(POST in r['new_channels'][s] for r in prim for s in sizes):
    NAME[POST] = 'MLP, corrected preprocessing (post hoc)'
    w('## Defined scores, and a corrected MLP (post hoc, not in the plan)\n')
    w('A score is undefined when a prediction is constant or not finite. Number of test stimuli with a defined score, smallest and largest over sizes:\n')
    w(table(['predictor'] + [lab(r) for r in prim], [[NAME[k]] + [f"{min(N(r, s, k)['n'] for s in sizes)} to {max(N(r, s, k)['n'] for s in sizes)}" for r in prim] for k in ACT + (HYB, POST, 'W_diff')]) + '\n')
    w("The MLP of the plan divides each input by that unit's own standard deviation over the fitting stimuli. A unit that is silent in fitting and active for a new channel is divided by about 1e-6, the output overflows, and the score is undefined for most test stimuli. "
      'Where it fails B1, W-diff is ahead by a wide margin on the few stimuli with a defined score, but with so few stimuli the test cannot reach p < 0.01. '
      'That is a defect of my preprocessing, found after the run. `MLPRobust` (one scale for all units, predicted log-rate kept in the fitted range) is the same network without it. It was written after the results above were seen, so it is reported here and does not replace the planned verdicts.\n')
    ACT2 = tuple(k for k in ACT if k != 'mlp') + (POST,)
    b1p = [(lab(r), s, k) for r in prim for s in sizes for k in ACT2 if not w_beats(N(r, s, k))]
    genp = {s: sum(beats_r0(N(r, s, POST)) for r in prim) for s in sizes}
    w(table(['direction'] + [f'{s}' for s in sizes] + [f'W-diff minus it at {sizes[-1]} (p)', 'known channels'],
            [[lab(r)] + [f3(N(r, s, POST)['median']) for s in sizes] + [f"{N(r, sizes[-1], POST)['W_diff_minus_this']['median']:+.3f} ({fp(N(r, sizes[-1], POST)['W_diff_minus_this']['wilcoxon_p'])})", f3(r['known_channels'][POST]['median'])] for r in prim]) + '\n')
    w(f"With the corrected MLP in place of the planned one, B1 would read: {yn(not b1p).lower()}" + ('' if not b1p else ' (' + '; '.join(f'{NAME[k]} {s} {p}' for p, s, k in b1p[:8]) + ')')
      + '. The corrected MLP beats r0 on new channels in this many of the four directions, by size: ' + ', '.join(f'{s}: {n}' for s, n in genp.items()) + '.\n')
    if b1_fail and all(k == 'mlp' for _, _, k in b1_fail):
        L.insert(3, f"All {len(b1_fail)} failing B1 comparisons involve the planned MLP, which has a numerical defect: it gives a defined score for only a small minority of the test stimuli (section 'Defined scores' below). "
                    + ('With a corrected MLP, written after the result was seen, W-diff beats every activity-only learner in every comparison. ' if not b1p else 'With a corrected MLP, written after the result was seen, B1 still fails. ')
                    + 'The planned verdict is reported as it came out; the corrected one is post hoc. B2 does not depend on the MLP.\n')
    summary.update(post_hoc=dict(B1_with_corrected_mlp=not b1p, B1_failures_with_corrected_mlp=b1p, corrected_mlp_beats_r0_in=genp,
                                 defined_scores={k: {lab(r): [N(r, s, k)['n'] for s in sizes] for r in prim} for k in ACT + (HYB, POST, 'W_diff')}))
    json.dump(summary, open(OUT / 'summary.json', 'w'), indent=1)
w('## What this does and does not show\n')
w('- Five learners and five training-set sizes do not exhaust learned maps. The statement is about these learners, with up to four times the paired data of the main study, on 25 touch and taste channels, in one neuron model.')
w('- The wired ridge is a hybrid: it learns its weights from paired activity but takes its inputs from the target wiring. Its row says what wiring used as structure for a learned map achieves; it is not an activity-only learner.')
w('- The MLP is small and trained for a fixed number of steps.\n')
w('## Deviations from the plan\n')
w('- Two analysis jobs ran at the same time on the first attempt (19065 and 19067; a waiting session that had lost its connection submitted the second). They compute the same thing and wrote the same files. The numbers in this document come from a later single run.')
w('- The corrected MLP and the table of defined scores are post hoc (see that section). The planned verdicts B1 to B4 are computed with the learners of the plan, including the defective MLP.')
w('- No other deviations.')
Path('docs/baselines_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print(f'B1 {yn(B1)} | B2 {yn(B2)} | B3 {yn(B3)} | B4 {yn(B4)} | reproduces main: {repro} | closest: {closest}')
print('learners beating r0 on known channels (of 4):', learned); print('directions in which a learner beats r0 on new channels:', summary['directions_in_which_a_learner_beats_r0'])
