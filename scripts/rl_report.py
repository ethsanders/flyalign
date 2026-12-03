"""Summary document for docs/analysis_plan_replib.md.  Reads results/replib/s<seed>/controls/results.json and the simulation
metadata only (and results/controls/results.json with the official metadata for the row of the original library);
writes docs/replib_results.md and results/replib/summary.json."""
import json
from pathlib import Path

RES = Path('results/replib'); SEEDS = ('20261211', '20261212', '20261213', '20261214', '20261215'); OFF = Path('results/crossanimal_official')
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
rng = lambda v: 'n/a' if not v else f'{min(v):.3f} to {max(v):.3f}'; sg = lambda v: 'n/a' if not v else f'{min(v):+.3f} to {max(v):+.3f}'
def load(p):
    return json.load(open(p))['across_primary'] if Path(p).exists() else None
def row(ap):
    """Summary over the four primary directions of one library."""
    if ap is None: return None
    c = lambda k: [r['comparisons'][k] for r in ap]; m = lambda k: [r['medians'][k] for r in ap if r['medians'][k] is not None]; h = lambda k: sum(bool(x['holds']) for x in c(k))
    k4 = [r['K4_units_without_direct_input'] for r in ap]
    return dict(stimuli=[r['n_mixtures_analysed'] for r in ap], channel_sets=[r['n_channel_sets'] for r in ap], units=[r['n_units'] for r in ap],
                r0=m('r0_anatomical'), W_diff=m('W_diff'), S_forward=m('S_forward'), other_side=m('K1a_source_other_side'), permuted=m('K1b_restricted_permutation'),
                gain_vs_r0=[x['median'] for x in c('K0_W_diff_vs_r0') if x['median'] is not None], holds_vs_r0=h('K0_W_diff_vs_r0'),
                gain_vs_learned=[x['median'] for x in c('K0_W_diff_vs_best_learned') if x['median'] is not None], holds_vs_learned=h('K0_W_diff_vs_best_learned'),
                holds_K1a=h('K1a_true_vs_source_other_side'), holds_K1b=h('K1b_true_vs_restricted_permutation'), holds_K2=h('K2_forward_target_vs_source_wiring'),
                holds_K3=h('K3_W_diff_vs_S_forward'), K4_testable=all(k['testable'] for k in k4),
                holds_K4=sum(bool(k['testable'] and k['W_diff_vs_r0']['holds']) for k in k4), testable=all(r['n_mixtures_analysed'] >= 90 for r in ap))
def guard(d):
    out = []
    for b in ('flywire', 'male'):
        for s in ('left', 'right'):
            p = Path(d) / f'meta_{b}_{s}.json'
            if not p.exists(): return None
            out.append(sum(i['ignited_at_step'] is not None for i in json.load(open(p))['items']))
    return out
S = {s: row(load(RES / f's{s}' / 'controls' / 'results.json')) for s in SEEDS}; ref = row(load('results/controls/results.json')); G = {s: guard(RES / f's{s}') for s in SEEDS}; G['main'] = guard(OFF)
ok = lambda s: S[s] is not None and S[s]['testable']
n1 = all(ok(s) and S[s]['holds_vs_r0'] == 4 and S[s]['holds_vs_learned'] == 4 for s in SEEDS); n2 = all(ok(s) and S[s]['holds_K1a'] == 4 and S[s]['holds_K1b'] == 4 for s in SEEDS)
cnt = lambda f: sum(bool(ok(s) and f(S[s])) for s in SEEDS)
json.dump(dict(plan='docs/analysis_plan_replib.md', N1_holds=n1, N2_holds=n2, libraries_analysed=[s for s in SEEDS if S[s] is not None], testable=[s for s in SEEDS if ok(s)],
               summary=S, original=ref, guard_trips_flywire_left_right_male_left_right=G), open(RES / 'summary.json', 'w'), indent=1)
