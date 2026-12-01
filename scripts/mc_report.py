"""Results document of the model-class test (docs/analysis_plan_modelclass.md).  Reads result files only; applies the
rules of the plan (not testable; MC1, MC2, MC3) exactly as written there.
Writes docs/modelclass_results.md and results/modelclass_summary.json.
  python scripts/mc_report.py"""
import json
from pathlib import Path

REF = Path('results/crossanimal_official'); J = lambda p: json.load(open(p))
N, K = 'new_channels', 'known_channels'; LEARNED = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity')
CLASSES = (('het', 'H, heterogeneous cell types (same draw in both animals)'), ('het_indep', 'Hi, heterogeneous and unmatched (independent draw per animal)'),
           ('cond', 'C, conductance-based synapses'), ('rate', 'R, rate network'))
INST = ('flywire_left', 'flywire_right', 'male_left', 'male_right')
nm = lambda s: s.replace('flywire', 'FlyWire').replace('_', ' ')
lab = lambda p: f"{nm(p['source'])} -> {nm(p['target'])}"
med = lambda p, st, k: p[st][k]['median']
f3 = lambda x: 'n/a' if x is None else f'{x:.3f}'
fp = lambda p: f'{p:.1g}' if p >= 1e-3 else f'{p:.0e}'
yn = lambda b: 'held' if b else 'FAILED'
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])

def mc1(p):
    e = p[N]['W_diff']; return e['wilcoxon_p'] < 0.01 and e['median_gain'] > 0 and sum(d > 0 for d in p['W_diff_minus_r0_by_fold']) >= 4
def mc2(p):
    v = p[N]['W_diff_vs_best_learned']; return v['wilcoxon_p'] < 0.01 and v['median_gain'] > 0
best_gain = lambda p, st: max(med(p, st, k) for k in LEARNED) - med(p, st, 'r0_anatomical')
mc3 = lambda p: best_gain(p, N) < 0.5 * best_gain(p, K)

