"""Candidate 8 of docs/analysis_plan_diag_baker.md (recording-side readout).  Runs on <cluster-login-host>, CPU.
  python -I scripts/bd_record.py --mat ~/incoming_baker/Baker_et_al_CB_psn_responses.mat [--out results/baker_diag]
Per fly and stimulus (pulse, sine, noise): noise-normalised response z, offset response O, and whether the stimulus
mean is below baseline by more than 2 baseline SD / sqrt(stimulus frames).  Class value = median over the class's
flies (the flies of results/baker/results.json).  Only per-class statistics are written.  The recorded file is
untrusted data: read in place with scipy.io, nothing in it is executed."""
import argparse, json
from pathlib import Path
import numpy as np, scipy.io as sio

ap = argparse.ArgumentParser(); ap.add_argument('--mat', required=True); ap.add_argument('--map', default='results/baker/mapping.json')
ap.add_argument('--results', default='results/baker/results.json'); ap.add_argument('--out', default='results/baker_diag'); a = ap.parse_args()
d = sio.loadmat(a.mat, squeeze_me=True); key = [str(x) for x in np.atleast_1d(d['splitGAL4_lineKey'])]
lid = np.asarray(d['meanResponses_celltypeID']).ravel().astype(int); on = np.asarray(d['stimON']).ravel() > 0
first = int(np.argmax(on)); last = int(np.flatnonzero(on).max()); base = np.arange(len(on)) < first; off = (np.arange(len(on)) > last) & (np.arange(len(on)) <= last + 42)
ST = ('pulse', 'sine', 'noise'); Z, O, Rr, INH = {}, {}, {}, {}
for s in ST:
    X = np.asarray(d[f'meanResponses_{s}'], float); bm = np.nanmean(X[:, base], 1); sd = np.nanstd(X[:, base], 1); sm = np.nanmean(X[:, on], 1)
    Rr[s] = sm - bm; Z[s] = (sm - bm) / sd; O[s] = np.nanmean(X[:, off], 1) - bm; INH[s] = (sm - bm) < -2 * sd / np.sqrt(on.sum())
Rfly = np.mean([Rr[s] for s in ST], 0); okfly = np.isfinite(Rfly)
zf = np.mean([Z[s] for s in ST], 0); of = np.mean([O[s] for s in ST], 0)
res = json.load(open(a.results)); out = {}
for t in res['table']:
    m = (lid == key.index(t['line']) + 1) & okfly
    inh = np.concatenate([INH[s][m] for s in ST]); fin = np.concatenate([np.isfinite(Z[s][m]) for s in ST])
    out[t['cls']] = dict(flies=int(m.sum()), R_check=float(np.median(Rfly[m])), R_results_json=t['R'], z=float(np.nanmedian(zf[m])), O=float(np.nanmedian(of[m])),
                         inhibition_share=float(inh[fin].mean()), fly_stimulus_pairs=int(fin.sum()))
o = dict(plan='docs/analysis_plan_diag_baker.md', candidate=8, frames=dict(n=int(len(on)), first_stimulus=first, last_stimulus=last, baseline=int(base.sum()), offset_window=[last + 1, last + 42], offset_frames=int(off.sum())),
         R_reproduced=bool(all(abs(v['R_check'] - v['R_results_json']) < 1e-9 for v in out.values())), classes=out)
Path(a.out).mkdir(parents=True, exist_ok=True); json.dump(o, open(Path(a.out) / 'record.json', 'w'), indent=1); print('written', Path(a.out) / 'record.json', 'R reproduced:', o['R_reproduced'], o['frames'])
