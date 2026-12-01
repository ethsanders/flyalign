"""Three-animal study: results document for the case the plan calls "not testable" at the pilot stage (fewer than 10
channels survive).  Reads the six pilot files and library.json only (standard library, any Python 3).
Writes docs/threeanimal_results.md."""
import json
from pathlib import Path

RES = Path('results/threeanimal'); lib = json.load(open(RES / 'library.json')); ANIMALS = ('flywire', 'male', 'banc'); SIDES = ('left', 'right')
P = {(b, s): json.load(open(RES / ('pilot_%s_%s.json' % (b, s)))) for b in ANIMALS for s in SIDES}
nm = dict(flywire='FlyWire', male='male CNS', banc='BANC')
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
n_c = len(lib['candidates']); kept = lib['channels']; L = []; w = L.append
w('# Three animals (FlyWire female, male CNS, BANC female): results\n')
w('Plan: `docs/analysis_plan_threeanimal.md` (frozen before any simulation on BANC). Written by `scripts/x3_pilot_report.py` from the pilot files in `results/threeanimal/`.\n')
w('**Outcome: not testable. %d of the %d candidate channels survive the pilot (%s); the plan requires at least 10. The mixtures were not simulated and no translation was analysed, so the study says nothing for or against the claim. '
  'The channels are lost in BANC: under the wiring-only calibration its brain enters the runaway state ("ignition") for most single-channel stimuli.**\n' % (len(kept), n_c, ', '.join(kept)))
w(table(['instance', 'calibration scalar', 'neurons', 'connections', 'synapses', 'channels tripping the guard, of %d' % n_c, 'which'],
        [['%s %s' % (nm[b], s), '%.4f' % m['w_scale'], '{:,}'.format(m['connectome']['n_neurons']), '{:,}'.format(m['connectome']['n_connections']), '{:,}'.format(m['connectome']['n_synapses']),
          sum(i['ignited_at_step'] is not None for i in m['items']), ', '.join(i['id'] for i in m['items'] if i['ignited_at_step'] is not None) or 'none'] for (b, s), m in P.items()]) + '\n')
w('Spikes in the pilot (two trials of 0.5 s, each channel alone at 100 Hz; a run that trips the guard is stopped early for that trial):\n')
w(table(['channel'] + ['%s %s' % (nm[b], s) for (b, s) in P], [[c] + ['{:,}'.format(next(i['spikes'] for i in m['items'] if i['id'] == c)) + (' (tripped)' if next(i['ignited_at_step'] for i in m['items'] if i['id'] == c) is not None else '') for m in P.values()]
                                                               for c in lib['candidates']]) + '\n')
cal = P[('banc', 'left')]['calibration']
w('## What can be said\n')
w('- FlyWire and the male brain behave as in the two-animal study with the coarser Johnston\'s-organ channels: no FlyWire channel trips the guard, and in the male brain only LB1e on the left does, as before.')
w('- BANC, with every published connection counted and each synapse weighted by the calibration scalar %.4f (median over %d shared cell types of FlyWire\'s mean input synapses over BANC\'s; interquartile range of the per-type ratio %.2f to %.2f), is unstable for these stimuli. '
  'The scalar makes a typical BANC neuron receive as much total synaptic weight as its FlyWire counterpart; it does not make the network behave alike. Whether the cause is the synapse detection (far fewer synapses per connection, so each one carries more weight), missing transmitter predictions (counted as excitatory), or incomplete inhibitory neurons is not known from this run.'
  % (cal['w_scale'], cal['n_types'], cal['iqr'][0], cal['iqr'][1]))
w('- This is the pilot rule doing what it is for. It is not evidence about translation in either direction.\n')
w('## What a second attempt would need (not done; needs its own frozen plan)\n')
w('- A rule, fixed before looking at any translation result, for how BANC is turned into a network in a comparable operating regime: for example the threshold of at least 5 synapses per connection that the BANC authors use, applied to all three animals, with the calibration recomputed. '
  'Choosing among such rules by how many pilot stimuli ignite is legitimate only if the rule for choosing is written down first and the translation analysis is not run until it is fixed.')
w('- The female-to-female pair therefore remains open, and with it the "several fly brains" half of the target claim.\n')
w('## Deviations from the plan\n')
w('- The analysis job chained after the simulations was cancelled, since there was nothing to analyse.')
w('- No other deviations.')
with open('docs/threeanimal_results.md', 'w', encoding='utf-8', newline='\n') as f:      # (write_text has no newline argument before Python 3.10)
    f.write('\n'.join(L) + '\n')
print('written; channels kept:', kept)
