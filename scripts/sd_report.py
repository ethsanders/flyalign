"""Results document for docs/analysis_plan_syndet.md.  Reads results/syndet/results.json and inspect.json only; writes docs/syndet_results.md.
(--results and --out exist for testing this script on a dry-run file outside the repository.)"""
import argparse, json
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument('--results', default='results/syndet/results.json'); ap.add_argument('--out', default='docs/syndet_results.md'); a = ap.parse_args()
R = json.load(open(a.results)); I = json.load(open('results/syndet/inspect.json'))
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
fp = lambda p: f'{p:.1g}' if p >= 1e-3 else f'{p:.0e}'; f3 = lambda x: 'n/a' if x is None else f'{x:.3f}'
cell = lambda e: 'n/a' if e['median'] is None else f"{e['median']:+.3f} (p = {fp(e['wilcoxon_p'])}; {e['n_better']} / {e['n_worse']} of {e['n_sets']})"
word = lambda b: 'held' if b else 'DID NOT HOLD'
NAME = dict(fwB='FlyWire (Buhmann)', fwP='FlyWire (Princeton, calibrated)', fwP1='FlyWire (Princeton, scale 1)', maleB='male', maleP='male (calibrated to Princeton)')
def direction(r):
    a, sa = r['source'].rsplit('_', 1); b, sb = r['target'].rsplit('_', 1); return f'{NAME[a]} {sa} -> {NAME[b]} {sb}'
pb = R['princeton_build']; b = pb['build']; bp = I['buhmann_against_princeton']['1']; sim = R['simulations']
L = ['# A synapse-detection pair on FlyWire v783 (Buhmann against Princeton synapses): results\n',
     'Plan: `docs/analysis_plan_syndet.md` (frozen before any simulation with the second detector). Written by `scripts/sd_report.py` from `results/syndet/results.json` and `results/syndet/inspect.json`. '
     'The Buhmann side and its male brain are the simulations of the official rerun.\n',
     '## The two connectomes\n',
     f"Same {I['model_neurons']:,} neurons, cell types, sides, signs and stimulated neurons. Buhmann (the model's own file): {I['shipped']['connections']:,} pairs, {I['shipped']['synapses']:,} synapses. "
     f"Princeton, built by the same rule: {pb['n_connections']:,} pairs, {pb['n_synapses']:,} synapses. Pairs in both {bp['pairs']['both']:,}; sum of absolute differences in count {bp['sum_abs_difference']:,}. "
     f"Signs: {b['sign_from_shipped']:,} presynaptic neurons take the sign of the model's file, {b['sign_from_princeton_label']:,} the Princeton transmitter label "
     f"(for the first group the label agrees with the model's sign in {100 * b['label_agrees_with_shipped_sign']:.1f} % of neurons).\n",
     f"Weight scales: Princeton build calibrated to the Buhmann one {R['calibration']['fwP']['w_scale']:.4f}; male calibrated to Buhmann FlyWire {R['calibration']['maleB']['w_scale']:.4f}; male calibrated to the Princeton build at scale 1 {R['calibration']['maleP']['w_scale']:.4f}.\n",
     table(['simulation', 'weight scale', 'stimuli tripping the guard (of 180)', 'spikes'], [[k, f"{v['w_scale_simulated']:.4f}", v['tripped_guard'], f"{v['spikes']:,}"] for k, v in sim.items()]) + '\n',
     f"## Check before anything else: {word(R['check']['holds'])}\n",
     f"The analysis of the Buhmann FlyWire and its male brain reproduces the controls study: {R['check']['reproduces_controls']}. The calibrations computed here equal those the simulations were run with: {R['calibration_matches_simulations']}.\n"]
if not R['check']['holds']:
    L.append('**The check failed, so nothing else was computed.**\n')
