"""Reports for the exploratory diagnoses (docs/analysis_plan_diag_pacheco.md, docs/analysis_plan_diag_vision.md).
  python scripts/diag_report.py  ->  docs/diag_pacheco_results.md, docs/diag_vision_results.md
Reads results/diag_pacheco/results.json and results/diag_vision/results.json only (and the GPU-run files they name)."""
import json
from pathlib import Path

CHANCE = ('With this many checks and thresholds, some "supports" readings are expected by chance alone; none was '
          'corrected for multiplicity. A supported cause is written "consistent with"; a cause would be called confirmed '
          'only after a conditional GPU resimulation supports it.')
f = lambda x, d=3: 'n/a' if x is None else (f'{x:+.{d}f}' if isinstance(x, float) else str(x))
def table(rows, head):
    L = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    return L + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]

# ===================================================================================================== Pacheco
P = json.load(open('results/diag_pacheco/results.json')); L = []
w = L.append
w('# Why the Pacheco et al. 2021 checks failed: exploratory diagnosis, results\n')
w('Plan: `docs/analysis_plan_diag_pacheco.md` (frozen in commit b83566d before any computation). Written by `scripts/diag_report.py` from '
  '`results/diag_pacheco/results.json` (`scripts/diag_pacheco.py`, run on <cluster-login-host>, CPU). **Exploratory diagnosis, not a test. No failed test is '
  're-scored: P1, P2, V1 and V2 of `docs/pacheco_results.md` did not hold and still do not.** No p-value is given for any modified statistic. ' + CHANCE + '\n')
c0 = P['check0']; w(f"**Check 0 (reproduction):** {'passed' if c0['passed'] else 'FAILED'}: `scripts/pa_analyze.py` rerun gives "
  + ', '.join(f"{k} {f(v)} (n = {c0['n'][k]})" for k, v in c0['r'].items()) + '; every coefficient, n, verdict and per-neuropil row equals `results/pacheco/results.json`. '
  f"P1 coefficient {f(P['r_full_P1'], 4)}; needed for p < 0.01: {P['r_crit_P1_p01']}.\n")
