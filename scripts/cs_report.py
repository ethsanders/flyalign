"""Results document for docs/analysis_plan_calib.md.  Reads results/calib/m<mult>_<reading>/controls/results.json and
the simulation metadata only (and results/controls/results.json for the row at multiplier 1); writes
docs/calib_results.md and results/calib/summary.json."""
import json
from pathlib import Path

RES = Path('results/calib'); MULTS = ('0.5', '0.7', '0.85', '1.2', '1.4', '2.0'); READINGS = ('nominal', 'informed'); C1 = ('0.7', '0.85', '1.2', '1.4'); C2 = ('0.85', '1.2')
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
f3 = lambda x: 'n/a' if x is None else f'{x:.3f}'; rng = lambda v: 'n/a' if not v else f'{min(v):.3f} to {max(v):.3f}'; sg = lambda v: 'n/a' if not v else f'{min(v):+.3f} to {max(v):+.3f}'
def load(p):
    return json.load(open(p))['across_primary'] if Path(p).exists() else None
def row(ap):
    """Summary over the four primary directions of one analysis."""
    if ap is None: return None
    c = lambda k: [r['comparisons'][k] for r in ap]; m = lambda k: [r['medians'][k] for r in ap if r['medians'][k] is not None]
    return dict(stimuli=[r['n_mixtures_analysed'] for r in ap], r0=m('r0_anatomical'), W_diff=m('W_diff'), S_forward=m('S_forward'),
                gain_vs_r0=[x['median'] for x in c('K0_W_diff_vs_r0') if x['median'] is not None], holds_vs_r0=sum(x['holds'] for x in c('K0_W_diff_vs_r0')),
                gain_vs_learned=[x['median'] for x in c('K0_W_diff_vs_best_learned') if x['median'] is not None], holds_vs_learned=sum(x['holds'] for x in c('K0_W_diff_vs_best_learned')),
                holds_K1a=sum(x['holds'] for x in c('K1a_true_vs_source_other_side')), testable=all(r['n_mixtures_analysed'] >= 90 for r in ap))
def guard(m):
    out = []
    for s in ('left', 'right'):
        p = (Path('results/crossanimal_official') if m == '1' else RES / f'sim_m{m}') / f'meta_male_{s}.json'
        if not p.exists(): return None
        it = json.load(open(p))['items']; out.append(sum(i['ignited_at_step'] is not None for i in it))
    return out
S = {r: {m: row(load(RES / f'm{m}_{r}' / 'controls' / 'results.json')) for m in MULTS} for r in READINGS}; ref = row(load('results/controls/results.json')); G = {m: guard(m) for m in MULTS + ('1',)}
tb = lambda r, ms: [m for m in ms if S[r][m] is not None and S[r][m]['testable']]          # multipliers with at least half of the stimuli analysed in every direction
t1, t2 = tb('informed', C1), tb('nominal', C2)
c1 = len(t1) >= 3 and all(S['informed'][m]['holds_vs_r0'] == 4 for m in t1); c2 = len(t2) == 2 and all(S['nominal'][m]['holds_vs_r0'] == 4 for m in t2)
json.dump(dict(plan='docs/analysis_plan_calib.md', C1_holds=c1, C2_holds=c2, C1_testable_multipliers=t1, C2_testable_multipliers=t2, summary=S, reference=ref, guard_trips=G), open(RES / 'summary.json', 'w'), indent=1)
def rows(r):
    out = []
    for m in MULTS[:3] + ('1',) + MULTS[3:]:
        x = ref if m == '1' else S[r][m]; g = G[m]
        if x is None: out.append([m, 'n/a' if g is None else f'{g[0]}, {g[1]}', 'analysis failed or not run', '', '', '', '', '', '']); continue
        out.append([m + (' (the main study)' if m == '1' else ''), 'n/a' if g is None else f'{g[0]}, {g[1]}', f"{min(x['stimuli'])} to {max(x['stimuli'])}", rng(x['r0']), f"**{rng(x['W_diff'])}**", rng(x['S_forward']),
                    f"{sg(x['gain_vs_r0'])}; {x['holds_vs_r0']} of 4", f"{sg(x['gain_vs_learned'])}; {x['holds_vs_learned']} of 4", f"{x['holds_K1a']} of 4"])
    return table(['multiplier of the male weight scale', 'male stimuli tripping the guard (left, right; of 180)', 'stimuli analysed', 'no correction (r0)', '**W-diff**', 'stimulus-only',
                  'W-diff minus r0 over channel sets; directions holding', 'W-diff minus best learned; directions holding', 'true target beats the source\'s other side (K1a)'], out)
word = lambda b: 'held' if b else 'DID NOT HOLD'
L = ['# How the main result depends on the male brain\'s weight scale: results\n',
     'Plan: `docs/analysis_plan_calib.md` (frozen before these simulations). Written by `scripts/cs_report.py` from `results/calib/`. Ranges are over the four primary directions; medians over stimuli. '
     'The guard-trip counts in the row at multiplier 1 are those of the official rerun.\n',
     f"**C1 (told the scale it was simulated with, the wiring correction beats no correction in all four directions at multipliers {', '.join(C1)}): {word(c1)}.** Testable multipliers (at least half of the stimuli analysed in every direction): {', '.join(t1) or 'none'}.\n",
     '## Informed reading: the analysis uses the weight scale the male brain was simulated with\n', rows('informed') + '\n',
     f"**C2 (not told, with the scale wrong by the factor shown, the wiring correction still beats no correction in all four directions at multipliers {', '.join(C2)}): {word(c2)}.** Testable multipliers: {', '.join(t2) or 'none'}.\n",
     '## Nominal reading: the analysis uses the calibrated scale whatever the simulation used\n', rows('nominal') + '\n',
     '## By the plan\n',
     ('- C1 held: the result does not need the male brain to sit at exactly the calibrated scale, as long as the wiring model is given the scale in use.' if c1 else
      '- **C1 did not hold: the result needs the male brain to be near the calibrated scale even when the wiring model is told the scale. The calibration rule is a narrower condition than stated so far.**'),
     ('- C2 held: a calibration error of 15 to 20 % does not remove the result.' if c2 else '- **C2 did not hold: a calibration error of 15 to 20 % removes the result in at least one direction. The claim states the calibration rule as a sharp condition.**'),
     '\n## Limits\n', '- One parameter (the overall weight scale of one brain) is varied; nothing else about the calibration rule is.', '- Touch and taste stimuli, the library of the official rerun.',
     '\n## Deviations from the plan\n', '- None.']
Path('docs/calib_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('C1:', c1, '| C2:', c2, '| analyses present:', {r: [m for m in MULTS if S[r][m] is not None] for r in READINGS})
