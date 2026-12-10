"""Writes docs/baker_diag_results.md from results/baker_diag/anatomy.json and results/baker_diag/record.json
(docs/analysis_plan_diag_baker.md).  Candidate 8's statistics are computed here (I from anatomy.json, class values
from record.json) and saved to results/baker_diag/record_stats.json.
  python -I scripts/bd_report.py"""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'scripts'))
import numpy as np
from bd_common import stat

D = json.load(open(ROOT / 'results/baker_diag/anatomy.json')); REC = json.load(open(ROOT / 'results/baker_diag/record.json'))
pc = D['per_class']; names = list(pc); I = np.array([pc[n]['I'] for n in names]); R = np.array([pc[n]['R'] for n in names]); rho0 = D['rho0']
z = np.array([REC['classes'][n]['z'] for n in names]); O = np.array([REC['classes'][n]['O'] for n in names]); inh = np.array([REC['classes'][n]['inhibition_share'] for n in names])
neg, pos = I < 0, I > 0; OR = O / R
c8 = dict(I_z=stat(I, z), I_O=stat(I, O), median_O_over_R_negative=float(np.median(OR[neg])), median_O_over_R_positive=float(np.median(OR[pos])),
          inhibition_share_negative_classes=float(np.mean(inh[neg])), inhibition_share_positive_classes=float(np.mean(inh[pos])),
          inhibition_share_all_pairs=float(sum(REC['classes'][n]['inhibition_share'] * REC['classes'][n]['fly_stimulus_pairs'] for n in names) / sum(REC['classes'][n]['fly_stimulus_pairs'] for n in names)),
          R_reproduced=REC['R_reproduced'], frames=REC['frames'])
rz = c8['I_z']['rho']; c8['verdict_scale'] = 'SUPPORTED' if rz >= 0 else ('REFUTED' if rz <= -0.4 else 'NOT DECIDED')
mn, mp = c8['median_O_over_R_negative'], c8['median_O_over_R_positive']
c8['verdict_offset'] = 'SUPPORTED' if (mn > 1 and mp < 1) else ('REFUTED' if mn <= 0.5 else 'NOT DECIDED')
json.dump(c8, open(ROOT / 'results/baker_diag/record_stats.json', 'w'), indent=1)

f = lambda x, d=3: 'n/a' if x is None else f'{x:+.{d}f}'
def S(s): return f"{f(s['rho'])} [{f(s['ci95'][0], 2)}, {f(s['ci95'][1], 2)}], p = {s['p_two_sided']:.3g}, n = {s['n']}" if s['rho'] is not None else f"undefined (n = {s['n']})"
s0, c1, c2, c3, c4, c5, c6, c7, c9 = D['step0'], D['c1'], D['c2'], D['c3'], D['c4'], D['c5'], D['c6'], D['c7'], D['c9']
trigG1 = [k for k, v in [('1b 0.5', c1['1b_flip_low_inhibitory_0.5']), ('1b 0.7', c1['1b_flip_low_inhibitory_0.7']), ('1c 0.5', c1['1c_flip_all_low_0.5']), ('1c 0.7', c1['1c_flip_all_low_0.7']),
                         ('1d', c1['1d_known_nt']), ('5c top 1', c5['5c_remove_top1']), ('5c top 3', c5['5c_remove_top3']), ('7', c7['glu_excitatory'])] if v['rho'] >= 0]
trigG2 = c4['verdict'] in ('SUPPORTED', 'NOT DECIDED')
L = []; w = L.append
w('# Why the model inverts the Baker et al. 2022 ranking: exploratory diagnosis (results)\n')
w('Plan: `docs/analysis_plan_diag_baker.md` (frozen in commit 2551b89 before any of these computations). Written by `scripts/bd_report.py` from '
  '`results/baker_diag/anatomy.json` (`scripts/bd_anatomy.py`, local CPU), `results/baker_diag/record.json` (`scripts/bd_record.py`, <cluster-login-host> CPU job) and '
  '`results/baker_diag/record_stats.json`.\n')