A1, A2, A3, A4 = P['A1'], P['A2'], P['A3'], P['A4']; B0, B1, B2, B3, B4, B5 = (P[k] for k in ('B0', 'B1', 'B2', 'B3', 'B4', 'B5')); C1, C2, C3, D1 = P['C1'], P['C2'], P['C3'], P['D1']
rows = [
 ('0', 'reproduction of the committed analysis', 'all values equal' if c0['passed'] else 'differs', 'passed' if c0['passed'] else 'FAILED'),
 ('A1', 'a few cell types carry the P1 shortfall', f"largest leave-one-type-out change {f(A1['largest_d'])} ({A1['groups'][0]['group']}); top three positive sum {f(A1['top3_positive_sum'])}; {A1['n_groups']} groups", A1['reading']),
 ('A2', 'shortfall from neuropils the model does not reach', f"top five by leave-one-out change: {', '.join(A2['top5'])}; unreached among them {A2['top5_unreached']} of 5", A2['reading']),
 ('A3', 'binary 1 Hz readout and zero ties cost P1', f"zero ties at 1 Hz {A3['zero_ties_1Hz']}; " + '; '.join(f"{k} {f(v['r'])} (ties {v['zero_ties']})" for k, v in A3['alternatives'].items()), A3['reading']),
 ('A3 variants', 'any spike / rate-weighted / 2 Hz / 5 Hz readouts', 'as in A3', 'descriptive'),
 ('A4', 'recorded "where" includes inhibited regions the model cannot show', f"recorded negative share {A4['recorded']['negative_share']} of {A4['recorded']['classified']} classified ROIs; with inhibited neurons r {f(A4['model']['r_with_inhibited'])} (change {f(A4['model']['d'])})", A4['reading']),
 ('A4 descriptive', 'inhibited input share against recorded negative share, per neuropil', f"Spearman {f(A4['model']['spearman_inhibited_share_vs_recorded_negative_share'])}", 'descriptive'),
 ('B0', 'one neuropil carries the V1 inversion', f"V1-type coefficient with one neuropil removed: {min(B0['without'].values()):+.3f} to {max(B0['without'].values()):+.3f}", B0['reading']),
 ('B1', 'transmitter-sign disagreement makes the model difference (and the inversion)', f"JO negative-fraction difference max {max(B1['jo_difference'].values()):.3f}; Spearman(s, d_mod) {f(B1['spearman_s_dmod'])}, s > 0 in {B1['neuropils_s_positive']} of 12; Spearman(s, variability) {f(B1['spearman_s_variability'])}", B1['reading']),
 ('B1 variant', 'd_mod without sign-disagreeing types', f"V1-type {f(B1['V1_type_without_disagreeing'])}", 'descriptive'),
 ('B2', 'model difference mostly noise of near-silent types', f"median noise / d_mod {B2['median_ratio_noise_to_dmod']}; Spearman(noise, d_mod) {f(B2['spearman_noise_dmod'])}; Spearman with variability: noise {f(B2['spearman_noise_variability'])}, silent share {f(B2['spearman_q_variability'])}", B2['reading']),
 ('B2 variant', 'd_mod over types >= 1 Hz only', f"V1-type {B2['V1_type_active'] if isinstance(B2['V1_type_active'], str) else f(B2['V1_type_active'])} ({B2['neuropils_computable_active']} neuropils computable)", 'descriptive'),
 ('B3', 'type-matching errors make the model difference', f"{B3['suspect_types']} of {B3['shared_types']} shared types suspect; Spearman(suspect share, d_mod) {f(B3['spearman_m_dmod'])}; Spearman(absent share, d_mod) {f(B3['spearman_u_dmod'])}", B3['reading']),
 ('B4', 'unequal JO drive shapes the difference and the inversion', f"driven FlyWire {B4['driven']['flywire']}, male {B4['driven']['male']}; matched FlyWire rate {B4['matched_flywire_rate']:g} Hz; V1-type {f(B4['V1_type_matched'])} (committed {f(P['V1_full'])})", B4['reading']),
 ('B4 variants', '3 x 3 grid of rate pairs', '; '.join(f"{k} {f(v)}" for k, v in B4['grid'].items()), 'descriptive'),
]
if 'B4_GPU' in P: rows.append(('B4-GPU', 'same, FlyWire JO subsampled to the male counts (GPU run)', f"V1-type {f(P['B4_GPU']['V1_type'])}", P['B4_GPU']['reading']))
else: rows.append(('B4-GPU', 'conditional GPU run', 'condition (B4 supports) not met; not run', 'not run'))
rows += [
 ('B5', 'pooled between-fly variability is the wrong counterpart', (f"Spearman(d_mod, between-sex distance) {f(B5['spearman_dmod_between_sex'])} over {B5['n_neuropils']} neuropils; V1-type within female {f(B5['V1_type_female'])}, within male {f(B5['V1_type_male'])}" if B5.get('one_sex_per_fly') else 'not computable'), B5['reading']),
 ('C1', 'drive level matters', '; '.join(f"{k} Hz: P1 {f(v['P1_r'])}, V1-type {f(v['V1_type'])}" for k, v in C1['by_rate'].items()) + f"; P1 range {C1['P1_range']}", C1['reading']),
 ('C2', 'zone (JO-A only, JO-B only)', '; '.join(f"{k} P1 {f(v)}" for k, v in C2.items()), 'descriptive'),
 ('C3', 'pooling three recorded stimuli costs P1', '; '.join(f"{k} {f(v['r'])} ({v['regions_total']} ROIs)" for k, v in C3['by_stimulus'].items()) + f"; span {C3['span']}", C3['reading']),
 ('C3 variants', 'recorded stimulus x model drive', '; '.join(f"{s}/{m} {f(v)}" for s, d in C3['table_stimulus_by_drive'].items() for m, v in d.items()), 'descriptive'),
 ('D1', 'Baker and Pacheco fail in the same place', f"classes with net input <= 0: {D1['n_negative']}, in neuropils with positive residual {D1['share_negative_in_positive_residual']}; net input > 0: {D1['n_positive']}, share {D1['share_positive_in_positive_residual']}", D1['reading']),
]
w('## Summary: every check and variant\n'); L += table(rows, ['check', 'hypothesis or variant', 'numbers', 'reading (rules fixed in the plan)']); w('')
rows_p = rows
PL = L