def line(name, x, g):
    gt = 'n/a' if g is None else ', '.join(str(v) for v in g)
    if x is None: return [name, gt] + ['analysis failed or not run'] + [''] * 9
    return [name, gt, f"{min(x['stimuli'])} to {max(x['stimuli'])}", rng(x['r0']), f"**{rng(x['W_diff'])}**", rng(x['S_forward']), f"{sg(x['gain_vs_r0'])}; {x['holds_vs_r0']} of 4",
            f"{sg(x['gain_vs_learned'])}; {x['holds_vs_learned']} of 4", f"{rng(x['other_side'])}; {x['holds_K1a']} of 4", f"{rng(x['permuted'])}; {x['holds_K1b']} of 4",
            f"{x['holds_K2']} of 4", f"{x['holds_K4']} of 4" if x['K4_testable'] else 'not testable']
head = ['library (seed)', 'stimuli tripping the guard (FlyWire left, right; male left, right; of 180)', 'stimuli analysed', 'no correction (r0)', '**W-diff**', 'stimulus-only',
        'W-diff minus r0 over channel sets; directions holding', 'W-diff minus best learned; directions holding', 'W-diff given the source\'s other side; true target better (K1a)',
        'W-diff, restricted permutation; true target better (K1b)', 'forward model needs the target\'s wiring (K2)', 'units with no direct input: W-diff beats r0 (K4)']
word = lambda b: 'held' if b else 'DID NOT HOLD'
allr = [x for x in [ref] + [S[s] for s in SEEDS] if x is not None]; over = lambda k: rng([v for x in allr for v in x[k]]); overs = lambda k: sg([v for x in allr for v in x[k]])
L = ['# The main result on further stimulus libraries: results\n',
     'Plan: `docs/analysis_plan_replib.md` (frozen before these libraries were built). Written by `scripts/rl_report.py` from `results/replib/`. Ranges are over the four primary directions; '
     'medians over stimuli; tests over channel sets. The first row is the original library (`docs/controls_results.md`). One results document per library: `docs/replib_s<seed>_results.md`.\n',
     f"**N1 (in each of the five libraries the wiring correction beats no correction and the best learned map in all four directions): {word(n1)}.** "
     f"Beats no correction in all four directions: {cnt(lambda x: x['holds_vs_r0'] == 4)} of 5 libraries; beats the best learned map in all four: {cnt(lambda x: x['holds_vs_learned'] == 4)} of 5.\n",
     f"**N2 (in each of the five libraries the gain needs the target's wiring): {word(n2)}.** True target beats the source's other side in all four directions: {cnt(lambda x: x['holds_K1a'] == 4)} of 5 libraries; "
     f"beats the restricted permutation in all four: {cnt(lambda x: x['holds_K1b'] == 4)} of 5.\n",
     table(head, [line(f"{json.load(open(OFF / 'library.json'))['seed']} (the original)", ref, G['main'])] + [line(s, S[s], G[s]) for s in SEEDS]) + '\n',
     f"Over the {len(allr)} libraries analysed, the original included: no correction {over('r0')}; W-diff {over('W_diff')}; stimulus-only predictor {over('S_forward')}; "
     f"W-diff minus no correction over channel sets {overs('gain_vs_r0')}; W-diff minus the best learned map {overs('gain_vs_learned')}.\n",
     '## By the plan\n',
     ('- N1 held: the result does not depend on the library it was first found on.' if n1 else '- **N1 did not hold in every library. The claim states the counts above, separately for no correction and for the best learned map.**'),
     ('- N2 held: in every library the gain needs the right wiring.' if n2 else '- **N2 did not hold in every library. The statement that the gain needs the right wiring is given with the counts above.**'),
     '\n## Limits\n', '- The libraries share the channels, the connectomes, the model and the calibration. They test dependence on the folds, the mixtures and the rates, and on nothing else; they are not independent confirmations.',
     '\n## Deviations from the plan\n', '- None.']
Path('docs/replib_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('N1:', n1, '| N2:', n2, '| analysed:', [s for s in SEEDS if S[s] is not None], '| testable:', [s for s in SEEDS if ok(s)])
