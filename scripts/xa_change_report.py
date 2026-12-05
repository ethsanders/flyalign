"""docs/change_results.md from results/change/results.json (docs/analysis_plan_change.md).  Standard library only.
    python scripts/xa_change_report.py [--res results/change] [--out docs/change_results.md]"""
import argparse, json
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/change'); ap.add_argument('--out', default='docs/change_results.md'); ap.add_argument('--plan', default='docs/analysis_plan_change.md'); ap.add_argument('--title', default='Predicted change against simulated change: results'); a = ap.parse_args()
R = json.load(open(Path(a.res) / 'results.json')); AP = R['across_primary']
NAME = dict(flywire='FlyWire', male='male')
def lab(s):
    b, side = s.rsplit('_', 1); return f'{NAME[b]} {side}'
dl = lambda r: f"{lab(r['source'])} -> {lab(r['target'])}"
f3 = lambda v: 'n/a' if v is None else '%.3f' % v
s3 = lambda v: 'n/a' if v is None else '%+.3f' % v
pp = lambda p: '%.1e' % p if p < 0.001 else '%.3f' % p
held = lambda b: 'held' if b else 'did not hold'
cnt = lambda k: sum(r['tests'][k]['holds'] for r in AP)
PRED = [('W_diff', '**W-diff, target wiring**'), ('W_diff_0pass', 'W-diff, no extra passes'), ('other_wiring', "W-diff, wiring of the source's other side"),
        ('raw_drive', 'difference in summed input, no fitted parameter'), ('raw_drive_other', "the same with the wiring of the source's other side"),
        ('S_change', 'stimulus-only model, target minus source'), ('S_forward', 'stimulus-only model minus source activity'),
        ('r2_gain_per_unit', 'learned gain per unit (frozen grid)'), ('r3_ridge_identity', 'learned ridge map (frozen grid)'), ('shrink', 'minus the source activity (every unit moves towards zero)')]
RAWT = ('raw_W_diff_vs_shrink', 'W-diff minus "towards zero", raw change score')
TEST = [('C1_W_diff_above_zero', 'C1: W-diff change score above zero'), ('C2_W_diff_vs_other_wiring', "C2: W-diff, target wiring minus source's other side"), ('C3_matched_vs_mismatched', 'C3: share of other stimuli scored below the same stimulus, minus one half'), ('matched_minus_mean_mismatched', 'same stimulus minus the mean over other stimuli (descriptive)'),
('W_diff_vs_raw_drive', 'W-diff minus difference in summed input'), ('raw_drive_above_zero', 'difference in summed input above zero'),
        ('raw_drive_vs_raw_drive_other', "difference in summed input: target wiring minus source's other side"), ('W_diff_vs_0pass', 'W-diff minus W-diff with no extra passes'),
        ('W_diff_vs_S_change', 'W-diff minus stimulus-only change'), ('W_diff_vs_S_forward', 'W-diff minus (stimulus-only model minus source activity)'),
        ('W_diff_vs_r2', 'W-diff minus learned gain per unit'), ('W_diff_vs_r3', 'W-diff minus learned ridge map'), ('r3_above_zero', 'learned ridge map above zero'), ('S_change_above_zero', 'stimulus-only change above zero')]
L = ['# ' + a.title, '']
L.append(f'Plan: `{a.plan}` (frozen before any of this was computed on the real target activity). Written by `scripts/xa_change_report.py` from `{a.res}/results.json`. '
         'Analysis only. The change score is the correlation, over units, between a predicted change and the simulated target activity after the source activity has been regressed out of both '
         '(a partial correlation given the source), on test stimuli of channels not used in fitting. The predictor sees one source trial; the other source trial is the one regressed out of the target.')
