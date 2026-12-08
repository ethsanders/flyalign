"""docs/hemibrain_results.md from results/hemibrain/analysis/results.json (and the pick and library files).
  python scripts/hb_report.py [--res results/hemibrain] [--out docs/hemibrain_results.md]"""
import argparse, json
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/hemibrain'); ap.add_argument('--out', default='docs/hemibrain_results.md'); a = ap.parse_args()
res = Path(a.res); R = json.load(open(res / 'analysis' / 'results.json')); lib = json.load(open(res / 'library.json')); pick = json.load(open(res / 'driven_types.json'))
dry = json.load(open(res / 'analysis_dry' / 'results.json')) if (res / 'analysis_dry' / 'results.json').exists() else None
V = R['verdict']; I = pick['inspection']; hb = I['hemibrain']
f3 = lambda v: 'n/a' if v is None else f'{v:.3f}'
pp = lambda p: f'{p:.0e}' if p < 1e-3 else f'{p:.3f}' if p < 0.1 else f'{p:.2f}'
nice = lambda s: s.replace('flywire_', 'FlyWire ').replace('hemibrain_', 'hemibrain ').replace('male_', 'male ')
def cell(t, lvl='channel_level'):
    c = t[lvl]
    if c.get('median') is None: return 'n/a'
    n = c.get('n_channels', c.get('n_sets')); ci = f" [{c['ci95'][0]:+.3f}, {c['ci95'][1]:+.3f}]" if 'ci95' in c else ''
    s = f"{c['median']:+.3f}{ci} ({c['n_better']}/{c['n_worse']} of {n}, p = {pp(c['wilcoxon_p'])})"
    return f'**{s}**' if c['holds'] else s
def held(k):
    return {True: '**held**', False: '**not held**'}[V[k]]
L = []; w = L.append
w('# Hemibrain (female) against FlyWire (female), central channels: results\n')
w('Plan: `docs/analysis_plan_hemibrain.md` (frozen before the mixture simulations; the type match, the draw of candidate channels and the ignition pilot were run before freezing, as the campaign rules allow). '
  'Written by `scripts/hb_report.py` from `results/hemibrain/analysis/results.json`, `results/hemibrain/library.json` and `results/hemibrain/driven_types.json`. No number here is typed by hand.\n')
w('## Outcome\n')
if not V['testable']:
    w(f"**Not testable** by the plan: {V['n_channels']} channels survived the pilot, or a primary direction has fewer than half of its test stimuli with a defined score.\n")
w('| | prediction (all four primary directions, channel-level test unless stated) | outcome |\n|---|---|---|')
rows = [('Z0a', 'W-diff beats no correction'), ('Z0b', 'W-diff beats the best learned map'), ('Z1a', 'W-diff with the target\'s wiring beats W-diff with a restricted permutation of it (wrong wiring)'),
        ('Z1b', 'W-diff with the target\'s wiring beats W-diff with the male CNS wiring (wrong animal)'), ('R1a', 'transfer loss of the reduction (within target minus across) below 0.03, median over stimuli'),
        ('R1b', 'the reduction with the target\'s wiring beats the reduction with the source\'s wiring, scored on the target'), ('C1', 'the change predicted by W-diff correlates positively with the simulated change'),
        ('C2a', 'the change score is higher with the target\'s wiring than with a restricted permutation'), ('C2b', 'the change score is higher with the target\'s wiring than with the male CNS wiring'),
        ('C3', 'the predicted change is specific to the stimulus')]
for k, d in rows: w(f'| {k} | {d} | {held(k)} |')
w(f"| CMP | the FlyWire-hemibrain difference is smaller than the FlyWire-male CNS difference (no correction, same units, stimuli and channels) | **{V['CMP']}** |\n")
w('## Data, match and model\n')
w(f"- Hemibrain v1.2 public files (no login; `storage.googleapis.com/hemibrain/v1.2`): {hb['neurons']} bodies in the all-traced table, {hb['noncropped']} of them not cropped; "
  f"{hb['typed']} typed ({hb['typed_noncropped']} not cropped), {hb['typed_matched_to_flywire']} with a type matched to FlyWire. {hb['provenance']['n_connections']} connections, {hb['provenance']['n_synapses']} synapses.")
w(f"- Side from the instance name: {hb['side_right']} right, {hb['side_left']} left, {hb['side_none']} without a side.")
w(f"- Match through the FlyWire `hemibrain_type` column: {I['hemibrain_types_matched']} of {I['hemibrain_types']} hemibrain types matched; {I['components']['n']} labels (connected components), "
  f"{I['components']['one_to_one']} one to one, largest component {I['components']['largest']} types.")
c = hb['calibration']; m = I['male_calibration']
w(f"- Calibration (wiring only, median ratio of mean input synapses over {c['n_types']} shared labels whose hemibrain neurons are all inside the volume): hemibrain weight scale {c['w_scale']:.3f} "
  f"(IQR {c['iqr'][0]:.3f} to {c['iqr'][1]:.3f}); male CNS {m['w_scale']:.3f} as in the main study.")
w(f"- Truncation: a cropped neuron is simulated with its synapses inside the volume only; only labels whose hemibrain neurons are all non-cropped can be units or channels.")
w(f"- Candidates: {pick['n_eligible']} eligible central labels, {len(pick['types'])} drawn (seed {pick['seed']}); dropped for ignition in the pilot: {len(lib['dropped_ignition'])} "
  f"({', '.join(f'{k} ({len(v)} instances)' for k, v in sorted(lib['dropped_ignition'].items())) or 'none'}); **{len(lib['channels'])} channels**, {len(lib['mixtures'])} stimuli.")