# ===================================================================================================== Vision
V = json.load(open('results/diag_vision/results.json')); L = []; w = L.append
w('# Why the vision comparisons failed: exploratory diagnosis, results\n')
w('Plan: `docs/analysis_plan_diag_vision.md` (frozen in commit b83566d before any computation). Written by `scripts/diag_report.py` from '
  '`results/diag_vision/results.json` (`scripts/diag_vision.py`, run on <cluster-login-host>, CPU, with `FLYALIGN_VIS_DRA=1`, `FLYALIGN_SENSORY_SIGN=1`, '
  '`FLYALIGN_XA_RES=results/vision/rule1`). **Exploratory diagnosis, not a test. No failed test is re-scored: the verdicts of `docs/vision_results.md` '
  'stand.** ' + CHANCE + '\n')
c0 = V['check0']; w(f"**Check 0 (reproduction):** {'passed' if c0['passed'] else 'FAILED'}: the instrumented rerun of `scripts/vision_analyze.py` equals "
  f"`results/vision/results.json` in every value to 4 decimals ({c0['n_differences']} differences).\n")
E2a, E2b, E3a, E3b, E4 = V['E2a'], V['E2b'], V['E3a'], V['E3b'], V['E4']
rows = [('0', 'reproduction of the committed analysis', f"{c0['n_differences']} differences", 'passed' if c0['passed'] else 'FAILED'),
        ('E1', 'per-direction failure pattern', 'tabulated below (F = negative V2 to V8 channel means per cell)', 'tabulation, no reading'),
        ('E2a', 'sign rule mis-applied', '; '.join(f"{n}: {v['neurons']} neurons, {v['outgoing_connections']} outgoing connections, {v['non_positive']} not positive, meta match {all(v['meta_match'].values())}" for n, v in E2a['by_connectome'].items()), E2a['reading']),
        ('E2b', 'downstream sign disagreement makes the failures', f"{E2b['sign_disagreeing_types']} of {E2b['types_in_both']} types disagree in sign; Spearman(D1, F_side) over 6 side cells {f(E2b['spearman_D1_F'])}", E2b['reading']),
        ('E2b variant', 'two-step exposure D2', '; '.join(f"{e['side']} {e['channel']} {e['D2']}" for e in E2b['cells']), 'descriptive'),
        ('E2c', 'the biologically wrong (excitatory) photoreceptor sign', 'needs a model with resting activity; flipped share ' + ', '.join(f"{k} {v}" for k, v in V['E2c']['flipped_share'].items()), V['E2c']['reading']),
        ('E3a', 'dorsal-rim grouping causes the R7/R8 failures', f"committed negative R7/R8 channel means {E3a['committed_negative_R7_R8']}, positive without the split {E3a['turned_positive']}; new negatives {E3a['new_negative_R7_R8']}", E3a['reading'])]
if 'E3_GPU' in V: rows.append(('E3-GPU', 'same, dorsal-rim neurons driven within R7/R8 (GPU)', V['E3_GPU']['summary'], V['E3_GPU']['reading']))
else: rows.append(('E3-GPU', 'conditional GPU run (if E3a supports or does not decide)', f"condition not met (E3a {E3a['reading']}); not run", 'not run'))
rows += [('E3b', 'dorsal-rim-like neurons inside the male R7/R8 channel', '; '.join(f"{k.split('|', 1)[1].replace('|', ' ')} n={v['neurons']} DRA share {v['dra_share']}" for k, v in E3b['groups'].items() if k.startswith('male') and ('unclear' in k or k.endswith('d'))), E3b['reading']),
         ('E4 floor', 'too few active units where comparisons fail', f"Spearman(median active target units, F) {f(E4['floor']['spearman_active_target_F'])}", E4['floor']['reading']),
         ('E4 counts', 'unequal photoreceptor counts make the failures', f"Spearman(abs log driven ratio, F) {f(E4['count_asymmetry']['spearman_a_F'])}", E4['count_asymmetry']['reading']),
         ('E4 undefined', 'dropping constant predictions biases channel means', f"negative channel means turning positive with undefined = 0: {len(E4['undefined']['negative_means_turning_positive'])}", E4['undefined']['reading'])]
