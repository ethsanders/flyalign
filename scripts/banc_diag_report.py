"""Writes docs/banc_diagnosis.md from results/banc_diag/diag.json (scripts/banc_diag.py).  Exploratory; no verdicts."""
import json
from pathlib import Path

d = json.load(open('results/banc_diag/diag.json')); I = d['instances']; A = d['assembly']; S = d['side_asymmetry']; T = d['assembly_types_vs_flywire']; R = d['reduction_by_state']
f = lambda v: 'n/a' if v is None else f'{v:.3f}'
q3 = lambda v: f'{v[1]:.3f} (IQR {v[0]:.3f} to {v[2]:.3f})'
L = []; w = L.append
w('# Why BANC\'s right side is poorly described by its own reduction: a diagnosis (exploratory)')
w('')
w('Written by `scripts/banc_diag_report.py` from `results/banc_diag/diag.json` (`scripts/banc_diag.py`). Exploratory: '
  'no plan was frozen for it, it makes no prediction and gives no verdict. It uses the existing simulations of '
  '`results/threeanimal2` (sign rule, one calibration scalar per animal) and the per-stimulus scores of stream A2 '
  '(`results/revision2_stats/explicit_banc_*.npz`); no new simulation was run.')
w('')
w('**Outcome. The cause found is a dynamical state of the simulated BANC network, not a documented data error. '
  'No new test of BANC was planned or run.** Details and reasoning below.')
w('')
w('## 1. BANC switches into a second activity state')
w('')
w(f'A trial is called "on" when more than {d["on_threshold_active_neurons"]} neurons are active. In BANC the number of active neurons '
  'has a gap: trials have either a few hundred active neurons or about 2,000 to 3,000. The "assembly" of an instance is '
  'the set of neurons active in more than 80 % of its on trials and fewer than 5 % of its off trials.')
w('')
w('| instance | on trials (of 312) | stimuli on in both trials | stimuli on in one trial only | assembly size |')
w('|---|---|---|---|---|')
for k, v in I.items():
    w(f'| {k.replace("_", " ")} | {v["on_trials"]} | {v["stimuli_on_both"]} | {v["stimuli_on_one"]} | {v["assembly_size"]} |')
w('')
w('Histogram of active neurons per trial (bins ' + ', '.join(str(e) for e in I['banc_left']['histogram_edges']) + '):')
w('')
for k, v in I.items():
    w(f'- {k.replace("_", " ")}: {v["active_histogram"]}')
w('')
w('Stimuli that switch on in one trial and not the other show the switch is stochastic near a threshold (a bistable '
  'regime). No trial in these files tripped the ignition guard of the plans, so the state was not excluded. FlyWire never '
  'enters such a state in this library; the male CNS has a smaller one (about 450 neurons) in fewer trials.')
w('')
w('## 2. The reduction fails on the on trials, and only there')
w('')
w('Median score per stimulus, split by how many of the two BANC trials of that stimulus were on (BANC as target, or '
  'as source):')
w('')
w('| direction | predictor | off in both | on in one | on in both |')
w('|---|---|---|---|---|')
for k, v in R.items():
    dr, pr = k.split('/score/')
    cells = [f'{f(v[f"banc_on_in_{j}_trials"]["median"])} (n {v[f"banc_on_in_{j}_trials"]["n"]})' for j in (0, 1, 2)]
    w(f'| {dr.replace("__", " -> ").replace("_", " ")} | {pr} | ' + ' | '.join(cells) + ' |')
w('')
w('With BANC as target, the reduction (within target, and across) and W-diff score about as well on off trials as in '
  'the FlyWire and male pair, and poorly on on trials. BANC right has more on trials than BANC left, which is why its '
  'own-reduction median (0.538 and 0.5439 in part 3 of `docs/revision2_stats_results.md`) is low. With BANC as source '
  'the reduction is barely affected, because it uses only the nominal input and the target wiring. The reduction is a '
  'feed-forward, three-step threshold-linear map; a self-sustained recurrent state is outside what it can describe.')
w('')
w('## 3. What the assembly is')
w('')
b = A['both']
w(f'Neurons in the assembly of both BANC instances: {b["n"]} (left instance {A["left"]["n"]}, right instance {A["right"]["n"]}).')
w('')
w(f'- Region: {b["region"]} (BANC base rate: {b["region_base_rate"]}).')
w(f'- Super class: {b["super_class"]}.')
w(f'- Cell class: {b["cell_class"]}.')
w(f'- Side: {b["side"]}. The assembly is bilateral and balanced; it is largely the same set of neurons whichever side is stimulated.')
w(f'- Cell type source: {b["type_source"]}. Reached by the sign rule: {b["sign_rule_reached"]}; sign changed by the rule: {b["sign_changed_by_rule"]}; excitatory under the rule: {b["excitatory_now"]}.')
w(f'- Most frequent types: {b["top_types"]}.')
w(f'- Share of a member\'s excitatory input that comes from the assembly: {q3(b["share_of_excitatory_input_from_assembly"])}.')
w(f'- Total input per member (scaled synapses): {q3(b["total_input_scaled_synapses"])}; all BANC neurons {q3(b["total_input_scaled_all_neurons"])}.')
w('')
w('It is mainly the central complex (its ring and fan-shaped body types: Delta7, EPG, PEN, PEG, hDelta, PFR, ...) and '
  'descending neurons, a strongly recurrent circuit.')