L.append('')
if R.get('dry'): L += ['**DRY RUN: the target responses were reassigned to other stimuli. No number below is a result.**', '']
rp = R.get('reproduction')
if rp: L += [f"Reproduction check (W-diff and no correction, level scores, against `results/controls/results.json`, four decimals, four directions): **{'holds' if rp['holds'] else 'DOES NOT HOLD'}**.", '']
L += [f"**Outcome. C1 {held(R['C1'])}; C2 {held(R['C2'])}; C3 {held(R['C3'])}.**", '']
L += ['| | prediction | outcome |', '|---|---|---|']
L.append(f"| C1 | the change predicted by W-diff correlates positively with the simulated change, in all four directions | **{held(R['C1'])}** ({cnt('C1_W_diff_above_zero')} of 4) |")
L.append(f"| C2 | it does so better with the target's wiring than with the wiring of the source's other side, in all four directions | **{held(R['C2'])}** ({cnt('C2_W_diff_vs_other_wiring')} of 4) |")
L.append(f"| C3 | the predicted change for a stimulus matches the simulated change for that stimulus better than for other stimuli of the same fold, in all four directions | **{held(R['C3'])}** ({cnt('C3_matched_vs_mismatched')} of 4) |")
L += ['', 'A comparison holds in a direction when it holds at both levels: over distinct channel sets and over single channels (stimuli of one channel, averaged per channel); at each level the median must be positive with Wilcoxon p < 0.01.', '']
L += ['## Change scores', '', 'Median over test stimuli. "Ceiling": the same score between the two target trials, each with a different source trial regressed out.', '']
L += ['| predicted change | ' + ' | '.join(dl(r) for r in AP) + ' |', '|---|' + '---|' * len(AP)]
for k, t in PRED: L.append(f'| {t} | ' + ' | '.join(f3(r['change_medians'][k]) for r in AP) + ' |')
L.append('| W-diff scored against the target responses to other stimuli | ' + ' | '.join(f3(r['mismatched_median']) for r in AP) + ' |')
L.append('| share of other stimuli scored below the same stimulus, minus one half | ' + ' | '.join(s3(r['specificity_rank_median']) for r in AP) + ' |')
L.append('| ceiling | ' + ' | '.join(f3(r['change_ceiling']) for r in AP) + ' |')
L.append('| units; stimuli | ' + ' | '.join(f"{r['n_units']}; {r['n_mixtures_analysed']}" for r in AP) + ' |')
und = [(t, [r['n_undefined'][k] for r in AP]) for k, t in PRED if any(r['n_undefined'][k] for r in AP)]
if und: L += ['', '### Raw change score (descriptive)', '', 'Correlation between the predicted change and (target minus source) with nothing regressed out. A unit that is active in the source and silent in the target raises this score for any predictor that lowers it, '
      'which the "towards zero" row shows; this is why the score above regresses the source out.', '']
L += ['| predicted change | ' + ' | '.join(dl(r) for r in AP) + ' |', '|---|' + '---|' * len(AP)]
for k, t in PRED: L.append(f'| {t} | ' + ' | '.join(f3(r['raw_change_medians'][k]) for r in AP) + ' |')
TEST.append(RAWT)
L += ['', 'Stimuli with an undefined score (a predicted change that is constant or a multiple of the source activity; "towards zero" is undefined by construction), per direction: ' + '; '.join(f"{t}: {', '.join(map(str, v))}" for t, v in und) + '.']
L += ['', '## Tests', '', 'Per direction: median over channel sets (p), then median over single channels (p; number of channels). **Bold** where the comparison holds at both levels.', '']
L += ['| | ' + ' | '.join(dl(r) for r in AP) + ' | holds in |', '|---|' + '---|' * (len(AP) + 1)]
for k, t in TEST:
    cell = []
    for r in AP:
        x = r['tests'][k]; c = f"{s3(x['sets']['median'])} ({pp(x['sets']['wilcoxon_p'])}); {s3(x['channels']['median'])} ({pp(x['channels']['wilcoxon_p'])}; {x['channels']['n']})"
        cell.append(f'**{c}**' if x['holds'] else c)
    L.append(f'| {t} | ' + ' | '.join(cell) + f' | {cnt(k)} of 4 |')
L += ['', '## By the plan', '']
if R['C1'] and R['C2'] and R['C3']: L.append('- C1, C2 and C3 held: the wiring model predicts the simulated difference between the connectomes, it needs the target\'s wiring to do so, and the predicted difference is specific to the stimulus.')
else:
    if not R['C1']: L.append('- C1 did not hold: the change predicted by W-diff is not shown to correlate with the simulated change in every direction. "Predicts activity differences" is not supported as written; the claim is reworded to predicting the other connectome\'s activity.')
    if R['C1'] and not R['C2']: L.append('- C1 held and C2 did not: the predicted change correlates with the simulated change, but not better with the target\'s wiring than with another real wiring in every direction. The claim about change is narrowed accordingly.')
    if R['C1'] and not R['C3']: L.append('- C1 held and C3 did not: the predicted change is not shown to be specific to the stimulus in every direction; it may be largely one pattern common to all stimuli. Stated as such.')
L.append('- The remaining rows are descriptive: no prediction was made for them.')
L += ['', '## Limits', '', '- One pair of connectomes, four simulated instances, one set of stimulus channels; the four directions are not independent, channel sets share channels, and channels of one fold share a fit.',
      '- Two trials per stimulus; the ceiling row shows what that allows. Scores are not divided by the ceiling.',
      '- The learned maps here are the two with frozen grids from `flyalign.translate`, not the widened-grid study.',
      '- Regressing the source out removes its linear part only. C2 and C3 compare predictors or targets that share whatever remains.', '', '## Deviations from the plan', '', '- None.' if not R.get('dry') else '- This is a dry run.', '']
open(a.out, 'w', encoding='utf-8', newline='\n').write('\n'.join(L)); print('wrote', a.out, '|', {c: R[c] for c in ('C1', 'C2', 'C3')})
