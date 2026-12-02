"""Exploratory, annotations only (no activity is read): do the stimulated neurons of one animal fall in cell-type
groups that exist in the other animal?

Background (audit of 2026-12-02): the three-animal study stimulates by channel name (Johnston's-organ types reduced
to their zone, x3_common.channel_name), but scripts/x3_analyze.py builds its groups, and so the group wiring that the
wiring correction uses, from the exact cell type.  Where two animals name the same sensory neurons differently, the
source's sensory activity then meets empty rows of the target's wiring.

For every ordered pair of animals, side and channel of the library: the stimulated neurons of the source, and how many
of them have a cell type with at least one neuron on that side in the target.
  python scripts/x3_sensory_match.py   ->  <RES>/sensory_match.json
"""
import json

import numpy as np

import x3_common as C3

B = C3.load3()
lib = json.load(open(C3.RES / 'library.json'))
chans = [c if isinstance(c, str) else c['name'] for c in lib['channels']]
ch = {k: C3.channels(b) for k, b in B.items()}
ct = {k: np.asarray(b.cell_type, dtype=str) for k, b in B.items()}
side = {k: np.asarray(b.side) for k, b in B.items()}
present = {k: [set(ct[k][side[k] == s]) - {''} for s in (0, 1)] for k in B}

rows, summary = [], {}
for a in B:
    for b in B:
        if a == b:
            continue
        for s, sname in enumerate(C3.SIDES):
            tot = hit = 0
            for c in chans:
                idx = np.asarray(ch[a][c][s])
                types_here = ct[a][idx]
                ok = np.array([t in present[b][s] for t in types_here], bool)
                names = sorted(set(types_here.tolist()))
                rows.append(dict(source=a, target=b, side=sname, channel=c, driven=int(len(idx)), in_target_group=int(ok.sum()),
                                 source_types=names[:12], n_source_types=len(names)))
                tot += len(idx); hit += int(ok.sum())
            summary[f'{a}_{sname} -> {b}_{sname}'] = dict(driven=tot, in_target_group=hit, share=round(hit / max(tot, 1), 4))

by_channel = {}
for r in rows:
    k = r['channel']; d = by_channel.setdefault(k, dict(driven=0, in_target_group=0, with_banc=dict(driven=0, in_target_group=0),
                                                        flywire_male=dict(driven=0, in_target_group=0)))
    sub = d['with_banc'] if 'banc' in (r['source'], r['target']) else d['flywire_male']
    for dd in (d, sub):
        dd['driven'] += r['driven']; dd['in_target_group'] += r['in_target_group']
folds = lib.get('folds')
out = dict(note='exploratory; annotations only', rule=C3.RULE, channels=chans, folds=folds, summary=summary, by_channel=by_channel, rows=rows)
json.dump(out, open(C3.RES / 'sensory_match.json', 'w'), indent=1)
for k, v in summary.items():
    print(k, v)
print('folds', folds)
for k, v in by_channel.items():
    fm, wb = v['flywire_male'], v['with_banc']
    print(f"{k:22s} FlyWire-male {fm['in_target_group']}/{fm['driven']}   pairs with BANC {wb['in_target_group']}/{wb['driven']}")
