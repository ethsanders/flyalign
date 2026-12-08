"""VNC study (stream C), testability pilot, annotations only: cell-type naming in the two nerve cords.
For the neurons each VNC build would keep, how often each candidate type column is filled, how many type names the two
animals share under each candidate naming, and what the candidate sensory channels look like.  Exploratory; writes
results/vnc/inspect_types.json.  No activity, no simulation."""
import json, os
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.feather as feather
MR = Path(os.environ['FLYALIGN_MALE_RAW']); BR = Path(os.environ['FLYALIGN_BANC_RAW']); out = Path('results/vnc'); out.mkdir(parents=True, exist_ok=True)
ma = feather.read_table(MR / 'body-annotations-male-cns-v1.0-minconf-0.5.feather').to_pandas()
bm = feather.read_table(BR / 'banc_888_meta.feather').to_pandas()
s = lambda df, c: df[c].fillna('').astype(str)
msc = s(ma, 'superclass'); mk = (msc.str.startswith('vnc') | msc.str.contains('ascending') | msc.str.contains('descending')) & (msc != '')
m = ma[mk].copy(); print('male kept', len(m), m['superclass'].value_counts().to_dict())
bsc = s(bm, 'super_class'); bk = ~bsc.isin(['', 'glia', 'trachea', 'not_a_neuron']) & ((s(bm, 'region') == 'ventral_nerve_cord') | bsc.str.contains('ascending') | bsc.str.contains('descending'))
b = bm[bk].copy(); print('banc kept', len(b), b['super_class'].value_counts().to_dict()); print('banc kept by region', b['region'].fillna('<NA>').value_counts().to_dict())
R = dict(male_kept=int(len(m)), banc_kept=int(len(b)), male_superclass=m['superclass'].value_counts().to_dict(), banc_super_class=b['super_class'].fillna('').value_counts().to_dict())
for c in ('type', 'mancType', 'flywireType', 'group'):
    R[f'male_fill_{c}'] = float((s(m, c) != '').mean()); print('male fill', c, R[f'male_fill_{c}'])
for c in ('cell_type', 'manc_cell_type', 'malecns_cell_type', 'fanc_cell_type', 'fafb_cell_type'):
    R[f'banc_fill_{c}'] = float((s(b, c) != '').mean()); print('banc fill', c, R[f'banc_fill_{c}'])
mt = set(s(m, 'type')) - {''}; mmt = set(s(m, 'mancType')) - {''}
R['overlap'] = {}
for c in ('cell_type', 'manc_cell_type', 'malecns_cell_type'):
    bt = set(s(b, c)) - {''}
    for mc, ms in (('type', mt), ('mancType', mmt)):
        sh = bt & ms; R['overlap'][f'banc_{c}__male_{mc}'] = dict(banc_types=len(bt), male_types=len(ms), shared=len(sh),
            banc_neurons_in_shared=int(s(b, c).isin(sh).sum()), male_neurons_in_shared=int(s(m, mc).isin(sh).sum()))
        print('overlap', c, mc, R['overlap'][f'banc_{c}__male_{mc}'])
# examples: where male type differs from mancType; BANC cell_type vs malecns_cell_type vs manc_cell_type
d = m[(s(m, 'type') != s(m, 'mancType')) & (s(m, 'mancType') != '')][['type', 'mancType', 'superclass']].head(15); print(d.to_string())
print(b[['cell_type', 'manc_cell_type', 'malecns_cell_type', 'super_class']].sample(25, random_state=0).to_string())
# sensory: male VNC sensory types with class, subclass, entry nerve and side counts
ms_ = m[s(m, 'superclass').str.contains('sensory')].copy(); ms_['side'] = s(ms_, 'somaSide').where(s(ms_, 'somaSide') != '', s(ms_, 'rootSide'))
g = ms_.groupby('type').agg(n=('bodyId', 'size'), L=('side', lambda x: int((x == 'L').sum())), R_=('side', lambda x: int((x == 'R').sum())),
                             cls=('class', lambda x: x.fillna('').mode().iat[0] if len(x.dropna()) else ''), sub=('subclass', lambda x: x.fillna('').mode().iat[0] if len(x.dropna()) else ''),
                             nerve=('entryNerve', lambda x: x.fillna('').mode().iat[0] if len(x.dropna()) else ''))
g = g[(g.L >= 5) & (g.R_ >= 5)]; print('male sensory types >=5/side', len(g)); print(g.sort_values('n', ascending=False).head(80).to_string())
bs = b[s(b, 'super_class').str.contains('sensory')]
for c in ('cell_type', 'manc_cell_type', 'malecns_cell_type'):
    gb = bs.groupby(s(bs, c)).agg(L=('side', lambda x: int((x == 'left').sum())), R_=('side', lambda x: int((x == 'right').sum())))
    gb = gb[(gb.index != '') & (gb.L >= 5) & (gb.R_ >= 5)]; sh = sorted(set(gb.index) & set(g.index))
    R[f'sensory_shared_{c}'] = dict(banc_types_5_per_side=int(len(gb)), shared_with_male_type=len(sh), shared=sh); print('BANC sensory', c, len(gb), 'shared', len(sh), sh[:60])
print(bs[['cell_type', 'manc_cell_type', 'malecns_cell_type', 'cell_class', 'cell_sub_class', 'body_part_sensory', 'side']].sample(30, random_state=1).to_string())
R['male_sensory_types'] = g.reset_index().to_dict(orient='records')
json.dump(R, open(out / 'inspect_types.json', 'w'), indent=1, default=str)
