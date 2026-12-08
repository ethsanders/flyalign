"""docs/hemibrain_results.md from results/hemibrain/analysis/results.json (and the pick and library files).
  python scripts/hb_report.py [--res results/hemibrain] [--out docs/hemibrain_results.md]"""
import argparse, json
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument('--res', default='results/hemibrain'); ap.add_argument('--out', default='docs/hemibrain_results.md'); a = ap.parse_args()
res = Path(a.res); R = json.load(open(res / 'analysis' / 'results.json')); lib = json.load(open(res / 'library.json')); pick = json.load(open(res / 'driven_types.json'))
ld = lambda d: json.load(open(res / d / 'results.json')) if (res / d / 'results.json').exists() else None
dry, dryd = ld('analysis_dry'), ld('analysis_dry_disjoint'); CH = ('C1', 'C2a', 'C2b', 'C3')
dry_ok = dry is not None and not any(dry['verdict'][k] for k in CH); diag_ok = dryd is not None and not any(dryd['verdict'][k] for k in CH)
change_reportable = dry_ok or diag_ok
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
    if k in CH and not change_reportable: return 'not reported (dry check failed, cause not established)'
    return {True: '**held**', False: '**not held**'}[V[k]] + (' (reported after the post hoc dry diagnostic, see below)' if k in CH and not dry_ok else '')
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
is_change = lambda k: k.startswith(('C1', 'C2', 'C3', 'change'))
for k in P[0]['tests']:
    if change_reportable or not is_change(k): w(f'| {k} | ' + ' | '.join(cell(r['tests'][k]) for r in P) + ' |')
w('| R1a: transfer loss, median over stimuli | ' + ' | '.join(f"{r['R1a']['transfer_loss_median']:+.3f}" for r in P) + ' |\n')
if change_reportable:
    w('### Change scores (median over test stimuli)\n'); w('| predicted change | ' + ' | '.join(f"{nice(r['source'])} -> {nice(r['target'])}" for r in P) + ' |'); w('|---|' + '---|' * len(P))
    for k in P[0]['change']['medians']: w(f'| {k} | ' + ' | '.join(f3(r['change']['medians'].get(k)) for r in P) + ' |')
    w('| ceiling | ' + ' | '.join(f3(r['change']['ceiling']) for r in P) + ' |'); w('| specificity rank (minus one half) | ' + ' | '.join(f3(r['change']['specificity_rank_median']) for r in P) + ' |\n')
else:
    w('Change-score rows (C1 to C3) are withheld: the dry check failed and its cause is not established (below).\n')
w('## Comparison of interest: same sex against opposite sex\n')
w('Per stimulus, the no-correction score of the FlyWire-hemibrain pair minus that of the FlyWire-male CNS pair (male right hemisphere in place of the hemibrain), on the same units, '
  'stimuli and channels; channel-level test. "More similar" needs a positive median with p < 0.01 in all four; "less similar" a negative one in all four.\n')
w('| hemibrain pair | male pair | no correction, hemibrain pair | no correction, male pair | difference | W-diff, hemibrain pair | W-diff, male pair | W-diff difference (descriptive) |\n|---|---|---|---|---|---|---|---|')
for c_ in R['comparison']:
    w(f"| {nice(c_['hemibrain_pair'])} | {nice(c_['male_pair'])} | {f3(c_['r0_hemibrain'])} | {f3(c_['r0_male'])} | {cell(c_['CMP'])} | {f3(c_['W_diff_hemibrain'])} | {f3(c_['W_diff_male'])} | {cell(c_['W_diff_difference'])} |")
w(f"\nOutcome: **{V['CMP']}**.\n")
w('## Dry check of the change analysis\n')
if dry is not None:
    dv = dry['verdict']
    w(f"Planned check (every target's responses reassigned to other analysed stimuli by one random permutation): C1 {dv['C1']}, C2a {dv['C2a']}, C2b {dv['C2b']}, C3 {dv['C3']}; none may hold. "
      + ('**Passed.**' if dry_ok else '**Failed.** By the plan the change analysis is not reported until the cause is understood.') + '\n')
    if not dry_ok:
        w('| direction | C1, dry: channel level | C1, dry: median over stimuli | C3, dry: channel level |\n|---|---|---|---|')
        for r in dry['primary'] + dry['male_pairs']:
            w(f"| {nice(r['source'])} -> {nice(r['target'])} | {cell(r['tests']['C1: W_diff change score'])} | {f3(r['change']['medians']['W_diff'])} | {cell(r['tests']['C3: specificity rank'])} |")
        w('')