w('**Exploratory diagnosis. No failed test is re-scored: P1, P2, S1 and S2 of `docs/baker_results.md` keep their verdicts (all did not hold).** Every correlation here is descriptive '
  '(Spearman; 95 % bootstrap interval over classes, 10,000 resamples; two-sided permutation p, 10,000 permutations).\n')
w('**Multiplicity.** The plan has nine candidates and about forty statistics on 25 classes. Some SUPPORTED verdicts below could arise by chance, and the candidates share data, '
  'so their outcomes are not independent. No candidate is called *the explanation*: that word is reserved for a candidate confirmed by a conditional GPU re-simulation (G1, G2), '
  'and none was triggered. A SUPPORTED verdict means only that the result is *consistent with* the candidate. Any model change it suggests is a hypothesis that needs its own frozen '
  'plan and data not used to choose it.\n')
w('## Step 0: reproduction gate\n')
w(f"Local SHA-256 of the two Shiu v783 files equal those of the scored runs: {D['sha256']['comp_ok'] and D['sha256']['con_ok']}. Recomputed rho0 = {rho0:+.4f} (results.json {s0['rho0_results_json']:+.4f}); "
  f"largest difference in class net input {s0['max_abs_diff_I']:.1e} synapses x Hz, in rate {s0['max_abs_diff_rate']:.1e}, in anatomy share {s0['max_abs_diff_anatomy']:.1e}. **Gate passed: {s0['passed']}.**\n")
w(f"Signs: of the {s0['active_presynaptic_partners']} active presynaptic partners of the 25 classes, {s0['sign_disagree_with_top_nt']} ({100 * s0['sign_disagree_share']:.1f} %) carry a sign in the Shiu file "
  f"that differs from the sign implied by their annotation `top_nt` (gaba or glutamate negative). Presynaptic rows with mixed signs in the whole connectome: {D['rows_with_mixed_sign']}. Negative classes: {D['n_negative']}; positive: {D['n_positive']}.\n")
w('## Summary of every check and variant\n')
w('| check | what | statistic | outcome |\n|---|---|---|---|')
row = lambda a, b, c, d: w(f'| {a} | {b} | {c} | {d} |')
row('0', 'reproduction gate', f'rho0 {rho0:+.4f}', '**passed**' if s0['passed'] else '**FAILED**')
row('1a', 'share of inhibitory input of the negative classes from `top_nt_conf` < 0.5 / < 0.7', f"{c1['1a_low_conf_share_of_H_below_0.5']:.3f} / {c1['1a_low_conf_share_of_H_below_0.7']:.3f}", 'no verdict (input to the rule)')
row('1b (primary)', 'flip low-confidence (< 0.5) inhibitory inputs to excitatory', 'rho ' + S(c1['1b_flip_low_inhibitory_0.5']), c1['verdict_1b_0.5'])
row('1b (0.7)', 'the same at < 0.7 (secondary)', 'rho ' + S(c1['1b_flip_low_inhibitory_0.7']), c1['verdict_1b_0.7_secondary'])
row('1c (0.5)', 'flip every low-confidence (< 0.5) sign', 'rho ' + S(c1['1c_flip_all_low_0.5']), c1['verdict_1c_0.5'])
row('1c (0.7)', 'the same at < 0.7 (secondary)', 'rho ' + S(c1['1c_flip_all_low_0.7']), c1['verdict_1c_0.7_secondary'])
row('1d', 'literature `known_nt` where given', 'rho ' + S(c1['1d_known_nt']) + f"; signs changed {c1['1d_known_nt']['partners_sign_changed']}", c1['verdict_1d'])
row('2 (rule)', 'readout: between-sign effect at the floor', f"r_rb {c2['2c']['r_rb']:+.3f}; within negative {f(c2['2c']['within_negative']['rho'])}; within positive {f(c2['2c']['within_positive']['rho'])}", c2['verdict'])
row('2a', 'classes below 1 Hz (0 Hz) among the 12 highest-R / 13 lowest-R', f"{c2['2a']['top12_below_1Hz']} ({c2['2a']['top12_zero']}) / {c2['2a']['bottom13_below_1Hz']} ({c2['2a']['bottom13_zero']})", 'no verdict')
row('2b', 'Spearman(I, R) within classes below 1 Hz; within the 5 spiking', S(c2['2b_within_below_1Hz']) + '; ' + S(c2['2b_within_spiking_n5']), 'no verdict')
row('2d', 'rectified readout max(I, 0)', S(c2['2d_rectified']), 'no verdict')
if '2e_toy' in c2:
    row('2e', 'subthreshold voltage = w_syn x tau x I (toy check, 3 levels)', 'ratios ' + ', '.join(f"{t['ratio']:.3f}" for t in c2['2e_toy']['levels']) + f"; threshold at I = {c2['2e_threshold_I']:.0f}", 'confirmed (within 5 %)' if c2['2e_toy']['all_within_5pct'] else 'NOT confirmed')
