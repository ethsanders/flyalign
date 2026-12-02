"""Results document of the three-animal study (docs/analysis_plan_threeanimal.md).  Reads <RES>/results_*.json and
library.json only; applies the plan's rules (not testable; T1, T2, T3).  Writes docs/threeanimal_results.md and
<RES>/summary.json.
  --second : the second attempt (docs/analysis_plan_threeanimal2.md).  Also reads <RES>/rule_selection.json and
             rule.json, reports the regime rules tried in the plan's order, and writes docs/threeanimal2_results.md.
             If no rule passed the pilot the document says "not testable" and nothing else is read."""
import argparse, json, sys
from pathlib import Path
import x3_common as C3

ap = argparse.ArgumentParser(); ap.add_argument('--second', action='store_true'); SECOND = ap.parse_args().second
RES = C3.RES; N, K = 'new_channels', 'known_channels'
DOC = 'docs/threeanimal2_results.md' if SECOND else 'docs/threeanimal_results.md'; PLAN = 'docs/analysis_plan_threeanimal2.md' if SECOND else 'docs/analysis_plan_threeanimal.md'
RULE_TEXT = dict(sign='transmitter sign by cell type taken from FlyWire, in the male brain and BANC; one calibration scalar per animal',
                 sign_ei='signs by cell type from FlyWire, and separate calibration scalars for excitatory and inhibitory synapses',
                 sign_ei_t5='signs by cell type from FlyWire, separate excitatory and inhibitory scalars, and only connections with at least 5 synapses, in all three animals')
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
rule_lines = []; chosen = None
if SECOND:
    sel = json.load(open(RES / 'rule_selection.json')); chosen = json.load(open(RES / 'rule.json'))['rule'] if (RES / 'rule.json').exists() else None
    rule_lines.append('## Regime rules, tried in the order fixed by the plan\n')
    rule_lines.append(table(['order', 'rule', 'what it does', f"candidate channels surviving the pilot (needs {sel['need']})", 'tripped the guard (channel: instances)', 'outcome'],
                            [[i + 1, f"`{t['rule']}`", RULE_TEXT[t['rule']], f"{t['surviving']} of {t['candidates']}", '; '.join(f"{c}: {', '.join(v)}" for c, v in t['tripped'].items()) or 'none',
                              ('passes, **used**' if t['rule'] == chosen else 'passes') if t['passes'] else 'does not pass'] for i, t in enumerate(sel['tried'])]) + '\n')
    rule_lines.append('Rules after the first that passes were not run. The pilot decision looks only at which single-channel runs trip the ignition guard; no translation result existed when the rule was fixed.\n')
    if chosen is None:
        L = ['# Three animals, second attempt (FlyWire female, male CNS, BANC female): results\n',
             f'Plan: `{PLAN}` (frozen before any simulation under these rules). Written by `scripts/x3_report.py --second` from `' + str(RES).replace('\\', '/') + '/`.\n',
             f"**Outcome: not testable. None of the {len(sel['tried'])} regime rules fixed in the plan brings the six instances through the pilot with at least {sel['need']} channels. "
             'The mixtures were not simulated and no translation was analysed, so the study says nothing for or against the claim. The female-to-female pair remains open.**\n'] + rule_lines
        L += ['## Deviations from the plan\n', '- None.']
        Path(DOC).write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n'); print('no rule passed: not testable; written', DOC); sys.exit(0)
lib = json.load(open(RES / 'library.json'))
R = {p: json.load(open(RES / f'results_{p[0]}__{p[1]}.json')) for p in C3.PAIRS if (RES / f'results_{p[0]}__{p[1]}.json').exists()}
nmn = dict(flywire='FlyWire (female)', male='male CNS', banc='BANC (female)')
nm = lambda s: s.replace('flywire', 'FlyWire').replace('banc', 'BANC').replace('_', ' ')
lab = lambda r: f"{nm(r['source'])} -> {nm(r['target'])}"
med = lambda r, st, k: r[st][k]['median']
f3 = lambda x: 'n/a' if x is None else f'{x:.3f}'; fp = lambda p: f'{p:.1g}' if p >= 1e-3 else f'{p:.0e}'; yn = lambda b: 'held' if b else 'FAILED'
def cal(res):
    """Calibration of each animal of a pair as text: one scalar, or the excitatory and inhibitory scalars."""
    out = []
    for k, v in res['w_scale'].items():
        c = (res.get('calibration') or {}).get(k) or {}
        out.append(f"{nmn[k]} excitatory {c['scalar_excitatory']:.4f}, inhibitory {c['scalar_inhibitory']:.4f}" if 'scalar_excitatory' in c else f'{nmn[k]} {v:.4f}')
    return ', '.join(out)
def t1(r):
    e = r[N]['W_diff']; return e['wilcoxon_p'] < 0.01 and e['median_gain'] > 0 and sum(d > 0 for d in r['W_diff_minus_r0_by_fold']) >= 4
def t2(r):
    v = r[N]['W_diff_vs_best_learned']; return v['wilcoxon_p'] < 0.01 and v['median_gain'] > 0
