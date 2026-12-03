"""Results document of the olfactory study (docs/analysis_plan_modalities.md), which stopped at its pilot.  Standard library
only.  Reads results/modalities_olfactory/ (pilot metadata, library, pilot_look.json) and, if present, the exploratory
dose scan in results/modalities_olfactory_dose/ (docs/exploratory_olfactory_dose.md).  Writes docs/modalities_olfactory_results.md."""
import collections, json
from pathlib import Path

RES = Path('results/modalities_olfactory'); DOSE = Path('results/modalities_olfactory_dose'); INST = [(b, s) for b in ('flywire', 'male') for s in ('left', 'right')]
nm = lambda b, s: f"{'FlyWire' if b == 'flywire' else 'male'} {s}"
def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])
def jl(p):
    return json.load(open(p)) if Path(p).exists() else None
med = lambda v: 'n/a' if not v else (sorted(v)[len(v) // 2] if len(v) % 2 else (sorted(v)[len(v) // 2 - 1] + sorted(v)[len(v) // 2]) / 2)
g = lambda x: 'n/a' if x is None else f'{x:,.0f}'
def pilot(d):
    """{instance: {channel: item}} for the instances present in folder d."""
    out = {}
    for b, s in INST:
        m = jl(Path(d) / f'pilot_{b}_{s}.json')
        if m is not None: out[(b, s)] = dict(meta=m, items={i['id']: i for i in m['items']})
    return out
def survivors(P):
    return sorted(set.intersection(*[{c for c, i in v['items'].items() if i['ignited_at_step'] is None} for v in P.values()])) if P else []

lib = jl(RES / 'library.json'); P = pilot(RES); look = jl(RES / 'pilot_look.json'); n_c = len(lib['candidates']); m0 = P[INST[0]]['meta']; dt_ms = m0['params']['dt'] * 1000
by_n = collections.Counter(len(v) for v in lib['dropped_ignition'].values())
L = ['# The two-connectome result on olfactory channels: results\n',
     'Plan: `docs/analysis_plan_modalities.md` (frozen before the pilot). Written by `scripts/mod_pilot_report.py` from `results/modalities_olfactory/` '
     'and, for the exploratory part, `results/modalities_olfactory_dose/`.\n',
     f"**Outcome: not testable.** The plan says: \"If fewer than ten channels survive the pilot in a study, that study is not testable and is reported as such.\" "
     f"{len(lib['channels'])} of {n_c} candidate channels survived ({', '.join(lib['channels'])}). No library was simulated and M0, M1 and M4 were not tested.\n",
     '## The pilot fixed in advance\n',
     f"Each of the {n_c} candidate channels (olfactory receptor neuron types) alone at {m0.get('pilot_rate') or 100:g} Hz, {m0['seconds']:g} s, {m0['trials']} trials, guard {m0['guard']:,} spikes plus twice the stimulated spikes per 10 ms.\n",
     table(['instance', 'male weight scale' if False else 'weight scale', 'channels tripping the guard', 'channels not tripping it', 'median time of the stop (ms)', 'channels not tripping it'],
           [[nm(b, s), f"{v['meta']['w_scale']:.4f}", sum(i['ignited_at_step'] is not None for i in v['items'].values()), sum(i['ignited_at_step'] is None for i in v['items'].values()),
             g(med([i['ignited_at_step'] * dt_ms for i in v['items'].values() if i['ignited_at_step'] is not None])), ', '.join(sorted(c for c, i in v['items'].items() if i['ignited_at_step'] is None))] for (b, s), v in P.items()]) + '\n',
     f"A channel is dropped when it trips the guard in any of the four instances. Dropped: {len(lib['dropped_ignition'])} of {n_c}; of these, " +
     ', '.join(f'{by_n[k]} tripped it in {k} of 4 instances' for k in sorted(by_n, reverse=True)) + '.\n',
     '## Exploratory, after the outcome was known\n',
     'Nothing below was planned and nothing below tests a prediction. No comparison between the two connectomes has been computed on any olfactory simulation. '
     'What was run and why is recorded in `docs/exploratory_olfactory_dose.md`, written before the run.\n']
def look_rows(lk, P_):
    rows = []
    for b, s in INST:
        o = (lk or {}).get(f'{b}_{s}')
        if o is None: continue
        t, n = o['tripped'], o['not_tripped']; cl = ', '.join(f'{c or "(no class)"} {v:,}' for c, v in t['spikes_by_class'][:5])
        rows.append([nm(b, s), o['n_tripped'], g(t['median_step'] * dt_ms if t['median_step'] is not None else None), g(t['median_other_spikes']), g(t['median_other_neurons_active']), cl or 'n/a',
                     o['n_not_tripped'], g(n.get('median_other_neurons_active')), g(n.get('max_other_neurons_active'))])
    return table(['instance', 'channels tripping the guard', 'median time of the stop (ms)', 'median spikes of other neurons by then', 'median number of other neurons that fired',
                  'their spikes by annotated class (summed over channels; five largest)', 'channels not tripping it', 'median number of other neurons that fired', 'largest number'], rows)
if look is not None and 'not_tripped' in next(iter(look.values())) and isinstance(next(iter(look.values()))['not_tripped'], dict):
    L += ['### What had fired at 100 Hz (`pilot_look.json`)\n',
          '"Other neurons" are all neurons except the stimulated ones; counts are summed over the two trials; a stopped instance keeps its spikes up to the stop. '
          'Classes are the FlyWire cell class and the male CNS superclass, which are not the same vocabulary.\n', look_rows(look, P) + '\n']
rates = sorted((float(d.name[1:]), d) for d in DOSE.glob('r*') if d.is_dir() and '_' not in d.name) if DOSE.exists() else []
if rates:
    rows = []; allP = [(100.0, RES, P, look)] + [(r, d, pilot(d), jl(d / 'pilot_look.json')) for r, d in reversed(rates)]
    for r, d, Pr, lk in allP:
        if len(Pr) < 4: rows.append([f'{r:g}', 'incomplete'] + [''] * 6); continue
        sv = survivors(Pr); act = lambda c: min((i['other_neurons_active'] for k in INST for i in (lk or {}).get(f'{k[0]}_{k[1]}', {}).get('items', []) if i['id'] == c), default=None)
        a = {c: act(c) for c in sv} if lk else {}
        rows.append([f'{r:g}' + (' (the planned pilot)' if r == 100.0 else '')] + [sum(i['ignited_at_step'] is not None for i in Pr[k]['items'].values()) for k in INST] +
                    [len(sv), 'n/a' if not lk else sum(v is not None and v >= 50 for v in a.values()), 'n/a' if not lk else sum(v is not None and v >= 10 for v in a.values())])
    L += ['### Lower stimulation rates (single channels, same guard)\n',
          table(['rate (Hz)'] + [f'tripping the guard, {nm(b, s)} (of {n_c})' for b, s in INST] + ['channels tripping it in no instance', 'of those, at least 50 other neurons firing in every instance', 'of those, at least 10'], rows) + '\n']
hg = DOSE / 'r100_guard20000'
if (hg / 'pilot_look.json').exists():
    Ph = pilot(hg); lk = jl(hg / 'pilot_look.json'); gh = next(iter(Ph.values()))['meta']['guard']
    L += [f'### 100 Hz with the guard at {gh:,} (left side of each connectome)\n',
          f'The same pilot with the guard ten times higher, to see whether the activity levels off below it. A 10 ms window with {gh:,} spikes is a mean of about {gh / 0.01 / 139000:.0f} spikes per second per neuron over the whole brain.\n',
          look_rows(lk, Ph) + '\n']
L += ['## Reading\n',
      '- That olfactory input drives the FlyWire model into a brain-wide state was known: reported by others (philshiu/Drosophila_brain_model issue 11) and seen in this project\'s first study '
      '(`docs/study_design.md`: 50 of 53 olfactory stimuli at 100 Hz, about 3,300 of 5,177 Kenyon cells active). The plan for this study should have named that as the expected obstacle and did not; the omission is the plan author\'s.',
      '- What this pilot adds: the same happens in the male CNS built from the official files, which carries its own transmitter predictions, at its calibrated weight scale.',
      '- The limit "touch and taste stimuli only" therefore stays next to the claim, with the reason: in this model, smell cannot be tested at the stimulation rate fixed in advance.',
      '\n## Deviations from the plan\n',
      '- The simulation job ended with an error instead of a message when the library had one channel (an empty fold cannot be turned into a stimulus). Nothing was simulated beyond the pilot and no analysis was run.']
Path('docs/modalities_olfactory_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('survivors at 100 Hz:', lib['channels'], '| dose folders:', [f'{r:g}' for r, _ in rates], '| high guard:', (hg / 'pilot_look.json').exists())