row('2f', 'largest inhibitory input type of each negative class is itself recorded', f"{sum(1 for v in c2['2f'].values() if v['recorded_as'])} of {len(c2['2f'])}", 'no verdict')
row('3 (rule)', 'mapping: root-only / pure classes / name check', f"{f(c3['3a_root_only']['rho'])} (n {c3['3a_root_only']['classes_kept']}) / {f(c3['3b_pure']['rho'])} (n {c3['3b_pure']['classes_kept']}) / {f(c3['3c_name_check']['rho'])} (n {c3['3c_name_check']['classes_kept']})", c3['verdict'])
row('3d', 'leave-one-out range; removals needed for rho >= 0', f"{c3['3d']['loo_min']:+.3f} to {c3['3d']['loo_max']:+.3f}; {c3['3d']['removals_to_reach_rho_ge_0']}", 'no verdict')
row('4a', 'JO neurons driven / undriven', f"{c4['4a']['driven']} / {c4['4a']['undriven']}", 'no verdict')
row('4 (rule)', 'stimulus: input within two steps from undriven JO', f"s_U {f(c4['4c']['sU_R']['rho'])}; s_D {f(c4['4c']['sD_R']['rho'])}; median u top 8 {c4['4c']['median_u_top8']:.3f}", c4['verdict'])
row('4d', 'zone balance: JO-A alone / JO-B alone', f"{f(c4['4d_zone']['IA_R']['rho'])} / {f(c4['4d_zone']['IB_R']['rho'])}", c4['verdict_zone_balance'])
row('4d (sub)', 'JO-A input vs R pulse; JO-B input vs R sine', f"{f(c4['4d_zone']['IA_Rpulse']['rho'])}; {f(c4['4d_zone']['IB_Rsine']['rho'])}", 'no verdict')
row('4e', 'drive level: 20 Hz / 40 Hz (80 Hz is rho0)', f"{f(c4['4e_drive']['I20_R']['rho'])} ({c4['4e_drive']['zero_classes_20']} classes at zero) / {f(c4['4e_drive']['I40_R']['rho'])}", c4['verdict_drive_level'])
row('5 (rule)', 'inhibition from a few inputs: median top-3-neuron share; rho after removing top 3 types', f"{c5['median_top3_neuron_share']:.3f}; {f(c5['5c_remove_top3']['rho'])}", c5['verdict'])
row('5c (top 1)', 'remove the top inhibitory type (' + c5['5c_remove_top1']['types'][0] + ')', S(c5['5c_remove_top1']), 'no verdict (enters G1 trigger)')
row('5d', 'wiring-only signed synapse balance', S(c5['5d_synapse_balance']), 'no verdict')
row('6 (rule)', 'magnitude vs sign: E + H; H', f"{f(c6['EH_R']['rho'])}; {f(c6['H_R']['rho'])}", c6['verdict'])
row('6 (other)', 'abs(I); E; E/(E + H)', f"{f(c6['absI_R']['rho'])}; {f(c6['E_R']['rho'])}; {f(c6['Efrac_R']['rho'])}", 'no verdict')
row('7', 'glutamate treated as excitatory', 'rho ' + S(c7['glu_excitatory']) + f"; glutamatergic share of H {c7['glutamate_share_of_H']:.3f}", c7['verdict'])
row('8 (scale)', 'noise-normalised response z', S(c8['I_z']), c8['verdict_scale'])
row('8 (offset)', 'offset / response, median in negative and in positive classes', f"{mn:+.3f} / {mp:+.3f}", c8['verdict_offset'])
row('8c', 'share of fly x stimulus pairs with a significant dip (negative classes / positive / all)', f"{c8['inhibition_share_negative_classes']:.3f} / {c8['inhibition_share_positive_classes']:.3f} / {c8['inhibition_share_all_pairs']:.3f}", 'no verdict')
row('8d', 'Spearman(I, O)', S(c8['I_O']), 'no verdict')
row('9', 'size: partial Spearman(I, R given total input); total input vs R', f"{c9['partial_I_R_given_total_input']['r']:+.3f}; {f(c9['total_input_R']['rho'])}", c9['verdict'])
row('G1', 'sign re-simulation (trigger: a variant of 1b, 1c, 1d, 5c or 7 with rho >= 0)', 'triggered by: ' + (', '.join(trigG1) if trigG1 else 'none'), 'run' if trigG1 else 'not triggered, not run')
row('G2', 'all JO driven (trigger: candidate 4 SUPPORTED or NOT DECIDED)', f"candidate 4: {c4['verdict']}", 'run' if trigG2 else 'not triggered, not run')
w('')
w('## Details\n')
w(f"**1. Transmitter signs.** Only {100 * c1['1a_low_conf_share_of_H_below_0.5']:.1f} % of the inhibitory input of the negative classes comes from presynaptic neurons with confidence below 0.5, so flipping them barely moves rho. "
  f"At the secondary threshold 0.7 the share is {100 * c1['1a_low_conf_share_of_H_below_0.7']:.1f} % and rho rises to {f(c1['1b_flip_low_inhibitory_0.7']['rho'])} but stays negative. Of the active partners, "
  f"{c1['1d_known_nt']['partners_by_known_nt'].get('gaba', 0)} have a literature `known_nt` of GABA and {c1['1d_known_nt']['partners_by_known_nt'].get('acetylcholine', 0)} of acetylcholine "
  f"({c1['1d_known_nt']['partners_by_known_nt'].get('none', 0)} none or ambiguous); none of them changes a sign.\n")