t3 = lambda r: abs(med(r, N, 'control_same') - med(r, N, 'r0_anatomical')) < 0.01 and med(r, N, 'control_permuted') < med(r, N, 'r0_anatomical')
S = dict(plan=PLAN, rule=chosen, channels=lib['channels'], dropped=lib['dropped_ignition'], candidates=lib['candidates'], pairs={}); body = []; b = body.append; over = []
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
    b(f"Calibration scalars: " + cal(res) + f". Eligible cell types: {res['n_types_eligible']}. Guard tripped, stimuli of {nst}: "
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
fm = P.get('flywire__male'); lower = {k: sum(x < y for x, y in zip(sorted(P[k]['W_diff'].values()), sorted(fm['W_diff'].values()))) for k in banc_pairs} if fm else {}
S.update(all_three_pairs_pass_T1_T2=ok_all, a_pair_with_banc_passes_T1_T2=second_pair)
json.dump(S, open(RES / 'summary.json', 'w'), indent=1)
L = []; w = L.append
if SECOND:
    w('# Three animals, second attempt (FlyWire female, male CNS, BANC female): results\n')
    w(f'Plan: `{PLAN}` (frozen before any simulation under these rules). Written by `scripts/x3_report.py --second` from `' + str(RES).replace('\\', '/') + f'/`. Regime rule used: `{chosen}` ({RULE_TEXT[chosen]}). All six instances were simulated under it.\n')
else:
    w('# Three animals (FlyWire female, male CNS, BANC female): results\n')
    w('Plan: `docs/analysis_plan_threeanimal.md` (frozen before any simulation on BANC). Written by `scripts/x3_report.py` from `' + str(RES).replace('\\', '/') + '/`. New stimulus set on channels present in all three animals; all six instances simulated with it.\n')
w(f"**Outcome. {'All three animal pairs are testable and pass T1 and T2 in all four primary directions: the wiring correction beats no correction and the best learned map on new channels in every pair, including the female-female pair.' if ok_all else 'Not all three pairs pass T1 and T2; see the table.'} "
  f"{'T3 (controls) holds in every pair.' if all(all(v['T3'].values()) for v in P.values()) else 'T3 (controls) does NOT hold everywhere.'}**\n")
w(f"Channels: {len(lib['candidates'])} candidates, dropped by the pilot rule: {lib['dropped_ignition'] or 'none'}; {len(lib['channels'])} channels in folds of {[len(f) for f in lib['folds']]}; {len(lib['mixtures'])} stimuli.\n")
w(table(['animal pair', 'T1: W-diff beats r0', 'T2: W-diff beats best learned', 'T3: controls', 'r0, primary directions', 'W-diff, primary directions'], over) + '\n')
w('The three r0 ranges are the comparison the plan makes no prediction about: one pair is female-female, two are female-male, and every pair also differs in imaging and reconstruction.\n')
if SECOND:
    w(f"Verdict by the plan's rule: {'the result is shown in a second pair of animals (a testable pair with BANC passes T1 and T2 in all four primary directions).' if second_pair else 'the result is NOT shown in a second pair of animals (no testable pair with BANC passes T1 and T2 in all four primary directions).'} "
      + (('Expectation stated in the plan, that W-diff is lower in the pairs with BANC than in FlyWire-male: ' + '; '.join(f"{nmn[k.split('__')[0]]} and {nmn[k.split('__')[1]]}: {v} of 4 directions lower, compared rank against rank" for k, v in lower.items()) + '.') if lower else '') + '\n')
    L += rule_lines
    reg = {}
    for res in R.values():
        for k, v in (res.get('regime') or {}).items(): reg.setdefault(k, (v, (res.get('calibration') or {}).get(k)))
    rows = []
    for k in C3.ANIMALS:
        if k not in reg: continue
        g, c = reg[k]; sg, th = g.get('sign'), g.get('threshold'); c = c or {}
        rows.append([nmn[k], 'unchanged' if sg is None else f"{sg['neurons_changed']:,} neurons, {100 * sg['share_of_synapses_changed']:.2f} % of synapses ({100 * sg['made_inhibitory']:.2f} % made inhibitory, {100 * sg['made_excitatory']:.2f} % made excitatory)",
                     'all' if th is None else f"{th['connections']:,} of {th['connections_before']:,} connections, {th['synapses']:,} of {th['synapses_before']:,} synapses",
                     f"excitatory {c['scalar_excitatory']:.4f}, inhibitory {c['scalar_inhibitory']:.4f}" if 'scalar_excitatory' in c else (f"{c['w_scale']:.4f}" if 'w_scale' in c else '1 (reference)')])
    w('What the rule used did to the wiring:\n'); w(table(['animal', 'transmitter signs changed', 'connections kept', 'calibration scalars'], rows) + '\n')
L += body
w('## What this does and does not show\n')
w('- Three animals from three imaging and reconstruction pipelines, one neuron model, touch and taste channels only.')
w('- BANC has incomplete optic lobes, far fewer detected synapses per connection than FlyWire, and Johnston\'s-organ subtypes on one side only; the stimulus set was coarsened to zones for that reason.')
w('- Nothing here separates individual differences from reconstruction differences.' + ('' if SECOND else '\n'))
if SECOND:
    w("- The regime rule was chosen by a pilot from a fixed, ordered list, without sight of any translation result. It is still a choice: under the first attempt's rule (each dataset's own signs, one scalar) BANC could not be tested at all. With signs taken from FlyWire the animals differ less in their signed wiring than their published tables do, and that is part of what is being compared.\n")
w('## Deviations from the plan\n')
w('- None.')
Path(DOC).write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('all three pass T1 and T2:', ok_all, '| a BANC pair passes:', second_pair)
for k, v in P.items(): print(k, 'testable', v['testable'], '| T1', sum(v['T1'].values()), 'T2', sum(v['T2'].values()), 'T3', sum(v['T3'].values()), '| r0', v['r0'], '| W', v['W_diff'], '| w_scale', v['w_scale'])
