"""Reproducibility check (docs/repro_results.md), part 3: conditioning of the threshold fit (translate.fit_transfer).
  REPRO_FIT_PROFILE=out.json [REPRO_FIT_RANK=k] python scripts/repro_fitcheck.py scripts/vision_analyze.py [args]
Runs the given analysis unchanged except that translate.fit_transfer is wrapped: every call records its whole grid
(theta, slope, sum of squared errors) in REPRO_FIT_PROFILE; with REPRO_FIT_RANK=k (k >= 1) the fit returns the grid point
with the k-th smallest error instead of the smallest (k = 0, the default, is the analysis as frozen); with
REPRO_FIT_TOL=t the runner-up is taken only where its error is within a fraction t of the smallest (near ties only).  Exploratory."""
import json, os, runpy, sys
import numpy as np
from flyalign import translate as tr_

RANK = int(os.environ.get('REPRO_FIT_RANK', '0')); TOL = float(os.environ.get('REPRO_FIT_TOL', '0')); PROF = os.environ['REPRO_FIT_PROFILE']; calls = []


def fit_transfer(d, x):
    d, x = d.ravel(), x.ravel(); pos = d[d > 0]
    grid = np.concatenate([[0.0], np.quantile(pos, np.linspace(0.05, 0.95, 19))]) if len(pos) else np.array([0.0])
    rows = []
    for th in grid:
        z = np.maximum(d - th, 0); a = (x * z).sum() / max((z * z).sum(), 1e-30); rows.append((float(th), float(a), float(((x - a * z) ** 2).sum())))
    order = sorted(range(len(rows)), key=lambda i: rows[i][2])     # stable: ties keep grid order, as the original loop does
    k = order[min(RANK, len(order) - 1)]
    if TOL > 0 and len(order) > 1 and rows[order[1]][2] <= rows[order[0]][2] * (1 + TOL): k = order[1]   # near tie: take the runner-up
    calls.append(dict(n=int(len(d)), sst=float(((x - x.mean()) ** 2).sum()), grid=rows, chosen=k, best=order[0]))
    return rows[k][0], rows[k][1]


tr_.fit_transfer = fit_transfer
sys.argv = sys.argv[1:]
try:
    runpy.run_path(sys.argv[0], run_name='__main__')
finally:
    json.dump(dict(rank=RANK, tol=TOL, script=sys.argv[0], calls=calls), open(PROF, 'w'))