else:
    def det_table(rows):
        out = []
        for x in rows:
            if not x['testable']: out.append([x['side'], 'not testable', f"{x['n_stimuli']}", '', '', '', '', '', '']); continue
            m = x['medians']; out.append([x['side'], x['n_units'], f"{x['n_stimuli']} ({x['n_channel_sets']})", f3(m['ceiling']), f"**{f3(m['detector'])}**", f"**{f3(m['connectome'])}**", cell(x['D1_detector_minus_connectome']),
                                          f3(x['D2_share_of_shortfall']['median']), f3(x['D2_share_of_shortfall']['median_relative_to_ceiling'])])
        return table(['side', 'units', 'stimuli (channel sets)', 'Buhmann trial against trial', '**Princeton against Buhmann**', '**male against Buhmann**', 'detector minus connectome, over channel sets', 'share of the shortfall (D2)', 'relative to the ceiling'], out)
    def rev(rows): return '; '.join(f"{x['side']}: Princeton {f3(x['medians']['detector_reverse'])} (its own trial against trial {f3(x['medians']['ceiling_princeton'])}), male {f3(x['medians']['connectome_reverse'])}, difference {cell(x['D1_reverse_detector_minus_connectome'])}" for x in rows if x['testable'])
    def d3_text(blk):
        rows = [x for x in blk['sides'] if x['testable']]
        s = '; '.join(f"{x['side']} ({'tested' if x['D3_tested'] else 'not tested, the two builds agree to within 0.02 of the ceiling'}): Princeton to Buhmann W-diff {f3(x['medians']['W_diff_P_to_B'])}, difference from r0 {cell(x['D3_P_to_B_W_diff_minus_r0'])}; "
                      f"Buhmann to Princeton W-diff {f3(x['medians']['W_diff_B_to_P'])}, difference from r0 {cell(x['D3_B_to_P_W_diff_minus_r0'])}" for x in rows)
        return ('not tested' if not blk['D3']['tested'] else word(blk['D3']['holds'])), s
    def d4_table(rows):
        out = []
        for r in rows:
            if not r['testable']: out.append([direction(r), 'not testable', r['n_mixtures_analysed'], '', '', '', '', '', '', '']); continue
            m = r['medians']; bl = r['W_diff_vs_best_learned']
            out.append([direction(r), r['n_units'], r['n_mixtures_analysed'], f3(m['r0_anatomical']), f"{f3(m[bl['best_learned']])} ({bl['best_learned']})", f"**{f3(m['W_diff'])}**", f3(m['W_forward']), f3(m['S_forward']),
                        cell(r['W_diff_vs_r0']), cell({k: v for k, v in bl.items() if k != 'best_learned'})])
        return table(['direction', 'units', 'stimuli', 'no correction (r0)', 'best learned map', '**W-diff**', 'W-forward', 'stimulus-only', 'W-diff minus r0, over channel sets', 'W-diff minus best learned'], out)
    for title, key, note in (('Primary: Princeton build calibrated to the Buhmann one', 'primary', ''), ('Secondary: Princeton build at scale 1 (male calibrated to it for D4)', 'secondary', '')):
        blk = R[key]; d3w, d3s = d3_text(blk)
        L += [f'## {title}\n', f"**D1 (a change of detector moves simulated activity less than a change of connectome): {word(blk['D1_holds'])}.**\n", det_table(blk['sides']) + '\n',
              'All values are pattern correlations without any correction (r0), predicting the Buhmann FlyWire; medians over stimuli. "Share of the shortfall" is (1 - detector) / (1 - connectome), median over stimuli.\n',
              'Other direction (predicting the Princeton build, or the male brain, from the Buhmann FlyWire): ' + rev(blk['sides']) + '.\n',
              f"**D3 (the wiring correction predicts what the change of detector does): {d3w}.** " + d3s + '.\n',
              f"**D4 (the main result with the Princeton build on the FlyWire side): {word(blk['D4_holds'])}.**\n", d4_table(blk['D4']) + '\n']
    L += ['## For comparison: the main result with the Buhmann FlyWire (the controls study, recomputed here)\n', d4_table(R['D4_buhmann']) + '\n']
    P = R['primary']; L += ['## By the plan\n',
          ('- D1 held: changing the synapse detector on fixed neurons moves simulated activity less than changing connectome does. The detector is not the whole of the between-connectome difference; imaging, segmentation, animal and sex remain together.'
           if P['D1_holds'] else '- **D1 did not hold: a change of synapse detector alone is as large as the difference between the two connectomes in this model. The between-connectome difference cannot be told apart from a difference in synapse detection.**'),
          ('- D3 was not tested: the two builds agree to within 0.02 of the ceiling, so there is nothing for the correction to predict.' if not P['D3']['tested'] else
           ('- D3 held: the wiring model also predicts what a change of detector does.' if P['D3']['holds'] else '- **D3 did not hold: the wiring correction does not predict what a change of detector does; the main result is not shown to extend to differences of this kind.**')),
          ('- D4 held: the main result does not depend on which of the two detectors is used for FlyWire.' if P['D4_holds'] else '- **D4 did not hold: the main result depends on which detector is used for FlyWire. This changes the claim.**'),
          f"- Secondary (no calibration): D1 {word(R['secondary']['D1_holds'])}, D3 {'not tested' if not R['secondary']['D3']['tested'] else word(R['secondary']['D3']['holds'])}, D4 {word(R['secondary']['D4_holds'])}."
          + ('' if (R['secondary']['D1_holds'], R['secondary']['D4_holds']) == (P['D1_holds'], P['D4_holds']) else ' This differs from the primary analysis: a dependence on the calibration rule.') + '\n']
L += ['## Limits\n', '- Two detectors on one animal; what each detector filters internally is not documented.', '- No minimum synapse count on either side (the convention of the model\'s own file), so weak pairs are included.',
      '- The male brain has its own, third detector.', '- Touch and taste stimuli, the same library as the official rerun.', '\n## Deviations from the plan\n', '- None.']
Path(a.out).write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('check:', R['check']['holds'], '| primary D1, D3, D4:', R.get('primary', {}).get('D1_holds'), R.get('primary', {}).get('D3'), R.get('primary', {}).get('D4_holds'),
      '| secondary D1, D3, D4:', R.get('secondary', {}).get('D1_holds'), R.get('secondary', {}).get('D3'), R.get('secondary', {}).get('D4_holds'))
