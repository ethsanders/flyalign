"""EXPLORATORY (no frozen plan; a diagnostic, not a test): for the cell types that results/sexpred found silent in one
connectome, compare their wiring in FlyWire and the male CNS, to see whether the silence is a matching or
reconstruction problem rather than a difference the model predicts.
  FLYALIGN_MALE_SOURCE=official python scripts/xa_silent_check.py -> results/silent_check/results.json"""
import json
from pathlib import Path
import numpy as np
import xa_common as X

R = json.load(open('results/sexpred/results.json')); out = Path('results/silent_check'); out.mkdir(parents=True, exist_ok=True)
B = X.load('both'); fw, ma = B['flywire'], B['male']
types = np.array(sorted((set(fw.cell_type) | set(ma.cell_type)) - {''})); T = len(types); lut = {t: i for i, t in enumerate(types)}
W = {k: b.group_wiring(types) for k, b in (('flywire', fw), ('male', ma))}
RAW = {k: np.asarray(abs(b.con.counts).sum(0)).ravel().astype(float) for k, b in (('flywire', fw), ('male', ma))}
P = {k: b.group_matrix(types, 'all') for k, b in (('flywire', fw), ('male', ma))}


def col(name, stim_side):
    t, where = name.rsplit(' (', 1); side = stim_side if where.startswith('stimulated') else 1 - stim_side
    return lut[t] * 2 + side, lut[t] * 2 + stim_side


rows = []
pairs = sorted({(r['channel'], r['group']) for r in R['silent_in_one']})
for c, g in pairs:
    row = dict(channel=c, group=g, silent_in='male' if max(next(r for r in R['silent_in_one'] if r['channel'] == c and r['group'] == g)['rate_male']) < 2 else 'female')
    for k in ('flywire', 'male'):
        S, n = W[k]; Pm, _ = P[k]; per = []
        for si in (0, 1):
            j, ch = col(g, si); cc = lut[c] * 2 + si; nn = max(n[j], 1)
            raw_in = float((Pm[:, j].T @ RAW[k]).item()) / nn if n[j] else float('nan')
            colw = np.asarray(S[:, j].todense()).ravel() / nn
            top = [f"{types[p // 2]} ({'stim' if p % 2 == si else 'other'}) {colw[p]:+.1f}" for p in np.argsort(-np.abs(colw))[:4] if colw[p] != 0]
            per.append(dict(n=int(n[j]), raw_input_synapses_per_neuron=round(raw_in, 1), from_channel_per_neuron=round(float(colw[cc]), 2), top_inputs_per_neuron=top))
        row[k] = per
    rows.append(row)
json.dump(dict(exploratory=True, rows=rows), open(out / 'results.json', 'w'), indent=1)
for r in rows[:60]:
    print(r['channel'], '|', r['group'], '| silent in', r['silent_in'], '| n fw/m', [x['n'] for x in r['flywire']], [x['n'] for x in r['male']],
          '| raw in fw/m', [x['raw_input_synapses_per_neuron'] for x in r['flywire']], [x['raw_input_synapses_per_neuron'] for x in r['male']],
          '| from channel fw/m', [x['from_channel_per_neuron'] for x in r['flywire']], [x['from_channel_per_neuron'] for x in r['male']])
    print('    fw', r['flywire'][0]['top_inputs_per_neuron'], '\n    m ', r['male'][0]['top_inputs_per_neuron'])
print('SILENT CHECK DONE')
