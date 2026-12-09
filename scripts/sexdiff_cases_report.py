"""Results document for docs/analysis_plan_sexdiff_cases.md.  Reads results/sexdiff_cases/results.json only; writes
docs/sexdiff_cases_results.md."""
import json
from pathlib import Path
import numpy as np

R = json.load(open('results/sexdiff_cases/results.json')); M = R['matching']; W = R['step2_wiring']; P = R['step3_pc2']; O = R['step4_olfactory_condition']
SIDES = ('left', 'right'); LN2, LN125 = np.log(2), np.log(1.25)
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
f2 = lambda x: 'n/a' if x is None else f'{x:.2f}'; f3 = lambda x: 'n/a' if x is None else f'{x:.3f}'; sg = lambda x: f'{x:+.2f}'
c1 = W['verdict']; c2 = P['verdict']; NT = ['none', 'one', 'two', 'three', 'four', 'five'][sum(not v.startswith(('untestable', 'error')) for v in (c1, c2)) + (2 if O['testable'] else 0)]
ratio = lambda d: f'{np.exp(d):.2f}x'
flip = {'agrees': 'disagrees', 'disagrees': 'agrees'}

L = ["# Case checks of the model's female-versus-male differences against recordings in both sexes: results (stream F)\n",
     'Plan: `docs/analysis_plan_sexdiff_cases.md` (frozen before any step-2 or step-3 number). Written by `scripts/sexdiff_cases_report.py` from '
     '`results/sexdiff_cases/results.json` (run script `scripts/sexdiff_cases.py`). '
     f'**These are at most five directional case checks, not a significance test**; {NT} of them could be computed. No effect size from the recordings is used: '
     'the source studies were read as abstracts only (`docs/sexdiff_literature.md`).\n']

L += ['## Verdicts\n',
      table(['#', 'check', 'source', 'outcome'], [
          ['C1', 'DA1 PN -> aSP-f higher in the male, DA1 PN -> aSP-g higher in FlyWire (wiring, calibrated synapses per neuron)', 'Kohl et al. 2013', f'**{c1}**'],
          ['C2', 'pC2l under JO-A/JO-B drive: no large difference between the connectomes', 'Deutsch et al. 2019', f'**{c2}**'],
          ['C3', 'DA1 PNs under olfactory drive: no difference', 'Kohl et al. 2013', '**not testable** (no non-igniting ORN_DA1 drive)' if not O['testable'] else 'condition met: see below'],
          ['C4', 'aSP-f / aSP-g under olfactory drive', 'Kohl et al. 2013', '**not testable** (no non-igniting ORN_DA1 drive)' if not O['testable'] else 'condition met: see below'],
          ['C5', 'aDN under visual drive', 'Nojima et al. 2021', "**not testable** (stream B's channels are photoreceptors R1-6, R7, R8; LC10 is not a channel)"]]) + '\n']

# ---- step 1
L += ['## Step 1: matching (literature cluster labels in the two annotation tables)\n',
      'Neurons per side, FlyWire and male CNS, and the cell types making up each cluster ("label": the neuron\'s own synonyms carry the label; '
      '"name match": its cell type carries the label in the other connectome). Dimorphism and Fru/Dsx as annotated in each table.\n']
rows = []
for c, v in M.items():
    for b in ('flywire', 'male'):
        rows.append([c, 'FlyWire' if b == 'flywire' else 'male CNS', f"{v[b]['left']} / {v[b]['right']}",
                     '; '.join(f"{t['cell_type']} ({t['left']}/{t['right']}{', name match' if t['how'] == ['name match'] else ''}{', ' + t['dimorphism'][0] if t['dimorphism'] else ''})" for t in v[b]['types'])])
L += [table(['cluster', 'connectome', 'neurons left / right', 'cell types (left/right, how, dimorphism)'], rows) + '\n',
      'Cell types shared by name: ' + '; '.join(f"{c}: {', '.join(v['types_in_both']) or 'none'}" for c, v in M.items()) + '. '
      f"Male side relabelling by the `{R['male_side_rule']}` rule touches {len(R['male_side_relabelled_cluster_types'])} of these types.\n"]

# ---- step 2
L += ['## Step 2 (C1): DA1 projection-neuron input to aSP-f and aSP-g\n',
      f"Male synapse counts multiplied by the calibration scalar {W['w_scale']:.3f}. d = ln((male + 1) / (FlyWire + 1)); the prediction needs aSP-f d >= ln 2 "
      f"(+{LN2:.2f}) and aSP-g d <= -ln 2 in both hemispheres.\n"]
rows = []
for c in ('aSP-f', 'aSP-g'):
    for s in SIDES:
        x = W['parts'][c][s]; fw, ma = x['flywire'], x['male']; v = W['parts_verdict'][c]
        rows.append([c, s, f"{fw['n']} / {ma['n']}", f"{fw['da1_synapses_total']:.0f} / {ma['da1_synapses_total']:.0f}", f"{f2(fw['per_neuron'])} / {f2(ma['per_neuron_calibrated'])}",
                     sg(v['d'][SIDES.index(s)]) if 'd' in v else 'n/a', f"{f3(fw['share_of_input'])} / {f3(ma['share_of_input'])}",
                     f"{fw['neurons_with_5_or_more']} / {ma['neurons_with_5_or_more']}"])
