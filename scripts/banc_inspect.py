"""EXPLORATORY inspection of the BANC v888 tables (docs/more_animals.md): can BANC be loaded as a `Brain` for this
study?  Measures what the documentation does not state: which rows are neurons of the brain, how many carry a cell
type shared with FlyWire and the male CNS, whether the study's sensory channels exist on both sides, proofreading
by region, and how connection counts compare.  No simulation.
  FLYALIGN_BANC_RAW=<dir with the two feather files> python scripts/banc_inspect.py
-> results/banc/inspect.json"""
import json, os
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.feather as feather
import xa_common as X
from flyalign.brains import shared_types

raw = Path(os.environ['FLYALIGN_BANC_RAW']); out = Path('results/banc'); out.mkdir(parents=True, exist_ok=True)
m = feather.read_table(raw / 'banc_888_meta.feather').to_pandas(); R = {}
s = lambda c: m[c].fillna('').astype(str)
R['rows'] = len(m); R['unique_ids'] = int(m['banc_888_id'].nunique())
R['region_by_super_class'] = pd.crosstab(s('region'), s('super_class')).to_dict()
R['proofread_by_region'] = pd.crosstab(s('region'), s('proofread')).to_dict()
R['status_top'] = s('status').value_counts().head(8).to_dict()
brain = m[s('region').isin(['central_brain', 'optic_lobe']) & ~s('super_class').isin(['', 'glia'])]
sb = lambda c: brain[c].fillna('').astype(str)
R['brain_neurons'] = dict(n=len(brain), by_region=sb('region').value_counts().to_dict(), by_side=sb('side').value_counts().to_dict(), proofread=sb('proofread').value_counts().to_dict(),
                          with_cell_type=int((sb('cell_type') != '').sum()), with_fafb_cell_type=int((sb('fafb_cell_type') != '').sum()), with_malecns_cell_type=int((sb('malecns_cell_type') != '').sum()),
                          with_transmitter=int((sb('neurotransmitter_predicted') != '').sum()),
                          fafb_type_by_region={r: [int(((sb('region') == r) & (sb('fafb_cell_type') != '')).sum()), int((sb('region') == r).sum())] for r in ('central_brain', 'optic_lobe')},
                          cell_type_equals_fafb_type=int(((sb('cell_type') == sb('fafb_cell_type')) & (sb('fafb_cell_type') != '')).sum()))
# overlap of type names with the two brains already in the study
B = X.load('both'); fw, ma = B['flywire'], B['male']
bt = np.where(sb('fafb_cell_type') != '', sb('fafb_cell_type'), sb('cell_type')).astype(str); side = sb('side').map({'left': 0, 'right': 1}).fillna(-1).astype(int).to_numpy(); sens = (sb('super_class').str.contains('sensory')).to_numpy()
def both_sides(types, sidev, ok):
    l = set(types[ok & (sidev == 0)]); r = set(types[ok & (sidev == 1)]); return (l & r) - {''}
banc_ns = both_sides(bt, side, ~sens); st2 = set(shared_types(fw, ma).tolist())
fw_ns = both_sides(fw.cell_type, fw.side, ~fw.sensory); ma_ns = both_sides(ma.cell_type, ma.side, ~ma.sensory)
R['types_non_sensory_on_both_sides'] = dict(flywire=len(fw_ns), male=len(ma_ns), banc=len(banc_ns), flywire_and_male=len(st2), flywire_and_banc=len(fw_ns & banc_ns), male_and_banc=len(ma_ns & banc_ns), all_three=len(st2 & banc_ns))
# units of the two-animal study (eligible types = shared, no sensory neuron): how many exist in BANC on both sides
R['share_of_flywire_male_shared_types_present_in_banc'] = round(len(st2 & banc_ns) / len(st2), 4)
# the study's sensory channels
lib = json.load(open('results/crossanimal_official/library.json')); chans = lib['candidates']
cf, cm = fw.sensory_channels(5), ma.sensory_channels(5); rows = {}
for c in chans:
    k = (bt == c) & sens; rows[c] = dict(banc_left=int((k & (side == 0)).sum()), banc_right=int((k & (side == 1)).sum()), flywire=[len(cf[c][0]), len(cf[c][1])], male=[len(cm[c][0]), len(cm[c][1])],
                                         banc_any_super_class=int((bt == c).sum()))
R['channels'] = rows; R['channels_with_5_per_side_in_banc'] = sum(1 for v in rows.values() if min(v['banc_left'], v['banc_right']) >= 5); R['n_candidate_channels'] = len(chans)
R['banc_sensory_types_top'] = pd.Series(bt[sens & np.isin(sb('region'), ['central_brain'])]).value_counts().head(40).to_dict()
# connections among brain neurons, at the threshold the paper uses
e = feather.read_table(raw / 'banc_888_edgelist_simple_v2.feather').to_pandas(); ids = set(brain['banc_888_id'].astype(str))
inb = e['pre'].isin(ids) & e['post'].isin(ids); e5 = e[inb & (e['count'] >= 5)]
R['edges'] = dict(rows=len(e), within_brain=int(inb.sum()), within_brain_count_ge5=len(e5), synapses_ge5=int(e5['count'].sum()), autapses=int((e['pre'] == e['post']).sum()),
                  flywire=dict(connections=int(fw.con.counts.nnz), synapses=int(abs(fw.con.counts).sum()), neurons=fw.n), male=dict(connections=int(ma.con.counts.nnz), synapses=int(abs(ma.con.counts).sum()), neurons=ma.n))
json.dump(R, open(out / 'inspect.json', 'w'), indent=1, default=str)
for k in ('rows', 'unique_ids', 'brain_neurons', 'types_non_sensory_on_both_sides', 'share_of_flywire_male_shared_types_present_in_banc', 'channels_with_5_per_side_in_banc', 'edges', 'proofread_by_region'): print(k, R[k])
print('region x super_class:'); print(pd.crosstab(s('region'), s('super_class')).T.to_string())
for c, v in rows.items(): print(f'{c:18s}', v)
print('sensory types in the central brain (top):', R['banc_sensory_types_top'])
