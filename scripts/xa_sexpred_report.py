"""docs/sexpred_predictions.md from results/sexpred/results.json (docs/analysis_plan_sexpred.md).  Standard library only.
    python scripts/xa_sexpred_report.py [--res results/sexpred] [--dry-res results/sexpred_dry] [--out docs/sexpred_predictions.md]"""
import argparse, json, math
from collections import Counter
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/sexpred'); ap.add_argument('--dry-res', default='results/sexpred_dry'); ap.add_argument('--out', default='docs/sexpred_predictions.md'); a = ap.parse_args()
R = json.load(open(Path(a.res) / 'results.json')); D = json.load(open(Path(a.dry_res) / 'results.json'))
assert not R['dry'] and D['dry']
sc = R['screen']; ctl = max(sc['floor_proofreading']['n'], sc['floor_detector']['n']); separates = sc['main']['n'] >= 2 * ctl
fold = lambda d: math.exp(abs(d))
pair = lambda v: ' / '.join('%g' % x for x in v)
def who(r): return 'male higher' if r['d_main'][0] > 0 else 'female higher'
L = ['# Pre-registered female-versus-male predictions: results', '',
     f"Plan: `{R['plan']}` (frozen before the script saw real male activity). Written by `scripts/xa_sexpred_report.py` from `{a.res}/results.json`. "
     'Simulated activity only: every number here is a prediction of the model run on two connectomes, not an observation in flies. '
     'd = ln((male rate + 1 Hz) / (female rate + 1 Hz)); rates are given for the two simulated instances (left stimulation / right stimulation).', '',
     f"**Outcome.** {R['n_candidates']} candidate (channel, cell type) pairs; **{R['n_positive']} positive predictions** pass all six checks; "
     f"{R['n_silent_in_one']} pairs ({R['n_silent_in_one_groups']} cell types) pass P1 to P4 but the cell type is silent for every channel in one connectome; "
     f"{R['n_cell_type_wide']} are cell-type-wide; {R['n_null']} null prediction{'s' if R['n_null'] != 1 else ''}.", '']
L += ['## Negative control (frozen rule)', '',
      'The single-simulation screen (activity, P1, P5, P6, main library) applied to the female-versus-male pair and to two pairs of simulations of the same female brain, where no sex difference exists:', '',
      '| pair | screen passes | channels |', '|---|---|---|',
      f"| female against male (real) | {sc['main']['n']} | {sc['main']['channels']} |",
      f"| female v630 against female v783 (reconstruction) | {sc['floor_proofreading']['n']} | {sc['floor_proofreading']['channels']} |",
      f"| female, Princeton against Buhmann synapses (detector) | {sc['floor_detector']['n']} | {sc['floor_detector']['channels']} |", '']
if separates: L.append(f"The female-versus-male count is at least twice the larger control count ({ctl}); the screen separates the two connectomes from reconstruction and detector differences of this size.")
else: L.append(f"**By the plan:** the female-versus-male count ({sc['main']['n']}) is less than twice the larger control count ({ctl}). A single simulation pair does not separate the sex difference from a "
               'difference in synapse detector: changing the detector alone, in one female brain, produces as many twofold, channel-specific differences as changing the brain. '
               'The positives below rest on the checks that address this: the same sign with both connectomes on the same (Princeton) synapses (P2 d) and a difference more than twice the reconstruction and detector floors for the same pair (P3).')
