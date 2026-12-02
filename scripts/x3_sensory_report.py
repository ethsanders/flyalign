"""Report of the corrected sensory grouping (docs/analysis_plan_threeanimal2_sensory.md; post hoc).
Reads results/threeanimal2/results_*.json (original) and results/threeanimal2_sensory/results_*.json (corrected),
applies T1 and T2 exactly as scripts/x3_report.py does, checks the plan's sanity condition, and writes
docs/threeanimal2_sensory_results.md and results/threeanimal2_sensory/summary.json."""
import json
from pathlib import Path

import x3_common as C3

A, Bd = Path('results/threeanimal2'), Path('results/threeanimal2_sensory'); N = 'new_channels'
LEARNED = ('r1_global_gain', 'r2_gain_per_unit', 'r3_ridge_identity', 'ridge_cf', 'kernel_ridge')
nmn = dict(flywire='FlyWire (female)', male='male CNS', banc='BANC (female)')
nm = lambda s: s.replace('flywire', 'FlyWire').replace('banc', 'BANC').replace('_', ' ')
lab = lambda r: f"{nm(r['source'])} -> {nm(r['target'])}"
med = lambda r, k: r[N][k]['median']
f3 = lambda x: f'{x:.3f}'; fp = lambda p: f'{p:.1g}' if p >= 1e-3 else f'{p:.0e}'
def t1(r):
    e = r[N]['W_diff']; return e['wilcoxon_p'] < 0.01 and e['median_gain'] > 0 and sum(d > 0 for d in r['W_diff_minus_r0_by_fold']) >= 4
def t2(r):
    v = r[N]['W_diff_vs_best_learned']; return v['wilcoxon_p'] < 0.01 and v['median_gain'] > 0
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])

lib = json.load(open(A / 'library.json')); folds = lib['folds']
S = dict(plan='docs/analysis_plan_threeanimal2_sensory.md', pairs={}); body = []; over = []; worst = 0.0; sane = True
for p in C3.PAIRS:
    o = json.load(open(A / f'results_{p[0]}__{p[1]}.json')); c = json.load(open(Bd / f'results_{p[0]}__{p[1]}.json'))
    assert c.get('sensory_groups') == 'channel' and o.get('sensory_groups', 'type') == 'type'
    name = f'{nmn[p[0]]} and {nmn[p[1]]}'; rows = []; s = dict(T1_original={}, T1_corrected={}, T2_original={}, T2_corrected={}, W_diff_original={}, W_diff_corrected={}, r0={})
    for ro, rc in zip(o['across_primary'], c['across_primary']):
        assert (ro['source'], ro['target']) == (rc['source'], rc['target'])
        for k in ('r0_anatomical',) + LEARNED:
            d = abs(med(ro, k) - med(rc, k)); worst = max(worst, d); sane &= d <= 0.001
        vo, vc = ro[N]['W_diff_vs_best_learned'], rc[N]['W_diff_vs_best_learned']; l = lab(ro)
        s['T1_original'][l], s['T1_corrected'][l], s['T2_original'][l], s['T2_corrected'][l] = t1(ro), t1(rc), t2(ro), t2(rc)
        s['W_diff_original'][l], s['W_diff_corrected'][l], s['r0'][l] = med(ro, 'W_diff'), med(rc, 'W_diff'), med(rc, 'r0_anatomical')
        yn = lambda b: 'yes' if b else 'no'
        rows.append([l, f3(med(rc, 'r0_anatomical')), f3(med(rc, vc['best_learned'])), f3(med(ro, 'W_diff')), f"**{f3(med(rc, 'W_diff'))}**",
                     f"{vo['median_gain']:+.3f} (p = {fp(vo['wilcoxon_p'])})", f"**{vc['median_gain']:+.3f}** (p = {fp(vc['wilcoxon_p'])})",
                     f"{yn(t1(ro))} / {yn(t2(ro))}", f"**{yn(t1(rc))} / {yn(t2(rc))}**",
                     ' '.join(f'{x:+.2f}' for x in ro['W_diff_minus_r0_by_fold']), ' '.join(f'{x:+.2f}' for x in rc['W_diff_minus_r0_by_fold'])])
    S['pairs']['__'.join(p)] = s
    over.append([name, f"{sum(s['T1_original'].values())} of 4", f"{sum(s['T1_corrected'].values())} of 4", f"{sum(s['T2_original'].values())} of 4", f"{sum(s['T2_corrected'].values())} of 4",
                 ' to '.join(f3(x) for x in (min(s['W_diff_original'].values()), max(s['W_diff_original'].values()))),
                 ' to '.join(f3(x) for x in (min(s['W_diff_corrected'].values()), max(s['W_diff_corrected'].values())))])
    body.append(f'## {name}\n')
    body.append(table(['source -> target', 'r0', 'best learned', 'W-diff, original', 'W-diff, corrected', 'W-diff minus best learned, original', 'corrected', 'T1 / T2, original', 'T1 / T2, corrected',
                       'W-diff minus r0 by fold, original', 'corrected'], rows) + '\n')
