"""Results document of the stimulation study across animals (docs/analysis_plan_xstim.md).  Reads results/xstim/results.json
(written by scripts/xs_analyze.py, which applies X1 to X3 as in the plan) and writes docs/xstim_results.md."""
import json
from pathlib import Path

R = json.load(open('results/xstim/results.json'))['pairs']; CONTROLS = ('places', 'target', 'permuted'); CONDS = ('wiring',) + CONTROLS + ('oracle',)
NAME = dict(wiring='**wiring-chosen**', places='control: wrong places', target='control: wrong target', permuted='control: wrong wiring', oracle='oracle (uses the stimulated animal)')
nm = lambda s: s.replace('flywire', 'FlyWire').replace('_', ' ')
lab = lambda r: f"{nm(r['source'])} -> {nm(r['target'])} ({nm(r['target'])} stimulated)"
f3 = lambda x: f'{x:.3f}'; fp = lambda p: f'{p:.1g}' if p >= 1e-3 else f'{p:.0e}'; yn = lambda b: 'held' if b else 'FAILED'
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
cmp_ = lambda e: f"{e['median_difference']:+.3f} ({e['n_better']} / {e['n_worse']}, p = {fp(e['wilcoxon_p'])})"
n1, n2, n3 = (sum(r[k] for r in R) for k in ('X1', 'X2', 'X3')); L = []; w = L.append
w('# Stimulation across animals: results\n')
w('Plan: `docs/analysis_plan_xstim.md` (frozen before any stimulation was simulated across animals). Written by `scripts/xs_report.py` from `results/xstim/results.json`. '
  'The stimulated animal receives the same sensory stimulus as in the unstimulated runs plus a constant drive on up to 20 cell-type groups; the drive is chosen from the source animal\'s response and the two wiring diagrams. '
  'Outcome: correlation with the source animal\'s response across units. Primary outcome on units that receive no drive in any condition.\n')
w(f"**Outcome, primary (unstimulated units), of {len(R)} directions: X1 (wiring-chosen stimulation improves on none) held in {n1}; X2 (it beats all three controls) held in {n2}; X3 (no control improves on none) held in {n3}.**\n")
for oname, title in (('unstimulated_units', 'Primary outcome: units that are not stimulated in any condition'), ('all_units', 'Secondary outcome: all analysed units')):
    w(f'## {title}\n')
    rows = []
    for r in R:
        o = r['outcomes'][oname]; m = o['medians']
        rows.append([lab(r), o['n_test_stimuli'], o['median_units_kept'], f3(m['ceiling']), f3(m['no_stimulation'])] + [f3(m[c]) for c in CONDS])
    w(table(['direction', 'stimuli', 'units (median)', 'ceiling', 'no stimulation'] + [NAME[c] for c in CONDS], rows) + '\n')
    w('Change against no stimulation, median (improved / worsened, p):\n')
    w(table(['direction'] + [NAME[c] for c in CONDS], [[lab(r)] + [cmp_(r['outcomes'][oname]['versus_no_stimulation'][c]) for c in CONDS] for r in R]) + '\n')
    w('Wiring-chosen minus each control, median (better / worse, p):\n')
    w(table(['direction'] + [NAME[c] for c in CONTROLS], [[lab(r)] + [cmp_(r['outcomes'][oname]['wiring_versus_control'][c]) for c in CONTROLS] for r in R]) + '\n')
w('## Verdicts per direction (primary outcome)\n')
w(table(['direction', 'X1', 'X2', 'X3'], [[lab(r), yn(r['X1']), yn(r['X2']), yn(r['X3'])] for r in R]) + '\n')
w('## Dose\n')
w('Dose chosen per test fold by the rule of the plan (highest median outcome on 12 fitting-fold stimuli), primary outcome:\n')
w(table(['direction', 'wiring-chosen, folds 0 to 4', 'oracle, folds 0 to 4'], [[lab(r), ', '.join(f"{v['wiring']:g}" for v in r['outcomes']['unstimulated_units']['dose_per_fold'].values()),
                                                                              ', '.join(f"{v['oracle']:g}" for v in r['outcomes']['unstimulated_units']['dose_per_fold'].values())] for r in R]) + '\n')