if 'E4_GPU' in V: rows.append(('E4-GPU', 'FlyWire left R1-6 subsampled to the male count (GPU)', V['E4_GPU']['summary'], V['E4_GPU']['reading']))
else: rows.append(('E4-GPU', 'conditional GPU run (if count asymmetry supports)', f"condition not met (count asymmetry {E4['count_asymmetry']['reading']}); not run", 'not run'))
w('## Summary: every check and variant\n'); L += table(rows, ['check', 'hypothesis or variant', 'numbers', 'reading (rules fixed in the plan)']); w('')
rows_v = rows
VL = L

# ------------------------------------------------------------------------------------------- Pacheco details
L = PL; w = L.append
LS = json.load(open('results/diag_pacheco/layout_sensitivity.json'))
w('## What the diagnosis says (plain reading of the rules)\n')
sup = [r[0] for r in rows_p if r[3] == 'supports']; ref_ = [r[0] for r in rows_p if r[3].startswith('refutes')]; nd = [r[0] for r in rows_p if r[3] == 'does not decide']
w(f"- Supported: {', '.join(sup) or 'none'}. Refuted: {', '.join(ref_) or 'none'}. Not decided: {', '.join(nd) or 'none'}. No conditional GPU run was due (B4 {P['B4']['reading']}).")
w(f"- **P1 shortfall: consistent with the drive level and with pooling the recorded stimuli; neither is confirmed.** The P1 coefficient falls as the drive rises "
  f"({', '.join(k + ' Hz ' + f(v['P1_r']) for k, v in C1['by_rate'].items())}); the frozen Pacheco plan took the highest rate without guard trips (80 Hz). "
  f"Against each recorded stimulus separately the coefficient is {', '.join(k + ' ' + f(v['r']) for k, v in C3['by_stimulus'].items())}. Several of these values exceed the "
  f"coefficient P1 needed ({P['r_crit_P1_p01']}); that is not a pass: they are post hoc variants, chosen among many.")
w(f"- Not decided: whether a few cell types carry the shortfall (largest single-type change {f(A1['largest_d'])}, below the {0.026} needed), whether unreached neuropils carry it "
  f"(three of the five most influential are the mushroom-body neuropils MB_ML, MB_CA, MB_VL; the rule needed four), and the readout threshold (a 2 Hz readout gives {f(A3['alternatives']['rate_ge_2Hz']['r'])}, but the rule looks at any-spike and rate-weighted readouts).")
w(f"- Refuted: inhibition the model cannot show (only {A4['recorded']['negative_share']:.1%} of classified auditory ROIs respond negatively; adding inhibited neurons lowers the coefficient to {f(A4['model']['r_with_inhibited'])}).")
w(f"- **V1/V2 inversion: none of the planned candidates explains it.** It does not rest on one neuropil (B0), JO outputs are excitatory in both connectomes (B1: negative fraction 0 in every zone and side), "
  f"spike-count noise is about {B2['median_ratio_noise_to_dmod']:.0%} of the model difference (B2), matching the JO input does not remove it (B4: {f(B4['V1_type_matched'])}), and the between-sex recorded distance runs the same wrong way (B5: {f(B5.get('spearman_dmod_between_sex'))}). "
  f"Descriptively, the V1-type coefficient changes sign across pairs of drive rates (B4 grid, {min(B4['grid'].values()):+.3f} to {max(B4['grid'].values()):+.3f}), so at 12 neuropils it is not a stable property of the model.")
w(f"- Baker (D1): refuted as a shared location: Baker classes of both signs sit mostly in AVLP, WED and SAD, whose residuals are positive ({sum(c['dominant_neuropil'] in ('AVLP', 'WED', 'SAD') for c in D1['classes'])} of {len(D1['classes'])} classes), whatever the sign of their model net input "
  f"(net input <= 0: {D1['share_negative_in_positive_residual']:.0%} of {D1['n_negative']}; > 0: {D1['share_positive_in_positive_residual']:.0%} of {D1['n_positive']}). The two failures cannot be told apart by place at this resolution.\n")