L += [table(['cluster', 'hemisphere', 'neurons (FlyWire / male)', 'DA1 synapses, total (FlyWire / male, raw)', 'per neuron (FlyWire / male calibrated)', 'd',
             'share of input from DA1 PNs (FlyWire / male)', 'neurons with >= 5 DA1 synapses'], rows) + '\n']
pv = W['parts_verdict']
L += ['Verdict by part: ' + '; '.join(f"{c} (predicted {'male' if pv[c]['predicted_sign'] > 0 else 'FlyWire'} higher): **{pv[c]['verdict']}**" for c in pv)
      + f". C1 overall: **{c1}**. Reported only, with the share of input instead of calibrated synapses: "
      + '; '.join(f"{c} d = {', '.join(sg(x) for x in pv[c]['d_share_of_input'])} ({pv[c]['verdict_share_of_input_reported_only']})" for c in pv if 'd_share_of_input' in pv[c]) + '.\n',
      f"DA1 projection neurons: FlyWire {W['da1_output']['flywire']['n']} with {W['da1_output']['flywire']['output_synapses_per_pn']:.0f} output synapses each on average; "
      f"male {W['da1_output']['male']['n']} with {W['da1_output']['male']['output_synapses_per_pn']:.0f} ({W['da1_output']['male']['calibrated']:.0f} calibrated).\n"]
rows = []
for c in ('aSP-f', 'aSP-g'):
    for b in ('flywire', 'male'):
        for s in SIDES:
            bt = W['parts'][c][s][b]['by_type']
            rows.append([c, 'FlyWire' if b == 'flywire' else 'male CNS', s, '; '.join(f"{t} {v['da1_synapses']:.0f} ({v['n']})" for t, v in bt.items())])
L += ['DA1 synapses by cell type (raw counts; neurons in brackets):\n', table(['cluster', 'connectome', 'hemisphere', 'cell type: DA1 synapses (neurons)'], rows) + '\n']
if c1 in flip:
    L.append(f"Under the reversed assignment (aSP-g responding in males, aSP-f in females), which the plan allows for because the full text of Kohl et al. was not read, "
             f"C1 would read **{flip[c1]}** (derived mechanically, not a second test).\n")

# ---- step 3
L += ['## Step 3 (C2): pC2l under Johnston\'s-organ drive (Pacheco runs, reused)\n']
if 'error' in P:
    L.append(f"**Error: {P['error']}.**\n")
else:
    rr = P['runs']
    L.append(f"Rate {P['rate_used']:g} Hz on every JO-A and JO-B neuron, both sides; trials used (tripping the guard): FlyWire {rr['flywire']['trials']} "
             f"({rr['flywire']['trials_tripping_guard']}), male {rr['male']['trials']} ({rr['male']['trials_tripping_guard']}); driven neurons FlyWire {rr['flywire']['n_driven']}, "
             f"male {rr['male']['n_driven']}; loaded builds match the runs: {rr['flywire']['build_matches_run'] and rr['male']['build_matches_run']}; driven neurons all JO-A/JO-B: "
             f"{rr['flywire']['driven_all_jo_a_or_b'] and rr['male']['driven_all_jo_a_or_b']}. Instances: the left and right populations. "
             f"Agreement needs |d| < ln 1.25 ({LN125:.2f}) in both; disagreement |d| >= ln 2 ({LN2:.2f}) in both with one sign.\n")
    rows = []
    for g, e in P['groups'].items():
        G = e['per_connectome']
        for s in SIDES:
            fw, ma = G['flywire'][s], G['male'][s]
            rows.append([g, s, f"{fw['n']} / {ma['n']}", f"{f2(fw['mean_rate_hz'])} / {f2(ma['mean_rate_hz'])}", f"{fw['neurons_at_2hz_or_more']} / {ma['neurons_at_2hz_or_more']}",
                         f"{f2(fw['max_rate_hz'])} / {f2(ma['max_rate_hz'])}", sg(e['d'][SIDES.index(s)]) + f" ({ratio(e['d'][SIDES.index(s)])})" if 'd' in e else 'n/a'])
    L += [table(['group', 'hemisphere', 'neurons (FlyWire / male)', 'mean rate, Hz (FlyWire / male)', 'neurons at >= 2 Hz', 'max rate, Hz', 'd (ratio of rate + 1 Hz)'], rows) + '\n']
    e = P['groups']['pC2l']
    L.append(f"**C2 (pC2l cluster): {e['verdict']}**" + (f"; silent in one connectome: {e['silent_in_one_connectome']}" if 'silent_in_one_connectome' in e else '') + '. '
             'Reported only (no verdict counted): ' + '; '.join(f"{g}: {P['groups'][g]['verdict']}" for g in P['groups'] if g != 'pC2l') + '.\n')
    if 'd' in e and all(x < 0 for x in e['d']):
        L.append('FlyWire is higher in both hemispheres. As fixed in the plan, part of this is expected from input alone: the male CNS annotates fewer JO-A/JO-B neurons, '
                 f"so the male run drove {rr['male']['n_driven']} neurons against FlyWire's {rr['flywire']['n_driven']}.\n")

