"""docs/coarse_results.md from results/coarse/results.json (docs/analysis_plan_coarse.md).  Standard library only.
    python scripts/xa_coarse_report.py [--res results/coarse] [--out docs/coarse_results.md]"""
import argparse, json
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/coarse'); ap.add_argument('--out', default='docs/coarse_results.md'); a = ap.parse_args()
R = json.load(open(Path(a.res) / 'results.json')); AP = R['across_primary']
NAME = dict(flywire='FlyWire', male='male')
def lab(s):
    b, side = s.rsplit('_', 1); return f'{NAME[b]} {side}'
dl = lambda r: f"{lab(r['source'])} -> {lab(r['target'])}"
f3 = lambda v: 'n/a' if v is None else '%.3f' % v
s3 = lambda v: 'n/a' if v is None else '%+.3f' % v
pp = lambda p: '%.1e' % p if p < 0.001 else '%.3f' % p
held = lambda b: 'held' if b else 'did not hold'
KS = [('input_total', 'input totals'), ('class_size_block', 'class-and-size blocks')]
def cell(x):
    c = f"{s3(x['sets']['median'])} ({pp(x['sets']['wilcoxon_p'])}); {s3(x['channels']['median'])} ({pp(x['channels']['wilcoxon_p'])}; {x['channels']['n']})"
    return f'**{c}**' if x['holds'] else c
n1 = {k: sum(r['coarse'][k]['true_minus_coarse']['holds'] for r in AP) for k, _ in KS}
L = ['# Coarse corrections against the full wiring correction: results', '']
L += ['Plan: `docs/analysis_plan_coarse.md` (frozen before any of this was computed on the real target activity). Written by `scripts/xa_coarse_report.py` from `results/coarse/results.json`. Analysis only, on the simulations of the official rerun. '
      'Each coarse correction gives W-diff the source\'s wiring rescaled with coarse quantities of the target: the unsigned input per neuron of every postsynaptic group (input totals), or the input summed over blocks of cell class, size bin and frame half '
      f"(class-and-size blocks; {R['n_strata']} strata per frame half).", '']
if R.get('dry'): L += ['**DRY RUN: the target responses were reassigned to other stimuli. No number below is a result.**', '']
rp = R.get('reproduction')
if rp: L += [f"Reproduction check (W-diff and no correction against `results/controls/results.json`, four decimals, four directions): **{'holds' if rp['holds'] else 'DOES NOT HOLD'}**.", '']
L += [f"**Outcome. G1 {held(R['G1'])}; G2 {held(R['G2'])}.**", '', '| | prediction | outcome |', '|---|---|---|']
L.append(f"| G1 | the full correction beats each coarse correction on the level score, in all four directions | **{held(R['G1'])}** ({'; '.join(f'{t}: {n1[k]} of 4' for k, t in KS)}) |")
L.append(f"| G2 | each coarse correction keeps less than half of the full correction's gain over no correction, in every direction | **{held(R['G2'])}** (fraction kept, per direction; " + '; '.join(f"{t}: " + ', '.join(f3(r['coarse'][k]['fraction_of_true_gain_kept']) for r in AP) for k, t in KS) + ') |')
L += ['', 'A comparison holds in a direction when it holds over distinct channel sets and over single channels, each with a positive median and Wilcoxon p < 0.01. Cells of the test table: median over channel sets (p); median over single channels (p; number of channels); **bold** where both hold.', '']
L += ['## Scores', '', 'Median over test stimuli of held-out channels.', '', '| | ' + ' | '.join(dl(r) for r in AP) + ' |', '|---|' + '---|' * len(AP)]
L.append('| level: no correction (r0) | ' + ' | '.join(f3(r['medians']['r0_anatomical']) for r in AP) + ' |')
for k, t in KS: L.append(f'| level: W-diff, {t} | ' + ' | '.join(f3(r['coarse'][k]['level_median']) for r in AP) + ' |')
L.append('| **level: W-diff, full target wiring** | ' + ' | '.join(f3(r['medians']['W_diff']) for r in AP) + ' |')
for k, t in KS: L.append(f'| change score: W-diff, {t} | ' + ' | '.join(f3(r['coarse'][k]['change_median']) for r in AP) + ' |')
L.append('| **change score: W-diff, full target wiring** | ' + ' | '.join(f3(r['change_median_true']) for r in AP) + ' |')
L += ['', '## Tests', '', '| | ' + ' | '.join(dl(r) for r in AP) + ' | holds in |', '|---|' + '---|' * (len(AP) + 1)]
L.append('| full minus no correction, level | ' + ' | '.join(cell(r['W_diff_minus_r0']) for r in AP) + f" | {sum(r['W_diff_minus_r0']['holds'] for r in AP)} of 4 |")
for q, qt in (('true_minus_coarse', 'G1: full minus {}, level'), ('coarse_minus_r0', '{} minus no correction, level'), ('change_true_minus_coarse', 'full minus {}, change score'), ('change_above_zero', '{}: change score above zero')):
    for k, t in KS: L.append(f'| {qt.format(t)} | ' + ' | '.join(cell(r['coarse'][k][q]) for r in AP) + f" | {sum(r['coarse'][k][q]['holds'] for r in AP)} of 4 |")
L += ['', 'Scaling factors (5th, 50th, 95th percentile over groups or blocks with input in the source), per direction: ' + '; '.join(f"{t}: " + ' / '.join(', '.join('%.2f' % x for x in r['coarse'][k]['ratio_quantiles_5_50_95']) for r in AP) for k, t in KS) + '.']
L += ['', '## By the plan', '']
if R['G1'] and R['G2']: L.append('- G1 and G2 held: the result is not coarse normalisation, in the sense of these two constructions.')
if not R['G1']:
    bad = [f"{t} in {dl(r)}" for k, t in KS for r in AP if not r['coarse'][k]['true_minus_coarse']['holds']]
    L.append('- G1 did not hold: the full wiring is not shown, at both levels, to add to ' + '; '.join(bad) + '. By the plan the claim about cell-type-specific wiring beyond that coarse correction is limited to the directions where it holds, and the paper says so.')
if R['G1'] and not R['G2']: L.append('- G2 did not hold: a coarse property carries half or more of the gain in at least one direction; the claim is narrowed to the remainder.')
if R['G2'] and not R['G1']: L.append('- G2 held: neither coarse correction keeps half of the gain in any direction.')
L.append('- The rows without a prediction are descriptive.')
L += ['', '## Limits', '', '- Two constructions of "coarse" among many; strata from FlyWire\'s annotation.', '- Same pair of connectomes, simulations and 25 channels as the main study; directions are not independent, channel sets share channels, channels of one fold share a fit.',
      '- The coarse corrections use the source\'s wiring as their base, so they also carry whatever the source\'s own cell-type wiring predicts.', '', '## Deviations from the plan', '', '- None.' if not R.get('dry') else '- This is a dry run.', '']
open(a.out, 'w', encoding='utf-8', newline='\n').write('\n'.join(L)); print('wrote', a.out, '| G1', R['G1'], '| G2', R['G2'])