w(f"**2. Readout.** The negative classes respond more than the positive ones (r_rb {c2['2c']['r_rb']:+.3f}; median R {c2['2c']['median_R_negative']:.4f} against {c2['2c']['median_R_positive']:.4f}), and within the negative classes "
  f"the more inhibited respond more ({S(c2['2c']['within_negative'])}). That graded inversion among inhibited, silent classes is what the rule calls REFUTED: a floor or threshold readout cannot produce it. "
  f"2e: a non-spiking model neuron's mean depolarisation is w_syn x tau x I (toy check within 5 %: {c2.get('2e_toy', {}).get('all_within_5pct')}), so a voltage readout ranks the silent classes exactly as net input does; no voltage simulation was run. "
  f"The model has no spontaneous activity and no rebound mechanism (code), so it cannot represent disinhibition or rebound.\n")
w(f"**3. Mapping.** Restricting to root-mapped neurons or to single-type classes leaves rho at {f(c3['3a_root_only']['rho'])} and {f(c3['3b_pure']['rho'])}. The name check (3c) could test nothing: none of the 25 class names or their Table S2 aliases "
  f"occurs as a FlyWire `cell_type`, `hemibrain_type` or synonym (the only Baker 2022 synonym in the annotations, WV-WV, belongs to no recorded class), so 3c equals rho0. Leave-one-out rho stays between {c3['3d']['loo_min']:+.3f} and {c3['3d']['loo_max']:+.3f}; "
  f"{c3['3d']['removals_to_reach_rho_ge_0']} classes must be removed to reach rho >= 0 ({', '.join(c3['3d']['removed_in_order'])}). Not checked (needs data): which neurons each split-GAL4 line labels, and which neurites were imaged.\n")
