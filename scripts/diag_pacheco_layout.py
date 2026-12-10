"""Deviation note for docs/analysis_plan_diag_pacheco.md (descriptive only; readings stay as frozen).
The recorded file holds three concatenated 61-point traces (pulse, sine, noise; 20 pre, 21 stimulus, 20 post points)
that share their timestamps, so the plan's 'timestamp order' interleaves them and each window's 'preceding 10
index-0 points' become the last pre-onset points of the three traces pooled.  This script recomputes the ROI
responses in FILE order (each stimulus window's own 10 preceding points) and reports the A4 negative share and the C3
coefficients under that baseline.  Reads the h5 and results/diag_pacheco/repro/results.json (table: size, model where).
  python scripts/diag_pacheco_layout.py --h5 FILE  ->  results/diag_pacheco/layout_sensitivity.json"""
import argparse, json
import numpy as np, h5py
from scipy import stats
ap = argparse.ArgumentParser(); ap.add_argument('--h5', required=True); a = ap.parse_args()
T = json.load(open('results/diag_pacheco/repro/results.json'))['table']; names = [t['neuropil'] for t in T]
size = np.array([t['size'] for t in T]); mw = np.array([t['model_where'] for t in T]); lsize = np.log(np.maximum(size, 1))
def pspear(x, y, covs=()):
    n = len(x); R = [stats.rankdata(v) for v in (x, y) + tuple(covs)]; C = np.column_stack([np.ones(n)] + R[2:])
    rx = R[0] - C @ np.linalg.lstsq(C, R[0], rcond=None)[0]; ry = R[1] - C @ np.linalg.lstsq(C, R[1], rcond=None)[0]; return round(float(rx @ ry / np.sqrt((rx @ rx) * (ry @ ry))), 4)
with h5py.File(a.h5, 'r') as f:
    d = f['dataset']; Z = np.asarray(d['median_z_scored_signal_per_roi'][()], float); si = np.asarray(d['stimuli_index_vector'][()]).ravel().astype(int)
    npl = np.asarray(d['neuropil_index_per_roi'][()]).ravel().astype(int); pn = [v.decode() for v in d['neuropil_full_names'][()]]; stimn = [v.decode() for v in d['stimuli_name_string'][()]]
pidx = {p: i + 1 for i, p in enumerate(pn)}; resp = np.zeros((3, Z.shape[1])); win = []
for s in (1, 2, 3):
    idx = np.flatnonzero(si == s); pre = np.flatnonzero(si[:idx[0]] == 0)[-10:]; resp[s - 1] = Z[idx].mean(0) - Z[pre].mean(0); win.append(dict(stimulus=stimn[s - 1], start=int(idx[0]), length=int(len(idx)), baseline=[int(pre[0]), int(pre[-1])]))
best = np.abs(resp).argmax(0); bv = resp[best, np.arange(resp.shape[1])]; cl = np.abs(bv) >= 1; neg = cl & (bv < 0); in36 = np.isin(npl, [pidx[p] for p in names])
c3 = {}
for s in range(3):
    rec = np.array([((np.abs(resp[s]) >= 1) & (npl == pidx[p])).sum() for p in names], float); c3[stimn[s]] = dict(regions_total=int(rec.sum()), r=pspear(rec, mw, (lsize,)))
rs = [v['r'] for v in c3.values()]
out = dict(note='deviation, descriptive only; the frozen readings use the timestamp-order rule', windows=win, classified=int(cl[in36].sum()), negative=int(neg[in36].sum()),
           negative_share=round(float(neg[in36].sum() / max(cl[in36].sum(), 1)), 4), C3=c3, C3_span=round(max(rs) - min(rs), 4))
json.dump(out, open('results/diag_pacheco/layout_sensitivity.json', 'w'), indent=1); print(out)
