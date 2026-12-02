"""Results document for docs/analysis_plan_pacheco.md.  Reads results/pacheco/results.json only; writes docs/pacheco_results.md."""
import json
from pathlib import Path

R = json.load(open('results/pacheco/results.json'))
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
fp = lambda p: f'{p:.2g}'; nn = lambda x, f='{:.3f}': 'n/a' if x is None else f.format(x)
L = ['# The model against recorded auditory activity by neuropil (Pacheco et al. 2021): results\n',
     'Plan: `docs/analysis_plan_pacheco.md` (frozen before the simulation and the analysis). Written by `scripts/pa_report.py` from `results/pacheco/results.json`. '
     'This is a check of the model, not a test of the claim: no recorded fly has wiring.\n',
     'Guard trips per rate (trials, FlyWire / male): ' + '; '.join(f"{r:g} Hz: {R['trials_tripping_guard'][str(r)]['flywire']} / {R['trials_tripping_guard'][str(r)]['male']}" for r in R['rates']) + '.\n']
if not R['testable']:
    L.append('**Outcome: not testable. Every rate trips the ignition guard in at least one animal; nothing was analysed.**\n')
else:
    T, V, M = R['tests'], R['verdicts'], R['model']; e = lambda k: f"{nn(T[k]['r'], '{:+.3f}')} (one-sided p = {'n/a' if T[k]['p_one_sided'] is None else fp(T[k]['p_one_sided'])}, n = {T[k]['n']})"
    yn = lambda b: 'held' if b else 'did not hold'
    L += [f"Rate used, by the plan's rule: **{R['rate_used']:g} Hz**. Stimulated neurons (zone: left, right): " + '; '.join(f"{b}: " + ', '.join(f'{z} {v[0]}, {v[1]}' for z, v in d.items()) for b, d in R['driven'].items())
          + f". Neurons firing at 1 Hz or more: FlyWire {M['flywire_neurons_active']:,} of {M['flywire_neurons']:,}; male {M['male_neurons_active']:,} of {M['male_neurons']:,}. "
          f"{R['n_neuropils']} neuropils compared; left out (tracts, no FlyWire neuropil): {', '.join(R['neuropils_unmatched'])}.\n",
          '## Verdicts\n',
          table(['', 'question', 'statistic', 'outcome'], [
              ['P1', 'the model puts sound-driven activity where it was recorded (partial Spearman, controlling for neuropil size; needs p < 0.01)', e('P1'), f"**{yn(V['P1'])}**"],
              ['P2', 'the simulation adds to anatomy (also controlling for weight within two synaptic steps; needs p < 0.05; no expectation)', e('P2'), f"**{yn(V['P2'])}**"],
              ['V1', 'model difference between the connectomes follows recorded variability between flies (Spearman; needs p < 0.05)', e('V1'), f"**{yn(V['V1'])}**"],
              ['V2', 'the same beyond distance from the periphery and regions per fly (partial; needs p < 0.05)', e('V2'), f"**{yn(V['V2'])}**"]]) + '\n',
          'Reported next to them, as planned: anatomy alone against recorded "where", controlling for size: ' + e('anatomy_alone') + '; P1 with the stimulated neurons excluded: ' + e('P1_stimulated_neurons_excluded')
          + '; recorded "where" against model "where" without any control: ' + e('raw_spearman_where') + '; recorded variability against hop distance: ' + e('variability_vs_hop')
          + '; model difference against hop distance: ' + e('model_difference_vs_hop') + '.\n',
          '## By the plan\n',
          ('- P1 held: in this stimulus regime the model\'s activity lands where auditory activity was recorded, beyond what neuropil size explains. A check of the model, with the limits below.' if V['P1'] else
           '- **P1 did not hold: at neuropil level the model\'s placement of sound-driven activity is not supported by these recordings. That limits how far the simulated result can be read as being about brains.**'),
          ('- P2 held: the simulation adds to counting synaptic steps.' if V['P2'] else '- P2 did not hold: at this resolution the simulation is not shown to add to counting synaptic steps.'),
          ('- V2 held: suggestive, and no more than that.' if V['V2'] else '- V2 did not hold: uninformative at this number of neuropils.') + (' V1 held, which by itself shows little (both quantities grow with distance from the periphery).' if V['V1'] else ' V1 did not hold either.'),
          '- The claim\'s wording does not change: it is about simulations.\n',
          '## Per neuropil\n',
          table(['neuropil', 'recorded auditory regions', 'model: share of weight on active neurons', 'anatomy: share within two steps', 'mean hop distance', 'flies with five or more regions', 'recorded variability between flies', 'model difference FlyWire vs male', 'cell types'],
                [[r['neuropil'], r['regions'], f"{r['model_share']:.3f}", f"{r['anatomy_share']:.3f}", f"{r['mean_hop']:.2f}", r['flies'], nn(r['recorded_variability']), nn(r['model_difference']), r['types']] for r in sorted(R['table'], key=lambda r: -r['regions'])]) + '\n']
L += ['## Limits\n', '- The recorded regions are only those the authors classed as auditory; how many regions were examined per neuropil is not in the file, so the recorded count depends on neuropil size and on which flies covered it.',
      '- Each fly was imaged over a quarter of the brain. Calcium in neuropil is not spike rate. One model stimulus stands for three recorded ones.',
      '- The recorded counts per neuropil had been seen before the plan was written; the model side had not been computed.',
      '- Male neurons are placed in neuropils by FlyWire\'s placement of their cell type.', '\n## Deviations from the plan\n', '- None.']
Path('docs/pacheco_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('testable', R['testable'], '|', R.get('verdicts'), '|', {k: (v['r'], v['p_one_sided'], v['n']) for k, v in R.get('tests', {}).items()})
