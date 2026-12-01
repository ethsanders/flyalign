"""Build results/crossanimal/library.json from the pilot (docs/analysis_plan_crossanimal.md): a pure function of the pilot
outcome (which channels tripped the ignition guard) and the seed."""
import json
import xa_common as X
cand, dropped = None, {}
for b in X.BRAINS:
    for s in X.SIDES:
        it = json.load(open(X.RES / f'pilot_{b}_{s}.json'))['items']
        ids = [i['id'] for i in it]; assert cand in (None, ids); cand = ids
        for i in it:
            if i['ignited_at_step'] is not None: dropped.setdefault(i['id'], []).append(f'{b}_{s}')
lib = X.build_library([c for c in cand if c not in dropped]); lib['candidates'] = cand; lib['dropped_ignition'] = dropped
p = X.RES / 'library.json'
if p.exists(): assert json.load(open(p)) == lib, 'library on disk differs'
else: json.dump(lib, open(p, 'w'), indent=1)
print(len(cand), 'candidates; dropped', dropped, ';', len(lib['channels']), 'channels;', len(lib['mixtures']), 'mixtures; folds', lib['folds'])
