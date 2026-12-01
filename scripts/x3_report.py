"""Results document of the three-animal study (docs/analysis_plan_threeanimal.md).  Reads <RES>/results_*.json and
library.json only; applies the plan's rules (not testable; T1, T2, T3).  Writes docs/threeanimal_results.md and
<RES>/summary.json."""
import json
from pathlib import Path
import x3_common as C3

RES = C3.RES; N, K = 'new_channels', 'known_channels'; lib = json.load(open(RES / 'library.json'))
R = {p: json.load(open(RES / f'results_{p[0]}__{p[1]}.json')) for p in C3.PAIRS if (RES / f'results_{p[0]}__{p[1]}.json').exists()}
nmn = dict(flywire='FlyWire (female)', male='male CNS', banc='BANC (female)')
nm = lambda s: s.replace('flywire', 'FlyWire').replace('banc', 'BANC').replace('_', ' ')
lab = lambda r: f"{nm(r['source'])} -> {nm(r['target'])}"
med = lambda r, st, k: r[st][k]['median']
f3 = lambda x: 'n/a' if x is None else f'{x:.3f}'; fp = lambda p: f'{p:.1g}' if p >= 1e-3 else f'{p:.0e}'; yn = lambda b: 'held' if b else 'FAILED'
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
def t1(r):
    e = r[N]['W_diff']; return e['wilcoxon_p'] < 0.01 and e['median_gain'] > 0 and sum(d > 0 for d in r['W_diff_minus_r0_by_fold']) >= 4
def t2(r):
    v = r[N]['W_diff_vs_best_learned']; return v['wilcoxon_p'] < 0.01 and v['median_gain'] > 0
t3 = lambda r: abs(med(r, N, 'control_same') - med(r, N, 'r0_anatomical')) < 0.01 and med(r, N, 'control_permuted') < med(r, N, 'r0_anatomical')
S = dict(plan='docs/analysis_plan_threeanimal.md', channels=lib['channels'], dropped=lib['dropped_ignition'], candidates=lib['candidates'], pairs={}); body = []; b = body.append; over = []
for p, res in R.items():
    name = f'{nmn[p[0]]} and {nmn[p[1]]}'; ap = res['across_primary']; nst = res['n_stimuli']; reasons = []
    if len(lib['channels']) < 10: reasons.append(f"only {len(lib['channels'])} channels survive the pilot")
    worst = max(v['n_ignited'] for v in res['instances'].values())
    if worst / nst > 0.25: reasons.append(f'{worst} of {nst} stimuli trip the guard in one instance')
    if min(r['n_units'] for r in ap) < 500: reasons.append(f"a primary direction has {min(r['n_units'] for r in ap)} analysed units")
    s = dict(testable=not reasons, not_testable_because=reasons, T1={lab(r): t1(r) for r in ap}, T2={lab(r): t2(r) for r in ap}, T3={lab(r): t3(r) for r in ap},
             r0={lab(r): med(r, N, 'r0_anatomical') for r in ap}, W_diff={lab(r): med(r, N, 'W_diff') for r in ap}, w_scale=res['w_scale'], instances=res['instances'], n_types_eligible=res['n_types_eligible'])
    S['pairs']['__'.join(p)] = s
    over.append([name + ('' if s['testable'] else ' (NOT TESTABLE: ' + '; '.join(reasons) + ')')] + [f"{yn(all(s[k].values()))} ({sum(s[k].values())} of 4)" for k in ('T1', 'T2', 'T3')]
                + [' to '.join(f3(x) for x in (min(s['r0'].values()), max(s['r0'].values()))), ' to '.join(f3(x) for x in (min(s['W_diff'].values()), max(s['W_diff'].values())))])
    b(f'## {name}\n')
    b(f"Calibration scalars: " + ', '.join(f'{nmn[k]} {v:.4f}' for k, v in res['w_scale'].items()) + f". Eligible cell types: {res['n_types_eligible']}. Guard tripped, stimuli of {nst}: "
      + ', '.join(f"{nm(k)} {v['n_ignited']}" for k, v in res['instances'].items()) + '.\n')
    rows = []
    for sec, t in (('across_primary', 'Across animals, same side (primary)'), ('across_secondary', 'Across animals, opposite sides (secondary)'), ('within_animal', 'Within one animal, left vs right')):
        rows.append([f'**{t}**'] + [''] * 10)
        for r in res[sec]:
            e, v = r[N]['W_diff'], r[N]['W_diff_vs_best_learned']
            rows.append([lab(r), r['n_units'], f3(r['noise_ceiling']['new']), f3(med(r, N, 'r0_anatomical')), f3(med(r, N, 'r3_ridge_identity')), f3(med(r, N, 'ridge_cf')), f3(med(r, N, 'kernel_ridge')), f"**{f3(e['median'])}**",
                         f"{e['n_better']} / {e['n_worse']} (p = {fp(e['wilcoxon_p'])}), {sum(x > 0 for x in r['W_diff_minus_r0_by_fold'])} of 5 folds", f"{v['median_gain']:+.3f} (p = {fp(v['wilcoxon_p'])}; {v['best_learned']})",
                         f"{f3(med(r, N, 'control_same'))} / {f3(med(r, N, 'control_permuted'))}"])
    b(table(['source -> target', 'units', 'ceiling', 'r0', 'r3 ridge', 'ridge, channel-fold tuning', 'kernel ridge', '**W-diff**', 'W-diff better / worse than r0', 'W-diff minus best learned', 'controls: same wiring / permuted types'], rows) + '\n')
    b('Known channels (reserved mixtures), primary directions: ' + '; '.join(f"{lab(r)}: r0 {f3(med(r, K, 'r0_anatomical'))}, best learned {f3(max(med(r, K, k) for k in ('r3_ridge_identity', 'ridge_cf', 'kernel_ridge')))}, W-diff {f3(med(r, K, 'W_diff'))}" for r in ap) + '.\n')
