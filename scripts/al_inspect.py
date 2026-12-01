"""EXPLORATORY, wiring only (no simulation, no recorded activity is read).  What do the three connectomes hold for the
antennal lobe?  For every glomerulus with receptor neurons typed 'ORN_<glomerulus>': number of receptor neurons and of
uniglomerular projection neurons per side, and the synapses from receptor neurons onto projection neurons.
Used to decide whether a comparison with recorded glomerulus responses (docs/recorded_activity_datasets.md) is possible.
  python scripts/al_inspect.py        -> results/antennal_lobe/inspect.json"""
import json, re
from pathlib import Path
import numpy as np
import x3_common as X3

OUT = Path('results/antennal_lobe'); OUT.mkdir(parents=True, exist_ok=True)
B = X3.load3(); res = {}
for name, b in B.items():
    ct = np.asarray(b.cell_type, dtype=str); side = np.asarray(b.side); C = abs(b.con.counts).tocsr().astype(float)   # counts[pre, post]
    tot_in = np.asarray(C.sum(0)).ravel(); inh_in = np.asarray((b.con.counts.multiply(b.con.counts < 0)).sum(0)).ravel() * -1.0
    gl = sorted({t[4:] for t in np.unique(ct) if t.startswith('ORN_') and len(t) > 4}); pn_like = sorted({t for t in np.unique(ct) if re.search(r'PN$', t)})
    r = dict(w_scale=float(b.w_scale), n_orn_types=len(gl), pn_like_types=len(pn_like), glomeruli={}, orn_side_counts={int(s): int(((np.char.startswith(ct, 'ORN_')) & (side == s)).sum()) for s in (-1, 0, 1)})
    for g in gl:
        orn = np.flatnonzero(ct == 'ORN_' + g); pat = re.compile(r'^' + re.escape(g) + r'_[A-Za-z0-9]*PN$'); pnt = [t for t in pn_like if pat.match(t)]; pn = np.flatnonzero(np.isin(ct, pnt))
        e = dict(pn_types=pnt, orn=[int((side[orn] == s).sum()) for s in (0, 1)], orn_no_side=int((side[orn] < 0).sum()), pn=[int((side[pn] == s).sum()) for s in (0, 1)])
        for s, sn in ((0, 'left'), (1, 'right')):
            p = pn[side[pn] == s]
            blk = C[orn][:, p] if len(p) and len(orn) else None
            e[sn] = dict(orn_to_pn=float(blk.sum()) if blk is not None else 0.0, orn_to_pn_same_side=float(C[orn[side[orn] == s]][:, p].sum()) if blk is not None else 0.0,
                         pn_total_input=float(tot_in[p].sum()), pn_inhibitory_input=float(inh_in[p].sum()))
        r['glomeruli'][g] = e
    res[name] = r
    print(f"== {name}: w_scale {b.w_scale:.4f}; ORN types {len(gl)}; types ending in PN {len(pn_like)}; ORNs by side (none, left, right) {r['orn_side_counts']}")
allg = sorted(set().union(*(set(r['glomeruli']) for r in res.values())))
print('glomerulus | ' + ' | '.join(f'{n}: ORN l/r, PN l/r, ORN->PN synapses l/r' for n in res))
full = []
for g in allg:
    row = []; ok = True
    for n, r in res.items():
        e = r['glomeruli'].get(g)
        if e is None: row.append('absent'); ok = False; continue
        row.append(f"{e['orn'][0]}/{e['orn'][1]}, {e['pn'][0]}/{e['pn'][1]}, {e['left']['orn_to_pn']:.0f}/{e['right']['orn_to_pn']:.0f}"); ok &= min(e['pn']) > 0 and min(e['left']['orn_to_pn'], e['right']['orn_to_pn']) > 0
    full.append(g) if ok else None; print(g, '|', ' | '.join(row))
res['_summary'] = dict(glomeruli_any=allg, glomeruli_with_orn_and_pn_on_both_sides_in_all=full)
print('glomeruli with receptor and projection neurons and synapses between them on both sides in all three:', len(full), full)
json.dump(res, open(OUT / 'inspect.json', 'w'), indent=1)
