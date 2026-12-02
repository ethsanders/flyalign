"""Results document of the controls study (docs/analysis_plan_controls.md).  Reads results/controls/results.json only,
applies the plan's rules, writes docs/controls_results.md and results/controls/summary.json.
--res, --out, --plan and --title let the same rules be applied to another stimulus library (docs/analysis_plan_modalities.md)."""
import argparse, json
from pathlib import Path

_ap = argparse.ArgumentParser(); _ap.add_argument('--res', default='results/controls'); _ap.add_argument('--out', default='docs/controls_results.md')
_ap.add_argument('--plan', default='docs/analysis_plan_controls.md'); _ap.add_argument('--title', default=''); _a = _ap.parse_args()
RES = Path(_a.res); R = json.load(open(RES / 'results.json')); AP = R['across_primary']
nm = lambda s: s.replace('flywire', 'FlyWire').replace('_', ' ')
lab = lambda r: f"{nm(r['source'])} -> {nm(r['target'])}"
f3 = lambda x: 'n/a' if x is None else f'{x:.3f}'; fp = lambda p: f'{p:.1g}' if p >= 1e-3 else f'{p:.0e}'
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
cell = lambda e: 'n/a' if e['median'] is None else f"{e['median']:+.3f} (p = {fp(e['wilcoxon_p'])}; {e['n_better']} / {e['n_worse']} of {e['n_sets']}){'' if e['holds'] else ' **no**'}"
allh = lambda key: all(r['comparisons'][key]['holds'] for r in AP); cnt = lambda key: sum(r['comparisons'][key]['holds'] for r in AP)
k4t = all(r['K4_units_without_direct_input']['testable'] for r in AP)
k4 = k4t and all(r['K4_units_without_direct_input'][k]['holds'] for r in AP for k in ('W_diff_vs_r0', 'W_diff_vs_best_learned'))
V = dict(reproduces=R['reproduction']['holds'], K0=allh('K0_W_diff_vs_r0') and allh('K0_W_diff_vs_best_learned'),
         K1=allh('K1a_true_vs_source_other_side') and allh('K1b_true_vs_restricted_permutation'), K2=allh('K2_forward_target_vs_source_wiring'),
         K3_W_diff_beats_S_forward=allh('K3_W_diff_vs_S_forward'), K4_testable=k4t, K4=k4)
json.dump(V, open(RES / 'summary.json', 'w'), indent=1)
yn = lambda b: 'held' if b else 'DID NOT HOLD'
L = [f"# {_a.title or 'Controls for the two-animal result (FlyWire and male CNS)'}: results\n",
     f"Plan: `{_a.plan}` (frozen before any of this was computed). Written by `scripts/xa_controls_report.py` from `{RES.as_posix()}/results.json`. Analysis only, on the simulations in `{R['simulations']}/`.\n",
     f"Reproduction check (r0, W-diff and W-forward medians equal the official analysis to four decimals): **{'holds' if V['reproduces'] else 'DOES NOT HOLD; nothing below is to be relied on'}**.\n",
     'Every test is over distinct channel sets (stimuli that differ only in rates are averaged first). A comparison holds in a direction when the median over channel sets is positive and p < 0.01; a prediction holds when that is so in all four primary directions. '
     'Cells show: median difference (p; channel sets better / worse of all); **no** marks a direction where the comparison does not hold.\n',
     '## Verdicts\n',
     table(['', 'question', 'outcome'], [
         ['K0', 'W-diff beats no correction and the best learned map, at channel-set level', f"**{yn(V['K0'])}** (r0: {cnt('K0_W_diff_vs_r0')} of 4 directions; best learned: {cnt('K0_W_diff_vs_best_learned')} of 4)"],
         ['K1', 'the gain needs the target animal\'s wiring', f"**{yn(V['K1'])}** (against the source\'s other side: {cnt('K1a_true_vs_source_other_side')} of 4; against a restricted permutation: {cnt('K1b_true_vs_restricted_permutation')} of 4)"],
         ['K2', 'the forward prediction needs the target animal\'s wiring', f"**{yn(V['K2'])}** ({cnt('K2_forward_target_vs_source_wiring')} of 4)"],
         ['K3', 'W-diff beats a predictor that sees only the stimulus and the target\'s wiring (no prediction made)', f"**{'yes' if V['K3_W_diff_beats_S_forward'] else 'no'}** ({cnt('K3_W_diff_vs_S_forward')} of 4)"],
         ['K4', 'W-diff beats no correction and the best learned map on units with no direct input from stimulated groups', '**not testable** (fewer than 200 such units in a direction)' if not k4t else
          f"**{yn(V['K4'])}** (r0: {sum(r['K4_units_without_direct_input']['W_diff_vs_r0']['holds'] for r in AP)} of 4; best learned: {sum(r['K4_units_without_direct_input']['W_diff_vs_best_learned']['holds'] for r in AP)} of 4)"]]) + '\n']
if V['K3_W_diff_beats_S_forward']:
    L.append('K3, by the plan: W-diff beats the stimulus-only predictor in all four directions; the size of the difference is in the table below and belongs next to any statement that the source\'s activity adds information.\n')
else:
    L.append('**K3, by the plan: W-diff does not beat the stimulus-only predictor in all four primary directions. The documents may not say that the source animal\'s activity is what is translated. '
             'The supported statement is that the wiring difference predicts the activity difference on unseen stimuli, given the stimulus. Which wording the claim takes is Ethan\'s decision.**\n')