P = S['pairs']; ok_all = len(P) == 3 and all(v['testable'] and all(v['T1'].values()) and all(v['T2'].values()) for v in P.values())
banc_pairs = [k for k in P if 'banc' in k]; second_pair = any(P[k]['testable'] and all(P[k]['T1'].values()) and all(P[k]['T2'].values()) for k in banc_pairs)
fm = P.get('flywire__male'); lower = {k: sum(P[k]['W_diff'][d] < w for d, w in zip(P[k]['W_diff'], sorted(fm['W_diff'].values()))) for k in banc_pairs} if fm else {}
S.update(all_three_pairs_pass_T1_T2=ok_all, a_pair_with_banc_passes_T1_T2=second_pair)
json.dump(S, open(RES / 'summary.json', 'w'), indent=1)
L = []; w = L.append
w('# Three animals (FlyWire female, male CNS, BANC female): results\n')
w('Plan: `docs/analysis_plan_threeanimal.md` (frozen before any simulation on BANC). Written by `scripts/x3_report.py` from `' + str(RES).replace('\\', '/') + '/`. New stimulus set on channels present in all three animals; all six instances simulated with it.\n')
w(f"**Outcome. {'All three animal pairs are testable and pass T1 and T2 in all four primary directions: the wiring correction beats no correction and the best learned map on new channels in every pair, including the female-female pair.' if ok_all else 'Not all three pairs pass T1 and T2; see the table.'} "
  f"{'T3 (controls) holds in every pair.' if all(all(v['T3'].values()) for v in P.values()) else 'T3 (controls) does NOT hold everywhere.'}**\n")
w(f"Channels: {len(lib['candidates'])} candidates, dropped by the pilot rule: {lib['dropped_ignition'] or 'none'}; {len(lib['channels'])} channels in folds of {[len(f) for f in lib['folds']]}; {len(lib['mixtures'])} stimuli.\n")
w(table(['animal pair', 'T1: W-diff beats r0', 'T2: W-diff beats best learned', 'T3: controls', 'r0, primary directions', 'W-diff, primary directions'], over) + '\n')
w('The three r0 ranges are the comparison the plan makes no prediction about: one pair is female-female, two are female-male, and every pair also differs in imaging and reconstruction.\n')
L += body
w('## What this does and does not show\n')
w('- Three animals from three imaging and reconstruction pipelines, one neuron model, touch and taste channels only.')
w('- BANC has incomplete optic lobes, far fewer detected synapses per connection than FlyWire, and Johnston\'s-organ subtypes on one side only; the stimulus set was coarsened to zones for that reason.')
w('- Nothing here separates individual differences from reconstruction differences.\n')
w('## Deviations from the plan\n')
w('- None.')
Path('docs/threeanimal_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('all three pass T1 and T2:', ok_all, '| a BANC pair passes:', second_pair)
for k, v in P.items(): print(k, 'testable', v['testable'], '| T1', sum(v['T1'].values()), 'T2', sum(v['T2'].values()), 'T3', sum(v['T3'].values()), '| r0', v['r0'], '| W', v['W_diff'], '| w_scale', v['w_scale'])
