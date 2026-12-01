"""Three-animal study: build <RES>/library.json from the six pilots, by the rule of the two-animal study (a channel is
dropped if it trips the ignition guard in any instance) and with the same library function and seed."""
import json
import xa_common as X
import x3_common as C3
cand, dropped = None, {}
for b in C3.ANIMALS:
    for s in C3.SIDES:
        it = json.load(open(C3.RES / f'pilot_{b}_{s}.json'))['items']; ids = [i['id'] for i in it]; assert cand in (None, ids); cand = ids
        for i in it:
            if i['ignited_at_step'] is not None: dropped.setdefault(i['id'], []).append(f'{b}_{s}')
lib = X.build_library([c for c in cand if c not in dropped]); lib['candidates'] = cand; lib['dropped_ignition'] = dropped
p = C3.RES / 'library.json'
if p.exists(): assert json.load(open(p)) == lib, 'library on disk differs'
else: json.dump(lib, open(p, 'w'), indent=1)
print(len(cand), 'candidates; dropped', dropped, ';', len(lib['channels']), 'channels;', len(lib['mixtures']), 'mixtures; fold sizes', [len(f) for f in lib['folds']])