w('Median outcome at each dose over all stimuli (descriptive; this includes test stimuli and played no part in choosing the dose):\n')
w(table(['direction', 'condition', '0.25', '0.5', '1', '2'], [[lab(r), NAME[c]] + [f3(r['outcomes']['unstimulated_units']['dose_response_descriptive'][c][d]) for d in ('0.25', '0.5', '1', '2')] for r in R for c in ('wiring', 'oracle')]) + '\n')
w('## Cost and guard\n')
w(table(['direction', 'neurons stimulated (median, wiring-chosen, dose 1)', 'summed absolute drive, mV of g per s', 'stimuli tripping the guard, by run (only runs with any)'],
        [[lab(r), r['cost_at_dose_1']['wiring']['median_neurons'], r['cost_at_dose_1']['wiring']['median_abs_drive_mV_per_s'], ', '.join(f'{k}: {v}' for k, v in r['guard_tripped'].items() if v) or 'none'] for r in R]) + '\n')
w('## Reading the two outcomes together\n')
pu = [r['outcomes']['unstimulated_units'] for r in R]; au = [r['outcomes']['all_units'] for r in R]
w(f"- On all units the wiring-chosen stimulation raises agreement in every direction (medians {min(o['medians']['no_stimulation'] for o in au):.3f} to {max(o['medians']['no_stimulation'] for o in au):.3f} without, "
  f"{min(o['medians']['wiring'] for o in au):.3f} to {max(o['medians']['wiring'] for o in au):.3f} with). On the units that receive no drive it does not "
  f"(median change {min(o['versus_no_stimulation']['wiring']['median_difference'] for o in pu):+.4f} to {max(o['versus_no_stimulation']['wiring']['median_difference'] for o in pu):+.4f}), and neither does the oracle "
  f"({min(o['versus_no_stimulation']['oracle']['median_difference'] for o in pu):+.4f} to {max(o['versus_no_stimulation']['oracle']['median_difference'] for o in pu):+.4f}). "
  'As fixed in the plan, a gain that appears only on all units is a gain on the stimulated cells themselves: the drive moves the cells it is applied to and the change does not travel on to the rest in a way that helps.')
w(f"- On all units the \"wrong wiring\" control gains almost as much as the wiring-chosen pattern (wiring-chosen ahead by {min(o['wiring_versus_control']['permuted']['median_difference'] for o in au):.3f} to {max(o['wiring_versus_control']['permuted']['median_difference'] for o in au):.3f}). "
  'Both push the units with the largest wanted change towards the target; knowing the wiring adds little to that. The "wrong places" control lowers agreement and the "wrong target" control leaves it unchanged, so what matters on all units is driving the right cells towards the right target, not the wiring-derived prediction.')
w(f"- The primary outcome is undefined for many stimuli ({min(o['n_excluded'] for o in pu)} to {max(o['n_excluded'] for o in pu)} excluded per direction, against {min(o['n_excluded'] for o in au)} to {max(o['n_excluded'] for o in au)} on all units): "
  'once the up to 100 units stimulated in any condition are removed, the remaining units are silent in at least one trial for those stimuli and a correlation cannot be computed. Without the stimulated units the two animals agree much less to begin with '
  f"({min(o['medians']['no_stimulation'] for o in pu):.3f} to {max(o['medians']['no_stimulation'] for o in pu):.3f}), which says that the agreement measured on all units is carried by a small number of strongly responding units. "
  'This property of the metric was not anticipated in the plan.\n')
w('## What this does and does not show\n')
w('- The actuator adds current to every non-sensory neuron of a cell type at once; no experiment can do that today. Both animals run in one neuron model.')
w('- The oracle is a reference, not an upper bound: it uses the same crude conversion from wanted rate to drive.')
w('- A "same wiring" control is degenerate in this design (zero wanted change, nothing stimulated) and was not run, as the plan states.\n')
w('## Deviations from the plan\n')
w('- None.')
Path('docs/xstim_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print(f'X1 held in {n1} of {len(R)} | X2 in {n2} | X3 in {n3}')
