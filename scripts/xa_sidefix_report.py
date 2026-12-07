"""docs/sidefix_results.md: the main analysis with and without the side relabelling (docs/analysis_plan_sidefix.md).  Standard library only.
    python scripts/xa_sidefix_report.py"""
import json
A = json.load(open('results/published_soma_labels/crossanimal_official/results.json')); B = json.load(open('results/crossanimal_official_sidefix/results.json'))
F = json.load(open('results/sideflip/results.json')); G = json.load(open('results/sideflip_wiring_matched/results.json'))
NAME = dict(flywire='FlyWire', male='male'); lab = lambda s: '%s %s' % (NAME[s.rsplit('_', 1)[0]], s.rsplit('_', 1)[1])
HEAD = [('r0_anatomical', 'median', 'no correction'), ('W_diff', 'median', 'W-diff'), ('W_diff', 'median_gain', 'gain of W-diff over no correction (median per stimulus)')]
moved = 0.0; S1 = True; L = ['# Left/right labels of ascending neurons: effect on the main result', '',
     'Plan: `docs/analysis_plan_sidefix.md` (frozen before the rerun). Written by `scripts/xa_sidefix_report.py` from `results/published_soma_labels/crossanimal_official/results.json` (published) and '
     '`results/crossanimal_official_sidefix/results.json` (male side labels of the flagged types exchanged; same simulations). New channels, across connectomes, primary directions.', '',
     f"Flagged types: {F['n_flipped']} of {F['n_types_judged']} judged ({F['flipped_prefixes']['AN']} ascending). After relabelling, {G['n_flipped']} types still match better exchanged.", '']
L += ['| | ' + ' | '.join(f"{lab(r['source'])} -> {lab(r['target'])}" for r in A['across_primary']) + ' |', '|---|' + '---|' * 4]
for k, f, t in HEAD:
    for tag, R in (('published', A), ('relabelled', B)):
        L.append(f'| {t}, {tag} | ' + ' | '.join('%.3f' % r['new_channels'][k][f] for r in R['across_primary']) + ' |')
    moved = max([moved] + [abs(b['new_channels'][k][f] - a['new_channels'][k][f]) for a, b in zip(A['across_primary'], B['across_primary'])])
for tag, R in (('published', A), ('relabelled', B)):
    L.append(f'| lead over the best learned map, {tag} | ' + ' | '.join('%+.3f (%s)' % (r['new_channels']['W_diff_vs_best_learned']['median_gain'], r['new_channels']['W_diff_vs_best_learned']['best_learned']) for r in R['across_primary']) + ' |')
    if R is B:
        for r in R['across_primary']:
            w, v = r['new_channels']['W_diff'], r['new_channels']['W_diff_vs_best_learned']
            S1 &= w['median_gain'] > 0 and w['wilcoxon_p'] < 0.01 and v['median_gain'] > 0 and v['wilcoxon_p'] < 0.01
moved = max([moved] + [abs(b['new_channels']['W_diff_vs_best_learned']['median_gain'] - a['new_channels']['W_diff_vs_best_learned']['median_gain']) for a, b in zip(A['across_primary'], B['across_primary'])])
L.append('| units, published; relabelled | ' + ' | '.join(f"{a['n_units']}; {b['n_units']}" for a, b in zip(A['across_primary'], B['across_primary'])) + ' |')
L += ['', f"**S1 {'held' if S1 else 'DID NOT HOLD'}** (W-diff above no correction and above the best learned map, median positive and Wilcoxon p < 0.01, in all four directions). "
      f"Largest change of a headline median: **{moved:.3f}**.", '']
if S1 and moved >= 0.005:
    L += ['**By the plan:** a headline median moved by 0.005 or more, so the relabelled analysis replaces the published main numbers, with a note. The main conclusion is unchanged; '
          'the gain of W-diff over no correction is smaller, because no correction no longer pays for the mismatched labels, which W-diff, reading the target wiring with its own labels, had absorbed. '
          'Every study built on the same labels (controls, change, shuffle, coarse, model classes, libraries, learners, calibration, detector) is to be rerun under the same rule before its numbers are quoted again. '
          'The non-sensory study drove AN_AVLP_51, a flagged type, on the opposite male side, and needs new simulations.']
elif S1: L.append('**By the plan:** no headline median moved by 0.005 or more; the published numbers stand and the relabelling is a robustness check.')
else: L.append('**By the plan:** S1 failed; nothing in the paper is quoted as it stands until this is resolved.')
L += ['', '## Limits', '', '- The flip list comes from a correlation margin of 0.1 chosen in the plan; the remaining ambiguous types were not relabelled.', '- Same simulations; only labels, and so groups, eligibility and wiring per group, change.', '']
open('docs/sidefix_results.md', 'w', encoding='utf-8', newline='\n').write('\n'.join(L)); print('S1', S1, 'moved', round(moved, 4))