main = J(REF / 'results.json'); main_lib = J(REF / 'library.json'); main_w = {(p['source'], p['target']): med(p, N, 'W_diff') for p in main['across_primary']}
anchor = {i: J(Path('results/modelclass_anchor') / f'check_counts_{i}.json') for i in INST}
anchor_ok = all(len(c['differing']) == 0 for c in anchor.values())
summary = dict(plan='docs/analysis_plan_modelclass.md', anchor={i: dict(compared=c['compared'], differing=len(c['differing'])) for i, c in anchor.items()}, classes={})
L = []; w = L.append; body = []; b = body.append; over = []
for c, title in CLASSES:
    d = Path(f'results/modelclass_{c}'); lib = J(d / 'library.json'); s = dict(title=title, dropped=lib['dropped_ignition'], channels=len(lib['channels']), same_library_as_main=lib['mixtures'] == main_lib['mixtures'])
    reasons = []
    if s['channels'] < 15: reasons.append(f"(a) only {s['channels']} of {len(lib['candidates'])} channels survive the pilot")
    have = (d / 'results.json').exists()
    if (d / 'meta_male_right.json').exists():
        metas = {i: J(d / f'meta_{i}.json') for i in INST}
        s['guard'] = {i: sum(x['ignited_at_step'] is not None for x in m['items']) for i, m in metas.items()}; s['stimuli'] = len(metas['male_left']['items'])
        s['spikes'] = {i: round(sum(x['spikes'] for x in m['items'])) for i, m in metas.items()}
        worst = max(s['guard'].values()) / s['stimuli']
        if worst > 0.25: reasons.append(f"(b) {max(s['guard'].values())} of {s['stimuli']} stimuli trip the guard in one instance ({worst:.0%})")
    if have:
        r = J(d / 'results.json'); ap = r['across_primary']
        s['units'] = {lab(p): p['n_units'] for p in ap}
        if min(s['units'].values()) < 500: reasons.append(f"(c) a primary pair has {min(s['units'].values())} analysed units")
        s['MC1'] = {lab(p): mc1(p) for p in ap}; s['MC2'] = {lab(p): mc2(p) for p in ap}; s['MC3'] = {lab(p): mc3(p) for p in ap}
        s['W_diff'] = {lab(p): med(p, N, 'W_diff') for p in ap}; s['W_diff_main'] = {lab(p): main_w[(p['source'], p['target'])] for p in ap}
    s['testable'] = have and not reasons; s['not_testable_because'] = reasons
    summary['classes'][c] = s
    b(f'## {title}\n')
    b(f"- Pilot: dropped {s['dropped'] or 'nothing'}; {s['channels']} channels; library {'identical to' if s['same_library_as_main'] else 'different from'} the main study's.")
    if 'guard' in s:
        b('- Guard tripped, stimuli of ' + str(s['stimuli']) + ': ' + ', '.join(f"{nm(i)} {s['guard'][i]}" for i in INST) + '. Total spikes: ' + ', '.join(f"{nm(i)} {s['spikes'][i]:,}" for i in INST)
          + '. Main study: ' + ', '.join(f"{nm(i)} {main['instances'][i]['total_spikes']:,}" for i in INST) + '.')
    b(f"- **{'Testable' if s['testable'] else 'NOT TESTABLE: ' + '; '.join(reasons) if reasons else 'No analysis available'}.**\n")
    if not have:
        over.append([title, 'not testable', '', '', '']); continue
    rows = []
    for sec, t2 in (('across_primary', 'Across animals, same side (primary)'), ('across_secondary', 'Across animals, opposite sides (secondary)'), ('within_animal', 'Within one animal, left vs right')):
        rows.append([f'**{t2}**'] + [''] * 9)
        for p in r[sec]:
            e, v = p[N]['W_diff'], p[N]['W_diff_vs_best_learned']
            rows.append([lab(p), p['n_units'], f3(p['noise_ceiling']['new']), f3(med(p, N, 'r0_anatomical')), f3(med(p, N, 'r2_gain_per_unit')), f3(med(p, N, 'r3_ridge_identity')), f"**{f3(e['median'])}**",
                         f"{e['n_better']} / {e['n_worse']} (p = {fp(e['wilcoxon_p'])}), {sum(x > 0 for x in p['W_diff_minus_r0_by_fold'])} of 5 folds",
                         f"{v['median_gain']:+.3f} (p = {fp(v['wilcoxon_p'])}; best = {v['best_learned'][:2]})", f"{f3(med(p, K, 'r3_ridge_identity'))} / {f3(med(p, K, 'W_diff'))}"])
    b('New channels (last column: known channels, ridge / W-diff):\n')
    b(table(['source -> target', 'units', 'ceiling', 'r0', 'r2 gain/unit', 'r3 ridge', '**W-diff**', 'W-diff better / worse than r0', 'W-diff minus best learned rung', 'known channels: r3 / W-diff'], rows) + '\n')
    b(table(['primary direction', 'MC1', 'MC2', 'MC3', 'W-diff here', 'W-diff in the main study', 'best learned gain: new / known'],
            [[lab(p), yn(mc1(p)), yn(mc2(p)), yn(mc3(p)), f3(med(p, N, 'W_diff')), f3(main_w[(p['source'], p['target'])]), f'{best_gain(p, N):+.3f} / {best_gain(p, K):+.3f}'] for p in ap]) + '\n')
    tag = '' if s['testable'] else ' (not testable; shown for the record)'
    over.append([title + tag] + [f"{yn(all(s[k].values()))} ({sum(s[k].values())} of 4)" for k in ('MC1', 'MC2', 'MC3')] + [' to '.join(f3(x) for x in (min(s['W_diff'].values()), max(s['W_diff'].values())))])

cl = summary['classes']; named = ('het', 'cond', 'rate')
target_ok = anchor_ok and all(cl[c]['testable'] and all(cl[c]['MC1'].values()) and all(cl[c]['MC2'].values()) for c in named)
failed = [cl[c]['title'] for c in named if cl[c]['testable'] and not (all(cl[c]['MC1'].values()) and all(cl[c]['MC2'].values()))]
untestable = [cl[c]['title'] for c in named if not cl[c]['testable']]
hi = cl['het_indep']; hi_ok = hi['testable'] and all(hi['MC1'].values()) and all(hi['MC2'].values())
hi_lower = sum(hi['W_diff'][k] < cl['het']['W_diff'][k] for k in hi['W_diff']) if 'W_diff' in hi and 'W_diff' in cl['het'] else None
summary.update(model_class_condition_of_target_claim_met=target_ok, classes_failing_MC1_or_MC2=failed, classes_not_testable=untestable,
               unmatched_physiology_passes=hi_ok, Hi_W_diff_lower_than_H_in_directions=hi_lower)