# ---- step 4
L += ['## Step 4: conditional items\n', 'ORN_DA1 in the olfactory pilots (guard tripped; other neurons firing), per instance:\n']
rows = []
for r, v in O['orn_da1'].items():
    rows.append([f'{r} Hz'] + [('tripped' if v[k]['tripped'] else 'not tripped') + f"; {v[k]['other_neurons_active']}" if k in v else 'n/a'
                               for k in ('flywire_left', 'flywire_right', 'male_left', 'male_right')])
L += [table(['rate', 'FlyWire left', 'FlyWire right', 'male left', 'male right'], rows) + '\n',
      f"Rates meeting the plan's condition (no trip in any instance and at least 10 other neurons firing in each): {', '.join(O['usable_rates']) or 'none'}. "
      + ('C3 and C4 are therefore **not testable**; no olfactory simulation was run.' if not O['testable'] else '') + '\n',
      "C5: stream B's frozen vision plan (branch `" + R['step4_visual_condition']['branch'] + "`) drives photoreceptors only; LC10 is not a channel, so aDN under visual drive "
      'is **not testable**. The aDN clusters are matched (step 1: FlyWire SMP029, male AOTU103m, both annotated sex-specific) for a later study.\n']

# ---- reading
L += ['## Reading\n',
      f'- These are case checks of single circuits. With {NT} computable check{"" if NT == "one" else "s"} nothing here is statistically significant, and nothing bears on the paper\'s 23 positive '
      'sex-difference predictions, none of which has a published recording in both sexes.\n',
      f"- C1 ({c1}): " + {'agrees': 'the two connectomes, as the model uses them, carry the published cVA switch in DA1 projection-neuron input to the two third-order clusters; '
                                    'this is a precondition for the model to reproduce the switch, which it cannot yet be driven to show (olfaction ignites).',
                          'disagrees': 'the two connectomes, as the model uses them, do not carry the published switch in the predicted direction; either the cluster matching or the '
                                       'reconstructions are at odds with the recordings here, and any model statement about cVA processing across the sexes would be wrong from the wiring up.',
                          'indeterminate': 'the published switch is not clearly present in DA1 synapse counts at the twofold threshold in both hemispheres.',
                          }.get(c1, 'not testable.') + '\n',
      '- How C1 is carried, from the by-type table: in the male the aSP-f input is concentrated in one type ('
      + ', '.join(f"{t} {max(W['parts']['aSP-f'][s]['male']['by_type'].items(), key=lambda kv: kv[1]['da1_synapses'])[1]['da1_synapses']:.0f} of "
                  f"{W['parts']['aSP-f'][s]['male']['da1_synapses_total']:.0f} synapses on the {s}"
                  for s in SIDES for t in [max(W['parts']['aSP-f'][s]['male']['by_type'].items(), key=lambda kv: kv[1]['da1_synapses'])[0]])
      + '); the FlyWire side of the aSP-g part rests on small counts ('
      + ', '.join(f"{W['parts']['aSP-g'][s]['flywire']['da1_synapses_total']:.0f} DA1 synapses on the {s}" for s in SIDES)
      + '). The verdict is directional at the planned twofold threshold and says nothing about functional strength.\n',
      f"- C2 ({c2.split(' (')[0]}): " + {'agrees': 'pC2l responds about equally in the two connectomes under the only song-like drive the model has; a weak agreement, since the recordings compare '
                                    'tuning to song features and the model compares response size to unpatterned drive.',
                          'disagrees': 'the model makes a twofold sex difference in pC2l, a cell type recorded as responding to song in both sexes; this is a failure of the model\'s sex '
                                       'difference in this case' + (' (with the input-count caveat above)' if 'd' in P['groups']['pC2l'] and all(x < 0 for x in P['groups']['pC2l']['d']) else '') + '.',
                          'indeterminate': 'the difference is neither below 25 % nor twofold in both hemispheres.',
                          }.get(c2, ('no neuron of the pC2l cluster (nor AVLP567, nor pC2m) spikes in either connectome' if 'groups' in P and all((P['groups'][g]['per_connectome'][b][s]['max_rate_hz'] or 0) == 0 for g in P['groups'] for b in ('flywire', 'male') for s in SIDES) else 'the pC2l cluster stays below 2 Hz in both connectomes in at least one hemisphere') + ' under JO-A/JO-B drive at the planned rate, so the model says nothing about pC2l here and cannot be compared with the recordings.') + '\n',
      '- Sex is confounded with individual, reconstruction and synapse detector in this single pair; an agreement shows that the connectomes and model can carry a known '
      'sex difference, not that the model\'s other predictions are right.\n',
      '## Deviations from the plan\n', '- None.\n']
Path('docs/sexdiff_cases_results.md').write_text('\n'.join(L), encoding='utf-8'); print('wrote docs/sexdiff_cases_results.md')