w('')
w(f'Whole cell types with at least one neuron in the assembly ({T["n_types"]} types; some, such as LC12 and Li17, have only a few of their neurons in it), compared with the same types in FlyWire (after the single calibration scalar, which sets the median over all shared types to 1): '
  f'scaled input per neuron BANC/FlyWire {q3(T["input_ratio_banc_over_flywire"])}; excitatory share of input BANC {q3(T["excitatory_share_banc"])}, '
  f'FlyWire {q3(T["excitatory_share_flywire"])}. Neurons of these types: BANC {T["neurons_banc"]} (left {T["banc_left_right"][0]}, right {T["banc_left_right"][1]}), '
  f'FlyWire {T["neurons_flywire"]}.')
w('')
w('| type | neurons BANC | neurons FlyWire | mean input BANC | mean input FlyWire | excitatory share BANC | FlyWire |')
w('|---|---|---|---|---|---|---|')
for t, v in T['top'].items():
    w(f'| {t} | {v["n"]} | {v["n_fw"]} | {v["mean_input"]:.0f} | {v["mean_input_fw"]:.0f} | {v["exc_share"]:.3f} | {v["exc_share_fw"]:.3f} |')
w('')
w('## 4. The candidate causes the brief named, checked')
w('')
sb = S['banc']
w('| candidate | what the data show | a documented data issue that explains the poor fit? |')
w('|---|---|---|')
w(f'| Side asymmetry in BANC | BANC has {sb["neurons"][0]:,} neurons labelled left and {sb["neurons"][1]:,} right; central brain {sb["by_region_neurons"]["central_brain"][0]:,} / {sb["by_region_neurons"]["central_brain"][1]:,}, optic lobes {sb["by_region_neurons"]["optic_lobe"][0]:,} / {sb["by_region_neurons"]["optic_lobe"][1]:,}. Input synapses left / right {sb["input_synapses_scaled"][0]:,} / {sb["input_synapses_scaled"][1]:,}. Per bilateral type, mean input right/left {q3(sb["mean_input_ratio_right_over_left"])}, spread of log2 ratio {sb["log2_ratio_sd"]} (FlyWire {q3(S["flywire"]["mean_input_ratio_right_over_left"])}, {S["flywire"]["log2_ratio_sd"]}; male {q3(S["male"]["mean_input_ratio_right_over_left"])}, {S["male"]["log2_ratio_sd"]}). | The optic-lobe asymmetry is real and documented (incomplete optic lobes), but the assembly is central and balanced between sides; no link from the optic lobes to the switch was shown. Not established as the cause. |')
w(f'| Typing and side labels | {b["type_source"]["flywire_matched"] if "flywire_matched" in b["type_source"] else 0} of {b["n"]} assembly neurons carry a FlyWire-matched type; the assembly is balanced between sides. | No. |')
w(f'| Calibration | One scalar (2.0857); the per-type ratio it summarises is wide (IQR 1.44 to 2.98, `docs/analysis_plan_threeanimal2.md`). The assembly types receive more input than in FlyWire after scaling (median ratio {T["input_ratio_banc_over_flywire"][1]:.3f}). | A known property of the one-scalar rule, not a data error. Changing it now (per-type or circuit-specific scaling, a lower scalar) would be chosen because it removes the state that hurts the result. |')
w(f'| Sign rule | {b["sign_rule_reached"]} of {b["n"]} assembly neurons are reached by the rule; it changed {b["sign_changed_by_rule"]}. Rule reach, share of output synapses left / right: {sb["sign_rule_reach_share_of_output"]}; changed: {sb["sign_changed_share_of_output"]}. | No: the assembly takes FlyWire\'s signs almost everywhere. |')
w('| Channel coverage on the right | Driven neurons per channel differ between BANC\'s sides (e.g. JO-B 159 left, 258 right; BM_InOm 456, 645; TPMN2 38, 11; BM_vOcci_vPoOr 155, 35; `results/threeanimal2/meta_banc_*.json`). | Annotation asymmetry, documented. It may set how often the switch is triggered from each side, but the failure itself is the on state, which occurs from both sides. Not a fixable cause of the poor fit. |')
w('')
w('## 5. Reading')
w('')
w('- BANC\'s right side is poorly described by its own reduction because in most of its trials a bilateral, central-complex-centred '
  'assembly switches into a self-sustained state; on off trials the reduction describes BANC (both sides) about as well as the other brains.')
w('- This is a property of the simulated network under the harmonisation used (FlyWire signs, one calibration scalar), not a documented '
  'error in BANC\'s data. The side asymmetries found (optic-lobe neurons, sensory annotation) are real but were not shown to cause it.')
w('- No principled, outcome-independent preprocessing rule follows from this. Every remedy in view (dropping on trials, removing or '
  'rescaling the central complex, per-type calibration, a stricter guard that counts the on state as ignition) would be chosen after '
  'seeing that this state is what makes BANC fail, and several of them would remove wiring differences the test is meant to probe. '
  'So, by the brief, no new BANC test was frozen or run, and the negative result on BANC stands as reported.')
w('- What the paper can add (wording for the coordinator): BANC\'s partial result coincides with a bistable recurrent state of the '
  'central complex in the simulated BANC brain, which the feed-forward reduction cannot describe; off that state the reduction '
  'describes BANC as well as the other brains. This is descriptive and post hoc.')
w('- A fair future test would need the regime criterion (for example, "no bistable assembly in any instance") written into a '
  'pilot rule for all connectomes before any translation is computed. That can no longer be done blind for this library.')
w('')
w('## Limits')
w('')
w('- The on threshold (1000 active neurons) and the assembly criterion (80 % / 5 %) were chosen after looking at the histograms; '
  'in BANC left almost no trial falls between 600 and 1500 active neurons; in BANC right about one trial in ten falls between 800 and 2000, so the split there is less sharp.')
w('- Exploratory: no correction for the number of looks. The scores split by state come from the existing fits; nothing was refitted.')
Path('docs/banc_diagnosis.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('wrote docs/banc_diagnosis.md')
