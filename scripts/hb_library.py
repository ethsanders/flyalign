"""Hemibrain study library (docs/analysis_plan_hemibrain.md): a pure function of the pilot outcome (a candidate that
trips the ignition guard in any of the four instances is dropped) and the seed of xa_common.build_library."""
import json
import hb_common as H
import xa_common as X
cand, dropped = None, {}
for b, s in H.INSTANCES:
    it = json.load(open(H.RES / f'pilot_{b}_{s}.json'))['items']; ids = [i['id'] for i in it]; assert cand in (None, ids); cand = ids
    for i in it:
        if i['ignited_at_step'] is not None: dropped.setdefault(i['id'], []).append(f'{b}_{s}')
lib = X.build_library([c for c in cand if c not in dropped]); lib['candidates'] = cand; lib['dropped_ignition'] = dropped
p = H.RES / 'library.json'
if p.exists(): assert json.load(open(p)) == lib, 'library on disk differs'
else: json.dump(lib, open(p, 'w'), indent=1)
print(len(cand), 'candidates; dropped', dropped, ';', len(lib['channels']), 'channels;', len(lib['mixtures']), 'mixtures')
