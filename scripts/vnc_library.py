"""Nerve-cord study (docs/analysis_plan_vnc.md): drop every candidate channel that tripped the ignition guard in any of
the four pilot instances, then build the stimulus library by the main study's rule (xa_common.build_library, same
seed).  -> results/vnc/library.json"""
import json
import xa_common as X
import vnc_common as V

pil = {f'{b}_{s}': json.load(open(V.RES / f'pilot_{b}_{s}.json')) for b in V.ANIMALS for s in V.SIDES}
cand = [i['id'] for i in pil['male_left']['items']]
dropped = {c: [k for k, p in pil.items() for i in p['items'] if i['id'] == c and i['ignited_at_step'] is not None] for c in cand}
dropped = {c: v for c, v in dropped.items() if v}
lib = X.build_library([c for c in cand if c not in dropped]); lib['dropped_by_pilot'] = dropped; lib['plan'] = 'docs/analysis_plan_vnc.md'
json.dump(lib, open(V.RES / 'library.json', 'w'), indent=1)
print(f"{len(cand)} candidates, {len(dropped)} dropped {dropped}, {len(lib['channels'])} channels, {len(lib['mixtures'])} stimuli, folds {[len(f) for f in lib['folds']]}")
