"""docs/shuffle_results.md from results/shuffle/results.json (docs/analysis_plan_shuffle.md).  Standard library only.
    python scripts/xa_shuffle_report.py [--res results/shuffle] [--out docs/shuffle_results.md]"""
import argparse, json
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/shuffle'); ap.add_argument('--out', default='docs/shuffle_results.md'); a = ap.parse_args()
R = json.load(open(Path(a.res) / 'results.json')); S = R['summary']; AP = R['across_primary']
NAME = dict(flywire='FlyWire', male='male')
def lab(s):
    b, side = s.rsplit('_', 1); return f'{NAME[b]} {side}'
dl = lambda r: f"{lab(r['source'])} -> {lab(r['target'])}"
f3 = lambda v: 'n/a' if v is None else '%.3f' % v
s3 = lambda v: 'n/a' if v is None else '%+.3f' % v
LEV = [('A', 'A, complete shuffle'), ('B', 'B, within cell class'), ('C', 'C, within cell class and size bin'), ('D0.1', 'D, 10 % of types'), ('D0.25', 'D, 25 % of types'), ('D0.5', 'D, 50 % of types')]
held = lambda b: 'held' if b else 'did not hold'
L = ['# Cell-type matches shuffled in the target wiring: results', '']
L.append('Plan: `docs/analysis_plan_shuffle.md` (frozen before any of this was computed on the real target activity). Written by `scripts/xa_shuffle_report.py` from `results/shuffle/results.json`. '
         'Analysis only, on the simulations of the official rerun. W-diff is given the target wiring with its eligible cell types relabelled by a permutation; the scoring keeps the true matching. '
         f"{R['n_eligible_types']} eligible types of {R['n_types']}; level B has {R['strata']['B']['n']} strata ({R['strata']['B']['n_single']} with one type), level C {R['strata']['C']['n']} ({R['strata']['C']['n_single']} with one type).")
L.append('')
if R.get('dry'): L += ['**DRY RUN: the target responses were reassigned to other stimuli. No number below is a result.**', '']
rp = R.get('reproduction')
if rp: L += [f"Reproduction check (complete shuffle with seed 11, W-diff and no correction against `results/controls/results.json`, four decimals, four directions): **{'holds' if rp['holds'] else 'DOES NOT HOLD'}**.", '']
L += [f"**Outcome. H1 {held(R['H1'])}; H2 {held(R['H2'])}.**", '']
L += ['| | prediction | outcome |', '|---|---|---|']
h1 = '; '.join(f"{t.split(',')[0]}: " + ', '.join(f"{d['seeds_true_beats_shuffled']} of {d['seeds']}" for d in S[k]['per_direction']) for k, t in LEV[:3])
L.append(f"| H1 | at levels A, B and C the true target beats the shuffled target in all four directions for every seed | **{held(R['H1'])}** (seeds in which it does, per direction; {h1}) |")
h2 = ', '.join(f3(d['fraction_of_true_gain_kept']) for d in S['C']['per_direction'])
L.append(f"| H2 | at level C the shuffled W-diff keeps less than half of the true gain over no correction, in every direction | **{held(R['H2'])}** (fraction kept per direction: {h2}) |")
L += ['', 'Tests are over distinct channel sets; a comparison holds when the median is positive and p < 0.01. "Fraction of the gain kept": median over seeds of (shuffled W-diff minus no correction) divided by (true W-diff minus no correction), both medians over channel sets. A negative fraction means the shuffled correction is worse than no correction.', '']
L += ['## Scores', '', 'Median pattern correlation over test stimuli (new channels). Shuffle rows: median over seeds, with the range over seeds in brackets.', '']
L += ['| | ' + ' | '.join(dl(r) for r in AP) + ' |', '|---|' + '---|' * len(AP)]
L.append('| no correction (r0) | ' + ' | '.join(f3(r['medians']['r0_anatomical']) for r in AP) + ' |')
L.append('| **W-diff, true target** | ' + ' | '.join(f3(r['medians']['W_diff']) for r in AP) + ' |')
for k, t in LEV:
    if k in S: L.append(f'| W-diff, {t} | ' + ' | '.join(f"{f3(d['median_score_over_seeds'])} ({f3(d['score_range'][0])} to {f3(d['score_range'][1])})" for d in S[k]['per_direction']) + ' |')
L += ['', '## Gain over no correction and what a shuffle keeps of it', '', 'Per direction: gain over no correction, median over channel sets (for shuffles the median over seeds); in brackets the fraction of the true gain kept; then the number of seeds in which the true target beats the shuffled one, and in which the shuffled W-diff beats no correction.', '']
L += ['| | ' + ' | '.join(dl(r) for r in AP) + ' | share of eligible types moved (median) |', '|---|' + '---|' * (len(AP) + 1)]
L.append('| **W-diff, true target** | ' + ' | '.join(s3(r['W_diff_minus_r0']['median']) for r in AP) + ' | 0 |')
for k, t in LEV:
    if k not in S: continue
    P = S[k]['per_direction']
    L.append(f'| {t} | ' + ' | '.join(f"{s3(d['median_gain_over_r0_over_seeds'])} ({f3(d['fraction_of_true_gain_kept'])}); true better {d['seeds_true_beats_shuffled']} of {d['seeds']}; beats r0 {d['seeds_shuffled_beats_r0']} of {d['seeds']}" for d in P)
             + f" | {f3(P[0]['median_share_moved'])} |")
L += ['', '## By the plan', '']
if R['H1'] and R['H2']: L.append('- H1 and H2 held: the gain depends on which cell type is which, beyond cell class and size.')
elif R['H1']: L.append('- H1 held and H2 did not: the right matching is better than a shuffled one, but a shuffle that keeps cell class and size keeps half or more of the gain in at least one direction. Part of the result is coarse normalisation; the claim is narrowed accordingly.')
else: L.append('- H1 did not hold: at one or more of the levels A, B, C the true target does not beat the shuffled target in every direction for every seed. The numbers per level are in the tables; the claim is narrowed accordingly.')
L += ['', '## Limits', '', '- One pair of connectomes, four simulated instances, 25 touch and taste channels; the four directions are not independent, and channel sets share channels.',
      '- The strata use FlyWire\'s class annotation and FlyWire neuron counts; other definitions of "coarse properties kept" (input counts, neuropil) are not tried.',
      '- Only the wiring given to the predictor is shuffled. Level D is descriptive.', '', '## Deviations from the plan', '', '- None.' if not R.get('dry') else '- This is a dry run.', '']
open(a.out, 'w', encoding='utf-8', newline='\n').write('\n'.join(L)); print('wrote', a.out, '| H1', R['H1'], '| H2', R['H2'])