json.dump(summary, open('results/modelclass_summary.json', 'w'), indent=1)

w('# Model-class test: results\n')
w('Plan: `docs/analysis_plan_modelclass.md` (frozen before any brain was simulated under these models). Written by `scripts/mc_report.py` from `results/modelclass_*/`; '
  'the verdicts are also in `results/modelclass_summary.json`. Both animals run the same model class; the predictor is the one of the main study and is not told the class.\n')
if target_ok:
    w('**Outcome. MC1 and MC2 hold in all three named classes (heterogeneous cell types, conductance-based synapses, rate network): in each, the wiring correction beats no correction and the best learned map on new channels in all four primary directions. '
      'The model-class condition of the target claim is met.** ' + ('With unmatched physiology (Hi) they hold as well.' if hi_ok else '**With unmatched physiology (Hi) they do not all hold, so the claim is limited to animals whose matched cell types share their physiology.**') + '\n')
else:
    w('**Outcome. The model-class condition of the target claim is NOT met.** ' + (f"MC1 or MC2 failed in: {'; '.join(failed)}. " if failed else '') + (f"Not testable: {'; '.join(untestable)}. " if untestable else '')
      + ('' if anchor_ok else 'The anchor check failed. ') + 'As fixed in the plan, the claim stays specific to the model classes in which it passed.\n')
w(f"Anchor (the Shiu model through the new code path against `results/crossanimal_official/`): " + ', '.join(f"{nm(i)} {c['compared']} stimuli compared, {len(c['differing'])} differ" for i, c in anchor.items()) + f". **{'Passed' if anchor_ok else 'FAILED'}.**\n")
w(table(['class', 'MC1: W-diff beats r0', 'MC2: W-diff beats best learned', 'MC3: learned maps do not carry over', 'W-diff, primary directions'], over))
w(f"\nMain study for comparison (Shiu model, official male brain): W-diff {min(main_w.values()):.3f} to {max(main_w.values()):.3f} in the primary directions.")
if hi_lower is not None:
    w(f"Prediction that W-diff is lower in Hi than in H in at least three of four directions: lower in {hi_lower} of 4, {yn(hi_lower >= 3).lower()}.")
w('')
L += body
w('## What this does and does not show\n')
w('- All classes are point neurons on the same wiring with the same sign rule; three keep the LIF threshold. A pass says the result is not an artefact of one parameter set, of current-based synapses or of spiking. It is not evidence about recorded activity.')
w('- The rate network is the easy case (stated in the plan): above threshold its transfer function is close to the threshold-linear function the predictor fits.')
w('- MC2 and MC3 compare with the learned rungs of the main study, whose hyper-parameters are tuned on mixed channels. `docs/baselines_results.md` (finished after this plan was frozen) shows that learners tuned by leaving channel folds out do slightly better on new channels in the Shiu model (at most 0.02 over no correction). Those learners were not run in these classes, so MC3 here says that the main study\'s ladder does not carry over, and no more.')
w('- Each class was run once with constants fixed in advance and not fitted to data.\n')
w('## Deviations from the plan\n')
w('- The first analysis job (19055) was marked failed by Slurm although all four analyses had written their results: while it ran, I stashed and restored untracked files in the repository on the cluster, which replaced its log files. The analyses were run again from scratch (job 19118) and this document is generated from that second run; the first run\'s results are kept in `results/modelclass_first_attempt/` for comparison.')
w('- No other deviations.')
Path('docs/modelclass_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('anchor passed:', anchor_ok, '| target condition met:', target_ok, '| failed:', failed, '| not testable:', untestable, '| Hi passes:', hi_ok, '| Hi lower than H in', hi_lower)
for c in cl: print(c, {k: (sum(v.values()) if isinstance(v, dict) and k.startswith('MC') else v) for k, v in cl[c].items() if k in ('testable', 'MC1', 'MC2', 'MC3', 'guard', 'channels')})