w('## Details\n')
w('### A1. Leave-one-type-out (ten largest and five smallest changes)\n')
L += table([(e['group'], e['neurons'], e['driven'], e['mean_rate'], f(e['d'], 4), ', '.join(e['top_neuropils'])) for e in A1['groups'][:10] + A1['groups'][-5:]], ['type', 'neurons', 'driven', 'mean rate (Hz)', 'change in r', 'main neuropils']); w('')
w('### A2. Leave-one-neuropil-out (eight largest changes)\n')
L += table([(x['neuropil'], f(x['d'], 4), x['residual'], 'yes' if x['unreached'] else 'no', x['regions'], x['model_share'], x['mean_hop']) for x in sorted(A2['neuropils'], key=lambda x: -x['d'])[:8]], ['neuropil', 'change in r', 'rank residual', 'unreached', 'recorded ROIs', 'model share', 'mean hop']); w('')
w(f"### A4 and C3. Recorded responses\n\nClassified ROIs in the 36 neuropils: {A4['recorded']['classified']} (unclassified {A4['recorded']['unclassified']}); negative {A4['recorded']['negative']} ({A4['recorded']['negative_share']:.1%}). "
  f"Model: theta {A4['model']['theta']} (from {A4['model']['n_neurons_1_to_2Hz']} neurons at 1 to 2 Hz); {A4['model']['inhibited_added']} inhibited neurons added. "
  f"Spearman of the inhibited input share with the recorded negative share across neuropils: {f(A4['model']['spearman_inhibited_share_vs_recorded_negative_share'])} (descriptive).\n")
L += table([(s, v['regions_total'], f(v['r']), *(f(C3['table_stimulus_by_drive'][s][m]) for m in ('JO-A only', 'JO-B only'))) for s, v in C3['by_stimulus'].items()], ['recorded stimulus', 'responding ROIs', 'r, both zones', 'r, JO-A only', 'r, JO-B only']); w('')
w('### B. Model difference per neuropil\n')
vn = P['V_neuropils']
L += table([(p, B1['s_j'][p], B2['silent_share_q'][p], B2['d_noise'][p], B3['m_j'][p], B3['u_j'][p], B2['d_mod_active_types'][p]['d'], B1['d_mod_without_disagreeing'][p]) for p in vn],
           ['neuropil', 'sign-disagreeing share', 'silent-type share', 'noise floor', 'suspect-type share', 'absent-type share', 'd_mod, types >= 1 Hz', 'd_mod, no disagreeing types']); w('')
w(f"B4 grid of V1-type coefficients (FlyWire rate x male rate): " + '; '.join(f"{k} {f(v)}" for k, v in B4['grid'].items()) + '.\n')
w(f"B5: {B5['flies_female']} female and {B5['flies_male']} male flies, each with one sex; V1-type coefficient within females {f(B5['V1_type_female'])}, within males {f(B5['V1_type_male'])}.\n")
w('### D1. Baker classes\n')
L += table([(c['cls'], c['neurons'], c['active'], f(c['I_root'], 1), c['R'], c['dominant_neuropil'], c['residual']) for c in D1['classes']], ['class', 'FlyWire neurons', 'firing >= 1 Hz', 'model net input', 'recorded R', 'dominant neuropil', 'Pacheco residual']); w('')
w('## Deviations and notes\n')
w(f"- **Recorded file layout.** The file holds three concatenated 61-point traces (pulse, sine, noise) that share timestamps (61 unique of 183). The plan's \"timestamp order\" therefore interleaves them, and "
  f"each window's baseline became the last pre-onset points of the three traces pooled. The frozen rule was applied as written. As a descriptive check (`scripts/diag_pacheco_layout.py`), the baseline taken from each trace's own 10 pre-onset points gives "
  f"a negative share of {LS['negative_share']:.1%} and C3 coefficients {', '.join(k + ' ' + f(v['r']) for k, v in LS['C3'].items())} (span {LS['C3_span']}); no reading changes.")
w('- A4: the inhibited input share h is computed over all FlyWire neurons (the plan does not restrict it).')
w('- Check 0 ran `scripts/pa_analyze.py` unchanged; it also wrote `results/diag_pacheco/repro/results.json`.')
w('- Baker statistics were not recomputed; only the `I_root` and `R` values of `results/baker/results.json` were used.\n')
Path('docs/diag_pacheco_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')

