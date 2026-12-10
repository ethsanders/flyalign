"""Writes docs/baker_inhibition_results.md from results/baker_inhib/ (docs/analysis_plan_baker_inhibition.md).
  python -I scripts/bi_report.py"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; O = ROOT / 'results/baker_inhib'
A = json.load(open(O / 'analysis.json')); CT = json.load(open(O / 'controls.json')); PA = json.load(open(ROOT / 'results/pacheco/results.json'))
pac = {c: json.load(open(O / f'pacheco_{c}/results.json')) for c in ('hubs_remove', 'hubs_flip', 'control_remove') if (O / f'pacheco_{c}/results.json').exists()}
f = lambda x: 'n/a' if x is None else f'{x:+.3f}'
L = []; w = L.append; C = A['conditions']; r80 = lambda c: C[c]['by_rate']['80.0']
w('# Does inhibition from three hub GABAergic types produce the inverted Baker ranking in the model? Results\n')
w('Plan: `docs/analysis_plan_baker_inhibition.md` (frozen in commit ba74487 before any simulation). Written by `scripts/bi_report.py` from `results/baker_inhib/analysis.json` '
  '(`scripts/bi_analyze.py`), the simulations of `scripts/bi_run.py` (`results/baker_inhib/sim_*`), `results/baker_inhib/controls.json` and `results/baker_inhib/pacheco_*`.\n')
w('**Scope.** The three types (CB3911, AN_multi_33, CB3882) were chosen after seeing the exploratory diagnosis, which used the recordings. This tests the **model\'s** mechanism only. '
  'It cannot say whether these neurons are inhibitory in real flies. **No failed test is re-scored:** P1, P2, S1 and S2 of `docs/baker_results.md` and the Pacheco verdicts stand. Every p value below is descriptive.\n')
g = A['gate']; w(f"## Gate\n\nThe `baseline` rerun reproduces the scored run `results/pacheco/sim/counts_flywire.npz` exactly: **{g['identical']}** (differing entries: {g['differing_entries']}).\n")
w('## Control types (chosen by rule before any modified run)\n')
ec = CT['eligibility_counts']
w(f"Of {ec['types']} FlyWire cell types, {ec['gaba_majority']} are GABAergic by majority, {ec['active']} are active in the scored 80 Hz run, {ec['gaba_and_active']} are both, and {ec['gaba_active_not_onto_baker']} of those make no synapse onto the 293 mapped Baker neurons. "
  f"So the frozen rule yields **{len(CT['controls'])} control types for 3 hubs**:\n")
w('| hub | out synapses | rate (Hz) | hop | control | out synapses | rate (Hz) | hop |\n|---|---|---|---|---|---|---|---|')
for p in CT['pairs']:
    h, c = p['hub'], p['control']
    w(f"| {h['type']} | {h['out_synapses']} | {h['mean_rate_hz']:.1f} | {h['hop_min']} | " + ('none left (rule exhausted)' + ' | | | |' if c is None else f"{c['type']} | {c['out_synapses']} | {c['mean_rate_hz']:.1f} | {c['hop_min']} |"))
w('\nThe control is therefore weaker than planned: two types rather than three, and both are nearly silent in the scored run (0.5 Hz, against 12 to 56 Hz for the hubs). A small control effect (d_C) is expected from this alone, and it makes the specificity condition d_C < d_H / 2 easier to meet. This is a limit of the result, stated here, not a change of rule.\n')
w('## Outcomes (labels fixed in the plan)\n')
op, of = A['outcome_primary'], A['outcome_flip_variant']
w('| condition | change | guard trips at 80 Hz | rho (net input, 80 Hz) [95 % CI] | one-sided p (P1 style, descriptive) | change from rho0 | outcome |\n|---|---|---|---|---|---|---|')
w(f"| scored run | none | 0 | {f(A['rho0'])} | (P1: did not hold) | | |")
for c, lab in (('baseline', 'gate'), ('hubs_remove', op['label'] + ' (primary)'), ('hubs_flip', of['label'] + ' (variant ii)'), ('control_remove', 'control (i)')):
    b = r80(c); ch = C[c]['change']
    w(f"| {c} | {ch['mode']} {', '.join(ch['types']) or '-'} ({ch['neurons']} neurons, {ch['synapses_changed']} synapses) | {b['guard_trips']} | {f(b['rho']['rho'])} [{f(b['rho']['ci95'][0])}, {f(b['rho']['ci95'][1])}] | {b['p_one_sided_P1_style']:.3g} | {f(b['rho']['rho'] - A['rho0'])} | {lab} |")
w(f"\nPrimary: d_H = {f(op['d_H'])}, d_C = {f(op['d_C'])} -> **{op['label']}**. Flip variant: d = {f(of['d_H'])} -> **{of['label']}** (secondary). First-order estimate for hub removal (diagnosis, rates fixed): {f(A['first_order_hubs_remove'])}.\n")
import scipy.sparse as sp
_b, _c = sp.load_npz(O / 'sim_baseline/counts_flywire.npz'), sp.load_npz(O / 'sim_control_remove/counts_flywire.npz'); _nd = int((_b != _c).nnz)
w(f"**About the control.** The FlyWire spike counts of `control_remove` differ from `baseline` in {_nd} entries (all neurons, all rates, all trials)" + (': the lesion of the two control types changed nothing in the network, so d_C = 0 is guaranteed and the specificity condition is met trivially. The control shows that the shift is not a by-product of the procedure; it does not show that removing a comparably *active* GABAergic input would leave the ranking alone. With the primary label PARTIAL, the result is: in the full model, removing the three hubs moves rho from -0.677 to near zero but not to zero or above; making them excitatory (flip, secondary) takes it just above zero.\n' if _nd == 0 else '.\n'))
w('## Secondary (descriptive)\n')
w('| condition | rate | guard trips | rho net input | rho new rates, unmodified connectome | rho class rate | classes below 1 Hz | zero-input classes | mean spikes per trial | mean active neurons |\n|---|---|---|---|---|---|---|---|---|---|')
for c in C:
    for rt, b in C[c]['by_rate'].items():
        w(f"| {c} | {float(rt):g} Hz | {b['guard_trips']} | {f(b['rho']['rho'])} | {f(b['rho_unmodified_connectome']['rho'])} | {f(b['rate_rho']['rho'])} | {b['classes_below_1Hz']} | {b['zero_input_classes']} | {sum(b['spikes']) / len(b['spikes']):.0f} | {sum(b['active']) / len(b['active']):.0f} |")
w('\nPer class at 80 Hz (net input in synapses x Hz / mean rate in Hz):\n')
names = list(r80('baseline')['per_class'])
w('| class | ' + ' | '.join(C) + ' |\n|---|' + '---|' * len(C))
for n in names: w(f'| {n} | ' + ' | '.join(f"{r80(c)['per_class'][n]['I']:.1f} / {r80(c)['per_class'][n]['rate']:.2f}" for c in C) + ' |')
w('\n## Pacheco, descriptive only (no test, no verdict)\n')
w('The Pacheco recordings played no role in choosing the types. `scripts/pa_analyze.py`, unchanged, on each condition (FlyWire and male CNS with the same types changed):\n')
w('| condition | rate used | P1 | V1 |\n|---|---|---|---|')
w(f"| committed | {PA['rate_used']} Hz | {f(PA['tests']['P1']['r'])} | {f(PA['tests']['V1']['r'])} |")
for c, p in pac.items():
    if p.get('testable') is False: w(f'| {c} | none (every rate trips the guard) | n/a | n/a |'); continue
    w(f"| {c} | {p['rate_used']} Hz | {f(p['tests']['P1']['r'])} | {f(p['tests']['V1']['r'])} |")
mm = {c: json.load(open(O / f'sim_{c}/meta_male.json'))['change'] for c in pac}
w('\nMale CNS neurons changed (by FlyWire type name): ' + '; '.join(f"{c}: {v['neurons']} ({v['per_type']})" for c, v in mm.items()) + '.\n')
w('## Deviations from the plan\n')
w(f"- Control (i): the frozen eligibility rule leaves only {len(CT['controls'])} eligible types, so CB3882 has no control and `control_remove` removes {len(CT['controls'])} types ({', '.join(CT['controls'])}). The rule was applied as written, not relaxed.")
w('- `cluster/job_bakerinhib.sh` was added to run the two stages; the results folder is `results/baker_inhib/` as named in the plan.')
(ROOT / 'docs/baker_inhibition_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8'); print('written docs/baker_inhibition_results.md')