P = S['pairs']; passes = lambda k, which: all(P[k][f'T1_{which}'].values()) and all(P[k][f'T2_{which}'].values())
banc = [k for k in P if 'banc' in k]; banc_pass = [k for k in banc if passes(k, 'corrected')]; fm_ok = passes('flywire__male', 'corrected')
S.update(sanity_max_abs_difference_r0_and_learned=round(worst, 6), sanity_holds=bool(sane), pairs_with_banc_passing_corrected=banc_pass, flywire_male_passes_corrected=fm_ok)
json.dump(S, open(Bd / 'summary.json', 'w'), indent=1)
L = ['# Second three-animal analysis with corrected sensory grouping: results (post hoc)\n',
     'Plan: `docs/analysis_plan_threeanimal2_sensory.md`, written before this analysis was run and **after the results of the second attempt were seen**. '
     'This is a correction of a flaw in my analysis, not a planned test. The frozen verdict in `docs/threeanimal2_results.md` (not shown in a second pair of animals) is not replaced. '
     'Written by `scripts/x3_sensory_report.py` from `results/threeanimal2/` and `results/threeanimal2_sensory/`. Nothing was simulated again.\n',
     'The one change: a sensory neuron is grouped under the name it is stimulated by (Johnston\'s-organ neurons by zone), not under its exact cell type. '
     'Before, the wiring correction in pairs with BANC sent sensory activity into empty rows of the other animal\'s wiring.\n',
     f"Sanity condition of the plan (no correction and the learned maps unchanged, within 0.001): **{'holds' if sane else 'DOES NOT HOLD'}** (largest difference of a median {worst:.4f}).\n"]
if not sane:
    L.append('**The corrected numbers below are not to be relied on until the cause is understood.**\n')
L.append(table(['animal pair', 'T1, original', 'T1, corrected', 'T2, original', 'T2, corrected', 'W-diff, original', 'W-diff, corrected'], over) + '\n')
L.append('T1: W-diff beats no correction (r0). T2: W-diff beats the best learned map. Counted over the four primary directions, by the rules of the second plan.\n')
if banc_pass:
    L.append('**Outcome by the plan: under the correction, ' + ' and '.join(f"{nmn[k.split('__')[0]]} and {nmn[k.split('__')[1]]}" for k in banc_pass) + ' pass' + ('es' if len(banc_pass) == 1 else '')
             + ' T1 and T2 in all four primary directions. The frozen analysis understated the wiring correction in pairs with BANC because of the grouping flaw. '
             'This is post hoc: "several fly brains" is not claimed from it. A confirmatory run on a new stimulus library, with this grouping fixed in advance, is the next step if Ethan wants it.**\n')
else:
    L.append('**Outcome by the plan: no pair with BANC passes T1 and T2 in all four primary directions under the correction either. The negative result of the second attempt stands, with the flaw and its size recorded.**\n')
L.append(f"FlyWire and male under the correction: {'passes T1 and T2 in all four primary directions.' if fm_ok else '**FAILS T1 or T2 in a primary direction; the claim has to be re-examined.**'}\n")
L.append(f"Folds (channels): {'; '.join(str(i + 1) + ': ' + ', '.join(f) for i, f in enumerate(folds))}.\n")
L += body
L.append('## Limits\n')
L.append('- Post hoc. The correction was chosen after the results were seen, on the advice of an audit that had also seen them.')
L.append('- T3 is not shown: the audit found that the "same wiring" control returns r0 by construction (`docs/audit_2026-12-02.md`).')
L.append('- The other audit findings (unequal numbers of stimulated neurons, a stimulus-only predictor, stimulus-level p-values) apply to these numbers as to the original ones.')
Path('docs/threeanimal2_sensory_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('sanity holds:', sane, 'max diff', round(worst, 5), '| BANC pairs passing corrected:', banc_pass, '| FlyWire-male passes corrected:', fm_ok)
for k, v in P.items():
    print(k, '| T1', sum(v['T1_original'].values()), '->', sum(v['T1_corrected'].values()), '| T2', sum(v['T2_original'].values()), '->', sum(v['T2_corrected'].values()), '| W', v['W_diff_original'], '->', v['W_diff_corrected'])