w(f"**4. Stimulus.** {c4['4a']['driven']} JO neurons (JO-A, JO-B) are driven, {c4['4a']['undriven']} are not (sub-classes {', '.join(x for x in c4['4a']['cell_sub_class_values'] if x)}). Input from undriven JO does not track the response "
  f"(s_U {S(c4['4c']['sU_R'])}). The JO-B-only run alone reproduces most of the inversion ({S(c4['4d_zone']['IB_R'])}); the JO-A-only run does not ({S(c4['4d_zone']['IA_R'])}). "
  f"At 20 Hz drive rho is {S(c4['4e_drive']['I20_R'])} with {c4['4e_drive']['zero_classes_20']} classes at zero input; at 40 Hz {S(c4['4e_drive']['I40_R'])}. The drive-level sub-result is SUPPORTED by its rule, "
  f"but at 20 Hz the input is nearly zero for many classes (more ties), so it says that rho falls as the drive rises (20, 40, 80 Hz), not that a lower rate would fit.\n")
w(f"**5. Inhibition dominance.** In the median negative class the top 3 presynaptic neurons carry {100 * c5['median_top3_neuron_share']:.1f} % of the inhibitory input. A few GABAergic types dominate:")
for h in c5['5b_hubs']: w(f"- {h['type']}: summed inhibitory contribution {h['summed_H']:.0f} synapses x Hz, reaches {h['negative_classes_reached']} of the negative classes")
w(f"\nRemoving {c5['5c_remove_top1']['types'][0]} alone gives rho {f(c5['5c_remove_top1']['rho'])}; removing the top 3 types gives {f(c5['5c_remove_top3']['rho'])} (not >= 0, so NOT DECIDED by the rule). Per negative class, top inhibitory types "
  "(type, share of H, transmitter, mean confidence, mean rate in Hz, minimum hops from driven JO):\n")
w('| class | top-3-neuron share | neurons for 80 % | GABA / glutamate share of H | top types |\n|---|---|---|---|---|')
for k, v in c5['5a'].items():
    w(f"| {k} | {v['top3_neuron_share']:.3f} | {v['neurons_for_80pct']} | {v['gaba_share']:.2f} / {v['glutamate_share']:.2f} | " + '; '.join(f"{t['type']} {t['share']:.2f} {t['nt']} {t['mean_conf']:.2f} {t['mean_rate_hz']:.1f} Hz hop {t['min_hop']}" for t in v['top_types']) + ' |')
w(f"\nWiring alone (5d, no rates): {S(c5['5d_synapse_balance'])}.\n")
w(f"**6. Magnitude versus sign.** The responsive classes are reached by the stimulus in the model: inhibitory input H correlates positively with R ({S(c6['H_R'])}), total input E + H weakly ({S(c6['EH_R'])}), "
  f"and the excitatory fraction negatively ({S(c6['Efrac_R'])}). SUPPORTED by the rule: consistent with the model driving the right classes with the wrong sign or E/I balance.\n")