if dryd is not None:
    dv = dryd['verdict']
    w("**Post hoc diagnostic (not in the plan).** In the random permutation many stimuli receive the responses of a stimulus that shares a channel with them (every channel is presented "
      "alone twice, and the mixtures of a fold share channels), so part of the real response comes back; the channel-level test, a mean per channel, picks up that tail. "
      "The diagnostic repeats the dry run with each stimulus reassigned only to a stimulus with no channel in common (seeded random assignment). "
      f"Result: C1 {dv['C1']}, C2a {dv['C2a']}, C2b {dv['C2b']}, C3 {dv['C3']}. "
      + (('None holds in all four directions, so most of the failure of the planned check came from reassignments that shared channels. Not all of it: in some directions a small positive score '
          f"remains with responses to stimuli sharing no channel (largest channel-level median of C1 {max(r['tests']['C1: W_diff change score']['channel_level']['median'] for r in dryd['primary']):+.3f}, "
          f"of C2a {max(r['tests']['C2a: change, target wiring - restricted permutation']['channel_level']['median'] for r in dryd['primary']):+.3f}, against at least "
          f"{min(r['tests']['C1: W_diff change score']['channel_level']['median'] for r in R['primary']):+.3f} for C1 on the real data). That part is a change common to all stimuli (the target "
          'differs from the source in the same direction whatever is driven), which C1 and C2 do not exclude and C3 does: '
          + ('C3 holds on the real data and not in either dry run. ' if V['C3'] and not dry['verdict']['C3'] and not dryd['verdict']['C3'] else 'C3 does not separate it here (see the tables). ')
          +
          'The change results are reported on that basis, as a deviation from the plan; C1 and C2 include that common part and C3 is the test of stimulus-specific change.')
         if diag_ok else '**At least one still holds: the cause is not established and the change predictions are not reported.**') + '\n')
    w('| direction | C1, disjoint dry: channel level | C2a, disjoint dry | C3, disjoint dry |\n|---|---|---|---|')
    for r in dryd['primary'] + dryd['male_pairs']:
        w(f"| {nice(r['source'])} -> {nice(r['target'])} | {cell(r['tests']['C1: W_diff change score'])} | {cell(r['tests']['C2a: change, target wiring - restricted permutation'])} | {cell(r['tests']['C3: specificity rank'])} |")
    w('')
w('## By the plan\n')
NC = ('Z0a', 'Z0b', 'Z1a', 'Z1b', 'R1a', 'R1b') + (CH if change_reportable else ())
if all(V[k] for k in NC) and change_reportable:
    w('- Z0 to C3 hold: the two-connectome result is not specific to a female-male pair; it holds between two females reconstructed by different pipelines, one of them truncated.')
else:
    if not V['Z0a']: w('- Z0a fails: the result does not carry to this pair; to be reported in the Limits with the numbers.')
    if V['Z1a'] and not V['Z1b']: w("- Z1b fails while Z1a holds: the gain needs connectome wiring but not this target's over the male's; the claim that the target's own wiring is needed is limited to the female-male pair.")
    if not V['R1a']: w("- R1a fails: the reduction's transfer loss is reported as a result for this pair.")
    w(f"- Held: {', '.join(k for k in NC if V[k]) or 'none'}. Not held: {', '.join(k for k in NC if not V[k]) or 'none'}." + ('' if change_reportable else ' C1 to C3 are not reported.'))
w('- ' + {'hemibrain pair more similar': 'CMP: the female-female difference is smaller than the female-male one on the same units; consistent with a sex contribution, not proof of it (the pairs also differ in pipeline, individual and truncation).',
          'hemibrain pair less similar': 'CMP: the same-sex pair differs more than the female-male pair. The most likely contributor is the truncation of the hemibrain, which this design cannot separate; the paper may not say from this that sex is a small part of the difference, nor the opposite.',
          'neither shown': 'CMP: neither ranking is shown; no ranking is claimed.'}[V['CMP']] + '\n')
w('## Limits\n')
w('- The hemibrain model lacks everything outside its volume, including input to cropped neurons; FlyWire and the male CNS are whole. The FlyWire-hemibrain difference therefore includes truncation as well as individual and pipeline.')
w('- Units and channels are restricted to labels fully inside the volume on the right side: not a random sample of the brain.')
w('- Hemibrain v1.2 (the public bucket), not v1.2.1; transmitter signs from Eckstein et al. 2024, not from the FlyWire predictor.')
w('- One hemibrain hemisphere against two FlyWire hemispheres; the four directions share the hemibrain instance and are not independent. Channels share stimuli; folds share fits.')
w('- Forcing central neurons to fire as Poisson inputs is not a physiological stimulus. One draw of candidates, one library, the same model and calibration rule.\n')
w('## Deviations from the plan\n')
dev = ['A commit made in the cluster working copy from a stale index removed the frozen plan and this script from the branch after the plan was frozen; both were restored unchanged (the plan is byte-identical to its frozen commit). Simulation and analysis code was not affected.']
if not dry_ok: dev.append('The planned dry check failed; a post hoc diagnostic (reassignment only to stimuli sharing no channel; `hb_analyze.py --dry --disjoint`) was added to find the cause. The real-data computation was not changed.')
for x in dev: w(f'- {x}')
txt = '\n'.join(L) + '\n'
Path(a.out).write_text(txt, encoding='utf-8', newline='\n'); print('written', a.out)
