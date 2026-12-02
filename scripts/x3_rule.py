"""Second attempt at the three-animal study (docs/analysis_plan_threeanimal2.md): the pilot decision for one regime rule.
  python scripts/x3_rule.py --rule <rule>
Reads the six pilot files in <RES>/pilot_<rule>/ and applies the plan's criterion: the rule passes if at least 10
candidate channels trip the ignition guard in none of the six instances.  The outcome is appended to
<RES>/rule_selection.json; if the rule passes and no rule has been chosen yet, <RES>/rule.json is written and the six
pilot files are copied to <RES>/ for scripts/x3_library.py.  Exit code 0 = passes, 3 = does not.
Standard library only.  It looks at nothing but which runs tripped the guard."""
import argparse, json, shutil, sys
from pathlib import Path
import os

ap = argparse.ArgumentParser(); ap.add_argument('--rule', required=True); ap.add_argument('--need', type=int, default=10); a = ap.parse_args()
RES = Path(os.environ.get('FLYALIGN_X3_RES', 'results/threeanimal2')); d = RES / f'pilot_{a.rule}'; ANIMALS = ('flywire', 'male', 'banc'); SIDES = ('left', 'right')
cand, tripped = None, {}
for b in ANIMALS:
    for s in SIDES:
        m = json.load(open(d / f'pilot_{b}_{s}.json')); assert m['regime']['rule'] == a.rule, (m['regime'], a.rule)
        ids = [i['id'] for i in m['items']]; assert cand in (None, ids); cand = ids
        for i in m['items']:
            if i['ignited_at_step'] is not None: tripped.setdefault(i['id'], []).append(f'{b}_{s}')
kept = [c for c in cand if c not in tripped]; ok = len(kept) >= a.need
f = RES / 'rule_selection.json'; S = json.load(open(f)) if f.exists() else dict(need=a.need, tried=[])
S['tried'] = [t for t in S['tried'] if t['rule'] != a.rule] + [dict(rule=a.rule, candidates=len(cand), surviving=len(kept), channels=kept, tripped=tripped, passes=ok)]
json.dump(S, open(f, 'w'), indent=1)
if ok and not (RES / 'rule.json').exists():
    json.dump(dict(rule=a.rule, surviving=len(kept)), open(RES / 'rule.json', 'w'), indent=1)
    for b in ANIMALS:
        for s in SIDES:
            for e in ('json', 'npz'): shutil.copyfile(d / f'pilot_{b}_{s}.{e}', RES / f'pilot_{b}_{s}.{e}')
print(f"rule {a.rule}: {len(kept)} of {len(cand)} candidate channels survive the pilot; {'PASSES' if ok else 'does not pass'} (needs {a.need}); tripped: {tripped or 'none'}")
sys.exit(0 if ok else 3)
