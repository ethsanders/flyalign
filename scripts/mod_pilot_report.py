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
med = lambda v: None if not v else (sorted(v)[len(v) // 2] if len(v) % 2 else (sorted(v)[len(v) // 2 - 1] + sorted(v)[len(v) // 2]) / 2)
g = lambda x: 'n/a' if x is None else f'{x:,.0f}'
rg = lambda v: 'n/a' if not v else (g(min(v)) if min(v) == max(v) else f'{g(min(v))} to {g(max(v))}')
def pilot(d):
    """{instance: dict(meta, items by channel)} for the instances present in folder d."""
    out = {}
    for b, s in INST:
        m = jl(Path(d) / f'pilot_{b}_{s}.json')
        if m is not None: out[(b, s)] = dict(meta=m, items={i['id']: i for i in m['items']})
    return out
def survivors(P):
    return sorted(set.intersection(*[{c for c, i in v['items'].items() if i['ignited_at_step'] is None} for v in P.values()])) if P else []
ntrip = lambda v: sum(i['ignited_at_step'] is not None for i in v['items'].values())

lib = jl(RES / 'library.json'); P = pilot(RES); look = jl(RES / 'pilot_look.json'); n_c = len(lib['candidates']); m0 = P[INST[0]]['meta']; dt_ms = m0['params']['dt'] * 1000
new_look = look is not None and isinstance(next(iter(look.values())).get('not_tripped'), dict)
by_n = collections.Counter(len(v) for v in lib['dropped_ignition'].values())
L = ['# The two-connectome result on olfactory channels: results\n',
     'Plan: `docs/analysis_plan_modalities.md` (frozen before the pilot). Written by `scripts/mod_pilot_report.py` from `results/modalities_olfactory/` '
     'and, for the exploratory part, `results/modalities_olfactory_dose/`.\n',
     f"**Outcome: not testable.** The plan says: \"If fewer than ten channels survive the pilot in a study, that study is not testable and is reported as such.\" "
     f"{len(lib['channels'])} of {n_c} candidate channels survived ({', '.join(lib['channels'])}). No library was simulated and M0, M1 and M4 were not tested.\n",
     '## The pilot fixed in advance\n',
     f"Each of the {n_c} candidate channels (olfactory receptor neuron types) alone at {m0.get('pilot_rate') or 100:g} Hz, {m0['seconds']:g} s, {m0['trials']} trials, guard {m0['guard']:,} spikes plus twice the number of stimulated neurons, per 10 ms.\n",
     table(['instance', 'weight scale', 'channels tripping the guard', 'channels not tripping it', 'median time of the stop (ms)', 'which channels do not trip it'],
           [[nm(b, s), f"{v['meta']['w_scale']:.4f}", ntrip(v), n_c - ntrip(v), g(med([i['ignited_at_step'] * dt_ms for i in v['items'].values() if i['ignited_at_step'] is not None])),
             ', '.join(sorted(c for c, i in v['items'].items() if i['ignited_at_step'] is None))] for (b, s), v in P.items()]) + '\n',
     f"A channel is dropped when it trips the guard in any of the four instances. Dropped: {len(lib['dropped_ignition'])} of {n_c}; of these, " +
     ', '.join(f'{by_n[k]} tripped it in {k} of 4 instances' for k in sorted(by_n, reverse=True)) + '.\n',
     '## Exploratory, after the outcome was known\n',
     'Nothing below was planned and nothing below tests a prediction. No comparison between the two connectomes has been computed on any olfactory simulation. '
     'What was run and why is recorded in `docs/exploratory_olfactory_dose.md`, written before the run.\n']
if new_look:
    rows = []
    for b, s in INST:
        o = look[f'{b}_{s}']; t, n = o['tripped'], o['not_tripped']
        rows.append([nm(b, s), o['n_tripped'], g(t['median_step'] * dt_ms), g(t['median_other_spikes']), g(t['median_other_neurons_active']),
                     ', '.join(f'{c or "(no class)"} {v:,}' for c, v in t['spikes_by_class'][:5]), o['n_not_tripped'], g(n['median_other_neurons_active']), g(n['max_other_neurons_active'])])
    L += ['### What had fired at 100 Hz (`pilot_look.json`)\n',
          '"Other neurons" are all neurons except the stimulated ones; counts are summed over the two trials; a stopped instance keeps its spikes up to the stop. '
          'Classes are the FlyWire cell class and the male CNS superclass, which are not the same vocabulary.\n',
          table(['instance', 'channels tripping the guard', 'median time of the stop (ms)', 'median spikes of other neurons by then', 'median number of other neurons that had fired',
                 'their spikes by annotated class (summed over channels; five largest)', 'channels not tripping it', 'median number of other neurons that fired', 'largest number'], rows) + '\n']
rates = sorted((float(d.name[1:]), d) for d in DOSE.glob('r*') if d.is_dir() and '_' not in d.name) if DOSE.exists() else []
scan = []                                         # (rate, trips per instance, channels tripping nowhere, of those with >= 10 other neurons everywhere, look)
if rates and new_look:
    for r, d, Pr, lk in [(100.0, RES, P, look)] + [(r, d, pilot(d), jl(d / 'pilot_look.json')) for r, d in reversed(rates)]:
        if len(Pr) < 4 or lk is None: continue
        act = {k: {i['id']: i['other_neurons_active'] for i in lk[f'{k[0]}_{k[1]}']['items']} for k in INST}; sv = survivors(Pr)
        scan.append(dict(rate=r, trips=[ntrip(Pr[k]) for k in INST], nowhere=len(sv), resp10=sum(min(act[k][c] for k in INST) >= 10 for c in sv), resp50=sum(min(act[k][c] for k in INST) >= 50 for c in sv),
                         quiet=[lk[f'{k[0]}_{k[1]}']['not_tripped']['median_other_neurons_active'] for k in INST], loud=[lk[f'{k[0]}_{k[1]}']['tripped']['median_other_neurons_active'] for k in INST],
                         stop=[lk[f'{k[0]}_{k[1]}']['tripped']['median_step'] * dt_ms for k in INST], any50=[lk[f'{k[0]}_{k[1]}']['n_not_tripped_with_50_other_neurons'] for k in INST]))
    L += ['### Lower stimulation rates (single channels, same guard)\n',
          table(['rate (Hz)'] + [f'tripping the guard, {nm(b, s)} (of {n_c})' for b, s in INST] + ['median time of the stop (ms), range over instances', 'other neurons that had fired when a channel trips it (median; range over instances)',
                 'other neurons that fire when a channel does not (median; range over instances)', 'channels not tripping it with at least 50 other neurons firing (per instance)',
                 'channels tripping it in no instance', 'of those, at least 10 other neurons firing in every instance'],
                [[f"{x['rate']:g}" + (' (the planned pilot)' if x['rate'] == 100.0 else '')] + x['trips'] + [rg(x['stop']), rg(x['loud']), rg(x['quiet']), ', '.join(str(v) for v in x['any50']), x['nowhere'], x['resp10']] for x in scan]) + '\n']
hg = DOSE / 'r100_guard20000'; high = []
if (hg / 'pilot_look.json').exists():
    Ph = pilot(hg); lk = jl(hg / 'pilot_look.json')
    for (b, s), v in Ph.items():
        o = lk[f'{b}_{s}']; n = o['not_tripped']; per = None if n['median_other_spikes'] is None else n['median_other_spikes'] / (o['trials'] * o['seconds'] / 0.01)
        high.append(dict(name=nm(b, s), guard=o['guard'], trips=o['n_tripped'], n=o['n_not_tripped'], with50=o['n_not_tripped_with_50_other_neurons'], spikes=n['median_other_spikes'], per10ms=per,
                         neurons=n['median_other_neurons_active'], most=n['max_other_neurons_active']))
    L += [f"### 100 Hz with the guard at {high[0]['guard']:,} (left side of each connectome)\n",
          'The same pilot with the guard ten times higher, to see whether the activity levels off below it.\n',
          table(['instance', 'channels tripping this guard', 'channels not tripping it', 'of those, at least 50 other neurons firing', 'median spikes of other neurons (two trials of 0.5 s)',
                 'that is, per 10 ms', 'median number of other neurons that fired', 'largest number'],
                [[h['name'], h['trips'], h['n'], h['with50'], g(h['spikes']), g(h['per10ms']), g(h['neurons']), g(h['most'])] for h in high]) + '\n']
L += ['## Reading\n',
      '- That olfactory input drives the FlyWire model into a state of its own was known: reported by others (philshiu/Drosophila_brain_model issue 11) and seen in this project\'s first study '
      '(`docs/study_design.md`: 50 of 53 olfactory stimuli at 100 Hz, about 8,000 active neurons). The plan for this study should have named that as the expected obstacle and did not; the omission is the plan author\'s.',
      '- What the pilot adds: the same happens in the male CNS built from the official files, which carries its own transmitter predictions, at its calibrated weight scale.']
if scan:
    lo = scan[-1]
    L += [f"- Exploratory: lowering the rate does not open a usable range. From {scan[0]['rate']:g} to {lo['rate']:g} Hz the number of channels tripping the guard falls ({', '.join(str(v) for v in scan[0]['trips'])} to "
          f"{', '.join(str(v) for v in lo['trips'])} of {n_c} in the four instances), but a channel that does not trip it evokes almost nothing downstream (median number of other neurons firing {rg([v for x in scan for v in x['quiet']])} "
          f"over all rates and instances), and at no rate is there a channel that stays under the guard in all four instances with at least 10 other neurons firing in each "
          f"({', '.join(str(x['resp10']) for x in scan)} such channels at {', '.join('%g' % x['rate'] for x in scan)} Hz). The response is all or none at every rate tested, so no lower-rate study is proposed."]
if high:
    L += [f"- Exploratory: the guard is not what stands in the way. With the guard at {high[0]['guard']:,}, {' and '.join(str(h['trips']) for h in high)} of {n_c} channels were stopped ({' and '.join(h['name'] for h in high)}); the activity stays below it, averaging about "
          f"{' and '.join(g(h['per10ms']) for h in high)} spikes per 10 ms over the run, with {' and '.join(g(h['neurons']) for h in high)} other neurons firing (median over channels; at most {' and '.join(g(h['most']) for h in high)}). "
          f"{' and '.join(str(h['with50']) for h in high)} of {n_c} channels recruit at least 50 other neurons, and the median count is close to the largest, so the channels that respond end with about the same number of active neurons. Whether they are the same neurons was not computed here; `docs/study_design.md` found the active sets of two triggers in FlyWire to overlap almost completely."]
L += ['- The limit "touch and taste stimuli only" therefore stays next to the claim, with the reason: in this model, in both connectomes, input to an olfactory channel gives either next to no downstream response or one state of several thousand neurons, '
      'not a response that differs from channel to channel. The cell-type forward model of the main result is not built to predict such a state and was not asked to.',
      '\n## Deviations from the plan\n',
      '- The simulation job ended with an error instead of a message when the library had one channel (an empty fold cannot be turned into a stimulus). Nothing was simulated beyond the pilot and no analysis was run.']
Path('docs/modalities_olfactory_results.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')
print('survivors at 100 Hz:', lib['channels'], '| scan rates:', [x['rate'] for x in scan], '| high guard:', [(h['name'], h['trips'], h['neurons'], h['per10ms']) for h in high])
