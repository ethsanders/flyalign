"""Results document of the metric check (docs/analysis_plan_metrics.md).  Reads results/metrics/pair_*.json and the main
analysis' results.json; applies Q1 and Q2 as in the plan.  Writes docs/metrics_results.md and results/metrics/summary.json."""
import json, glob
from pathlib import Path

OUT = Path('results/metrics'); R = [json.load(open(f)) for f in sorted(glob.glob(str(OUT / 'pair_*__*.json')))]
main = json.load(open('results/crossanimal_official/results.json')); mainp = {(p['source'], p['target']): p for sec in ('across_primary', 'within_animal') for p in main[sec]}
is_primary = lambda r: r['source'].split('_')[0] != r['target'].split('_')[0]
prim = [r for r in R if is_primary(r)]; within = [r for r in R if not is_primary(r)]; assert len(prim) == 4, len(prim)
MET = list(prim[0]['metrics']); TEST = [m for m in MET if not m.startswith('M0')]
NAME = dict(M0_pearson_rate='M0 Pearson, rates (main metric)', M1_pearson_log_rate='M1 Pearson, log(1 + rate)', M2_spearman='M2 Spearman rank',
            M3a_pearson_without_20_loudest='M3a Pearson without the 20 loudest units', M3b_pearson_without_100_loudest='M3b Pearson without the 100 loudest units', M4_median_abs_log_error='M4 median absolute log error (lower is better)')
PN = dict(r0_anatomical='r0', r3_ridge_identity='r3 ridge', ridge_cf='ridge, channel-fold tuning', kernel_ridge='kernel ridge', W_diff='**W-diff**')
nm = lambda s: s.replace('flywire', 'FlyWire').replace('_', ' '); lab = lambda r: f"{nm(r['source'])} -> {nm(r['target'])}"
f3 = lambda x: f'{x:.3f}'; fp = lambda p: f'{p:.1g}' if p >= 1e-3 else f'{p:.0e}'; yn = lambda b: 'held' if b else 'FAILED'
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
sig = lambda e: e['wilcoxon_p'] < 0.01 and e['median_difference'] > 0
q1 = {m: [sig(r['metrics'][m]['W_diff_vs_r0']) for r in prim] for m in TEST}; q2 = {m: [sig(r['metrics'][m]['W_diff_vs_best_learned']) for r in prim] for m in TEST}
repro = all(abs(r['metrics']['M0_pearson_rate']['medians'][k] - mainp[(r['source'], r['target'])]['new_channels'][k]['median']) < 5e-5 for r in R for k in ('r0_anatomical', 'r3_ridge_identity', 'W_diff'))
restrict = sum(not x for x in q1['M1_pearson_log_rate']) >= 2 and sum(not x for x in q1['M2_spearman']) >= 2
answered = all(all(q1[m]) and all(q2[m]) for m in ('M1_pearson_log_rate', 'M2_spearman', 'M4_median_abs_log_error'))
S = dict(plan='docs/analysis_plan_metrics.md', Q1={m: sum(v) for m, v in q1.items()}, Q2={m: sum(v) for m, v in q2.items()}, reproduces_main_metric=repro,
         claim_must_be_restricted_to_strongly_responding_units=restrict, objection_8_answered_for_M1_M2_M4=answered)
json.dump(S, open(OUT / 'summary.json', 'w'), indent=1)
L = []; w = L.append
w('# Does the result depend on the metric? Results\n')
w('Plan: `docs/analysis_plan_metrics.md` (frozen before any metric other than the main one was computed). Written by `scripts/xa_metrics_report.py` from `results/metrics/`. Two-animal study on the male brain from the official files, new channels, current training size; the same predictions scored under each metric.\n')
w('**Outcome.** ' + ('**Q1 fails under both the log-rate and the rank metric in two or more directions: the wiring correction translates the rates of the strongly responding units and not the pattern of activity more broadly. The claim has to be restricted.** ' if restrict else '')
  + ('**Q1 and Q2 hold under the log-rate metric, the rank metric and the log-error measure in all four directions: the result is not a property of the main metric.** ' if answered else '')
  + 'Directions (of 4) in which W-diff is better than no correction (Q1) and than the best learned map (Q2):\n')
w(table(['metric', 'Q1: better than r0', 'Q2: better than the best learned map'], [[NAME[m], f'{yn(all(q1[m]))} ({sum(q1[m])} of 4)', f'{yn(all(q2[m]))} ({sum(q2[m])} of 4)'] for m in TEST]) + '\n')
w(f"Reproduction check: under M0 the medians of r0, r3 and W-diff computed here {'equal' if repro else '**do NOT equal**'} those of the main analysis for all {len(R)} pairs.\n")
for r in prim:
    w(f"## {lab(r)} ({r['n_units']} units, {r['n_stimuli']} stimuli)\n")
    w(table(['metric', 'ceiling'] + [PN[k] for k in PN] + ['W-diff vs r0: median difference (better / worse, p)', 'W-diff vs best learned (which)'],
            [[NAME[m], f3(v['ceiling'])] + [f3(v['medians'][k]) for k in PN] + [f"{v['W_diff_vs_r0']['median_difference']:+.3f} ({v['W_diff_vs_r0']['n_better']} / {v['W_diff_vs_r0']['n_worse']}, {fp(v['W_diff_vs_r0']['wilcoxon_p'])})",
              f"{v['W_diff_vs_best_learned']['median_difference']:+.3f} ({fp(v['W_diff_vs_best_learned']['wilcoxon_p'])}; {PN[v['best_learned']]})"] for m, v in r['metrics'].items()]) + '\n')
    w('Differences are signed so that positive means W-diff is better under that metric. Stimuli with a defined score: ' + '; '.join(f"{m.split('_')[0]} {min(v['n_defined'].values())} to {max(v['n_defined'].values())}" for m, v in r['metrics'].items()) + '.\n')
if within:
    w('## Within one animal, left vs right (reported, not part of the predictions)\n')
    w(table(['direction', 'metric', 'r0', 'best learned', 'W-diff', 'W-diff vs r0 (p)'],
            [[lab(r), NAME[m].split(' ')[0], f3(v['medians']['r0_anatomical']), f3(v['medians'][v['best_learned']]), f3(v['medians']['W_diff']), f"{v['W_diff_vs_r0']['median_difference']:+.3f} ({fp(v['W_diff_vs_r0']['wilcoxon_p'])})"] for r in within for m, v in r['metrics'].items()]) + '\n')
w('## What this does and does not show\n')
w('- Every predictor is fitted by least squares on rates, so all are tuned towards M0. A predictor fitted under another metric might rank differently.')
w('- The "loudest" units of M3 are defined per stimulus from the target animal\'s own response; they are part of how the score is computed, not information given to any predictor.\n')
w('## Deviations from the plan\n')
w('- None.')
Path('docs/metrics_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('Q1 (of 4):', S['Q1']); print('Q2 (of 4):', S['Q2']); print('reproduces M0:', repro, '| restrict claim:', restrict, '| objection answered:', answered)