w(f"- Units: {R['n_units']} labels on the stimulated side (eligible {R['n_units_eligible']}); stimuli analysed {R['n_analysed']} of {R['n_stimuli']} "
  f"(guard tripped: {', '.join(f'{nice(k)} {v}' for k, v in R['excluded_ignition'].items())}).\n")
w('## Medians over stimuli (held-out channel folds)\n')
keys = [('r0_anatomical', 'no correction'), ('r1_global_gain', 'r1'), ('r2_gain_per_unit', 'r2'), ('r3_ridge_identity', 'r3'), ('ridge_cf', 'ridge'), ('kernel_ridge', 'kernel ridge'), ('W_diff', '**W-diff**'),
        ('W_diff_0pass', 'W-diff, no extra passes'), ('W_forward', 'W-forward'), ('W_diff_permuted', 'W-diff, permuted wiring'), ('W_diff_third_animal', 'W-diff, third animal\'s wiring'),
        ('W_diff_other_flywire_side', 'W-diff, other FlyWire side'), ('S_forward', 'reduction, across'), ('S_within_source', 'reduction, within source'), ('S_within_target', 'reduction, within target'),
        ('S_source_wiring_on_target', 'reduction, source wiring on target')]
groups = [('Primary: FlyWire and hemibrain', R['primary']), ('Same analysis, FlyWire and male CNS (right)', R['male_pairs']), ('Descriptive pairs (no prediction)', R['descriptive_pairs'])]
for title, G in groups:
    w(f'### {title}\n'); w('| predictor | ' + ' | '.join(f"{nice(r['source'])} -> {nice(r['target'])}" for r in G) + ' |'); w('|---|' + '---|' * len(G))
    for k, lab in keys:
        if any(k in r['medians'] for r in G): w(f'| {lab} | ' + ' | '.join(f3(r['medians'].get(k)) for r in G) + ' |')
    w('| ceiling (target trial against trial) | ' + ' | '.join(f3(r['ceiling']) for r in G) + ' |')
    w('| best learned map | ' + ' | '.join(r.get('best_learned', 'n/a') for r in G) + ' |')
    w('| third animal (wrong-animal wiring) | ' + ' | '.join(nice(r.get('third_animal') or 'n/a') for r in G) + ' |\n')
w('## Tests, primary directions\n')
w('Channel level (plan of revision R3): median over channels of the per-channel mean difference, bootstrap 95 % interval, channels better / worse, Wilcoxon p; bold where it holds (median > 0, p < 0.01). '
  'The channel-set and single-channel versions are in the results file.\n')
P = R['primary']; w('| comparison | ' + ' | '.join(f"{nice(r['source'])} -> {nice(r['target'])}" for r in P) + ' |'); w('|---|' + '---|' * len(P))
for k in P[0]['tests']: w(f'| {k} | ' + ' | '.join(cell(r['tests'][k]) for r in P) + ' |')
w('| R1a: transfer loss, median over stimuli | ' + ' | '.join(f"{r['R1a']['transfer_loss_median']:+.3f}" for r in P) + ' |\n')
w('### Change scores (median over test stimuli)\n'); w('| predicted change | ' + ' | '.join(f"{nice(r['source'])} -> {nice(r['target'])}" for r in P) + ' |'); w('|---|' + '---|' * len(P))
for k in P[0]['change']['medians']: w(f'| {k} | ' + ' | '.join(f3(r['change']['medians'].get(k)) for r in P) + ' |')
w('| ceiling | ' + ' | '.join(f3(r['change']['ceiling']) for r in P) + ' |'); w('| specificity rank (minus one half) | ' + ' | '.join(f3(r['change']['specificity_rank_median']) for r in P) + ' |\n')
w('## Comparison of interest: same sex against opposite sex\n')
w('Per stimulus, the no-correction score of the FlyWire-hemibrain pair minus that of the FlyWire-male CNS pair (male right hemisphere in place of the hemibrain), on the same units, '
  'stimuli and channels; channel-level test. "More similar" needs a positive median with p < 0.01 in all four; "less similar" a negative one in all four.\n')
w('| hemibrain pair | male pair | no correction, hemibrain pair | no correction, male pair | difference | W-diff, hemibrain pair | W-diff, male pair | W-diff difference (descriptive) |\n|---|---|---|---|---|---|---|---|')
for c_ in R['comparison']:
    w(f"| {nice(c_['hemibrain_pair'])} | {nice(c_['male_pair'])} | {f3(c_['r0_hemibrain'])} | {f3(c_['r0_male'])} | {cell(c_['CMP'])} | {f3(c_['W_diff_hemibrain'])} | {f3(c_['W_diff_male'])} | {cell(c_['W_diff_difference'])} |")
w(f"\nOutcome: **{V['CMP']}**.\n")
if dry:
    dv = dry['verdict']; w('## Dry run (target responses reassigned to other stimuli)\n')
    w(f"C1 {dv['C1']}, C2a {dv['C2a']}, C2b {dv['C2b']}, C3 {dv['C3']} (none may hold). " + ('Passed.' if not any(dv[k] for k in ('C1', 'C2a', 'C2b', 'C3')) else '**FAILED: the change analysis is not interpretable.**') + '\n')
txt = '\n'.join(L) + '\n'
interp = Path(res / 'interpretation.md')
if interp.exists(): txt += '\n' + interp.read_text()
Path(a.out).write_text(txt, encoding='utf-8'); print('written', a.out)
