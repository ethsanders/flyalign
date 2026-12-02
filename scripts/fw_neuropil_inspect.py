"""Exploratory, structure only: the FlyWire per-neuron neuropil synapse tables (Zenodo record 10676866) and how their
neuropil names line up with those of the Pacheco et al. 2021 file.  No activity is read.
  python -I scripts/fw_neuropil_inspect.py DIR_WITH_FEATHER_FILES COMPLETENESS_783.csv PACHECO_STRUCTURE.json OUT.json
"""
import json
import sys

import pandas as pd

d, comp, pstruct, outp = sys.argv[1:5]
ids = set(pd.read_csv(comp, index_col=0).index)
pach = [k for ds in json.load(open(pstruct))['datasets'] if ds['name'].endswith('neuropil_full_names') for k in ds['text_values']]
out = dict(note='exploratory; structure only', pacheco_names=pach, files={})
for kind in ('pre', 'post'):
    t = pd.read_feather(f'{d}/per_neuron_neuropil_count_{kind}_783.feather')
    idc = [c for c in t.columns if 'root' in c][0]; cnt = [c for c in t.columns if c.lower() == 'count'][0]
    names = sorted(t['neuropil'].astype(str).unique())
    base = sorted({n.rsplit('_', 1)[0] if n.rsplit('_', 1)[-1] in ('L', 'R') else n for n in names})
    out['files'][kind] = dict(columns=list(t.columns), dtypes={c: str(x) for c, x in t.dtypes.items()}, rows=int(len(t)), neurons=int(t[idc].nunique()),
                              neurons_in_model=int(len(set(t[idc]) & ids)), model_neurons=len(ids), synapses=int(t[cnt].sum()),
                              neuropil_names=names, base_names=base)
base = set(out['files']['post']['base_names'])
norm = lambda s: s.replace('_', '').upper()
lut = {norm(b): b for b in base}
out['match'] = {p: lut.get(norm(p)) for p in pach}
out['pacheco_unmatched'] = [p for p, v in out['match'].items() if v is None]
out['flywire_not_in_pacheco'] = sorted(base - set(v for v in out['match'].values() if v))
json.dump(out, open(outp, 'w'), indent=1)
for k, v in out['files'].items():
    print(k, {x: v[x] for x in ('columns', 'rows', 'neurons', 'neurons_in_model', 'model_neurons', 'synapses')})
print('base names', len(base), sorted(base))
print('pacheco unmatched', out['pacheco_unmatched'])
print('flywire not in pacheco', out['flywire_not_in_pacheco'])