w(f"**7. Glutamate convention.** Glutamate carries {100 * c7['glutamate_share_of_H']:.1f} % of the inhibitory input of the negative classes (GABA {100 * c7['gaba_share_of_H']:.1f} %). Treating it as excitatory gives rho {f(c7['glu_excitatory']['rho'])}.\n")
w(f"**8. Recordings.** Recorded R reproduced from the file: {c8['R_reproduced']}; frames {c8['frames']}. Noise-normalised response against net input: {S(c8['I_z'])}. Offset response against net input: {S(c8['I_O'])}. "
  f"Median offset / response: {mn:+.3f} in negative classes, {mp:+.3f} in positive classes. Significant dips during the stimulus: {100 * c8['inhibition_share_negative_classes']:.1f} % of fly x stimulus pairs in the negative classes, "
  f"{100 * c8['inhibition_share_positive_classes']:.1f} % in the positive classes.\n")
w(f"**9. Size.** Total input does not track R ({S(c9['total_input_R'])}); controlling for it leaves the inversion ({c9['partial_I_R_given_total_input']['r']:+.3f}).\n")
w('## Per class\n')
w('| class | R | net input I | E | H | rate (Hz) | I at 20 Hz | I at 40 Hz | z | offset O | dip share |\n|---|---|---|---|---|---|---|---|---|---|---|')
for n in sorted(names, key=lambda n: -pc[n]['R']):
    p_, r_ = pc[n], REC['classes'][n]
    w(f"| {n} | {p_['R']:.3f} | {p_['I']:.1f} | {p_['E']:.1f} | {p_['H']:.1f} | {p_['rate']:.2f} | {p_['I20']:.1f} | {p_['I40']:.1f} | {r_['z']:.2f} | {r_['O']:.3f} | {r_['inhibition_share']:.2f} |")
w('\n## What the outcomes say together (no new rule)\n')
ver = {'1b (primary)': c1['verdict_1b_0.5'], '2': c2['verdict'], '3': c3['verdict'], '4': c4['verdict'], '4 zone balance': c4['verdict_zone_balance'], '4 drive level': c4['verdict_drive_level'],
       '5': c5['verdict'], '6': c6['verdict'], '7': c7['verdict'], '8 scale': c8['verdict_scale'], '8 offset': c8['verdict_offset'], '9': c9['verdict']}
for v_ in ('SUPPORTED', 'NOT DECIDED', 'REFUTED'): w(f"- {v_}: " + (', '.join(k for k, x in ver.items() if x == v_) or 'none'))
w('\nThe Baker verdicts stand. No conditional GPU re-simulation was triggered, so no candidate is confirmed as the explanation; the supported ones are consistent with the data, and some may be chance findings.\n')
w('## Deviations from the plan\n')
w("- 2e: the toy check ran 2.0 s and averaged the voltage over 0.1 to 2.0 s, to keep the onset edge (about t_mbr + tau = 25 ms) out of a check of the steady-state relation; three levels as planned (two excitatory, one inhibitory), 20 presynaptic neurons each at 20 Hz.")
w("- 3c: the Table S2 aliases were read from the supplement text on <cluster-login-host> (`~/bk_work/s1.txt`) and written into `bd_anatomy.py`. Because FlyWire carries none of the names, 3c tested nothing; its rho equals rho0. It still enters the candidate-3 rule as written.")
w("- 1d: `known_nt` strings were parsed as: the set of classical transmitters named (entries ending in '-negative' and neuropeptides ignored); used only when exactly one is named; gaba and glutamate negative, all else positive (the model's convention).")
w("- 1c and 1d were judged with the 1a low-confidence share at 0.5, as the plan's rule names; the 0.7 variants are secondary.")
w("- G2: its trigger names candidate 4's verdict, which is the rule on 4b and 4c (REFUTED); the separately named sub-results (zone balance, drive level) were not read as triggers.")
(ROOT / 'docs/baker_diag_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8'); print('written docs/baker_diag_results.md'); print(json.dumps({k: c8[k] for k in ('I_z', 'I_O', 'median_O_over_R_negative', 'median_O_over_R_positive', 'verdict_scale', 'verdict_offset')}))
