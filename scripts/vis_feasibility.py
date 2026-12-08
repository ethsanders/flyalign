"""Exploratory feasibility check (no analysis): which sensory cell types, by FlyWire class, have >= 5 neurons per
side in both FlyWire and the male CNS, and how many neurons.  python scripts/vis_feasibility.py"""
import sys, collections
sys.path.insert(0, 'scripts'); import xa_common as X
fw, ma = X.load('both')
cf, cm = fw.sensory_channels(5), ma.sensory_channels(5); cc = fw.info['cell_class']
by = collections.defaultdict(list)
for t in sorted(set(cf) & set(cm)):
    by[cc[cf[t][0][0]]].append((t, len(cf[t][0]), len(cf[t][1]), len(cm[t][0]), len(cm[t][1])))
for k, v in sorted(by.items()):
    print(f'== {k}: {len(v)} types'); [print('  ', *x) for x in v[:40]]
only_fw = sorted(set(cf) - set(cm)); print('FlyWire-only sensory types (>=5/side):', len(only_fw), only_fw[:60])