keys = ['r0_anatomical', 'ridge_cf', 'kernel_ridge', 'W_diff', 'W_forward', 'K1a_source_other_side', 'K1b_restricted_permutation', 'K1c_target_other_side', 'K2_forward_source_wiring', 'S_forward', 'S_forward_11', 'S_forward_source', 'S_diff']
head = ['r0', 'ridge, channel folds', 'kernel ridge', '**W-diff**', 'W-forward', 'W-diff, source\'s other side', 'W-diff, restricted permutation', 'W-diff, target\'s other side', 'W-forward, source wiring', '**S-forward**', 'S-forward, 11 passes', 'S-forward, source', 'S-diff']
L += ['## Medians over stimuli (new-channel test)\n', table(['source -> target', 'units', 'channel sets'] + head, [[lab(r), r['n_units'], r['n_channel_sets']] + [f3(r['medians'][k]) for k in keys] for r in AP]) + '\n',
      'S-forward: stimulated groups at the nominal rate (times a gain fitted on the source, ' + ', '.join(f"{min(r['stimulus_gain_per_fold']):.2f} to {max(r['stimulus_gain_per_fold']):.2f}" for r in AP[:1]) + ' in the first direction), the target\'s wiring, the same transfer function; it never sees the source\'s activity on test stimuli.\n']
for title, ks, names in (('K0 and K1', ['K0_W_diff_vs_r0', 'K0_W_diff_vs_best_learned', 'K1a_true_vs_source_other_side', 'K1b_true_vs_restricted_permutation', 'K1c_true_vs_target_other_side'],
                          ['W-diff minus r0', 'W-diff minus best learned', 'true target minus source\'s other side', 'true target minus restricted permutation', 'true target minus target\'s other side (no prediction)']),
                         ('K2 and K3', ['K2_forward_target_vs_source_wiring', 'K3_W_diff_vs_S_forward', 'K3_W_forward_vs_S_forward', 'K3_W_diff_vs_S_forward_11', 'K3_W_diff_vs_S_diff', 'K3_S_forward_target_vs_source', 'K3_S_forward_vs_r0'],
                          ['W-forward: target minus source wiring', 'W-diff minus S-forward', 'W-forward minus S-forward', 'W-diff minus S-forward (11 passes)', 'W-diff minus S-diff', 'S-forward: target minus source', 'S-forward minus r0'])):
    L += [f'## {title}: differences over channel sets\n', table(['source -> target'] + names, [[lab(r)] + [cell(r['comparisons'][k]) for k in ks] for r in AP]) + '\n']
L.append('Best learned map per direction: ' + '; '.join(f"{lab(r)}: {r['comparisons']['K0_W_diff_vs_best_learned']['best_learned']}" for r in AP) + '.\n')
L.append('## K4: units with no direct input from any stimulated group\n')
rows = []
for r in AP:
    k = r['K4_units_without_direct_input']
    rows.append([lab(r), f"{k['n_units']} of {r['n_units']}"] + ([f3(k['medians']['r0_anatomical']), f3(k['medians'][k['W_diff_vs_best_learned']['best_learned']]) + f" ({k['W_diff_vs_best_learned']['best_learned']})", f3(k['medians']['W_diff']),
                                                                 cell(k['W_diff_vs_r0']), cell(k['W_diff_vs_best_learned'])] if k['testable'] else ['not testable'] * 5))
L.append(table(['source -> target', 'units', 'r0', 'best learned', 'W-diff', 'W-diff minus r0', 'W-diff minus best learned'], rows) + '\n')
L.append('## K5: unequal numbers of stimulated neurons (no prediction)\n')
L.append(table(['source -> target', 'channels with a source/target ratio between 0.8 and 1.25', 'Spearman, gain of W-diff against absolute log ratio (single-channel stimuli)', 'matched stimuli', 'W-diff minus r0 on matched stimuli'],
               [[lab(r), f"{r['K5_stimulated_counts']['channels_within_0p8_1p25']} of {r['K5_stimulated_counts']['n_channels_library']}",
                 'n/a' if r['K5_stimulated_counts']['spearman_gain_vs_abs_log_ratio'] is None else f"{r['K5_stimulated_counts']['spearman_gain_vs_abs_log_ratio']:+.3f} (p = {fp(r['K5_stimulated_counts']['spearman_p'])}, {r['K5_stimulated_counts']['n_channels']} channels)",
                 r['K5_stimulated_counts']['matched_stimuli'], cell(r['K5_stimulated_counts']['W_diff_vs_r0_matched'])] for r in AP]) + '\n')
few = [lab(r) for r in AP if r['K5_stimulated_counts']['W_diff_vs_r0_matched']['n_sets'] < 8 or not r['K5_stimulated_counts']['W_diff_vs_r0_matched']['holds']]
L.append(('By the plan, a simulation with equalised numbers of stimulated neurons is planned next (W-diff does not beat r0 on matched stimuli, or fewer than eight channel sets remain, in: ' + '; '.join(few) + ').\n') if few else
         'W-diff beats r0 on the matched stimuli in all four directions, with at least eight channel sets in each.\n')
L += ['## Limits\n', '- One pair of animals, four simulated instances; the four directions are not independent.',
      '- The controls use the same group-level forward model as the predictor they test. They show what the predictor depends on, not that the model is right about real brains.',
      '- K4 excludes direct targets of the stimulated groups only; units two synapses away remain.', '\n## Deviations from the plan\n', '- None.']
Path(_a.out).write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print(json.dumps(V))
for r in AP:
    print(lab(r), '|', {k: r['medians'][k] for k in ('r0_anatomical', 'W_diff', 'W_forward', 'K1a_source_other_side', 'K1b_restricted_permutation', 'K2_forward_source_wiring', 'S_forward', 'S_diff')})
