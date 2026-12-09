"""Testability pilot of the depth study (docs/analysis_plan_depth.md, 'Pilot').  Counts only: no prediction is fitted or scored.
  python scripts/dp_pilot.py  ->  results/depth/pilot.json (per condition and direction: guard exclusions, stimuli qualifying in
  the D1 and D2 bins; the decision: condition and number of blocks of the main library)"""
import json, math
from pathlib import Path
import numpy as np
import xa_common as X, dp_common as DP

OUT = Path('results/depth'); EXCL_MAX = 0.20; TARGET = 100; FLOOR = 50; MIN_BLOCKS = 4; MAX_BLOCKS = 20; PER_BLOCK = 50
B = X.load('both'); types = np.array(sorted((set(B['flywire'].cell_type) | set(B['male'].cell_type)) - {''})); elig = DP.eligible(B, types)
KEYS = {'D1': ('any', '3'), 'D2': ('strong', '>=4'), 'any_ge4': ('any', '>=4')}
res = {}; adj = None
for c in DP.CONDITIONS:
    lib, inst = DP.load_instances(OUT / f'pilot_{c}', B, types)
    if adj is None: adj = {k: DP.adjacency(v['S'], v['n'])[0] for k, v in inst.items()}
    rows = {}
    for src, tgt in DP.DIRECTIONS:
        A, Bt = inst[src], inst[tgt]; ok = ~(A['ign'] | Bt['ign']); nm = len(ok)
        act_all = (A['F'].mean(1) > 0) | (Bt['F'].mean(1) > 0); cache = {}; q = {k: [] for k in KEYS}; chans = {k: set() for k in KEYS}
        for i in np.flatnonzero(ok):
            srcs = tuple(np.flatnonzero(Bt['nom'][i] > 0))
            if srcs not in cache: cache[srcs] = {a: DP.dist_from(adj[tgt][a], srcs) for a in DP.ADJ}
            act = act_all[i] & elig
            for k, (a, b) in KEYS.items():
                good = int((DP.bin_mask(cache[srcs][a], b) & act).sum()) >= 10; q[k].append(good)
                if good: chans[k] |= set(lib['mixtures'][i]['channels'])
        n_ok = int(ok.sum())
        rows['->'.join('_'.join(x) for x in (src, tgt))] = dict(n=nm, excluded=int(nm - n_ok), excluded_fraction=round(1 - n_ok / nm, 4),
            **{k: dict(qualifying=int(sum(v)), fraction_of_analysed=round(sum(v) / max(n_ok, 1), 4), channels=len(chans[k])) for k, v in q.items()})
    adm = all(r['excluded_fraction'] <= EXCL_MAX for r in rows.values())
    per_block = {k: min(r[k]['qualifying'] for r in rows.values()) for k in ('D1', 'D2')}   # expected per block = pilot count (one block)
    res[c] = dict(window_s=DP.CONDITIONS[c][0], rates_hz=DP.CONDITIONS[c][1:], directions=rows, admissible=adm, min_qualifying_per_block=per_block,
                  criterion=min(per_block.values()) / PER_BLOCK)
best = None
for c, r in res.items():                                   # first in the fixed order wins ties
    if r['admissible'] and (best is None or r['criterion'] > res[best]['criterion']): best = c
dec = dict(condition=best, n_blocks=None, testable_before_main={})
if best is not None:
    pb = res[best]['min_qualifying_per_block']
    need = {k: (math.ceil(TARGET / v) if v > 0 else None) for k, v in pb.items()}
    dec['testable_before_main'] = {k: bool(v > 0 and MAX_BLOCKS * v >= FLOOR) for k, v in pb.items()}
    feas = [n for k, n in need.items() if n is not None and dec['testable_before_main'][k]]
    dec['n_blocks'] = int(min(MAX_BLOCKS, max([MIN_BLOCKS] + feas))) if feas else MAX_BLOCKS
    dec['blocks_needed_per_prediction'] = need
json.dump(dict(plan='docs/analysis_plan_depth.md', rule=dict(max_excluded_fraction=EXCL_MAX, target_expected=TARGET, floor=FLOOR, min_blocks=MIN_BLOCKS, max_blocks=MAX_BLOCKS,
               stimuli_per_block=PER_BLOCK), conditions=res, decision=dec), open(OUT / 'pilot.json', 'w'), indent=1)
for c, r in res.items(): print(c, 'admissible', r['admissible'], 'min qualifying per block', r['min_qualifying_per_block'], {d: (v['excluded'], v['D1']['qualifying'], v['D2']['qualifying'], v['any_ge4']['qualifying']) for d, v in r['directions'].items()})
print('decision', dec)
