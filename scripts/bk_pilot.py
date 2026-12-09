"""Testability pilot for docs/analysis_plan_baker.md, run BEFORE the plan is frozen (model side only; no recording).
Counts (second pass, added before freezing: also the sign of the net synaptic input), over the recorded classes that map to FlyWire, how many are silent (< 1 Hz class mean) in the existing 80 Hz
JO-A + JO-B runs (results/pacheco/sim), in FlyWire by root and by type, and in the male CNS by type.  Prints counts
only; no per-class rate is printed or saved.
  python scripts/bk_pilot.py --map results/baker/mapping.json --out results/baker/pilot.json"""
import argparse, json
import numpy as np, scipy.sparse as sp
import x3_common as C3

ap = argparse.ArgumentParser(); ap.add_argument('--map', required=True); ap.add_argument('--sim', default='results/pacheco/sim'); ap.add_argument('--out', required=True); a = ap.parse_args()
mp = json.load(open(a.map)); cls = [c for c in mp['classes'] if c['mapped'] > 0]
meta = {b: json.load(open(f'{a.sim}/meta_{b}.json')) for b in ('flywire', 'male')}; k0 = meta['flywire']['rates'].index(80.0) * meta['flywire']['trials']; ntr = meta['flywire']['trials']
rate = {b: np.asarray(sp.load_npz(f'{a.sim}/counts_{b}.npz')[k0:k0 + ntr].mean(0)).ravel() / meta[b]['seconds'] for b in meta}
B = C3.load3(('flywire', 'male'), rule='none'); fw, ma = B['flywire'], B['male']
pos = {int(r): i for i, r in enumerate(np.asarray(fw.con.ids))}; ctf = np.asarray(fw.cell_type, dtype=str); ctm = np.asarray(ma.cell_type, dtype=str)
out = dict(n_classes=len(cls)); fr, ft, mt, mt_n = [], [], [], []
for c in cls:
    idx = [pos[int(r)] for r in c['roots'] if int(r) in pos]; fr.append(rate['flywire'][idx].mean() if idx else np.nan)
    ty = [t for t in c['flywire_cell_types'] if t]; mf = np.isin(ctf, ty); mm = np.isin(ctm, ty)
    ft.append(rate['flywire'][mf].mean() if mf.any() else np.nan); mt.append(rate['male'][mm].mean() if mm.any() else np.nan); mt_n.append(int(mm.sum()))
for nm, v in (('flywire_root', fr), ('flywire_type', ft), ('male_type', mt)):
    v = np.array(v, float); out[nm] = dict(defined=int(np.isfinite(v).sum()), silent_below_1Hz=int((v[np.isfinite(v)] < 1).sum()), zero=int((v[np.isfinite(v)] == 0).sum()))
C = fw.con.counts.tocsr(); I = np.asarray(C.T @ rate['flywire']).ravel()           # signed net synaptic input, synapses x Hz
ni = np.array([I[[pos[int(r)] for r in c['roots']]].mean() for c in cls]); out['flywire_root_net_input'] = dict(zero=int((ni == 0).sum()), positive=int((ni > 0).sum()), negative=int((ni < 0).sum()))
out['roots_found_in_model'] = int(sum(int(r) in pos for c in cls for r in c['roots'])); out['roots_total'] = int(sum(len(c['roots']) for c in cls))
out['male_classes_with_neurons'] = int(sum(n > 0 for n in mt_n))
json.dump(out, open(a.out, 'w'), indent=1); print(json.dumps(out))
