"""Vision study (docs/analysis_plan_vision.md): pilot decision and stimulus library, as frozen in the plan.
  FLYALIGN_XA_RES=results/vision/rule1 python scripts/vision_library.py
Reads pilot_<brain>_<side>.json and pilot_look.json in $FLYALIGN_XA_RES.  A channel is usable if it trips the ignition
guard in no instance and at least 10 neurons other than the driven ones fire in every instance.  With at least 3
usable channels the library is written: xa_common.build_library with one fold per channel (seed 20261202, as the
main study), followed by a block of cross-channel mixtures (every pair and the triple of usable channels, 6 rate draws
each, rates uniform 20 to 100 Hz, seed 20261209; kind 'cross', fold -1).  Otherwise the study is not testable and
library.json records that.  Looks at nothing but guard trips and counts of active neurons."""
import itertools, json
import numpy as np
import xa_common as X

R = X.RES; look = json.load(open(R / 'pilot_look.json')); cand = None; why = {}
for b in X.BRAINS:
    for s in X.SIDES:
        it = json.load(open(R / f'pilot_{b}_{s}.json'))['items']; ids = [i['id'] for i in it]; assert cand in (None, ids); cand = ids
        lk = {r['id']: r for r in look[f'{b}_{s}']['items']}
        for i in it:
            if i['ignited_at_step'] is not None: why.setdefault(i['id'], []).append(f'{b}_{s}: guard')
            elif lk[i['id']]['other_neurons_active'] < 10: why.setdefault(i['id'], []).append(f"{b}_{s}: {lk[i['id']]['other_neurons_active']} other neurons active")
usable = [c for c in cand if c not in why]
out = dict(candidates=cand, excluded=why, usable=usable, testable=len(usable) >= 3, sensory_sign=__import__('os').environ.get('FLYALIGN_SENSORY_SIGN', ''))
if out['testable']:
    lib = X.build_library(usable, n_folds=len(usable)); rng = np.random.default_rng(20261209); k = len(lib['mixtures'])
    for size in range(2, len(usable) + 1):
        for cs in itertools.combinations(sorted(usable), size):
            for rep in range(6):
                lib['mixtures'].append(dict(id=f'xc{k:03d}', fold=-1, kind='cross', channels=list(cs), rates=[round(float(r), 1) for r in rng.uniform(20, 100, size=len(cs))])); k += 1
    out.update(lib)
p = R / 'library.json'
if p.exists(): assert json.load(open(p)) == out, 'library on disk differs'
else: json.dump(out, open(p, 'w'), indent=1)
print(len(cand), 'candidates; excluded', why, '; usable', usable, '; testable', out['testable'], '; stimuli', len(out.get('mixtures', [])))
