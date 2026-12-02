"""Exploratory, annotations only (no wiring analysis, no simulation): which sensory cell types could serve as
stimulus channels beyond touch and taste?  For every FlyWire sensory class: the sensory cell types with at least five
neurons on each side in both FlyWire and the male brain, with their neuron counts.
  FLYALIGN_MALE_SOURCE=official python scripts/mod_inspect.py  ->  results/modalities/inspect.json"""
import json
from pathlib import Path
import numpy as np
import xa_common as X

out = Path('results/modalities'); out.mkdir(parents=True, exist_ok=True)
B = X.load('both'); fw, ma = B['flywire'], B['male']; cf, cm = fw.sensory_channels(5), ma.sensory_channels(5); cc = fw.info['cell_class']
res = dict(note='exploratory; annotations only', sensory_neurons=dict(flywire=int(np.asarray(fw.sensory, bool).sum()), male=int(np.asarray(ma.sensory, bool).sum())),
           sensory_types_with_5_per_side=dict(flywire=len(cf), male=len(cm), both=len(set(cf) & set(cm))), classes={})
for t in sorted(set(cf) & set(cm)):
    k = str(cc[cf[t][0][0]]); res['classes'].setdefault(k, {})[t] = dict(flywire=[int(len(cf[t][0])), int(len(cf[t][1]))], male=[int(len(cm[t][0])), int(len(cm[t][1]))])
res['channels_per_class'] = {k: len(v) for k, v in res['classes'].items()}
res['flywire_only_by_class'] = {}
for t in sorted(set(cf) - set(cm)):
    res['flywire_only_by_class'].setdefault(str(cc[cf[t][0][0]]), []).append(t)
res['male_only'] = sorted(set(cm) - set(cf))
json.dump(res, open(out / 'inspect.json', 'w'), indent=1)
print(json.dumps(dict(sensory_neurons=res['sensory_neurons'], types=res['sensory_types_with_5_per_side'], channels_per_class=res['channels_per_class'],
                      flywire_only={k: len(v) for k, v in res['flywire_only_by_class'].items()}, male_only=len(res['male_only'])), indent=1))