# ------------------------------------------------------------------------------------------- Vision details
L = VL; w = L.append
sup = [r[0] for r in rows_v if r[3] == 'supports']; ref_ = [r[0] for r in rows_v if r[3].startswith('refutes')]; nd = [r[0] for r in rows_v if r[3] == 'does not decide']
w('## What the diagnosis says (plain reading of the rules)\n')
w(f"- Supported: {', '.join(sup) or 'none'}. Refuted: {', '.join(ref_) or 'none'}. Not decided: {', '.join(nd) or 'none'}. No conditional GPU run was due (E3a {E3a['reading']}; count asymmetry {E4['count_asymmetry']['reading']}).")
fc = {k: v for k, v in V['F_cell'].items() if v > 0}
w(f"- Where the failures sit (E1): negative channel means occur in {', '.join(f"{k.replace(' | ', ', ')} ({v})" for k, v in fc.items())}; male right -> FlyWire right has none. "
  "Most are in the two left directions, and most of those in male left -> FlyWire left through R7 and R8.")
w(f"- **No planned candidate explains them.** The sign rule was applied as intended in both connectomes (E2a); sign disagreement downstream (mainly Dm9 and Lai) does not track the failures (E2b, {f(E2b['spearman_D1_F'])}); "
  f"the dorsal-rim grouping changes {E3a['turned_positive']} of {E3a['committed_negative_R7_R8']} negative R7/R8 means (E3a), and the male's unlabelled R7/R8 send almost nothing to dorsal-rim types (E3b); "
  f"photoreceptor count ratios do not track the failures (E4, {f(E4['count_asymmetry']['spearman_a_F'])}); undefined scores change no sign.")
w(f"- Closest to a cause, but **not decided** by the rule: the floor. The cells with two or more failures all have fewer active target units than the median cell ({E4['median_active_target_all']}); "
  f"male left -> FlyWire left R8 and R7 have medians of 2 and 5 active units in FlyWire left; but the Spearman coefficient over the 12 cells is {f(E4['floor']['spearman_active_target_F'])}, short of the -0.5 the rule needs.")
w('- Whether the biologically wrong (excitatory) photoreceptor sign is the cause cannot be decided in this model (E2c): it has no resting activity, so inhibitory drive gives no response; a test needs a model change and its own plan.\n')
w('## Details\n')
w('### E1 and E4. Per cell\n')
cellrows = []
for e, x in zip(V['E1'], E4['cells']):
    cellrows.append((e['direction'], e['channel'], e['F_cell'], ' '.join(f"{k} {v:+.3f}" for k, v in e['per_channel'].items()), x['driven_source'], x['driven_target'], x['median_active_source'], x['median_active_target'], x['silent_unit_share_target'],
                     ', '.join(f'{k} {v}' for k, v in e['undefined'].items()) or 'none'))
L += table(cellrows, ['direction', 'channel', 'F', 'V2 to V8 channel means', 'driven, source', 'driven, target', 'median active units, source', 'median active units, target', 'target units silent on all', 'undefined scores (of 28)']); w('')
w('### E2b. Downstream sign disagreement per side and channel\n')
L += table([(e['side'], e['channel'], e['F_side'], e['D1'], e['D2'], e['share_on_types_not_in_both'], ', '.join(f'{t} {v}' for t, v in e['top_disagreeing_targets'])) for e in E2b['cells']], ['side', 'channel', 'F (both directions)', 'D1', 'D2', 'share on types not in both', 'largest disagreeing targets']); w('')
w(f"Types present in both connectomes: {E2b['types_in_both']}; with opposite majority output sign: {E2b['sign_disagreeing_types']}.\n")
w('### E3. Dorsal rim\n')
L += table([(x['direction'], x['comparison'], x['channel'], x['committed'], x['no_split']) for x in E3a['sign_changes']], ['direction', 'comparison', 'channel', 'committed mean', 'without split']); w('')
L += table([(k.replace('|', ' '), v['neurons'], v['dra_share']) for k, v in E3b['groups'].items()], ['group', 'neurons', 'share of output onto DRA types']); w('')
w('## Deviations and notes\n')
w('- `scripts/diag_vision.py` first failed on a variable-name clash after check 0 (a boolean reused the name of the reference results); fixed in 157ee99 without changing any computation, then rerun.')
w('- E3b compares R7_unclear with R7d and R8_unclear with R8d (the plan says "R7d/R8d").')
w('- E3a uses the existing no-split analysis (`results/repro/cluster_a/vis_nodra.json`); no simulation drove the dorsal-rim neurons.\n')
Path('docs/diag_vision_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('written docs/diag_pacheco_results.md, docs/diag_vision_results.md')