L += ['', '## Positive predictions', '', 'Ranked by the smallest |d| over the two main instances and the five further libraries ("conservative"). Fold = exp(|d|). '
      '"Wiring" is the sign and size of d predicted by W-diff from the female to the male wiring, fitted without the channel. '
      '"Inputs" are the three presynaptic cell types whose change in per-neuron weight, times their female rate, moves the drive most in the predicted direction (candidate mechanism, not tested).', '',
      '| # | channel | cell type | direction | d (L / R) | female Hz | male Hz | d, five libraries | floor | wiring d | conservative fold | inputs |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
for i, r in enumerate(R['positives'], 1):
    L.append(f"| {i} | {r['channel']} | {r['group']} | {who(r)} | {pair(r['d_main'])} | {pair(r['rate_female'])} | {pair(r['rate_male'])} | {r['d_replib_range'][0]} to {r['d_replib_range'][1]} | "
             f"{r['d_floor_max']} | {pair(r['d_wiring'])} | {fold(r['conservative']):.1f} | {', '.join(r.get('inputs_driving_the_difference', []))} |")
cp = Counter(r['channel'] for r in R['positives']); dirs = Counter(who(r) for r in R['positives'])
L += ['', f"By channel: {', '.join(f'{c} {n}' for c, n in cp.most_common())}. By direction: {', '.join(f'{k} {n}' for k, n in dirs.most_common())}. "
      'The predictions are not independent: several cell types downstream of one channel share inputs, and the same cell type can appear for two channels.']
Q = R['silent_in_one']; an = sum(r['group'].startswith('AN_') for r in Q); qg = {r['group'] for r in Q}; ang = sum(g.startswith('AN_') for g in qg)
fz = sum(max(r['rate_female']) == 0 for r in Q)
qg0 = {r['group'] for r in R['silent_in_one']}; dep = [i for i, r in enumerate(R['positives'], 1) if any(x in qg0 for x in r.get('inputs_driving_the_difference', []))]
L += ['', f"**Dependence on the silent cell types.** {len(dep)} of the {R['n_positive']} positives (#{', #'.join(map(str, dep))}) list among their three main inputs a cell type that is silent in one connectome (next section). "
      'Those positives are downstream of the same open question about matching, and stand or fall with it. The rest do not depend on it through their main inputs.' if dep else '']
L += ['', '## Silent in one connectome (not predictions until matching is checked)', '',
      f"{len(Q)} pairs, {len(qg)} cell types: the cell type passes P1 to P4 but fires below 2 Hz for every channel in one connectome ({len(Q) - fz} silent in the male, {fz} silent in the female). "
      f"{ang} of the {len(qg)} cell types ({an} of the {len(Q)} pairs) are ascending neurons (AN_*). FlyWire is a brain-only volume and the male CNS includes the ventral nerve cord, so ascending neurons "
      'are reconstructed differently in the two; a cell type that a stimulus drives at 50 to 130 Hz in one brain and never in the other is first a question about the match, then possibly about sex. '
      'Before any of these is offered as a prediction, the per-neuron input to the cell type from the stimulated channel should be compared in the two connectomes by hand.', '',
      '| channel | cell type | female Hz | male Hz |', '|---|---|---|---|']
for r in Q[:20]: L.append(f"| {r['channel']} | {r['group']} | {pair(r['rate_female'])} | {pair(r['rate_male'])} |")
if len(Q) > 20: L.append(f'| ... | {len(Q) - 20} more in `{a.res}/results.json` | | |')
L += ['', '## Null predictions', '']
if R['nulls']:
    L += ['| channel | cell type | female Hz | male Hz | d (L / R) |', '|---|---|---|---|---|']
    for r in R['nulls']: L.append(f"| {r['channel']} | {r['group']} | {pair(r['rate_female'])} | {pair(r['rate_male'])} | {pair(r['d_main'])} |")
L += ['', f"Only {R['n_null']} candidate met the null rule. The rule asks for agreement within 25 % in both instances, in 80 % of five further libraries and a floor below ln 1.5; with differences between the "
      'connectomes as widespread as the screen counts show, almost no strongly driven cell type is that stable. An experiment therefore has few model-certified controls; a laboratory would use its own (for example a cell type with no predicted difference of any size).']
L += ['', '## Each check alone (real run)', '', '| check | pairs passing |', '|---|---|'] + [f'| {k} | {v} |' for k, v in R['passing_each_check'].items()]
L += ['', '## Dry run (reassigned male responses)', '',
      f"With the frozen criteria the reassigned run gave {D['n_positive']} positives and {D['n_silent_in_one']} silent-in-one pairs, against {R['n_positive']} and {R['n_silent_in_one']} on real data. "
      'As the plan records, reassignment creates differences rather than removing them, so this is not a false-positive rate; that more positives survive on reassigned data than on real data '
      'says that the checks do not select for a stimulus-matched difference beyond what a selective response in one brain and a weak response in the other already gives. '
      'What the positives add over such a pattern is that they hold across libraries, model classes, weight scales and a common synapse detector, exceed the reconstruction floors, and agree in sign with the wiring prediction.']
L += ['', '## Limits', '', '- Simulated rates, not calcium signals; Poisson drive of sensory neurons at a fixed rate, not real touch or taste.',
      '- One female and one male connectome: sex is confounded with individual, reconstruction pipeline and volume (brain-only against whole CNS). The floors measure two of those factors in one female brain only.',
      '- The thresholds are choices fixed in the plan, not derived. The count of positives is not a count of independent findings.',
      '- Whether driver lines exist for these cell types is not checked here.', '', '## Deviations from the plan', '', '- None.', '']
open(a.out, 'w', encoding='utf-8', newline='\n').write('\n'.join(L)); print('wrote', a.out, '| positives', R['n_positive'], '| separates', separates)
